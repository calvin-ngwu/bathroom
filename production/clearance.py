import numpy as np,json
s=np.fromfile('scene','f').reshape(-1,12)
p=s[:,:3];x,y,z=p.T
id=s[:,10].astype(int)
sel=((id==25)&(x>1.039)&(y>.841))|((id==26)&(x>1.0308)&(y>.841)&(y<1.4688))|(((id==6)|(id==7))&(x>.97)&(x<1.10)&(y>1.37)&(y<1.394))
tri=sel.reshape(-1,3)
print('Door vertices',sel.sum(),'split triangles',np.count_nonzero(tri.any(1)!=tri.all(1)));assert not (tri.any(1)!=tri.all(1)).any()
def dims(title,find):
 pts=p[find];a=pts.min(0);b=pts.max(0);print(title,a.round(4),b.round(4),'inches',((b-a)/.0254).round(1))
 return a,b
dims('Vanity slab',(id==11)&(x>1)&(y>2.61)&(z<.89))
dims('Shower base',(id==11)&(y<1.58)&(z<.13))
dims('Standing bath',id==24)
dims('Moving door',sel)
wc=dims('Toilet',(x>1.2)&(y<.8)&(id==12))
pivot=np.array([1.03565,.841]);pts=p[sel,:2]-pivot
gap=3
for a in np.linspace(0,np.pi/2,181):
 new=pts@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])+pivot
 gap=min(gap,(new[:,1]-wc[1][1]).min())
print('Minimum Y separation from toilet bounding box (mm)',round(gap*1000))
assert gap>.1
