"""SRT subtitles from the same word timings that drive the burned-in captions.
Writes ../delivery/captions.srt (short phrases) and ../delivery/words.srt (one word per cue)."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'delivery')
groups = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf8'))
SPEAKER = {'N': '', 'A': 'ANGUS: ', 'L': 'NELL: '}


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)


def write(name, cues):
    with open(os.path.join(OUT, name), 'w', encoding='utf8') as f:
        for i, (a, b, text) in enumerate(cues, 1):
            f.write('%d\n%s --> %s\n%s\n\n' % (i, ts(a), ts(b), text))


phr, single = [], []
for g in groups:
    ws = g['words']
    chunk = []
    for j, w in enumerate(ws):
        chunk.append(w)
        end_here = j == len(ws) - 1 or len(chunk) >= 6 or re.search(r'[.,!?]$', w[0]) and len(chunk) >= 3
        if end_here:
            text = ' '.join(c[0] for c in chunk)
            if not phr or chunk[0] is ws[0]:
                text = SPEAKER[g['who']] + text
            phr.append([chunk[0][1], chunk[-1][2] + .15, text])
            chunk = []
    for w, a, b in ws:
        single.append([a, b + .1, w])
for cues in (phr, single):
    for i in range(len(cues) - 1):
        cues[i][1] = min(cues[i][1], cues[i + 1][0] - .02)
write('captions.srt', phr)
write('words.srt', single)
print(len(phr), 'phrases', len(single), 'words')
