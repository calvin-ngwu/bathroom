import bpy as b, math, sys,os
from math import *
from mathutils import Vector,Matrix
s=b.context.scene
cam=s.camera
idx,res,count=map(int,sys.argv[-3:])
b.context.view_layer.update()
for o in list(s.objects):
 if o.type=='LIGHT':
  o.data.energy*=1.55 if o.location.x<0 and o.location.y<1.55 else .46
  continue
 if o.type not in ('MESH','CURVE'):continue
 m=o.data.materials[0].name
 pts=[o.matrix_world@Vector(pt) for pt in o.bound_box]
 x,y,z=sum(pts,Vector())/8
 if z>2.48 and m in ('Warm LED','Brushed nickel','Satin trim') or o.name=='Ceiling':
  o.hide_render=True;continue
 if x>2.675 or (x>2.61 and 1.975<y<2.56 and .64<z<1.43) or (x>1.964 and y<1.02 and .023<z<2.5) or (y>2.879 and z>1.11 and x>.12) or (m=='Limewash' and y>3.18):
  o.hide_render=True;continue
 if m=='Trees':o.hide_render=True;continue
 if m in ('Limestone','Sand grout') and z<0:
  o.hide_render=True;continue
 if x>1.82 and y<.9 and z>.47 and z<.775:
  o.hide_render=True;continue
 if m=='Satin trim' and y>3.17 and x>.45:o.hide_render=True
wall=b.data.materials['Limewash'];stone=b.data.materials['Limestone'];trim=b.data.materials['Satin trim'];grout=b.data.materials['Sand grout']
src=open('room.py').read()
exec(src[src.index('def mesh('):src.index('def profile(')])
import random
random.seed(11)
oak,marble=b.data.materials['Oak'],b.data.materials['Arabescato 4D']
# clipped floor
for i in range(5):
 for j in range(6):
  xmax=2.76 if j>=2 else 2.
  x0=i*.6;x1=min(xmax,x0+.6)
  y0=max(0.,j*.6-.2);y1=min(3.2,j*.6+.4)
  if x0>=xmax:continue
  box(stone,(x1+x0)/2,(y1+y0)/2,-.015,x1-x0-.0016,y1-y0-.0016,.03,.0009)
box(grout,1,.5,-.077,2.,1.,.114)
box(grout,1.38,2.1,-.077,2.76,2.2,.114)
# section and rim
for x,y,w,d,h in [(2.062,.493,.124,.988,.91),(2.443,.925,.648,.124,.912),(2.818,1.028,.116,.33,.196),(2.818,2.577,.116,1.246,.196),(2.818,1.574,.116,.762,.012),(1.38,3.26,2.98,.12,.879)]:
 box(wall,x,y,h/2-.05,w,d,h+.1,.002)
 box(trim,x,y,h+.009,w+.002,d+.002,.019,.002)
for x,y,w,d in [(-.068,1.551,.185,3.329), (1.076,-.052,2.10,.145)]:
 box(trim,x,y,2.547+(0.001 if w>1 else 0),w,d,.038,.004)
box(wall,-.139,.744,1.23,.039,1.491,2.59,.002)
box(wall,.524,-.07,1.23,1.06,.086,2.59,.002)
box(wall,-.096,3.209,1.264,.185,.021,2.544,.002)
box(wall,2.008,-.051,1.26,.016,.121,2.557,.001)
# opaque bottom
box(trim,1,.5,-.141,2.,1.,.035,.001)
box(trim,1.38,2.105,-.141,2.76,2.211,.035,.001)
# pale ambient sky
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.64,.78,1.10,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.42
def area(loc,target,power,size,col):
 l=b.data.lights.new('Skylight','AREA');l.energy=power;l.color=col;l.shape='DISK';l.size=size
 o=b.data.objects.new('Skylight',l);s.collection.objects.link(o);o.location=loc
 o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((2.5,2.7,5.9),(1.1,1.47,0),325,4.4,(1,.726,.515))
area((4.,.97,2.91),(.8,1.2,.72),104,2.8,(1,.85,.67))
# camera
center=Vector((1.322,1.547,1.08))
angle=2.335;tilt=.88
cam.location=center+Vector((sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)))*10
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=5.77
s.render.resolution_x=res;s.render.resolution_y=round(res*1.20)
s.cycles.samples=count;s.cycles.diffuse_bounces=3
s.view_layers[0].cycles.denoising_store_passes=True
s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
s.render.image_settings.color_depth='16'
os.makedirs('output', exist_ok=True)
s.render.filepath=os.path.abspath('output/shot%d.exr'%idx)
b.ops.render.render(write_still=True)
