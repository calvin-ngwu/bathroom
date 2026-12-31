#include <embree4/rtcore.h>
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <cstring>
#include <unordered_map>
#include <omp.h>
using namespace std;
struct V{
 float x,y,z;
 float& operator[](int j){return (&x)[j];}
 V operator+(V q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(V q)const{return {x-q.x,y-q.y,z-q.z};}
 V operator*(float k)const{return {x*k,y*k,z*k};}
 V operator*(V q)const{return {x*q.x,y*q.y,z*q.z};}
 V& operator+=(V q){return *this=*this+q;}
 float dot(V q)const{return x*q.x+y*q.y+z*q.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 float len(){return sqrtf(dot(*this));}
 V unit(){return *this*(1/max(.00000001f,len()));}
};
struct P{V p,n;float u,v,x,y,m,g;};
struct M{V col;float metal,r,e;string name;};
struct A{float x,y,w,h,t,u,v,l,b,a,c;};
struct Pair{
 V day,night;
 Pair operator*(float k){return {day*k,night*k};}
 Pair operator*(V k){return {day*k,night*k};}
 Pair operator+(Pair p){return {day+p.day,night+p.night};}
};
struct Sample{V p,n;int m=-1;};
RTCScene scene;
int W,H,T,R,N,S;
vector<P>p;vector<M>m;vector<A>a;
vector<int>indexRef;vector<Sample>samples;
vector<Pair>direct,light,prevL,indirect;
vector<unsigned>indices;
thread_local unsigned seed=42;
float rnd(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed*2.3283064365386963e-10f;}
V randomUnit(){float z=2*rnd()-1, r=sqrtf(max(0.f,1-z*z)),t=6.2831853f*rnd();return {r*cosf(t),r*sinf(t),z};}
bool shadow(V origin,V d,float dist){
 RTCRay ray={origin.x,origin.y,origin.z,.00005f,d.x,d.y,d.z,0.f,dist-.00012f,~0u,0,0};
 rtcOccluded1(scene,&ray);return ray.tfar<0;
}
int trace(V origin,V d,float &dist,int depth=0){
 RTCRayHit r={};r.ray={origin.x,origin.y,origin.z,.00005f,d.x,d.y,d.z,0.f,12,~0u,0,0};
 r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&r);
 if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return -1;
 dist=r.ray.tfar;
 int i=indices[r.hit.primID*3];auto q=&p[i];
 if(q->g==4&&depth<1){V o=origin+d*dist;d.y=-d.y;return trace(o+d*.0005f,d,dist,1);}
 float u=r.hit.u,v=r.hit.v,t=1-u-v;
 if(q->x<0)return indexRef[i+(u>t&&u>v?1:v>t?2:0)];
 int x=int(t*q[0].x+u*q[1].x+v*q[2].x+.5f),y=int(t*q[0].y+u*q[1].y+v*q[2].y+.5f);
 return y*W+x;
}
void init(){
 ifstream f("info");f>>W>>H>>T>>R>>N;m.resize(N);
 for(auto &z:m){f>>z.col.x>>z.col.y>>z.col.z>>z.metal>>z.r>>z.e>>z.name;}
 p.resize(T*3);a.resize(R);indexRef.resize(T*3,-1);samples.resize(W*H);
 fread(p.data(),sizeof(P),T*3,fopen("scene","rb"));fread(a.data(),sizeof(A),R,fopen("rects","rb"));
 for(int i=0;i<T*3;i+=3){
  if(p[i].g==3||p[i].g==5)continue;
  indices.insert(indices.end(),{(unsigned)i,(unsigned)i+1,(unsigned)i+2});
 }
 auto device=rtcNewDevice("threads=2");scene=rtcNewScene(device);auto geo=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p.data(),0,sizeof(P),p.size());
 rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,indices.data(),0,12,indices.size()/3);
 rtcCommitGeometry(geo);rtcAttachGeometry(scene,geo);rtcReleaseGeometry(geo);rtcCommitScene(scene);
 for(auto r:a){
  P pt=p[int(r.t)*3];V n=pt.n;
  int k=3-r.u-r.v;V face={};face[k]=n[k]>0?1:-1;
  for(int i=0;i<r.h;i++)for(int j=0;j<r.w;j++){
   V pos=pt.p;pos[int(r.u)]=r.l+r.a*clamp(j/(r.w-1),.0009f,.9991f);pos[int(r.v)]=r.b+r.c*clamp(i/(r.h-1),.0009f,.9991f);
   samples[int(r.y+i)*W+int(r.x+j)]={pos,face,int(pt.m)};
  }
 }
 unordered_map<string,int>unique;
 for(size_t i=0;i<p.size();i++){
  auto q=p[i];if(q.x>=0||q.g>=3)continue;
  string key((char*)&q,24);key.push_back(q.m);
  if(!unique.count(key)){unique[key]=samples.size();samples.push_back({q.p,q.n.unit(),int(q.m)});}
  indexRef[i]=unique[key];
 }
 printf("samples %zu\n",samples.size());fflush(stdout);
 direct.resize(samples.size());light.resize(samples.size());prevL.resize(samples.size());indirect.resize(samples.size());
}
V lamp(V o,V n,V l,float size,V col,float flux,int ns=1,float focus=0){
 V r=l-o;float ds=r.dot(r),d=sqrtf(ds);
 if(n.dot(r)<-size)return {};
 float val=0;
 for(int j=0;j<ns;j++){
  V dir=r+randomUnit()*size;
  float len=dir.len();dir=dir.unit();float cosine=n.dot(dir);
  if(cosine<=0)continue;
  float directional=focus>0?powf(max(0.f,dir.z),focus):1;
  if(directional<=0||shadow(o,dir,len))continue;
  val+=cosine*directional;
 }
 return col*(flux*val/(ds+size*size*2+.002f)/ns);
}
Pair lighting(Sample pt,int ns){
 V n=pt.n,o=pt.p+n*.00036f;
 V sun={},electric={};
 int count=ns/2;
 float r=rnd();
 for(int i=0;i<count;i++){
  V l={-.064f,1.84f+.98f*(i+rnd())/count,.925f+1.14f*fmodf(r+i*.618034f,1.f)};
  V v=l-o;float dist=v.len();V dir=v.unit();float f=n.dot(dir)*max(0.f,-dir.x);
  if(f>0&&!shadow(o,dir,dist))sun+=V{1.f,1.022f,1.065f}*(f*3.3f/((dist*dist+.05f)*count));
 }
 V white={1,.824,.655},gold={1,.627,.32};
 for(V loc: {V{1.57,.72,2.51},V{1.78,2.22,2.51},V{.553,.8,2.51},V{.56,2.44,2.51}}){
  electric+=lamp(o,n,loc,.024f,white,.265f,max(1,ns/16),1.9f);
 }
 for(float y:{.122f,1.48f}){
  electric+=lamp(o,n,{1.068f+y,3.03f,1.67},.044f,gold,.046f,max(1,ns/12));
  electric+=lamp(o,n,{1.068f+y,3.03f,1.89},.038f,gold,.039f,max(1,ns/12));
 }
 if(o.y<1.93&&o.x<1.35){
  int k=ns/3;
  for(int i=0;i<k;i++){
   float x=1.52f+.99f*(i+rnd())/k;
   electric+=lamp(o,n,{-.018f,2.76f-x,1.44f},.004f,gold,.13f/k,1,1.f);
  }
 }
 return {sun+electric*.55f,electric*1.65f+sun*.025f};
}
int main(int argc,char**argv){
 double start=omp_get_wtime();
 init();int K=atoi(argv[1]);int Npts=samples.size();
 vector<int>links(size_t(Npts)*K,-1);
 #pragma omp parallel for schedule(dynamic,128)
 for(int i=0;i<Npts;i++){
  auto pt=samples[i];if(pt.m<0)continue;
  seed=131+unsigned(i)*906587U;
  V n=pt.n,o=pt.p+n*.00044f;
  int ns=K;
  if(pt.m==6||pt.m==7||pt.m==13)ns=min(K,16);
  direct[i]=lighting(pt,ns);
  V u=n.cross(abs(n.z)<.9f?V{0,0,1}:V{1,0,0}).unit(),v=n.cross(u);
  float rot=rnd(),off=rnd();
  for(int j=0;j<ns;j++){
   float t=6.2831853f*fmodf(j*.618033989f+rot,1.f),z=(j+off)/ns;
   V dir=(u*cosf(t)+v*sinf(t))*sqrtf(z)+n*sqrtf(1-z);
   float d=0;int hit=trace(o,dir,d);
   links[size_t(i)*K+j]=hit;
  }
 }
 printf("rays %.1f sec\n",omp_get_wtime()-start);fflush(stdout);
 for(int it=0;it<6;it++){
  #pragma omp parallel for
  for(int i=0;i<Npts;i++){
   int id=samples[i].m;if(id<0)continue;
   Pair accum={};
   int ns=(id==6||id==7||id==13)?min(K,16):K;
   if(it)for(int j=0;j<ns;j++){
    int k=links[size_t(i)*K+j];if(k>=0)accum=accum+prevL[k];
   }
   indirect[i]=accum*(1.f/ns);
   Pair irr=direct[i]+indirect[i];
   V albedo=m[id].col*.843f;
   if(id==10)albedo={.286,.125,.053};
   if(id==11)albedo={.70,.68,.633};
   light[i]=irr*albedo;
  }
  swap(light,prevL);
 }
 for(int i=0;i<Npts;i++){
  light[i]=direct[i]+indirect[i];
 }
 fwrite(light.data(),sizeof(Pair),light.size(),fopen("light","wb"));
 fwrite(indexRef.data(),4,indexRef.size(),fopen("ref","wb"));
 printf("done %.1f sec\n",omp_get_wtime()-start);
}
