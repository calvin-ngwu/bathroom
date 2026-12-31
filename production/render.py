import os
import bpy as b,math,sys
from mathutils import Vector
s=b.context.scene
cam=s.camera
idx,res,count=map(int,sys.argv[-3:])
if idx==0:
 for o in s.objects:
  x,y,z=o.location
  if o.type not in ['MESH','CURVE']:continue
  if o.type=="MESH" and (x>2.686 and z<2.54 or (x>2.61 and 1.975<y<2.56 and .65<z<1.43) or (x>1.807 and y<1.02 and .023<z<2.5)):o.visible_camera=False
  if o.type=='CURVE' and o.data.splines and o.data.splines[0].type=='BEZIER':
   pt=o.matrix_world@o.data.splines[0].bezier_points[0].co
   if pt.x>2.61 and 1.975<pt.y<2.56:o.visible_camera=False
loc,target,fov=[
 ((3.25,1.48,1.31),(.47,2.015,1.11),100),
 ((1.869,1.28,1.3),(1.869,3.2,1.05),83),
 ((1.81,2.05,1.30),(.3,2.32,.82),88),
 ((1.98,1.616,1.36),(.17,.62,1.02),88)
][idx]
cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.angle=math.radians(fov)
s.render.resolution_x=res;s.render.resolution_y=round(res*.75)
s.cycles.samples=count
s.view_layers[0].cycles.denoising_store_passes=True
s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
s.render.image_settings.color_depth='16'
os.makedirs('output', exist_ok=True)
s.render.filepath=os.path.abspath('output/shot%d.exr'%idx)
b.ops.render.render(write_still=True)
