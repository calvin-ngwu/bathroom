import sys

import moderngl as gl, numpy as np,math,os,json,gzip,struct
from PIL import Image
from math import *
ctx=gl.create_context(standalone=True,backend='egl')
out='../dist/'
code=open(out+'scene.js').read()
h='#version 330\n#define textureCubeLodEXT textureLod\n#define texture2D texture\n'
v=h+'#define varying out\n#define attribute in\nin vec3 position,normal;in vec2 uv;uniform mat4 projectionMatrix,modelViewMatrix;\n'+code.split(chr(96))[1]
f=h+'#define varying in\nuniform vec3 cameraPosition;out vec4 FragColor;\n'+code.split(chr(96))[3].replace('gl_FragColor','FragColor')
pr=ctx.program(vertex_shader=v,fragment_shader=f)
pal=np.asarray(json.load(open(out+'palette.json')),dtype='f')
pr['colors'].write(pal[:,:3].copy());pr['surface'].write(pal[:,3:].copy())
meshes=[]
with gzip.open(out+'room.bin','rb') as fh:
 for k in range(6):
  n,l=struct.unpack('II',fh.read(8));bb=np.frombuffer(fh.read(n*24),'u1').reshape(24,-1).T.copy()
  a=bb.view('u2').astype('f')
  g=np.hstack([(a[:,:3]-18000)/10000,(bb[:,14:17].astype('f')-128)/127,(a[:,3:5]-20000)/10000,a[:,5:7]/65535,bb[:,17:18],bb[:,18:]/255]).astype('f')
  e=fh.read(4*l)
  meshes.append(ctx.vertex_array(pr,[(ctx.buffer(g.tobytes()),'3f 3f 2f 2f 1f 3f 3f','position','normal','uv','baked','matId','sun','evening')],ctx.buffer(e)))
textures=[]
for i,t in enumerate(['day','night','oak','sabbia','arab','runner','garden']):
 im=Image.open(out+t+'.webp').convert('RGB')
 if i>1:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 tex=ctx.texture(im.size,3,im.tobytes());tex.use(i);textures.append(tex)
 if i>1:tex.build_mipmaps();tex.anisotropy=6
 pr[['sunMap','nightMap'][i] if i<2 else t]=i
def norm(x):return x/np.linalg.norm(x)
def look(eye,d,up,asp,fov):
 a=norm(np.cross(d,up));b=norm(np.cross(a,d))
 mat=np.eye(4);mat[:3,:3]=[a,b,-d];mat[:3,3]=-mat[:3,:3]@eye
 s=1/tan(fov*pi/360)
 proj=np.array([[s/asp,0,0,0],[0,s,0,0],[0,0,-1.001,-.030015],[0,0,-1,0]])
 pr['projectionMatrix'].write(proj.astype('f').T.copy());pr['modelViewMatrix'].write(mat.astype('f').T.copy());pr['cameraPosition'].value=tuple(eye)
 return proj@mat
def draw(fbo,p,objects):
 fbo.use();fbo.clear(.90,.882,.855,1)
 pr['pass'].value=p
 ctx.enable_only(gl.CULL_FACE|gl.DEPTH_TEST)
 for i in objects:
  if i==3:
   ctx.enable(gl.BLEND);ctx.disable(gl.CULL_FACE)
  meshes[i].render()
