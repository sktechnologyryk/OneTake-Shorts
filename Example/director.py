"""Generate Blender camera rig and the 9:16 camera master from the shot list."""
from flight import *
import bpy
from mathutils import Quaternion
import bpy,math
from mathutils import Matrix,Vector
def to_bl(v):return (float(v[0]),-float(v[2]),float(v[1]))
def to_gl(v):return V(v[0],v[2],-v[1])
def start():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.name="Mail on the Fly"
 sc.render.resolution_x=1440;sc.render.resolution_y=2560;sc.render.resolution_percentage=100
 sc.render.fps=60;sc.frame_start=1;sc.frame_end=N
 sc.render.use_sequencer=False
 sc.render.image_settings.file_format='PNG'
 sc.render.filepath='//frames/s'
 sc.view_settings.view_transform='Standard'
 ca=bpy.data.cameras.new("Vertical • 36 mm")
 ca.sensor_fit='VERTICAL';ca.sensor_height=36;ca.clip_start=.05;ca.clip_end=240
 obj=bpy.data.objects.new('A | tracking camera',ca)
 sc.collection.objects.link(obj);sc.camera=obj;obj.rotation_mode='QUATERNION'
 for i,r in enumerate(s):sc.timeline_markers.new('%02d  %s'%(i+1,r[2]),frame=round(r[0]*60)+1)
 return sc,obj
def bake(sc,obj):
 old=None
 for n in range(N):
  t=(n+.5)/60
  dy,(eye,at,fov),i=frame(t)
  obj.location=to_bl(eye)
  q=(Vector(to_bl(at))-obj.location).to_track_quat('-Z','Y') @ Quaternion((0,0,1),bank(t))
  if old is not None and q.dot(old)<0:q.negate()
  obj.rotation_quaternion=q;old=q;obj.data.lens=18/tan(fov*pi/360)
  obj.keyframe_insert(data_path='location',frame=n+1)
  obj.keyframe_insert(data_path='rotation_quaternion',frame=n+1)
  obj.data.keyframe_insert(data_path='lens',frame=n+1)
  yield n,t,i,dy,(eye,at,fov)
def render(width,path):
 if Path(path).exists():raise FileExistsError(path)
 sc,obj=start()
 e=Engine(width)
 base=outside();sets=[base,environment(base,5)]
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',str(width)+'x'+str(e.H),'-r','60','-i','-','-i','mixed.wav','-c:v','libx264','-crf','16','-preset','veryfast','-threads','7','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart','-t',str(N/60),path]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 tm=time.time()
 stream=list(bake(sc,obj))
 print('Camera ready',len(stream),round(time.time()-tm,1),flush=True)
 try:
  for n,t,i,dy,(eye,at,fov) in stream:
   sc.frame_set(n+1)
   pos=to_gl(obj.location);direction=to_gl(obj.rotation_quaternion@Vector((0,0,-1)))
   cam=(pos,pos+np.linalg.norm(at-eye)*direction,math.degrees(2*math.atan(18/obj.data.lens)))
   assert np.linalg.norm(cam[1]-at)<.001,(cam,at)
   pixels=e.render(sets[int(i in trainshots)],dy,cam,style(cam,i,t),t,*subtitle(t))
   p.stdin.write(pixels)
   if n%150==0:print(n,'/',N,'in',round(time.time()-tm,1),flush=True)
 finally:
  p.stdin.close();assert p.wait()==0
 print('Master complete',N/60,'seconds',round(time.time()-tm,1),flush=True)
if __name__=='__main__':render(int(sys.argv[1]),sys.argv[2])

