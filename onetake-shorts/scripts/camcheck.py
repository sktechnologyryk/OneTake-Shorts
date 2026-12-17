"""Camera collision checker: finds camera problems WITHOUT rendering (seconds, not minutes).

python onetake-shorts/scripts/camcheck.py episodes/<slug> [--fps 30] [--margin .18] [--near 1.0]

For every sampled frame it rebuilds the scene (static() + frame(t)) and measures the distance from the camera eye to
every primitive (treated as an oriented box). It reports time ranges where:
  INSIDE  the eye is inside an object (you will see a flat colour or the inside of a wall)
  GRAZE   the eye is closer than --margin to an object (a foreground wipe)
  NEAR    the camera target is closer than --near to the eye (a whip pan aiming at the lens: flat close-up)
Run it after every camera edit and before any draft render. Exit code 1 if anything is found.
Ignore a range only when it is intended (e.g. an extreme close-up on a prop at the very start).
"""
import argparse, os, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('episode')
ap.add_argument('--fps', type=float, default=30)
ap.add_argument('--margin', type=float, default=.18)
ap.add_argument('--near', type=float, default=1.0)
ap.add_argument('--start', type=float, default=0)
ap.add_argument('--end', type=float, default=None)
a = ap.parse_args()
scene = os.path.abspath(os.path.join(a.episode, 'scene'))
sys.path.insert(0, scene)
os.chdir(scene)
import flight as F  # noqa: E402


def boxes(data):
    rows = [np.asarray(v, 'f') for k, v in data.items() if len(v)]
    names = [k for k, v in data.items() if len(v) for _ in range(len(v))]
    m = np.concatenate(rows)
    return m[:, :3], m[:, 3:6] / 2, m[:, 6:15].reshape(-1, 3, 3), names


def dist(eye, P, Hh, R):
    d = eye[None, :] - P
    loc = np.einsum('nij,ni->nj', R, d)          # project on the three local axes (columns)
    q = np.abs(loc) - Hh
    out = np.linalg.norm(np.maximum(q, 0), axis=1)
    inside = np.minimum(q.max(1), 0)
    return out + inside


SP, SH, SR, SN = boxes(F.static())
end = a.end or F.END
hits = []
for t in np.arange(a.start, end, 1 / a.fps):
    eye, at, fov, bank = F.camera(t)
    eye = np.asarray(eye, 'f')
    DP, DH, DR, DN = boxes(F.frame(t))
    ds = dist(eye, SP, SH, SR); dd = dist(eye, DP, DH, DR)
    i, j = int(ds.argmin()), int(dd.argmin())
    m, name = (ds[i], 'static ' + SN[i]) if ds[i] < dd[j] else (dd[j], 'moving ' + DN[j])
    tgt = float(np.linalg.norm(np.asarray(at) - eye))
    kind = 'INSIDE' if m < 0 else 'GRAZE' if m < a.margin else 'NEAR' if tgt < a.near else None
    if kind:
        hits.append((round(t, 3), kind, name, round(float(m), 2), round(tgt, 2)))

# merge consecutive samples of the same kind into ranges
ranges = []
for h in hits:
    if ranges and ranges[-1][1] == h[1] and h[0] - ranges[-1][0][1] < 1.5 / a.fps:
        ranges[-1][0][1] = h[0]; ranges[-1][2].append(h)
    else:
        ranges.append([[h[0], h[0]], h[1], [h]])
print('camcheck: %d samples, %d problem ranges' % (int((end - a.start) * a.fps), len(ranges)))
for (t0, t1), kind, hs in ranges:
    worst = min(hs, key=lambda h: h[3])
    print('  %6.2f - %6.2f s  %-6s  nearest: %-14s dist %.2f m  target %.2f m' % (t0, t1, kind, worst[2], worst[3], worst[4]))
sys.exit(1 if ranges else 0)
