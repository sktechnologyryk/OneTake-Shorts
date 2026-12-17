"""Original score + sound design for the Penny Clock episode, synthesized with numpy.
Writes ../sound/music.wav, ../sound/sfx.wav and ../sound/mixed.wav (48 kHz stereo, before loudness pass)."""
import json, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SND = os.path.join(HERE, '..', 'sound')
SR = 48000
END = 46.2
L = int(END * SR)
rng = np.random.default_rng(7)


def note(n):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    base = names[n[0]]; i = 1
    if n[i] in '#b':
        base += 1 if n[i] == '#' else -1; i += 1
    return 440 * 2 ** ((base + 12 * (int(n[i:]) + 1) - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def add(buf, x, at, gain=1., pan=0.):
    i = int(at * SR)
    if i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x), 0] += x * gain * min(1, 1 - pan)
    buf[i:i + len(x), 1] += x * gain * min(1, 1 + pan)


def pluck(f, d=.9, bright=1.):
    t = tt(d)
    y = sum((1 / h) * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (2.5 + h * 1.6 / bright)) for h in range(1, 9))
    return y * np.minimum(1, t / .003) * .35


def whistle(f, d, vib=1.):
    t = tt(d)
    ph = 2 * np.pi * f * t + vib * .012 * f / 5.5 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .25)
    y = np.sin(ph) + .12 * np.sin(2 * ph)
    y += .04 * rng.standard_normal(len(t)) * np.exp(-t * 8)
    env = np.minimum(1, t / .04) * np.minimum(1, (d - t) / .08)
    return y * env * .28


def saw(f, d, nh=14, att=.06, rel=.2, bright=1.):
    t = tt(d)
    y = sum(((-1) ** h / h) * np.sin(2 * np.pi * f * h * t) * np.exp(-h / (6 * bright)) for h in range(1, nh))
    env = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (d - t) / rel))
    return y * env * .25


def drum(d=.45, f0=120, f1=55):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    y += .3 * rng.standard_normal(len(t)) * np.exp(-t * 60)
    return y * .6


def bandnoise(d, lo, hi):
    n = int(d * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    spec *= ((fr > lo) & (fr < hi)) * 1.
    y = np.fft.irfft(spec, n)
    return y / (np.abs(y).max() + 1e-9)


def whoosh(d=.9, lo=300, hi=3500):
    y = bandnoise(d, lo, hi)
    t = tt(d)
    env = np.sin(np.pi * np.minimum(1, t / d)) ** 2.2
    return y * env * .5


def sweep(f0, f1, d, kind='sin'):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)


# ------------------------------------------------------------------ beats (shared with flight.py)
import flight as F

BPM = 120.
BEAT = 60 / BPM


def marimba(f, d=.45):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30) + .15 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t * 60)
    return y * np.exp(-t * 9) * np.minimum(1, t / .002) * .4


def woodblock(f=900, d=.09):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 70) * .5


def clap(d=.18):
    t = tt(d)
    y = bandnoise(d, 900, 6000)
    env = np.exp(-t * 28) + .6 * np.exp(-np.maximum(0, t - .012) * 40) * (t > .012) + .4 * np.exp(-np.maximum(0, t - .024) * 30) * (t > .024)
    return y * env * .45


def bell(f=196, d=4.5, g=1.):
    """Big tower bell: inharmonic partials (hum, prime, tierce, quint, nominal)."""
    t = tt(d)
    y = np.zeros(len(t))
    for r, a, k in [(.5, .6, .5), (1., 1., .8), (1.19, .55, 1.2), (1.5, .35, 1.6), (2., .5, 1.4), (2.51, .25, 2.4), (3.0, .15, 3.)]:
        y += a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * k)
    y += .5 * bandnoise(d, 1500, 7000) * np.exp(-t * 40)
    return y * np.minimum(1, t / .004) * .3 * g


def clang(f=520, d=.9):
    t = tt(d)
    y = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * (6 + 3 * i)) for i, r in enumerate((1, 2.76, 5.4, 8.93)))
    return (y + .6 * bandnoise(d, 2000, 9000) * np.exp(-t * 50)) * .3


