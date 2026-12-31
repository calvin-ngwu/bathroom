import bpy as b, os, sys, random, math
from math import *
from mathutils import Vector,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.use_denoising=False
s.cycles.max_bounces=7
s.cycles.diffuse_bounces=4
s.cycles.glossy_bounces=4
s.cycles.transmission_bounces=7
s.cycles.transparent_max_bounces=14
s.cycles.sample_clamp_indirect=5
s.cycles.blur_glossy=.7
s.cycles.use_adaptive_sampling=False
s.world=b.data.worlds.new('Window light');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.74,.84,1,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.2
random.seed(21)
def rgb(hex):
 return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,c,rough=.45,metal=0,tex='',emit=0,bump=0):
 m=b.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;n=t.nodes;L=t.links.new
 p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=rgb(c)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 m.diffuse_color=rgb(c);m.metallic=metal;m.roughness=rough
 if tex:
  a=n.new('ShaderNodeTexImage');a.image=b.data.images.load(os.path.abspath(os.path.join('textures',tex+'.jpg')),check_existing=True)
  L(a.outputs[0],p.inputs['Base Color'])
 if bump:
  z=n.new('ShaderNodeBump');z.inputs['Strength'].default_value=.28;z.inputs['Distance'].default_value=bump
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=340;noise.inputs['Detail'].default_value=3
  coord=n.new('ShaderNodeTexCoord');L(coord.outputs['Object'],noise.inputs[0]);L(noise.outputs[0],z.inputs['Height']);L(z.outputs[0],p.inputs['Normal'])
 if emit:
  p.inputs['Emission Color'].default_value=rgb(c);p.inputs['Emission Strength'].default_value=emit
  if tex:L(a.outputs[0],p.inputs['Emission Color'])
 return m
wall=mat('Limewash','f7f2ea',.82,bump=.00032)
trim=mat('Satin trim','fbf7ef',.35)
grout=mat('Sand grout','c0b39e',.85)
stone=mat('Limestone','ded4c2',.49,0,'sabbia',bump=.00035)
marble=mat('Arabescato 4D','f2efe9',.24,0,'arab')
oak=mat('Oak','995431',.36,0,'oak',bump=.00024)
wood=mat('Oak edge','96532e',.44)
gap=mat('Shadow','38261d')
nickel=mat('Brushed nickel','b2afa9',.23,1)
chrome=mat('Polished nickel','c2c0bc',.125,1)
black=mat('Rubber','282523',.37)
white=mat('Porcelain','fcfcfa',.175)
tub=mat('Solid surface','fffefa',.27)
mirror=mat('Mirror','f9fbff',.008,1)
glass=mat('Clear glass','e9fffd',.03)
nt=glass.node_tree
p=nt.nodes.get('Principled BSDF');p.inputs['Metallic'].default_value=1
trans=nt.nodes.new('ShaderNodeBsdfTransparent');trans.inputs[0].default_value=(.987,.997,.994,1)
mix=nt.nodes.new('ShaderNodeMixShader');fres=nt.nodes.new('ShaderNodeFresnel');fres.inputs[0].default_value=1.43
for a,z in [(fres.outputs[0],mix.inputs[0]),(trans.outputs[0],mix.inputs[1]),(p.outputs[0],mix.inputs[2]),(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])]:nt.links.new(a,z)
edge=mat('Glass edges','6a8983',.16,.57)
linen=mat('Linen','c6b191',.85,bump=.0011)
ivory=mat('Cotton','fffcf3',.95,bump=.002)
shade=mat('Silk','ffd492',.73,emit=2.6,bump=.0004)
lightmat=mat('Warm LED','ffdfb7',emit=12)
leaf=mat('Olive','53602c',.52)
leaf2=mat('Sage','87905c',.52)
bark=mat('Stems','615132')
rug=mat('Oushak','c5b495',.91,0,'runner',bump=.002)
garden=mat('Trees','faffee',.82,0,'garden',emit=3.3)
sage=mat('Pottery','b8ac97',.67,bump=.001)
soap=mat('Amber','603116',.2)
paper=mat('Label','eee6d5',.61)
def mesh(name,verts,faces,m,smooth=False):
 d=b.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
 o=b.data.objects.new(name,d);s.collection.objects.link(o)
 d.materials.append(m)
 if smooth:
  for p in d.polygons:p.use_smooth=True
 return o
