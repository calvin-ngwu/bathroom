import numpy as np,json,os,sys
spec=json.load(open('raw.json'))
data=np.fromfile('raw.bin','f').reshape(-1,3,8)
ids=np.repeat(np.arange(len(spec)),[a[-1] for a in spec.values()])
p=data[:,:,:3];n=data[:,:,3:6]
c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(c,axis=1)*.5
norm=c/(2*a[:,None])
keep=np.ones(len(p),bool)
def mat(k):return list(spec).index(k)
def uses(k):return ids==mat(k)
def remove(k):keep[k]=False
q=p.mean(axis=1)
remove((uses('Limewash')|uses('Sand grout')|uses('Limestone'))&((q[:,0]<-.21)|(q[:,0]>2.8)|(q[:,1]>3.34)|(q[:,1]<-.021)|(q[:,2]>2.55)|(q[:,2]<-.003)))
remove(uses('Trees')&(norm[:,0]<.9))
remove(uses('Mirror')&(norm[:,1]>-.96))
remove(uses('Clear glass')&((norm[:,0]<.99)&(norm[:,1]>-.99)))
remove(uses('Limestone')&(q[:,2]<.001)&(norm[:,2]<.995))
remove(uses('Sand grout')&(q[:,2]<0)&(norm[:,2]<.95))
remove((q[:,0]<-.02)&(q[:,2]>2.2))
remove(uses('Limewash')&(q[:,0]<-.02)&(abs(norm[:,0])>.9))
# split meshes for cutaway views
group=np.zeros(len(p),int)
group[(q[:,0]>1.96)&(q[:,1]<1.025)&(q[:,2]>.025)&(q[:,2]<2.53)&(uses('Limewash')|uses('Satin trim'))]=1
group[(q[:,0]>1.827)&(q[:,1]<.8)&(q[:,2]>.45)&(q[:,2]<.84)]=1
group[(q[:,2]>=2.53)|(uses('Warm LED')&(q[:,2]>2.48))|((uses('Brushed nickel')|uses('Satin trim'))&(q[:,2]>2.49))]=2
group[uses('Clear glass')]=3
group[uses('Mirror')]=4
group[uses('Trees')]=5
remove(uses('Clear glass')&(a<.01))
mask=np.where(keep)[0];mask=mask[np.argsort(group[mask],kind='stable')]
group=group[mask];ids=ids[mask];p=p[mask];a=a[mask];n=n[mask];norm=norm[mask];data=data[mask]
def aligned(axis):
 return np.abs(norm[:,axis])>.99999
kmap=np.argmax(abs(norm),axis=1)
big=(aligned(0)|aligned(1)|aligned(2))&(a>.0008)&(group<3)&(~uses('Warm LED'))&(~uses('Sand grout'))
# Cut invisible faces from atlas
big&=~(uses('Limewash')&(np.abs(p[:,0,0]-.001)<.01)&(norm[:,0]<-.99))
big&=~(uses('Limestone')&(norm[:,1]>.99)&(p[:,0,1]>3.18))
big&=~(uses('Limestone')&(norm[:,0]>.99)&(p[:,0,0]>2.73))
big&=~(uses('Limewash')&(q[mask,1]>3.205))
bins={}
for i in np.where(big)[0]:
 k=kmap[i];key=(ids[i],k,np.sign(norm[i,k]),round(float(p[i,0,k]),5))
 bins.setdefault(key,[]).append(i)
# join touching triangles into planes
charts=[]
for key,faces in bins.items():
 k=key[1];u,v=[j for j in range(3) if j!=k]
 components=[]
 for idx in faces:
  pts=p[idx][:,[u,v]]
  lo=pts.min(axis=0);hi=pts.max(axis=0)
  lst=[idx];remain=[]
  for l,h,f in components:
   if np.all(h+.003>lo) and np.all(hi+.003>l):
    lo=np.minimum(lo,l);hi=np.maximum(hi,h);lst+=f
   else:remain.append((l,h,f))
  components=remain+[(lo,hi,lst)]
 for l,h,f in components:
  extent=h-l
  if extent.min()<.015:continue
  if extent[0]<extent[1]:l=l[::-1];extent=extent[::-1];axes=(v,u)
  else:axes=(u,v)
  charts.append((extent,l,axes,key,f))
density=int(sys.argv[1])
W=2048
uv=np.zeros((len(p),3,2),'f')-1
rects=[]
x=y=height=0
for extent,l,(u,v),key,f in sorted(charts,key=lambda z:-z[0][1]):
 w,h=np.ceil(extent*density).astype(int)+1
 if x+w+4>W:y+=height;x=0;height=0
 uv[f]=((p[f][:,:,[u,v]]-l)/extent)*[w-1,h-1]+[x+2,y+2]
 rects.append([x+2,y+2,w,h,f[0],u,v,*l,*extent])
 height=max(height,h+4);x+=w+4
H=int(y+height)
print('atlas',W,H,len(rects),sum(w*h for _,_,w,h,*_ in rects),flush=True)
np.array(rects,'f').tofile('rects')
for i in np.where((uses('Arabescato 4D')|uses('Oak')) & (np.abs(data[:,:,6:8]).max(axis=(1,2))<.001))[0]:
 u,v=[j for j in range(3) if j!=kmap[i]]
 data[i,:,6]=.11+p[i,:,u]/2.26
 data[i,:,7]=.49+p[i,:,v]/1.13
g=np.concatenate([data,uv,ids[:,None,None].repeat(3,1),group[:,None,None].repeat(3,1)],axis=2).astype('f')
g.tofile('scene')
json.dump([W,H,len(p),len(rects)],open('atlas.json','w'))
with open('info','w') as f:
 print(W,H,len(p),len(rects),len(spec),file=f)
 for k,(col,met,r,em,_) in spec.items():print(*col,met,r,em,k.replace(' ','_'),file=f)
print(np.bincount(group))