def score():
    """Light comedy bed at 120 bpm: woodblock tick-tock, marimba motif, bass plucks, soft kick + clap."""
    full = END + 4
    Lf = int(full * SR)
    m = np.zeros((Lf, 2), 'f')
    chords = [('C3', ['C5', 'E5', 'G5']), ('A2', ['A4', 'C5', 'E5']), ('F2', ['F4', 'A4', 'C5']), ('G2', ['G4', 'B4', 'D5'])]
    motif = ['E5', 'G5', 'C6', 'G5', 'A5', 'G5', 'E5', 'D5']
    motif2 = ['C5', 'E5', 'G5', 'E5', 'F5', 'E5', 'D5', 'G4']
    nb = int(full / BEAT)
    for i in range(nb):
        t0 = i * BEAT
        bar = i // 4
        bass, triad = chords[bar % 4]
        add(m, woodblock(1050 if i % 2 == 0 else 780), t0, .55, -.35 if i % 2 == 0 else .35)
        if i % 4 in (0, 2):
            add(m, drum(.3, 110, 50), t0, .5)
        else:
            add(m, clap(), t0, .35, .1)
        if i % 2 == 0:
            add(m, pluck(note(bass), .5, .7), t0, .7)
        add(m, pluck(note(bass) * 2, .25, .7), t0 + BEAT / 2, .35)
        if bar >= 2:
            mo = motif if (bar // 2) % 2 == 0 else motif2
            for k in range(2):
                n = mo[(i % 4) * 2 + k]
                add(m, marimba(note(n)), t0 + k * BEAT / 2, .5, .25)
        if i % 4 == 0 and bar >= 1:
            for j, n in enumerate(triad):
                add(m, marimba(note(n), .7), t0 + .01 * j, .18, -.2 + .2 * j)
    # time map: tape-stop at "Big mistake", silence until "Then I saw it", stop before the ending
    out_t = np.arange(L) / SR
    tau = np.zeros(L)
    r = np.ones(L)
    stop0, stop1 = F.T_SLOW, F.T_SAW - .05
    sl = (out_t >= stop0) & (out_t < stop1)
    r[sl] = np.clip(1 - (out_t[sl] - stop0) / .7, 0, 1)
    tau = np.cumsum(r) / SR
    music_env = np.ones(L)
    music_env[sl & (r <= .02)] = 0
    music_env *= np.clip(1 - (out_t - (F.T_EVERY - .15)) / .08, 0, 1)    # music stops for the punchline
    y = np.zeros((L, 2), 'f')
    for c in range(2):
        y[:, c] = np.interp(tau, np.arange(Lf) / SR, m[:, c]) * music_env
    # hits: "Problem solved!" sting, the 2-note tag after the final bong
    add(y, sum(marimba(note(n), 1.2) for n in ('C5', 'E5', 'G5', 'C6')), F.T_SOLVED + .1, .5)
    add(y, marimba(note('G5'), .5), F.T_LAST + .55, .8)
    add(y, marimba(note('C6'), 1.0), F.T_LAST + .8, .8)
    return y


def effects():
    s = np.zeros((L, 2), 'f')
    ts = np.arange(L) / SR
    # town ambience: breeze + far birds
    amb = bandnoise(END, 200, 2500) * .03
    s[:, 0] += amb[:L]; s[:, 1] += np.roll(amb, 4800)[:L]
    for i in range(int(END * 1.3)):
        t0 = rng.uniform(0, END)
        f0 = rng.uniform(2500, 4200)
        y = sweep(f0, f0 * rng.uniform(1.2, 1.6), .09) * np.sin(np.pi * tt(.09) / .09) * .04
        add(s, y, t0, 1., rng.uniform(-.8, .8))
    # the clock: tick on every pendulum swing (louder inside the tower)
    last = None
    for n in range(int(END * 60)):
        t = n / 60
        k = int(np.floor(F.phase(t) / np.pi))
        if last is not None and k != last:
            eye = F.camera(t)[0]
            inside = abs(eye[0]) < 4 and abs(eye[2]) < 4 and eye[1] > 14
            add(s, woodblock(1500 if k % 2 else 1250, .07), t, .5 if inside else .12)
        last = k
    # pennies
    def ting(t0, g=1., f=3100):
        th = tt(.6)
        add(s, (np.sin(2 * np.pi * f * th) + .5 * np.sin(2 * np.pi * f * 2.3 * th)) * np.exp(-th * 9) * .25, t0, g, .1)
    ting(F.T_PENNY, 1.2)
    ting(F.T_ADD + .45, 1.1)
    for i in range(10):
        ting(F.T_TEN + .16 * i + .3, .9, 2400 * 2 ** (i / 12))
    add(s, sweep(500, 1600, .15) * np.exp(-tt(.15) * 10) * .4, F.T_ADD + .5, 1.)         # "+0.4 s" pop
    # bells
    add(s, bell(196, 4.5, 1.), F.T_BONG, 1.)
    add(s, bell(330, 2.5, .6), F.T_BONG2, 1.)
    add(s, bell(196, 4.5, 1.), F.T_LAST, 1.1)
    # bakery shop bell + door
    for j in range(3):
        add(s, np.sin(2 * np.pi * (2400 + 300 * j) * tt(.5)) * np.exp(-tt(.5) * 8) * .2, F.T_OPEN + .06 * j, 1., -.5)
    # bus: hiss + door clunk, engine away
    add(s, bandnoise(.9, 2000, 9000) * np.exp(-tt(.9) * 3) * .25, F.T_DOORS - .1, 1., .4)
    add(s, drum(.4, 80, 40), F.T_DOORS + .3, .8, .4)
    for t0 in (F.T_GO, F.T_LEAVE):
        th = tt(3.)
        eng = (np.sin(2 * np.pi * np.cumsum(40 + 30 * th / 3) / SR) + .4 * bandnoise(3., 60, 300)) * np.minimum(1, th / .2) * np.maximum(0, 1 - th / 3) * .35
        add(s, eng, t0, 1., .5)
    # Grandpa: comic bonk on "Instantly", then snores
    add(s, woodblock(500, .15), F.W('Instantly.'), 1.4)
    t0 = F.T_SLEEP + .4
    while t0 < END:
        th = tt(1.3)
        sn = bandnoise(1.3, 80, 600) * np.sin(np.pi * th / 1.3) ** 2 * (1 + .6 * np.sin(2 * np.pi * 28 * th)) * .25
        add(s, sn, t0, 1., -.2)
        t0 += 2.2
    # running feet
    t0 = 9.05
    while t0 < F.T_SMACK:
        add(s, drum(.08, 200, 120) * .5 + bandnoise(.06, 800, 4000)[:int(.08 * SR)].sum() * 0, t0, .6)
        t0 += .19
    t0 = F.T_LEAVE + .2
    while t0 < 41.2:
        add(s, drum(.08, 180, 110) * .5, t0, .5, .3)
        t0 += .22
    # smack into the bus door + sad wah
    add(s, drum(.5, 120, 50), F.T_SMACK, 1.1)
    add(s, bandnoise(.3, 300, 3000) * np.exp(-tt(.3) * 12) * .5, F.T_SMACK, 1.)
    for j, f0 in enumerate((392, 370, 349, 330)):
        add(s, saw(f0, .32 if j < 3 else .7, 8, .02, .1) * .6, F.T_GO + .35 + .3 * j, .7)
    # tower door creak, stair steps rising
    add(s, sweep(180, 420, .6) * (1 + .5 * bandnoise(.6, 100, 900)) * np.sin(np.pi * tt(.6) / .6) * .2, 13.6, 1.)
    for j in range(12):
        add(s, drum(.07, 220 + 18 * j, 150 + 12 * j) * .4, 14.2 + .065 * j, .7)
    # whack, clang, pendulum whoosh + boing, oil squelch
    add(s, clang(520), F.T_WHACK + .25, .9, -.3)
    add(s, clang(560), F.T_WHACK + .55, .9, -.3)
    add(s, whoosh(.7, 200, 2500), F.T_HIT - .5, .9)
    th = tt(.8)
    add(s, np.sin(2 * np.pi * np.cumsum(220 * (1 + .4 * np.sin(2 * np.pi * 12 * th) * np.exp(-th * 4))) / SR) * np.exp(-th * 3) * .4, F.T_HIT, 1.)
    add(s, drum(.4, 90, 40), F.T_HIT + .05, .8)
    for j in range(6):
        add(s, sweep(300, 120, .12) * np.exp(-tt(.12) * 20) * .4, F.T_OIL + .15 * j, .8, -.2)
    # sparkle on the penny stack, record scratch, time-lapse ticks
    for j, n in enumerate(('C6', 'E6', 'G6', 'C7')):
        add(s, marimba(note(n), .5), F.W('stack') + .06 * j, .35, .3)
    add(s, sweep(1800, 300, .35) * bandnoise(.35, 500, 6000) * .5 + sweep(900, 200, .35) * .3, F.T_EXCEPT, 1.)
    t0 = F.T_YEAR + .3
    while t0 < F.T_YEAR + 2.6:
        add(s, woodblock(1600, .04), t0, .35, rng.uniform(-.5, .5))
        t0 += .045
    # whooshes on the big camera moves
    for t0, d, g in [(2.2, 1.0, .55), (5.45, .7, .4), (6.35, .6, .3), (13.5, .9, .4), (14.1, 1.0, .7), (19.9, .7, .35), (21.2, .6, .3),
                     (24.5, .6, .3), (35.6, 1.0, .5), (36.6, 1.0, .45), (39.6, .7, .35), (41.6, .8, .35)]:
        add(s, whoosh(d), t0, g, .3 * np.sin(t0))
    return s


def voice_track():
    with wave.open(os.path.join(SND, 'voice.wav'), 'rb') as f:
        v = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype('f') / 32768.
        r = f.getframerate()
    x = np.interp(np.arange(L) / SR, np.arange(len(v)) / r, v, right=0.)
    return x.astype('f')


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    mus = score(); sfx = effects(); v = voice_track()
    # VOICE FIRST (user feedback ep1: voice too low, music too loud).
    # 1) compress + level the voice so every word is loud and even
    env = np.sqrt(np.convolve(v * v, np.ones(960) / 960, 'same')) + 1e-6
    act = env > env.max() * .06
    vr = np.sqrt(np.mean(v[act] ** 2))
    thr = vr * .7; ratio = 3.
    g = np.where(env > thr, (env / thr) ** (1 / ratio - 1), 1.)
    g = np.convolve(g, np.ones(480) / 480, 'same')
    v = v * g
    v *= 10 ** (-16 / 20) / np.sqrt(np.mean(v[act] ** 2))          # speech RMS -16 dBFS before mastering
    VR = 10 ** (-16 / 20)
    # 2) music bed -18 dB under the voice, ducked a further 8 dB while anyone speaks
    mus *= VR * 10 ** (-18 / 20) / (np.sqrt(np.mean(mus ** 2)) + 1e-9)
    speech = np.convolve(act.astype('f'), np.ones(4800) / 4800, 'same') > .05
    duck = np.where(speech, 10 ** (-8 / 20), 1.).astype('f')
    duck = np.convolve(duck, np.ones(7200) / 7200, 'same').astype('f')   # 150 ms smooth attack/release
    mus *= duck[:, None]
    # 3) SFX: RMS of active effects -14 dB under the voice, also tucked under speech
    sa = np.abs(sfx).max(1) > 1e-4
    sfx *= VR * 10 ** (-14 / 20) / (np.sqrt(np.mean(sfx[sa] ** 2)) + 1e-9)
    sfx_d = sfx * (.5 + .5 * duck / duck.max())[:, None]
    fade = np.minimum(1, (END - np.arange(L) / SR) / .6)[:, None]
    mix = (mus + sfx_d + v[:, None]) * fade
    mix /= max(1., np.abs(mix).max() / .95)
    write(os.path.join(SND, 'music.wav'), mus / (np.abs(mus).max() + 1e-9) * .9)
    write(os.path.join(SND, 'sfx.wav'), sfx / (np.abs(sfx).max() + 1e-9) * .9)
    write(os.path.join(SND, 'mixed_raw.wav'), mix)
    print('mix', END, 's')
