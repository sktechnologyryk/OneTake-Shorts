"""Narration for the Falkirk Wheel episode with local Kokoro TTS (Apache-2.0, offline).
Writes ../sound/voice.wav (24 kHz mono 16-bit) and words.json with per-word timings.
Run with the TTS venv:  ..\\..\\..\\..\\.venv-tts\\Scripts\\python voice.py
"""
import json, os, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
MODELS = Path(os.environ.get('ONETAKE_MODELS', r'C:\xampp\htdocs\One Take\models'))
k = Kokoro(str(MODELS / 'kokoro-v1.0.onnx'), str(MODELS / 'voices-v1.0.bin'))
# Young, energetic American male narrator: blend of two American male styles.
narr = .35 * k.get_voice_style('am_michael') + .65 * k.get_voice_style('am_puck')
VOICES = {'N': (narr, 1.18), 'A': (k.get_voice_style('bm_george'), .88), 'L': (k.get_voice_style('bf_emma'), 1.0)}
SR = 24000
lines = json.load(open(HERE / 'lines.json', encoding='utf8'))


def tokens(text):
    """Return [(caption_word, spoken_text)] — {cap|spoken} keeps captions numeric."""
    out = []
    for m in re.finditer(r'\{([^|}]+)\|([^}]+)\}([^\s]*)|(\S+)', text):
        if m.group(4):
            out.append((m.group(4), m.group(4)))
        else:
            out.append((m.group(1) + m.group(3), m.group(2) + m.group(3)))
    return out


def spoken(text):
    return ' '.join(s for _, s in tokens(text))


def trim(x, thr=.012):
    env = np.convolve(np.abs(x), np.ones(240) / 240, 'same')
    idx = np.where(env > thr)[0]
    return x[max(0, idx[0] - 240):idx[-1] + 600] if len(idx) else x


def align(x, toks):
    """Distribute words over voiced time by phoneme weight; snap punctuation pauses to detected gaps."""
    hop = 120
    env = np.sqrt(np.convolve(x * x, np.ones(hop * 2) / (hop * 2), 'same'))[::hop]
    voiced = env > .02
    # find internal silent gaps longer than 90 ms
    gaps = []
    i = 0
    n = len(voiced)
    while i < n:
        if not voiced[i]:
            j = i
            while j < n and not voiced[j]:
                j += 1
            if i > 0 and j < n and (j - i) * hop / SR > .09:
                gaps.append((i * hop / SR, j * hop / SR))
            i = j
        else:
            i += 1
    start = np.argmax(voiced) * hop / SR
    end = (n - np.argmax(voiced[::-1])) * hop / SR
    w = []
    for cap, sp in toks:
        ph = k.tokenizer.phonemize(re.sub(r'[^\w\s\'-]', '', sp), 'en-us')
        w.append(max(2, len(ph.replace(' ', ''))))
    # segments split at punctuation; each break snaps to the silent gap nearest its expected time
    # (expected = phoneme-weight position). Fast speech often hides pauses, so unmatched breaks stay proportional.
    breaks = [i for i, (c, s) in enumerate(toks[:-1]) if re.search(r'[.,!?]$|\.\.\.$', s)]
    tot_w = sum(w)
    used = set()
    cuts = []
    prev = start
    for bi in breaks:
        exp_t = start + (end - start) * sum(w[:bi + 1]) / tot_w
        nwords = bi + 1 - (cuts[-1][0] + 1 if cuts else 0)
        exp_t = max(exp_t, prev + .09 * nwords)
        best = None
        for gi, (ga, gb) in enumerate(gaps):
            m = (ga + gb) / 2
            if gi in used or ga <= prev or m >= end - .05:
                continue
            if abs(m - exp_t) < max(.25, .18 * (end - start)) and (best is None or abs(m - exp_t) < abs(sum(gaps[best]) / 2 - exp_t)):
                best = gi
        if best is None:
            cuts.append((bi, exp_t, exp_t)); prev = exp_t
        else:
            used.add(best); cuts.append((bi, *gaps[best])); prev = gaps[best][1]
    segs = []
    b0, t0 = 0, start
    for bi, ga, gb in cuts:
        segs.append((b0, bi + 1, t0, ga))
        b0, t0 = bi + 1, gb
    segs.append((b0, len(toks), t0, end))
    res = []
    for a, b, ta, tb in segs:
        tot = sum(w[a:b])
        t = ta
        for i in range(a, b):
            d = (tb - ta) * w[i] / tot
            res.append([toks[i][0], t, t + d])
            t += d
    return res


def main():
    out = []
    groups = []
    t = .35  # a breath of room tone before the first word
    pad = np.zeros(int(t * SR), 'f')
    out.append(pad)
    for who, text, pause, mood in lines:
        style, speed = VOICES[who]
        x, sr = k.create(spoken(text), voice=style, speed=speed, lang='en-us')
        assert sr == SR
        x = trim(np.asarray(x, 'f'))
        words = align(x, tokens(text))
        groups.append(dict(who=who, text=text, mood=mood, start=t, end=t + len(x) / SR,
                           words=[[w, round(t + a, 3), round(t + b, 3)] for w, a, b in words]))
        out.append(x)
        out.append(np.zeros(int(pause * SR), 'f'))
        t += len(x) / SR + pause
    y = np.concatenate(out)
    y = y / max(1e-6, np.abs(y).max()) * .89
    sf.write(str(HERE.parent / 'sound' / 'voice.wav'), y, SR, subtype='PCM_16')
    json.dump(groups, open(HERE / 'words.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print('voice', round(len(y) / SR, 2), 's,', sum(len(g['words']) for g in groups), 'words')
    for g in groups:
        print('%6.2f-%6.2f %s %s' % (g['start'], g['end'], g['who'], g['text']))


if __name__ == '__main__':
    main()
