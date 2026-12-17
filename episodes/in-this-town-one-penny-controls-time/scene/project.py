"""Export the editable, self-contained Blender project (one camera, packed textures + soundtrack).
python project.py [KEY_STEP]   -> ../delivery/PennyClock-OneTake.blend
Static set = real objects. Every moving part (pendulum, pennies, gears, dial, bus, doors, cast, pigeons) is keyed
every KEY_STEP frames (default 3 = 20 keys/s, Bezier-smoothed); the camera is keyed on every frame."""
import sys
from pathlib import Path
from functools import lru_cache
OUT = Path(__file__).resolve().parent.parent / 'delivery' / 'PennyClock-OneTake.blend'
if OUT.exists():
    raise FileExistsError(OUT)
from director import *
from mathutils import Matrix

STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 3
sc, cam = start()
list(bake(sc, cam))
print('camera keyed', flush=True)

mat = bpy.data.materials.new('Painted')
mat.use_nodes = True
nt = mat.node_tree
info = nt.nodes.new('ShaderNodeObjectInfo')
nt.links.new(info.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])


def group(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c


@lru_cache(None)
def geo(k):
    v = mesh('cube' if k == 'box' else k)[:, :3]
    pts, j = np.unique(v.round(6), axis=0, return_inverse=True)
    faces = []
    for a, b, c in j.reshape(-1, 3):
        if len({a, b, c}) < 3:
            continue
        if k not in parts and np.dot(np.cross(pts[b] - pts[a], pts[c] - pts[a]), pts[a]) < 0:
            b, c = c, b
        faces.append((int(a), int(b), int(c)))
    m = bpy.data.meshes.new(k); m.from_pydata(pts.tolist(), [], faces); m.update()
    if k not in parts:
        m.materials.append(mat)
    else:
        uv = m.uv_layers.new()
        for loop in m.loops:
            co = m.vertices[loop.vertex_index].co; uv.data[loop.index].uv = (co.x + .5, co.y + .5)
        mm = bpy.data.materials.new(k); mm.use_nodes = True
        nodes = mm.node_tree.nodes
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(os.path.join(HERE, 'parts', k[1:] + '.png'))
        bs = nodes['Principled BSDF']; links = mm.node_tree.links
        links.new(tex.outputs['Color'], bs.inputs['Base Color'])
        links.new(tex.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = .53
        links.new(tex.outputs['Alpha'], bs.inputs['Alpha'])
        m.materials.append(mm)
    if k in ('ball', 'cyl'):
        for p in m.polygons:
            p.use_smooth = True
    return m


A = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def quat(r):
    return (A @ Matrix(r[6:15].reshape(3, 3).T)).to_quaternion() if r[3] else Matrix.Identity(3).to_quaternion()


def obj(k, r, c, name):
    o = bpy.data.objects.new(name, geo(k)); c.objects.link(o); o.rotation_mode = 'QUATERNION'
    o.location = to_bl(r); o.rotation_quaternion = quat(r); o.scale = r[3:6]; o.color = (*np.clip(r[15:18], 0, None) ** 2.2, 1)
    return o


def curve(o, key, i, x, y):
    if not o.animation_data:
        o.animation_data_create().action = bpy.data.actions.new(o.name)
    f = o.animation_data.action.fcurves.new(data_path=key, index=i)
    p = f.keyframe_points; p.add(len(x)); p.foreach_set('co', np.column_stack([x, y]).astype('f').ravel()); f.update()


setc = group('Penny Clock town + tower (static)')
for k, v in static().items():
    for i, r in enumerate(v):
        obj(k, r, setc, 'set %s %d' % (k, i))
print('static objects', len(setc.objects), flush=True)

frames = list(range(0, N, STEP))
if frames[-1] != N - 1:
    frames.append(N - 1)
x = np.array(frames, 'f') + 1
samples = []
for n in frames:
    samples.append(frame((n + .5) / 60))
    if n % 600 == 0:
        print('sampled', n, flush=True)
dyn = group('Action (pendulum, pennies, bus, hero, Grandpa, baker, driver)')
for k in sorted(set().union(*(s.keys() for s in samples))):
    arrs = [s.get(k, np.zeros((0, 19), 'f')) for s in samples]
    v = np.zeros((len(x), max(map(len, arrs)), 19), 'f')
    for j, a in enumerate(arrs):
        v[j, :len(a)] = a
    for idx, rows in enumerate(v.transpose(1, 0, 2)):
        live = np.flatnonzero(rows[:, 3:6].any(1))
        o = obj(k, rows[live[0]], dyn, 'act %s %d' % (k, idx))
        if np.max(np.ptp(rows, axis=0)) < 1e-7:
            continue
        q = np.array([tuple(quat(r)) if r[3] else tuple(quat(rows[live[0]])) for r in rows])
        for h in range(1, len(q)):  # keep quaternion hemisphere continuous
            if np.dot(q[h], q[h - 1]) < 0:
                q[h] = -q[h]
        for key, vs in [('location', rows[:, [0, 2, 1]] * [1, -1, 1]), ('rotation_quaternion', q),
                        ('color', np.clip(rows[:, 15:18], 0, None) ** 2.2), ('scale', rows[:, 3:6])]:
            for h, ys in enumerate(vs.T):
                if np.ptp(ys) < 1e-7:
                    continue
                keep = np.r_[True, np.abs(np.diff(ys, 2)) > 2e-5, True]
                curve(o, key, h, x[keep], ys[keep])
    print('keyed', k, v.shape[1], flush=True)
    del v

sc.world = bpy.data.worlds.new('Scottish daylight'); sc.world.color = (.42, .58, .78)
for nm, d, pw, col in [('Sun', (.55, .6, .9), 3.2, (1, .9, .74)), ('Sky fill', (-.4, -.6, .7), 1.2, (.75, .85, 1))]:
    l = bpy.data.lights.new(nm, 'SUN'); l.energy = pw; l.color = col
    ob = bpy.data.objects.new(nm, l); sc.collection.objects.link(ob)
    ob.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.sequence_editor_create().strips.new_sound('Soundtrack (voice + score + sfx)', os.path.join(HERE, '..', 'sound', 'mixed.wav'), 1, 1)
bpy.ops.file.pack_all()
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(OUT))
sc = bpy.context.scene; sc.frame_set(1800)
print('check', sc.frame_end, len(sc.objects), [o.name for o in sc.objects if o.type == 'CAMERA'],
      bool(bpy.data.sounds[0].packed_file), sum(bool(im.packed_file) for im in bpy.data.images), len(bpy.data.images))
