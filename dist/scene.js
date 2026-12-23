import * as T from './three.js';
const vertexShader=`
attribute vec3 sun,evening;
attribute float matId;
attribute vec2 baked;
varying vec3 vN,vP,vDay,vNight;
varying vec2 vUV,vBake;
flat varying int mat;
void main(){
 vP=position; vN=normal; vDay=sun; vNight=evening; vUV=uv; vBake=baked; mat=int(matId+.5);
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}`;
const fragmentShader=`
varying vec3 vN,vP,vDay,vNight;
varying vec2 vUV,vBake;
flat varying int mat;
uniform vec3 colors[29],surface[29];
uniform sampler2D sunMap,nightMap,oak,sabbia,arab,runner,garden,lookingGlass;
uniform samplerCube env;
uniform float night;
uniform int pass;
uniform mat4 mirrorVP;
vec3 tonemap(vec3 v){
 v=max(v,vec3(0.));
 vec3 c=v*(2.51*v+.03)/(v*(2.43*v+.59)+.14);
 return pow(clamp(c,0.,1.),vec3(.454545));
}
vec3 linearize(vec3 s){return pow(s,vec3(2.2));}
vec3 boxProject(vec3 origin,vec3 dir){
 vec3 wall=mix(vec3(.0,.0,.0),vec3(2.76,3.20,2.54),step(vec3(0.),dir));
 vec3 dist=(wall-origin)/(dir+vec3(.0000001));
 return normalize(origin+max(.001,min(dist.x,min(dist.y,dist.z)))*dir-vec3(1.34,1.49,1.28));
}
float shine(vec3 r,vec3 pos,float size){
 vec3 L=pos-vP;
 float t=max(0.,dot(r,L));vec3 d=L-t*r;
 return exp(-dot(d,d)/(size*size+.0001));
}
void main(){
 if(pass==1&&vP.x<.051)discard;
 if(pass==3&&(vP.x<-.15||vP.x>2.89||vP.y<-.115||vP.y>3.325||(vP.x>2.12&&vP.y<.862)))discard;
 vec3 N=normalize(vN),V=normalize(cameraPosition-vP);
 if(dot(N,V)<0.)N=-N;
 vec3 R=reflect(-V,N);
 if(mat==14){
  vec4 uvM=mirrorVP*vec4(vP,1.);
  vec2 uv=uvM.xy/uvM.w*.5+.5;
  gl_FragColor=vec4(texture2D(lookingGlass,uv).rgb*vec3(.965,.975,.985),1.);return;
 }
 vec3 reflectColor=vec3(.5);
 float rough=surface[mat].y;
 if(pass!=2)reflectColor=textureCubeLodEXT(env,boxProject(vP,R),rough*5.).rgb;
 float f=pow(1.-clamp(dot(N,V),0.,1.),5.);
 if(mat==25){
  gl_FragColor=vec4(reflectColor*vec3(.91,1.,.994)+vec3(.025,.028,.028),min(.47,.08+f*.68));return;
 }
 vec3 albedo=colors[mat];
 if(mat==2)albedo=linearize(texture2D(sabbia,vUV).rgb);
 else if(mat==10)albedo=linearize(texture2D(oak,vUV).rgb);
 else if(mat==11)albedo=linearize(texture2D(arab,vUV).rgb);
 else if(mat==16)albedo=linearize(texture2D(runner,vUV).rgb);
 else if(mat==4||mat==28)albedo=linearize(texture2D(garden,vUV).rgb);
 vec3 sunLight=vDay;
 vec3 tungsten=vNight;
 if(vBake.x>0.){
  sunLight=texture2D(sunMap,vBake).rgb;
  tungsten=texture2D(nightMap,vBake).rgb;
 }
 vec3 irradiance=mix(sunLight*sunLight,tungsten*tungsten,night)/.36;
 vec3 diffuse=albedo*(irradiance+mix(vec3(.053,.05,.045),vec3(.021,.016,.012),night));
 if(mat==4)diffuse=albedo*mix(vec3(6.6,7.,7.5),vec3(.048,.086,.224),night)+mix(vec3(.51,.54,.62),vec3(.009,.015,.04),night);
 else if(mat==8||mat==15)diffuse=albedo*surface[mat].z*mix(.77,1.,night);
 else if(mat==1)diffuse=albedo*mix(.43,.21,night);
 vec3 lit=tonemap(diffuse*vec3(1.065,1.119,1.22));
 if(rough<.6&&pass!=2){
  float shineVal=shine(R,vec3(1.38,.72,2.528),.06+rough*.4)+shine(R,vec3(1.39,1.91,2.528),.06+rough*.4)
    +shine(R,vec3(2.15,2.69,2.528),.06+rough*.4)+shine(R,vec3(.56,2.44,2.528),.06+rough*.4);
  shineVal+=shine(R,vec3(.17,.122,1.77),.082+rough*.35)+shine(R,vec3(.17,1.48,1.77),.082+rough*.35);
  vec3 spec=shineVal*vec3(1.,.86,.68);
  if(surface[mat].x>.5){
   vec3 metal=clamp((reflectColor-.46)*1.43+.41,.025,1.)*sqrt(albedo);
   lit=mix(lit,metal,.78)+.047+spec*.65;
  }else{
   float fres=(.065+f*.43)*(1.-rough);
   lit=mix(lit,reflectColor,fres)+spec*.21*(1.-rough);
  }
 }
 if(mat==11&&vP.x<.52&&vP.z>.835&&vP.z<.877)lit=max(lit,vec3(.685,.662,.633)*(1.-.31*night));
 if(mat==5)lit+=vec3(.118,.095,.066)*(1.-night);
 gl_FragColor=vec4(lit,1.);
}`;
const vector=(x,y,z)=>new T.Vector3(x,y,z);
export async function createRoom(canvas){
 const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
 renderer.setClearColor(0xd2c8b7);
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(70,1,.015,30),mc=new T.PerspectiveCamera();
 camera.up.set(0,0,1);mc.up.copy(camera.up);
 const loader=new T.TextureLoader();
 async function texture(name){
  const t=await loader.loadAsync(name+'.webp');
  if(['day','night'].includes(name)){
   t.flipY=false;t.generateMipmaps=false;t.minFilter=T.LinearFilter;
  }else{t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy())}
  return t;
 }
 async function geometry(){
  const res=await fetch('./room.bin');
  if(!res.ok)throw Error('Geometry unavailable');
  const data=await res.arrayBuffer();
  const raw=new Uint8Array(data);
  if(raw[0]!==31||raw[1]!==139)return data;
  return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 }
 const [buf,palette,day,eve,oak,sabbia,arab,runner,garden]=await Promise.all([geometry(),fetch('palette.json').then(x=>x.json()),...['day','night','oak','sabbia','arab','runner','garden'].map(texture)]);
 const mirror=new T.WebGLRenderTarget(1024,768,{depthBuffer:true});
 const cube=new T.WebGLCubeRenderTarget(256,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const probe=new T.CubeCamera(.012,12,cube);
 probe.position.set(1.34,1.49,1.28);
 const uni={sunMap:day,nightMap:eve,oak,sabbia,arab,runner,garden,night:0,colors:palette.map(c=>vector(...c)),surface:palette.map(c=>vector(...c.slice(3))),pass:0,lookingGlass:mirror.texture,mirrorVP:new T.Matrix4(),env:null};
 const uniforms=Object.fromEntries(Object.entries(uni).map(([k,value])=>[k,{value}]));
 let at=0;
 const groups=[];
 for(let k=0;k<6;k++){
  const [n,l]=new Uint32Array(buf,at,2);at+=8;
  const source=new Uint8Array(buf,at,n*24);at+=n*24;
  const xyz=new Float32Array(n*3),norm=new Float32Array(n*3),uv=new Float32Array(n*2),bake=new Float32Array(n*2),id=new Uint8Array(n),sun=new Uint8Array(n*3),evening=new Uint8Array(n*3);
  for(let i=0;i<n;i++){
   const read=j=>source[i+n*j]+source[i+n*(j+1)]*256;
   for(let j=0;j<3;j++){
    xyz[i*3+j]=(read(2*j)-18000)/1e4;
    norm[i*3+j]=(source[i+n*(14+j)]-128)/127;
    sun[i*3+j]=source[i+n*(18+j)];evening[i*3+j]=source[i+n*(21+j)];
   }
   id[i]=source[i+n*17];
   uv[i*2]=(read(6)-2e4)/1e4;uv[i*2+1]=(read(8)-2e4)/1e4;
   bake[i*2]=read(10)/65535;bake[i*2+1]=read(12)/65535;
  }
  const geom=new T.BufferGeometry();
  for(const [key,a,count,normalized] of [['position',xyz,3],['normal',norm,3],['uv',uv,2],['baked',bake,2],['sun',sun,3,true],['evening',evening,3,true],['matId',id,1]]){
   geom.setAttribute(key,new T.BufferAttribute(a,count,normalized));
  }
  geom.setIndex(new T.BufferAttribute(new Uint32Array(buf,at,l),1));at+=l*4;
  const material=new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,side:k===3?T.DoubleSide:T.FrontSide,transparent:k===3,depthWrite:k!==3,forceSinglePass:true});
  const mesh=new T.Mesh(geom,material);scene.add(mesh);groups.push(mesh);
 }
 const caps=new T.Group();
 const capMat=new T.MeshBasicMaterial({color:0xfaf5ed});
 for(const [x,y,w,d] of [[-.071,1.6,.15,3.2],[1.38,3.26,3.05,.121],[2.82,2.03,.124,2.34],[2.38,.922,.76,.13],[2.056,.43,.116,.87],[.98,-.055,2.27,.115]]){
  const rim=new T.Mesh(new T.BoxGeometry(w,d,.038),capMat);
  rim.position.set(x,y,2.543);caps.add(rim);
 }
 scene.add(caps);caps.visible=false;
 function capture(){
  caps.visible=false;
  groups[3].visible=groups[4].visible=false;
  uniforms.pass.value=2;uniforms.env.value=null;
  probe.update(renderer,scene);
  uniforms.env.value=cube.texture;
  groups[3].visible=groups[4].visible=true;
  uniforms.pass.value=0;
 }
 capture();
 let lastEnv=0;
 const vp=new T.Matrix4(),frustum=new T.Frustum();
 function resize(){
  const w=canvas.clientWidth,h=canvas.clientHeight;
  const ratio=Math.min(2,window.devicePixelRatio,Math.sqrt(3400000/(w*h)));
  renderer.setPixelRatio(ratio);renderer.setSize(w,h,false);
  camera.aspect=w/h;
  mirror.setSize(Math.round(Math.min(w*ratio,1400)),Math.round(Math.min(h*ratio,1200)));
 }
 resize();
 function render(v){
  const {x,y,z,yaw,pitch,fov,night,cut,plan}=v;
  camera.fov=fov;
  camera.updateProjectionMatrix();
  camera.position.set(x,y,z);
  const dir=vector(-Math.sin(yaw)*Math.cos(pitch),Math.cos(yaw)*Math.cos(pitch),Math.sin(pitch));
  camera.lookAt(camera.position.clone().add(dir));camera.updateMatrixWorld();
  vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);frustum.setFromProjectionMatrix(vp);
  uniforms.night.value=night;
  groups[1].visible=groups[2].visible=groups[5].visible=true;
  caps.visible=false;uniforms.pass.value=0;
  if(Math.abs(night-lastEnv)>.49){capture();lastEnv=night}
  if(frustum.intersectsObject(groups[4])&&!plan){
   mc.position.set(.101-x,y,z);mc.lookAt(mc.position.clone().add(vector(-dir.x,dir.y,dir.z)));
   mc.projectionMatrix.copy(camera.projectionMatrix);mc.updateMatrixWorld();
   uniforms.mirrorVP.value.multiplyMatrices(mc.projectionMatrix,mc.matrixWorldInverse);
   uniforms.pass.value=1;groups[4].visible=false;
   uniforms.lookingGlass.value=null;
   renderer.setRenderTarget(mirror);renderer.render(scene,mc);renderer.setRenderTarget(null);
   uniforms.lookingGlass.value=mirror.texture;uniforms.pass.value=0;groups[4].visible=true;
  }
  caps.visible=plan;
  if(plan)uniforms.pass.value=3;
  groups[1].visible=!cut;groups[2].visible=!plan;groups[5].visible=!plan;
  renderer.render(scene,camera);
 }
 function project(xyz){
  let p=vector(...xyz).project(camera);
  return [(.5+p.x*.5)*canvas.clientWidth,(.5-p.y*.5)*canvas.clientHeight,p.z];
 }
 return {render,resize,project};
}
