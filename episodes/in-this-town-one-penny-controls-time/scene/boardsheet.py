"""Storyboard thumbnails pulled from the verified master -> ../boards/storyboard.jpg (python boardsheet.py MASTER.mp4)"""
import sys, subprocess as sp, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
beats = [(1.8, 'Hook: piano aboard'), (3.8, 'Tilt up to the wheel'), (6.0, 'Angus shouts the bet'), (7.7, 'Nell: "Deal."'),
         (9.4, 'Falkirk Wheel reveal'), (12.3, '24 m drop'), (16.0, 'Gondola + seesaw'), (20.3, 'Angus winks: right?'),
         (23.5, 'Boat floats in, water out'), (27.5, 'Displaced water block'), (31.0, 'Archimedes bust'), (33.6, 'Both sides level'),
         (35.6, 'Nell presses button'), (37.6, 'Wheel turns'), (40.0, 'Gear train'), (45.5, 'Eight kettles'),
         (49.3, 'Nell waits up top'), (52.3, 'Eight teas, Angus.')]
W, H = 270, 480
out = Image.new('RGB', (W * 6, (H + 56) * 3), (24, 26, 34))
d = ImageDraw.Draw(out); f = ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 19)
for i, (t, label) in enumerate(beats):
    px = sp.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', sys.argv[1], '-frames:v', '1', '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    x, y = i % 6 * W, i // 6 * (H + 56)
    out.paste(Image.frombytes('RGB', (W, H), px), (x, y + 56))
    d.text((x + 8, y + 4), '%d  %.1fs' % (i + 1, t), font=f, fill=(255, 214, 90))
    d.text((x + 8, y + 28), label, font=f, fill='white')
out.save(os.path.join(HERE, '..', 'boards', 'storyboard.jpg'), quality=90)
print('ok', out.size)
