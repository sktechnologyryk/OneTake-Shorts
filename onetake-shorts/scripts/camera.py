"""Bake a smooth Blender camera into the current working scene, without saving."""
import csv, math
from pathlib import Path
from bisect import bisect_right

def read_path(file):
    with Path(file).open(encoding="utf-8-sig", newline="") as h:
        data = csv.DictReader(h)
        if data.fieldnames != 'seconds x y z radius yaw rise vfov bank'.split():
            raise ValueError("See assets/path.csv for column names and order")
        rows = [tuple(float(row[k]) for k in data.fieldnames) for row in data]
    if len(rows)<2 or rows[0][0]!=0:
        raise ValueError("Need at least two waypoints starting at time zero")
    for i,r in enumerate(rows):
        if not all(map(math.isfinite,r)) or r[4]<=0 or not 5<r[7]<150:
            raise ValueError(f"Invalid camera data on line {i+2}")
        if i and (r[0]<=rows[i-1][0] or abs(r[5]-rows[i-1][5])>180):
            raise ValueError("Use increasing times and unwrapped yaw angles with short steps")
    return rows

def sample(rows,fps=60):
    ts=[r[0] for r in rows]
    def at(t):
        i=max(0,min(len(ts)-2,bisect_right(ts,t)-1))
        a,b=rows[i:i+2]
        f=max(0,min(1,(t-a[0])/(b[0]-a[0])))
        return [x*(1-f)+y*f for x,y in zip(a[1:],b[1:])]
    count=round(ts[-1]*fps)
    if count<2:raise ValueError("Path shorter than two frames")
    raw=[at((k+0.5)/fps) for k in range(-16,count+16)]
    w=[math.exp(-0.5*(k/(.081*fps))**2) for k in range(-16,17)]
    for n in range(count):
        yield [sum(a*b for a,b in zip(w,col))/sum(w) for col in zip(*raw[n:n+33])]

def bake(file):
    import bpy
    from mathutils import Vector, Quaternion
    values=list(sample(read_path(file)))
    scene=bpy.context.scene
    if any(m.camera for m in scene.timeline_markers):
        raise ValueError("Resolve camera cuts on the working copy first")
    lens=bpy.data.cameras.new("OneTake vertical")
    lens.sensor_fit="VERTICAL"
    lens.sensor_height=36
    lens.clip_start=.025
    lens.clip_end=1500
    cam=bpy.data.objects.new("OneTake tracking camera",lens)
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.render.fps=60
    scene.render.fps_base=1
    scene.render.resolution_x,scene.render.resolution_y=1440,2560
    scene.render.resolution_percentage=100
    scene.frame_start,scene.frame_end=1,len(values)
    cam.rotation_mode='QUATERNION'
    prev=None
    for frame,(x,y,z,d,yaw,rise,vfov,bank) in enumerate(values,1):
        a=math.radians(yaw)
        cam.location=(x+d*math.sin(a),y-d*math.cos(a),z+rise)
        q=(Vector((x,y,z))-cam.location).to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(bank))
        if prev is not None and prev.dot(q)<0:q.negate()
        cam.rotation_quaternion=q
        prev=q
        lens.lens=18/math.tan(math.radians(vfov)/2)
        cam.keyframe_insert(data_path='location',frame=frame)
        cam.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        lens.keyframe_insert(data_path='lens',frame=frame)
    scene.frame_set(1)
    return cam.name,scene.frame_end
