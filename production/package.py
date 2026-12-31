import numpy as np,json,gzip,os,struct
from PIL import Image,ImageFilter,ImageOps
from scipy.ndimage import gaussian_filter
out='../dist/'
W,H,T,R=json.load(open('atlas.json'))
s=np.fromfile('scene','f').reshape(-1,12);info=json.load(open('raw.json'))
rects=np.fromfile('rects','f').reshape(-1,11)
ref=np.fromfile('ref',np.int32)
light=np.fromfile('light','f').reshape(-1,6)
images=light[:W*H].reshape(H,W,6)
def enc(x):
 return np.rint(np.sqrt(np.minimum(np.maximum(x,0)*.36,1))*255).astype('uint8')
for x,y,w,h,*etc in rects:
 x,y,w,h=map(int,(x,y,w,h))
 part=images[y:y+h,x:x+w]
 b=gaussian_filter(part,[1.03,1.03,0],mode='nearest')
 smooth=gaussian_filter(part,[2.2,2.2,0],mode='nearest')
 d=abs(b-smooth)/(.15+b)
 mix=.55*np.clip(1-d*6.,0,1)
 part[:]=np.clip(part,b*.65,b*1.4)*.12+b*(.88-mix)+smooth*mix
 images[y-2:y+h+2,x-2:x+w+2]=np.pad(part,[(2,2),(2,2),(0,0)],mode='edge')
for i,name in enumerate(['day','night']):
 Image.fromarray(enc(images[:,:,i*3:i*3+3])).save(out+name+'.webp',quality=96,method=5)
refs=light[ref].copy()
refs[ref<0]=0
g=s[:,11].astype(int)

# preserve more precision on positions
z=np.empty((len(s),12),'u2')
z[:,:3]=np.round(s[:,:3]*10000+18000).clip(0,65535)
z[:,3:5]=np.round(s[:,6:8]*10000+20000).clip(0,65535)
z[:,5]=np.round((s[:,8]+.5)*65535/W).clip(0,65535)
z[:,6]=np.round((s[:,9]+.5)*65535/H).clip(0,65535)
buf=z.view('u1')
buf[:,14:17]=np.rint(s[:,3:6]*127+128).clip(1,255)
buf[:,17]=s[:,10]
buf[:,18:]=enc(refs)
pieces=[]
for k in range(6):
 bb=buf[g==k].copy()
 uniq,i,indices=np.unique(bb.view('V24').ravel(),return_index=True,return_inverse=True)
 verts=bb[i]
 pieces.append([len(verts),len(indices),verts.T.copy().tobytes()+indices.astype('u4').tobytes()])
 print(k,len(verts),len(indices))
with gzip.open(out+'room.bin','wb',compresslevel=6) as f:
 for n,l,data in pieces:f.write(struct.pack('II',n,l)+data)
json.dump([[*np.round(col,4).tolist(),met,r,e] for col,met,r,e,n in info.values()],open(out+'palette.json','w'))
for t in ['arab','oak','sabbia','garden','runner']:
 img=Image.open('textures/'+t+'.jpg').convert('RGB')
 if t=='oak':img=Image.blend(img,Image.new('RGB',img.size,(150,98,62)),.17)
 if t=='arab':img=ImageOps.autocontrast(img,cutoff=.25);img=Image.blend(Image.open('textures/'+t+'.jpg'),img,.58)
 img.save(out+t+'.webp',quality=90,method=5)
