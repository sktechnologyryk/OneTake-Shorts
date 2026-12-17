from pathlib import Path
if Path('OneTake-Pilot.blend').exists():raise FileExistsError('Use a fresh project directory')
from director import *
sc,cam=start()
data=list(bake(sc,cam))
mat=bpy.data.materials.new("Enamel")
mat.use_nodes=True
nodes=mat.node_tree.nodes
info=nodes.new('ShaderNodeObjectInfo')
mat.node_tree.links.new(info.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
def group(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
@lru_cache(None)
def geo(k):
 v=mesh('cube' if k=='box' else k)[:,:3]
 pts,j=np.unique(v.round(6),axis=0,return_inverse=True)
 faces=[]
 for a,b,c in j.reshape(-1,3):
  if len({a,b,c})<3:continue
  if k not in parts and np.dot(np.cross(pts[b]-pts[a],pts[c]-pts[a]),pts[a])<0:b,c=c,b
  faces.append((int(a),int(b),int(c)))
 m=bpy.data.meshes.new(k);m.from_pydata(pts.tolist(),[],faces);m.update()
 if k not in parts:m.materials.append(mat)
 else:
  uv=m.uv_layers.new()
  for loop in m.loops:
   co=m.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(co.x+.5,co.y+.5)
  mm=bpy.data.materials.new(k);mm.use_nodes=True
  nodes=mm.node_tree.nodes
  tex=nodes.new('ShaderNodeTexImage')
  tex.image=bpy.data.images.load(str(Path('parts/'+k[1:]+'.png').resolve()))
  bs=nodes['Principled BSDF'];links=mm.node_tree.links
  links.new(tex.outputs['Color'],bs.inputs['Base Color'])
  links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
  bs.inputs['Emission Strength'].default_value=.53
  links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
  m.materials.append(mm)
 if k=='ball':
  for p in m.polygons:p.use_smooth=True
 return m
A=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def quat(r):return (A@Matrix(r[6:15].reshape(3,3).T)).to_quaternion() if r[3] else Matrix.Identity(3).to_quaternion()
def obj(k,r,c):
 o=bpy.data.objects.new(c.name[:3]+' '+k,geo(k));c.objects.link(o);o.rotation_mode='QUATERNION'
 o.location=to_bl(r);o.rotation_quaternion=quat(r);o.scale=r[3:6];o.color=(*r[15:18]**2.2,1)
 return o
def curve(o,key,i,x,y):
 if not o.animation_data:o.animation_data_create().action=bpy.data.actions.new(o.name)
 f=o.animation_data.action.fcurves.new(data_path=key,index=i)
 p=f.keyframe_points;p.add(len(x));p.foreach_set('co',np.column_stack([x,y]).astype('f').ravel());f.update()
base=group('Landscape and track');station=group('Depot')
root=bpy.data.objects.new('Station visibility',None);station.objects.link(root)
for k,v in outside().items():
 for r,z in zip(v,fore(v)):
  o=obj(k,r,station if z else base)
  if z:o.parent=root
for i,r in enumerate([(0,cuts[-1],'Mail Express • Continuous action')],1):
 root.scale=((0.,)*3 if i in trainshots else (1.,)*3)
 for n in (1+round(r[0]*60),round(r[1]*60)):root.keyframe_insert(data_path='scale',frame=n)
 g=group('%02d %s'%(i,r[2]))
 part=data[round(r[0]*60):round(r[1]*60)]
 x=np.array([p[0]+1 for p in part])
 for k in set().union(*(p[3].keys() for p in part)):
  arrs=[p[3].get(k,np.empty((0,19))) for p in part]
  v=np.zeros((len(x),max(map(len,arrs)),19),'f')
  for j,a in enumerate(arrs):v[j,:len(a)]=a
  for rows in v.transpose(1,0,2):
   r=rows[0];o=obj(k,r,g)
   if np.max(np.ptp(rows,axis=0))<1.e-7:continue
   if np.max(np.ptp(rows[:,6:15],axis=0))<1.e-7:q=np.zeros((len(rows),0))
   else:q=np.array([tuple(quat(row)) if row[3] else (1,0,0,0) for row in rows])
   for key,vs in [('location',rows[:,[0,2,1]]*[1,-1,1]),('rotation_quaternion',q),('color',rows[:,15:18]**2.2),('scale',rows[:,3:6])]:
    for h,ys in enumerate(vs.T):
     if key=='scale' and np.ptp(ys)>1.e-7:
      xx=np.r_[x[0]-1,x,x[-1]+1];yy=np.r_[0.,ys,0.]
      if np.ptp(ys)<1e-7:xx=xx[[0,1,-2,-1]];yy=yy[[0,1,-2,-1]]
     elif np.ptp(ys)<1e-7:continue
     else:xx=x;yy=ys
     keep=np.r_[True,(np.abs(np.diff(yy,2))>2e-6),True]
     curve(o,key,h,xx[keep],yy[keep])
 print(i,flush=True)
sc.world=bpy.data.worlds.new('Twilight');sc.world.color=(.22,.24,.42)
for n,d,pow,col in [('Sun',(.6,-.7,1),2.4,(1,.79,.51)),('Fill',(-.2,.9,.6),1.8,(.8,.83,1))]:
 l=bpy.data.lights.new(n,'SUN');l.energy=pow;l.color=col
 ob=bpy.data.objects.new(n,l);sc.collection.objects.link(ob);ob.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.type='MATERIAL';v.shading.color_type='OBJECT';v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA'
sc.sequence_editor_create().strips.new_sound("Soundtrack",str(Path("mixed.wav").resolve()),1,1)
bpy.ops.file.pack_all()
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
path=str(Path('OneTake-Pilot.blend').resolve())
bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene;sc.frame_set(720)
print(sc.frame_end,len(sc.objects),len(sc.timeline_markers),bool(bpy.data.sounds[0].packed_file),sum(bool(im.packed_file) for im in bpy.data.images))