def project(o,ax,ay,sx,sy,dx=0,dy=0):
 d=o.data;uv=d.uv_layers.new()
 for l in d.loops:
  v=d.vertices[l.vertex_index].co
  uv.data[l.index].uv=(v[ax]/sx+dx,v[ay]/sy+dy)
def bevel(o,v,n=3):
 if v:
  a=o.modifiers.new('Eased','BEVEL');a.width=v;a.segments=n;a.harden_normals=True
  a=o.modifiers.new('Normals','WEIGHTED_NORMAL');a.keep_sharp=True
 return o
def box(m,x,y,z,w,d,h,r=0,uv=None,name=''):
 pts=[(a*w/2,b*d/2,c*h/2) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=mesh(name or m.name,pts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
 o.location=(x,y,z)
 if uv:project(o,*uv)
 elif m in (stone,marble,oak):
  a=o.data.uv_layers.new()
  off1,off2=random.random(),random.random()
  for p in o.data.polygons:
   i,j=[(1,2),(0,2),(0,1)][max(range(3),key=lambda k:abs(p.normal[k]))]
   for l in p.loop_indices:
    v=o.data.vertices[o.data.loops[l].vertex_index].co
    if m==stone:u,t=v[i]/1.7+off1,v[j]/1.7+off2
    elif m==marble:u,t=v[i]/2.5+.5,v[j]/1.25+.5
    else:u,t=v[i]/1.12+off1,v[j]/1.12+off2
    a.data[l].uv=(u,t)
 return bevel(o,r)
def profile(m,x,y,z,rings,n=48,powr=1,cap=True,flute=0):
 vs=[];fs=[]
 for k,q in enumerate(rings):
  rx,ry,H=(q[0],q[0],q[1]) if len(q)==2 else q
  for i in range(n):
   a=2*pi*i/n;f=1+flute*(-1)**i
   vs.append((rx*copysign(abs(cos(a))**powr,cos(a))*f,ry*copysign(abs(sin(a))**powr,sin(a))*f,H))
   if k:
    j=(k-1)*n+i;t=(k-1)*n+(i+1)%n;fs.append((j,t,t+n,j+n))
 if cap:fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
 o=mesh(m.name,vs,fs,m,True);o.location=(x,y,z)
 if cap:
  for f in o.data.polygons[-2:]:f.use_smooth=False
 return o
def rod(m,a,c,r,r2=None,n=24,e=0):
 A=Vector(a);C=Vector(c);v=C-A
 o=profile(m,*A,[(r,0),(r if r2==None else r2,v.length)],n)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 return bevel(o,e,2)
def cyl(m,x,y,z,r,h,e=.001):
 return rod(m,(x,y,z-h/2),(x,y,z+h/2),r,n=48,e=e)
def ball(m,x,y,z,a,b=None,c=None,n=22):
 return profile(m,x,y,z,[(a*cos(t*pi/14),(b or a)*cos(t*pi/14),(c or a)*sin(t*pi/14)) for t in range(-7,8)],n)
def pipe(m,points,r):
 cu=b.data.curves.new('Bend','CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for p,c in zip(sp.bezier_points,points):p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
 o=b.data.objects.new(m.name,cu);s.collection.objects.link(o);cu.materials.append(m);return o
def lamp(loc,targ,power,size,col='fff4dc',sizey=0):
 l=b.data.lights.new('Glow','AREA' if targ else 'POINT');l.energy=power;l.color=rgb(col)[:3]
 o=b.data.objects.new('Glow',l);s.collection.objects.link(o);o.location=loc
 if targ:
  l.shape='RECTANGLE' if sizey else 'DISK';l.size=size
  if sizey:l.size_y=sizey
  o.rotation_euler=(Vector(targ)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 else:l.shadow_soft_size=size
 return o
nt.nodes.get('Mix Shader').inputs[0].default_value=.043
nt.links.remove(mix.inputs[0].links[0])
# shell
W,D,H=2.76,3.20,2.54
box(wall,1.38,1.60,H+.055,W+.2,D+.2,.11,name='Ceiling')
box(grout,1.38,1.6,-.052,W,D,.10)
for i in range(5):
 for j in range(6):
  if i>=4 and j<2:continue
  box(stone,.30+i*.60,.1+j*.60,-.012,.598,.598,.024,.001)
box(wall,1.528,-.059,1.27,.959,.12,H)
box(wall,2.06,.488,1.27,.12,.986,H)
box(wall,2.40,.927,1.27,.72,.12,H)
box(wall,W+.060,2.56,1.27,.12,1.28,H)
box(wall,W+.060,1.535,2.31,.12,.77,.46)
box(wall,W+.060,1.06,1.27,.12,.18,2.54)
box(wall,1.38,D+.06,1.27,W,.12,H)
# window
for y,z,d,h in [(1.635,1.27,.29,H),(3.04,1.27,.32,H),(2.33,.423,1.1,.846),(2.33,2.32,1.1,.44)]:
 box(wall,-.092,y,z,.185,d,h)
for y in [1.78,2.88]:
 box(trim,.012,y,1.48,.032,.065,1.3,.003)
 box(trim,-.133,y,1.47,.08,.11,1.28,.004)
 box(trim,.027,y,1.48,.012,.02,1.31,.003)
for z in [.87,2.08]:
 box(trim,-.133,2.33,z,.08,1.1,.084,.005)
box(trim,.01,2.33,2.11,.03,1.22,.08,.004)
box(trim,-.05,2.33,.843,.24,1.26,.035,.005)
box(trim,.014,2.33,.80,.03,1.17,.06,.003)
for y in [2.33,2.31,2.35]:box(trim,-.126,y,1.47,.067,.024,1.16,.002)
box(garden,-1.55,2.35,1.34,.005,4.5,3.4,uv=(1,2,4.5,3.4,.5,.5)).visible_shadow=False
lamp((-.18,2.33,1.50),(1.5,1.5,.81),138,1.02,'f1f6ff',1.2)
# blind
for k in range(5):
 vs=[];fs=[]
 for j in range(13):
  v=j/12
  for i in range(81):
   u=i/80*2-1
   a=.027*sin(pi*v)+.0018*sin(18*u+1.3*k)+.002*cos(41*u)
   z=(2.19-.49*v if k==0 else 1.81-.056*(k-1)-.123*v)+(.079*u*u+.003*cos(7*u))*((v if k==0 else 1))
   vs.append((.055+a-.003*k,2.33+.614*u,z))
   if j*i:idx=j*81+i;fs.append((idx-82,idx-1,idx,idx-81))
 o=mesh('Roman linen',vs,fs,linen,True);o.modifiers.new('Cloth','SOLIDIFY').thickness=.003
 pipe(linen,vs[-81::4],.005)
# trim
for m,x,y,w,d in [(trim,1.529,.012,.947,.024),(trim,1.985,.49,.03,.98),(trim,2.40,1.001,.72,.03),(trim,.01,2.35,.02,1.69)]:
 box(m,x,y,.061,w,d,.122,.003)
 box(m,x,y,.128,w+.003,d+.003,.014,.003)
# door
box(trim,2.81,1.535,1.04,.045,.79,2.08,.005)
for y in [1.125,1.948]:
 box(trim,2.747,y,1.056,.035,.072,2.11,.005)
box(trim,2.746,1.536,2.098,.035,.895,.078,.005)
for z,h in [(.47,.64),(1.45,1.04)]:
 for y in [1.258,1.817]:box(trim,2.775,y,z,.024,.038,h,.007)
 for zz in [z-h/2,z+h/2]:box(trim,2.775,1.538,zz,.024,.60,.04,.007)
rod(nickel,(2.79,1.846,.94),(2.775,1.846,.94),.034)
rod(chrome,(2.78,1.846,.94),(2.718,1.846,.94),.012)
rod(nickel,(2.718,1.85,.94),(2.718,1.732,.94),.01,e=.004)
# lighting
for x,y in [(1.57,.72),(1.78,2.22),(.553,.8),(.56,2.44)]:
 cyl(trim,x,y,H-.003,.071,.012)
 cyl(nickel,x,y,H-.01,.052,.006)
 cyl(lightmat,x,y,H-.014,.045,.003)
 lamp((x,y,H-.026),(x,y,0),8 if x!=.56 else 3,.125,'ffe8cc')
def mark():
 b.context.view_layer.update()
 return set(s.objects)
def move_group(old,mat):
 b.context.view_layer.update()
 for o in set(s.objects)-old:o.matrix_world=mat@o.matrix_world
 b.context.view_layer.update()
vanity=mark()
# joinery
box(gap,.264,.801,.387,.507,1.49,.627,.008)

box(oak,.244,.801,.07,.446,1.414,.14,.005)
for y in [.071,.801,1.531]:
 box(oak,.532,y,.414,.052,.045,.821,.004)
 box(oak,.032,y,.412,.044,.045,.816,.004)
for y in [.054,1.548]:
 box(oak,.265,y,.47,.50,.037,.715,.006)
 for x in [.065,.475]:
  box(oak,x,y,.467,.044,.054,.73,.004)
for y in [.436,1.166]:
 for z in [.299,.654]:
  box(oak,.524,y,z,.031,.676,.343,.004)
  for dy in [-.322,.322]:box(oak,.545,y+dy,z,.017,.032,.344,.003)
  for dz in [-.156,.156]:box(oak,.545,y,z+dz,.017,.61,.032,.003,(2,1,.85,1.1,.33,.45))
  for dy in [-.073,.073]:rod(nickel,(.544,y+dy,z+.085),(.576,y+dy,z+.085),.005)
  rod(nickel,(.576,y-.092,z+.085),(.576,y+.092,z+.085),.0055,e=.002)
box(oak,.28,.801,.10,.548,1.502,.049,.004)
top=box(marble,.292,.801,.857,.584,1.56,.042,uv=None)
box(marble,.012,.801,.965,.024,1.56,.175,.002,(1,2,2,1,.5,.464))
def diff(o,tool):
 a=o.modifiers.new('Inset','BOOLEAN');a.object=tool;a.operation='DIFFERENCE'
 b.context.view_layer.objects.active=o;b.ops.object.modifier_apply(modifier=a.name)
 b.data.objects.remove(tool,do_unlink=True)
for y in [.436,1.166]:
 cutter=box(white,.338,y,.85,.332,.493,.26,.035)
 b.context.view_layer.objects.active=cutter
 for md in list(cutter.modifiers):b.ops.object.modifier_apply(modifier=md.name)
 diff(top,cutter)
 profile(white,.338,y,0,[(.171,.251,.84),(.171,.251,.83),(.157,.24,.749),(.146,.223,.732),(.126,.207,.72),(.095,.16,.71),(.016,.02,.707)],80,.24,False)
 cyl(chrome,.338,y,.712,.029,.006)
 cyl(nickel,.101,y,.883,.026,.011)
 cyl(nickel,.101,y,.96,.019,.15)
 cyl(chrome,.101,y,1.041,.0193,.008)
 cyl(nickel,.101,y,1.057,.018,.024)
 rod(chrome,(.101,y,1.059),(.178,y,1.059),.005,e=.002)
 rod(nickel,(.101,y,1.016),(.264,y,1.016),.012,e=.002)
 cyl(nickel,.254,y,1.008,.0105,.021)
 cyl(black,.254,y,.997,.008,.002)
bevel(top,.0025)
box(nickel,.028,.801,1.585,.039,1.122,.952,.009)
box(mirror,.048,.801,1.585,.005,1.102,.932,.003)
for y in [.122,1.48]:
 rod(nickel,(0,y,1.621),(.032,y,1.621),.053,e=.004)
 pipe(nickel,[(.023,y,1.624),(.11,y,1.587),(.155,y,1.594),(.17,y,1.645),(.17,y,1.70)],.008)
 cyl(chrome,.17,y,1.697,.019,.06)
 profile(shade,.17,y,0,[(.098,1.707),(.095,1.716),(.05,1.856)],96,1,False,.029)
 cyl(shade,.17,y,1.707,.098,.006)
 cyl(shade,.17,y,1.856,.051,.005)
 lamp((.18,y,1.673),None,1.95,.075,'ffd398')
 lamp((.18,y,1.887),None,1.7,.072,'ffdda6')
box(rug,.94,.83,.005,.637,1.426,.010,.004,(0,1,.637,1.426,.5,.5))
for j in range(75):
 x=.63+j*.00835
 for i in [-1,1]:
  rod(linen,(x,.83+i*.708,.005),(x+random.uniform(-.005,.005),.83+i*random.uniform(.727,.742),.002),.002,n=5)
def bottle(x,y,z,m=soap,h=.135,r=.032,pump=True):
 profile(m,x,y,z,[(r*.87,0),(r,.005),(r,h*.8),(r*.91,h*.9),(r*.53,h*.96),(r*.44,h)],40)
 cyl(black,x,y,z+h+.011,r*.54,.025)
 if pump:
  cyl(black,x,y,z+h+.03,.005,.019)
  rod(black,(x-.008,y,z+h+.04),(x+.033,y,z+h+.04),.004)
 cyl(paper,x,y,z+h*.443,r+.0006,h*.49,.0002)
 for dz,w in [(.48,1),(.52,1),(.38,.7)]:
  rod(gap,(x+r+.001,y-r*w*.39,z+h*dz),(x+r+.001,y+r*w*.39,z+h*dz),.0008,n=6)
box(sage,.335,.801,.891,.202,.168,.026,.012)
bottle(.315,.767,.904)
cyl(ivory,.37,.837,.932,.039,.056,.004)
cyl(oak,.37,.837,.967,.041,.014,.002)
# vase with airy branches
def branches(x,y,z):
 profile(sage,x,y,z,[(.048,0),(.063,.01),(.073,.045),(.073,.10),(.057,.14),(.03,.174),(.029,.20),(.023,.20),(.023,.17)],56,1,False)
 for i in range(8):
  v=Vector((random.uniform(-.125,.195),random.uniform(-.21,.13),random.uniform(.21,.44)))
  start=Vector((x,y,z+.159));base=start+v*.33;tip=start+v
  pipe(bark,[start,base+Vector((.012,0,0)),tip],.00145)
  for k in range(11):
   pt=start+v*(.25+.07*k)
   a=random.random()*6.283
   off=Vector((.048*cos(a),.048*sin(a),random.uniform(-.013,.06)))
   rod(bark,pt,pt+off*.46,.0008,n=5)
   le=ball(random.choice([leaf,leaf2]),*(pt+off*.78),.010,.002,.028,9)
   le.rotation_euler=off.to_track_quat('Z','X').to_euler()
branches(.122,1.442,.878)
move_group(vanity, Matrix(((0,1,0,1.068),(-1,0,0,3.20),(0,0,1,0),(0,0,0,1))))
# oval bath
X,Y=.492,2.387
profile(tub,X,Y,0,[(.228,.578,.002),(.26,.615,.008),(.279,.633,.03),(.303,.656,.083),(.365,.738,.451),(.379,.755,.554),(.38,.756,.576),(.378,.754,.583),(.37,.746,.585),(.353,.729,.585),(.348,.724,.58),(.346,.722,.566),(.32,.683,.407),(.275,.574,.203),(.253,.529,.167),(.227,.488,.151),(.19,.43,.14),(.06,.15,.137)],128,.72)
cyl(chrome,X,Y,.14,.039,.009)
box(nickel,.148,Y,.51,.009,.113,.018,.004)
box(black,.153,Y,.512,.002,.104,.008,.001)
for y in [2.197,2.387,2.577]:
 rod(chrome,(0,y,.709),(.024,y,.709),.039,e=.002)
 if y==2.387:
  pipe(nickel,[(0,y,.709),(.22,y,.709),(.265,y,.7),(.277,y,.675),(.277,y,.651)],.014)
  cyl(chrome,.277,y,.647,.014,.012)
 else:
  rod(nickel,(.02,y,.709),(.077,y,.709),.021,e=.002)
  rod(nickel,(.063,y,.709),(.063,y,.646),.006,e=.002)
# shower
shower=mark()
substrate=box(grout,2.015,3.267,1.27,1.49,.105,2.54)
def panel(x1,x2,z1,z2):
 box(stone,(x1+x2)/2,3.209,(z1+z2)/2,x2-x1-.0016,.018,z2-z1-.0016,.0007)
for x1,x2 in [(1.27,2.015),(2.015,2.76)]:
 for z1,z2 in [(0,.57),(.57,1.14),(1.48,2.01),(2.01,2.54)]:panel(x1,x2,z1,z2)
 if x2<=1.27:panel(x1,x2,1.14,1.48)
panel(1.27,1.48,1.14,1.48);panel(2.55,2.76,1.14,1.48)
diff(substrate,box(wall,2.015,3.35,1.31,1.07,.43,.34))
box(marble,2.015,3.321,1.31,1.07,.018,.34,.002,(0,2,1.65,.825,.5,.7))
for z in [1.15,1.47]:box(marble,2.015,3.254,z,1.07,.122,.02,.002)
for x in [1.49,2.54]:box(marble,x,3.254,1.31,.02,.12,.30,.002)
box(lightmat,2.015,3.218,1.453,1.013,.011,.01,.001)
lamp((2.015,3.227,1.44),(2.015,3.28,1.17),3.2,1,'ffd491',.026)
for i,(x,m,h) in enumerate([(1.628,ivory,.17),(1.72,sage,.125),(2.212,soap,.147),(2.309,soap,.178),(2.409,ivory,.153)]):
 bottle(x,3.25,1.16,m,h,.032,i>=2)
for i in range(2):
 for j in range(4):
  box(stone,2.77,2.33+.58*i,.3175+.635*j,.02,.578,.633,.001)
box(marble,2.007,2.628,.043,1.506,1.144,.086,.005)
box(marble,1.283,2.632,.103,.059,1.13,.037,.004)
box(marble,2.01,2.082,.103,1.508,.057,.037,.004)
box(black,2.615,2.635,.087,.074,.713,.002,.001)
box(nickel,2.615,2.635,.09,.061,.698,.006,.001)
def pane(x,y,w,d):
 box(glass,x,y,1.159,w,d,2.074,.001)
 box(edge,x,y,2.196,w,d,.003)
 for i in [-1,1]:box(edge,x+i*(w-.003)/2 if w>d else x,y+i*(d-.003)/2 if d>w else y,1.159,.003 if w>d else w,d if w>d else .003,2.074)
pane(1.286,2.642,.01,1.114)
pane(1.605,2.084,.627,.01)
pane(2.339,2.084,.83,.01)
for z in [.292,1.97]:
 for x,y,w,d in [(1.286,3.173,.026,.054),(2.721,2.084,.057,.03),(1.919,2.084,.096,.029)]:
  box(nickel,x,y,z,w,d,.078,.005)
for z in [.889,1.163]:rod(chrome,(1.378,2.028,z),(1.378,2.141,z),.009)
for y in [2.028,2.141]:rod(nickel,(1.378,y,.857),(1.378,y,1.195),.009,e=.002)
for z,r in [(.99,.072),(1.231,.046),(2.234,.038)]:
 rod(nickel,(2.754,2.635,z),(2.729,2.635,z),r,e=.002)
 if z<2:
  rod(chrome,(2.733,2.635,z),(2.671,2.635,z),.023,e=.002)
  rod(nickel,(2.68,2.635,z),(2.68,2.635,z-.073),.006,e=.002)
pipe(chrome,[(2.74,2.635,2.234),(2.367,2.635,2.234),(2.31,2.635,2.219),(2.294,2.635,2.165),(2.294,2.635,2.121)],.012)
cyl(nickel,2.294,2.635,2.12,.025,.037)
cyl(chrome,2.294,2.635,2.094,.134,.014,.004)
cyl(nickel,2.294,2.635,2.086,.126,.004)
for k in range(1,7):
 for i in range(6*k):
  t=i*pi/(3*k);rod(black,(2.294+k*.019*cos(t),2.635+k*.019*sin(t),2.081),(2.294+k*.019*cos(t),2.635+k*.019*sin(t),2.085),.002,n=7)
for z in [1.03,1.831]:
 rod(chrome,(2.754,2.946,z),(2.687,2.946,z),.017)
cyl(nickel,2.687,2.946,1.43,.012,.889)
rod(nickel,(2.687,2.946,1.51),(2.624,2.898,1.51),.019)
rod(chrome,(2.634,2.898,1.436),(2.597,2.898,1.655),.014)
rod(nickel,(2.61,2.898,1.658),(2.583,2.898,1.644),.052,e=.004)
pipe(nickel,[(2.634,2.898,1.436),(2.595,2.89,.805),(2.614,2.799,.546),(2.65,2.653,.562),(2.672,2.63,.76),(2.68,2.635,.95)],.008)
move_group(shower,Matrix(((0,-.928,0,3.20*.928),(-1,0,0,2.76),(0,0,1,0),(0,0,0,1))))
# toilet
X=1.531
profile(white,X,.337,0,[(.149,.238,0),(.156,.246,.009),(.155,.249,.077),(.145,.24,.184),(.168,.296,.291),(.184,.334,.347),(.183,.333,.381),(.172,.324,.397)],72,.7)
profile(white,X,.108,.351,[(.158,.085,0),(.176,.088,.09),(.178,.086,.411),(.172,.083,.422)],56,.31)
box(white,X,.105,.779,.359,.186,.033,.016)
cyl(chrome,X,.11,.799,.029,.009)
profile(white,X,.428,.396,[(.17,.225,0),(.181,.239,.009),(.181,.24,.026),(.177,.236,.033)],72,.86)
profile(white,X,.428,.434,[(.18,.24,0),(.183,.245,.007),(.181,.242,.022),(.175,.236,.027),(.146,.2,.03)],72,.86)
rod(chrome,(1.992,.594,.684),(1.897,.594,.684),.013)
rod(nickel,(1.897,.54,.684),(1.897,.74,.684),.011)
rod(ivory,(1.897,.608,.684),(1.897,.721,.684),.063,e=.003)
rod(gap,(1.897,.721,.684),(1.897,.722,.684),.024)
box(ivory,1.834,.665,.631,.002,.109,.106,.0008)
rail=mark()
# towel rails
for x in [.802,1.234]:
 rod(nickel,(x,0,1.314),(x,.088,1.314),.01)
 rod(nickel,(x,0,1.314),(x,.019,1.314),.031)
rod(nickel,(.774,.088,1.314),(1.26,.088,1.314),.01,e=.002)
def towel(x,y,z,w,h,m):
 vs=[];fs=[]
 for j in range(41):
  t=j/40
  for i in range(41):
   u=i/40-.5
   vs.append((x+u*w*(.96+.04*t),y+.018*sin(23*u+.9*t)*t+.006*cos(37*u)+.009*sin(5*t),z-h*t+.011*t*sin(9*u)))
   if i*j:k=j*41+i;fs.append((k-42,k-1,k,k-41))
 o=mesh('Towel',vs,fs,m,True);o.modifiers.new('Cloth','SOLIDIFY').thickness=.007
 for k in [35,37,38]:pipe(m,vs[k*41:k*41+41:2],.003)
towel(1.015,.099,1.331,.316,.532,ivory)
towel(1.015,.074,1.331,.316,.404,ivory)
rod(ivory,(.86,.088,1.324),(1.17,.088,1.324),.017)
move_group(rail,Matrix(((0,-1,0,2.76),(1,0,0,1.27),(0,0,1,0),(0,0,0,1))))
# landscape art print
box(wood,1.531,.021,1.69,.571,.042,.448,.006)
box(ivory,1.531,.044,1.69,.546,.006,.424)
printmat=mat('Landscape','91806a',.8,0,'garden')
box(printmat,1.531,.048,1.69,.435,.005,.31,uv=(0,2,.435,.31,.5,.5))
cam=b.data.cameras.new('Camera');obj=b.data.objects.new('Camera',cam);s.collection.objects.link(obj);s.camera=obj
cam.clip_start=.012
def camera(loc,target,fov):
 obj.location=loc;obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.angle=radians(fov)
camera((2.617,1.43,1.38),(.36,1.98,1.03),108)
s.render.resolution_percentage=100
s.render.resolution_x=960;s.render.resolution_y=640
s.cycles.samples=5;s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath='//output/daylight.jpg';s.render.image_settings.file_format='JPEG'
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('room.blend'))
exec(open('export.py').read())