pr['env']=7;pr['lookingGlass']=8
def cube(night):
 pr['night']=night
 fb=ctx.simple_framebuffer((256,256),components=3)
 env=ctx.texture_cube((256,256),3)
 for i in range(6):
  d=np.eye(3)[i//2]*(-1 if i%2 else 1)
  up=[0,-1,0] if not i in [2,3] else [0,0,1 if i==2 else -1]
  look(np.array([1.34,1.49,1.28]),d,up,1,90)
  draw(fb,2,[0,1,2,5])
  env.write(i,fb.read())
 env.build_mipmaps();env.use(7)
 textures.append(env)
def render(name,eye,yaw,pitch,hfov,w=1120,h=720,night=0,cut=False,plan=False):
 pr['night']=night
 eye=np.array(eye);up=[0,0,1];asp=w/h
 vfov=degrees(2*atan(tan(radians(hfov)/2)/asp))
 d=np.array([-sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)])
 tex=ctx.texture((w,h),3);mirror=ctx.framebuffer([tex],ctx.depth_renderbuffer((w,h)))
 vp=look(eye*[1,-1,1]+[0,6.299,0],d*[1,-1,1],up,asp,vfov)
 draw(mirror,1,[0,1,2,5,3]);tex.use(8)
 pr['mirrorVP'].write(vp.astype('f').T.copy())
 look(eye,d,up,asp,vfov)
 fb=ctx.simple_framebuffer((w,h),components=3,samples=4)
 draw(fb,3 if plan else 4 if cut else 0,[0,1]+([] if plan else [2,5])+[4,3])
 if plan:
  ctx.enable_only(gl.DEPTH_TEST)
  cap=ctx.program(vertex_shader="#version 330\nin vec3 pos;in float val;out float brightness;uniform mat4 vp;void main(){brightness=val;gl_Position=vp*vec4(pos,1.);}",fragment_shader="#version 330\nin float brightness;out vec4 c;void main(){c=vec4(vec3(.98,.96,.93)*brightness,1.);}")
  cap['vp'].write(look(eye,d,up,asp,vfov).astype('f').T.copy())
  verts=[]
  for j,(x,y,wid,dep) in enumerate([[-.071,1.6,.15,3.2],[1.37,3.26,3.032,.121],[2.82,2.03,.124,2.34],[2.44,.924,.88,.128],[2.06,.43,.122,.87],[.987,-.055,2.268,.115],[-.07,3.199,.15,.008],[2.003,-.055,.009,.114],[-.141,1.59,.012,3.2],[1.0,-.111,2.258,.011]]):
   heights=[1.53 if eye[0]<-.37 else 2.54,.88 if eye[1]>3.62 else 2.54,.05 if eye[0]>3.12 else 2.54,.72 if eye[0]>3.12 else 2.54,.72 if eye[0]>3.12 else 2.54,.98 if eye[1]<-.37 else 2.54]
   heights+= [heights[0],heights[5],heights[0],heights[5]]
   top=heights[j]+.022;bottom=2.526 if j<6 and heights[j]==2.54 else -.042
   for face in range(5):
    for u,v in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
     if face==0:verts.append((x+.5*u*wid,y+.5*v*dep,top,1))
     if face in (1,2):verts.append((x+.5*u*wid,y+.5*(face*2-3)*dep,top if v==1 else bottom,.89))
     if face in (3,4):verts.append((x+.5*(face*2-7)*wid,y+.5*u*dep,top if v==1 else bottom,.86))
  ctx.simple_vertex_array(cap,ctx.buffer(np.array(verts,'f').tobytes()),'pos','val').render()
 target=ctx.simple_framebuffer((w,h),components=3)
 ctx.copy_framebuffer(target,fb)
 Image.frombytes('RGB',(w,h),target.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('output/'+name+'.jpg',quality=96)
 for o in [fb,mirror,target,tex]:o.release()
if __name__=='__main__':
 cube(0.)
 render('first',[1.92,.137,1.31],.474,-.076,96,cut=True)
 render('second',[1.9,1.0,1.35],1.67,-.148,88)
 render('third',[1.46,1.244,1.41],.73,-.204,76)
 render('fourth',[1.43,1.15,1.43],-.29,-.19,78)
 render('fifth',[1.38,1.6,5.73],0,-1.57,64,900,900,plan=True)
 cube(1.)
 render('sixth',[1.92,.137,1.31],.474,-.076,96,night=1,cut=True)
