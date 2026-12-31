from PIL import Image,ImageDraw,ImageFilter
import numpy as np,random,math
random.seed(19)
np.random.seed(7)
def tint(t,n,col,contrast):
 v=np.array(Image.open('inputs/'+t+'.jpg').convert('L'),float)
 v=(v-v.mean())/(v.std()+.001)
 a=(np.array(col)+v[:,:,None]*contrast).clip(0,255)
 Image.fromarray(a.astype('uint8')).resize((1536,1536)).save('textures/'+n+'.jpg',quality=94)
tint('oak_veneer_01','oak',[154,98,60],15)
tint('concrete_floor_02','sabbia',[218,206,186],10)
Image.open('inputs/marble.jpg').convert('RGB').rotate(90,expand=True).save('textures/arab.jpg',quality=99)
Image.open('inputs/leaves.jpg').crop((1700,650,3150,1670)).resize((860,650)).filter(ImageFilter.GaussianBlur(3)).save('textures/garden.jpg',quality=95)
w,h=700,1500
colors=['#CEC09E','#AA9676','#EBDFC6','#947F62','#CCB495','#897861','#B6AD91']
im=Image.new('RGB',(w,h),colors[0]);d=ImageDraw.Draw(im)
def line(pts,c,u=3): d.line(pts,fill=colors[c],width=u,joint='curve')
def flower(x,y,r,c=1,n=8):
 for k in range(n):
  t=math.pi*k*2/n
  def p(a,b):return x+r*(a*math.cos(t)+b*math.sin(t)),y+r*(a*math.sin(t)-b*math.cos(t))
  d.polygon([p(.12,0),p(.57,.19),p(.8,.16),p(1,0),p(.8,-.16),p(.57,-.19)],colors[c],colors[3],2)
  line([p(.28,0),p(.75,0)],2 if c!=2 else 1,3)
 for f,j in [(.32,3),(.24,2),(.13,1)]:
  m=f*r;d.ellipse((x-m,y-m,x+m,y+m),colors[j])
for l,c,u in [(3,3,6),(11,2,4),(18,1,5),(28,3,3),(34,2,61),(96,3,3),(104,4,8),(114,2,4),(122,3,4)]:
 d.rectangle((l,l,w-l,h-l),outline=colors[c],width=u)
for x,y,dx,dy,count in [(62,62,0,1,24),(w-62,62,0,1,24),(62,62,1,0,10),(62,h-62,1,0,10)]:
 for j in range(count+1):
  a,b=x+j*dx*57.5,y+j*dy*57.5
  flower(a,b,25,1 if j%2 else 6)
  if j<count:line([(a,b),(a+dx*29+dy*23*(-1)**j,b+dy*29+dx*23*(-1)**j),(a+dx*57.5,b+dy*57.5)],3,2)
for y in (350,750,1150):
 for r,c in [(210,3),(201,2),(192,6),(170,3),(166,0),(147,2),(122,1),(116,0)]:
  d.polygon([(350+r*math.cos(i*math.pi/16)*(1 if i%2==0 else .83),y+r*math.sin(i*math.pi/16)*(1 if i%2==0 else .83)) for i in range(32)],colors[c])
 flower(350,y,99,2,12)
 for k in range(12):
  t=k*math.pi/6
  flower(350+135*math.cos(t),y+135*math.sin(t),18,1,6)
 for dx in [-1,1]:
  for dy in [-1,1]:
   flower(350+dx*147,y+dy*138,49,2)
   for i in range(3):flower(350+dx*(199-i*61),y+dy*196,20,1)
v=np.asarray(im,float)
v=(v*.78+np.array([225,214,186])*.22)+np.random.normal(0,18,(h,w,1))+np.random.normal(0,7,(1,w,1))
v[::3]*=.91
Image.fromarray(v.clip(0,255).astype('uint8')).save('textures/runner.jpg',quality=94)
