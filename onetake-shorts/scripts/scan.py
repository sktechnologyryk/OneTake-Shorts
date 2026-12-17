"""Auto glitch scan for a OneTake render: finds moments where the camera is inside / pressed against a surface
(one flat colour fills the frame) or the frame is nearly featureless. Run on a draft BEFORE the full-res master.

python onetake-shorts/scripts/scan.py VIDEO.mp4 [--fps 10] [--sheet out.jpg]
Prints suspicious time ranges; --sheet saves thumbnails of each flagged range for a quick look.
Thresholds: flat > 0.55 (share of pixels within a small distance of the frame's median colour) or detail < 4.5.
Typical clean frame: flat 0.1-0.4, detail 8-25. A wall/cap/counter fill: flat 0.6-0.95, detail 1-4."""
import argparse, subprocess as sp, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('--fps', type=float, default=10); ap.add_argument('--sheet')
ap.add_argument('--flat', type=float, default=.55); ap.add_argument('--detail', type=float, default=4.5)
a = ap.parse_args()
W, H = 90, 160
raw = sp.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', 'fps=%g,scale=%d:%d' % (a.fps, W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
             capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
# ignore the caption band (around 62-78% of height) so burned-in words don't count as detail
mask = np.ones((H, W), bool); mask[int(H * .6):int(H * .8), :] = False
bad = []
for i, f in enumerate(fr):
    px = f[mask]
    med = np.median(px, 0)
    flat = float((np.abs(px - med).sum(1) < 36).mean())
    g = f.mean(2)
    detail = float((np.abs(np.diff(g, axis=0))[mask[1:]].mean() + np.abs(np.diff(g, axis=1))[mask[:, 1:]].mean()))
    if flat > a.flat or detail < a.detail:
        bad.append((i / a.fps, flat, detail))
ranges = []
for t, fl, de in bad:
    if ranges and t - ranges[-1][1] <= 1.5 / a.fps:
        ranges[-1][1] = t; ranges[-1][2] = max(ranges[-1][2], fl)
    else:
        ranges.append([t, t, fl])
print('frames scanned', len(fr), '| flagged ranges', len(ranges))
for s, e, fl in ranges:
    print('  %6.2f - %6.2f s  (%.2f s)  max flat %.2f' % (s, e + 1 / a.fps, e - s + 1 / a.fps, fl))
if a.sheet and ranges:
    from PIL import Image
    out = Image.new('RGB', (W * 2 * min(8, len(ranges)), H * 2 * ((len(ranges) + 7) // 8)))
    for j, (s, e, fl) in enumerate(ranges):
        k = int(round((s + e) / 2 * a.fps))
        out.paste(Image.fromarray(fr[k].astype(np.uint8)).resize((W * 2, H * 2)), (j % 8 * W * 2, j // 8 * H * 2))
    out.save(a.sheet)
sys.exit(1 if ranges else 0)
