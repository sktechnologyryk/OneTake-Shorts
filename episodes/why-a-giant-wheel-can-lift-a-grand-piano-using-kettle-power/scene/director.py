"""Bake the single continuous camera into Blender (bpy) and render the 1440x2560 60 fps master.
python director.py WIDTH OUT.mp4 [START END]   (START/END in seconds for previews)"""
from flight import *
import subprocess as sp, time
import bpy
from mathutils import Quaternion, Vector


def to_bl(v):
    return (float(v[0]), -float(v[2]), float(v[1]))


def to_gl(v):
    return V(v[0], v[2], -v[1])


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = 'Falkirk Wheel - One Take'
    sc.render.resolution_x = 1440; sc.render.resolution_y = 2560; sc.render.resolution_percentage = 100
    sc.render.fps = 60; sc.render.fps_base = 1; sc.frame_start = 1; sc.frame_end = N
    sc.render.use_sequencer = False
    sc.view_settings.view_transform = 'Standard'
    ca = bpy.data.cameras.new('Vertical 36 mm')
    ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.clip_start = .05; ca.clip_end = 600
    obj = bpy.data.objects.new('OneTake tracking camera', ca)
    sc.collection.objects.link(obj); sc.camera = obj; obj.rotation_mode = 'QUATERNION'
    for g in words:  # story markers (not camera-bound, so no cuts)
        sc.timeline_markers.new(g['text'][:40], frame=round(g['start'] * 60) + 1)
    return sc, obj


def bake(sc, obj):
    old = None
    for n in range(N):
        t = (n + .5) / 60
        eye, at, fov, bank = camera(t)
        obj.location = to_bl(eye)
        q = (Vector(to_bl(at)) - obj.location).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), bank)
        if old is not None and q.dot(old) < 0:
            q.negate()
        obj.rotation_quaternion = q; old = q
        obj.data.lens = 18 / tan(fov * pi / 360)
        obj.keyframe_insert(data_path='location', frame=n + 1)
        obj.keyframe_insert(data_path='rotation_quaternion', frame=n + 1)
        obj.data.keyframe_insert(data_path='lens', frame=n + 1)
        yield n, t, (eye, at, fov, bank)


def render(width, path, a=0., z=END):
    if Path(path).exists():
        raise FileExistsError(path)
    sc, obj = start()
    e = Engine(width)
    st = static()
    n0, n1 = int(a * 60), min(N, int(round(z * 60)))
    audio = os.path.join(HERE, '..', 'sound', 'mixed.wav')
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (width, e.H), '-r', '60', '-i', '-',
           '-ss', str(n0 / 60), '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-profile:v', 'high',
           '-pix_fmt', 'yuv420p', '-r', '60', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-t', str((n1 - n0) / 60), path]
    p = sp.Popen(cmd, stdin=sp.PIPE)
    tm = time.time()
    stream = list(bake(sc, obj))
    print('camera baked', len(stream), 'frames', round(time.time() - tm, 1), 's', flush=True)
    try:
        for n, t, (eye, at, fov, bank) in stream[n0:n1]:
            sc.frame_set(n + 1)
            pos = to_gl(obj.location); d = to_gl(obj.rotation_quaternion @ Vector((0, 0, -1)))
            cam = (pos, pos + np.linalg.norm(at - eye) * d, math.degrees(2 * math.atan(18 / obj.data.lens)))
            assert np.linalg.norm(cam[1] - at) < .002 and np.linalg.norm(pos - eye) < .002, (n, cam, at)
            px = e.render(st, frame(t), cam, style(t), t, *subtitle(t))
            p.stdin.write(px)
            if n % 120 == 0:
                el = time.time() - tm
                print(n, '/', n1, round(el, 1), 's', flush=True)
    finally:
        p.stdin.close(); assert p.wait() == 0
    print('done', path, round(time.time() - tm, 1), 's', flush=True)


if __name__ == '__main__':
    import math
    from pathlib import Path
    args = sys.argv[1:]
    render(int(args[0]), args[1], *(float(x) for x in args[2:4]))
