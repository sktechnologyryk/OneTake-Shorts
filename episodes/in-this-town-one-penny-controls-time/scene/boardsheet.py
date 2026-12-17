"""Storyboard thumbnails pulled from the verified master -> ../boards/storyboard.jpg (python boardsheet.py MASTER.mp4)"""
import sys, subprocess as sp, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
beats = [(.8, 'Hook: one penny lands'), (2.6, 'Pull back from the pendulum'), (4.6, 'Tower reveal'), (5.9, 'Baker flips OPEN'),
         (6.8, 'Bus doors close'), (8.6, 'Grandpa: instantly asleep'), (10.4, 'Hero sprints, 4 s late'), (12.5, 'Smack: missed the bus'),
         (13.9, 'Into the tower'), (15.5, 'Whack the gears'), (17.9, 'Pendulum pushes back'), (19.6, 'Oil: big mistake'),
         (22.7, 'The penny stack'), (25.6, 'Great Clock fact'), (28.2, '+0.4 s a day'), (33.3, 'Ten pennies: solved!'),
         (36.4, 'A year flies by'), (44.4, 'Five more minutes.')]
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
