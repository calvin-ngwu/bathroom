import bpy as b,numpy as np,json
from mathutils import Vector
s=b.context.scene
dg=b.context.evaluated_depsgraph_get()
tables={};specs={};tris=[]
for obj in s.objects:
 if obj.type not in ('MESH','CURVE') or obj.hide_render:continue
 eo=obj.evaluated_get(dg);me=eo.to_mesh()
 me.transform(eo.matrix_world)
 if eo.matrix_world.to_3x3().determinant()<0:me.flip_normals()
 me.calc_loop_triangles()
 m=me.materials[0]
 if not m.name in tables:
  tables[m.name]=[]
  p=m.node_tree.nodes['Principled BSDF']
  specs[m.name]=[list(m.diffuse_color[:3]),m.metallic,m.roughness,p.inputs['Emission Strength'].default_value]
 count=len(me.loop_triangles)
 if count==0:continue
 xyz=np.empty(3*len(me.vertices),np.float32);me.vertices.foreach_get('co',xyz)
 vert=np.empty(3*count,np.int32);me.loop_triangles.foreach_get('vertices',vert)
 loop=np.empty(3*count,np.int32);me.loop_triangles.foreach_get('loops',loop)
 normal=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',normal)
 uv=np.zeros(len(me.loops)*2,np.float32)
 if me.uv_layers.active:me.uv_layers.active.data.foreach_get('uv',uv)
 tables[m.name].append(np.hstack((xyz.reshape(-1,3)[vert],normal.reshape(-1,3)[loop],uv.reshape(-1,2)[loop])))
 eo.to_mesh_clear()
with open('raw.bin','wb') as f:
 for k,v in tables.items():
  a=np.vstack(v).reshape(-1,3,8)
  ar=np.linalg.norm(np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3]),axis=1)/2
  a=a[ar>1e-11]
  a.tofile(f)
  print(k,len(a),round(sum(ar),2))
  specs[k].append(len(a))
json.dump(specs,open('raw.json','w'))
