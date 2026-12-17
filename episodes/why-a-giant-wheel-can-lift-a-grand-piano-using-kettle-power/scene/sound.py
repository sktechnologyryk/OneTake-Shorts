"""Original score + sound design for the Falkirk Wheel episode, synthesized with numpy.
Writes ../sound/music.wav, ../sound/sfx.wav and ../sound/mixed.wav (48 kHz stereo, before loudness pass)."""
import json, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SND = os.path.join(HERE, '..', 'sound')
SR = 48000
END = 53.2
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


# ------------------------------------------------------------------ score
def score():
    m = np.zeros((L, 2), 'f')
    bpm = 104; e = 60 / bpm / 2  # eighth note
    motif = ['A4', 'D5', 'F#5', 'A5', 'G5', 'F#5', 'E5', 'D5', 'B4', 'D5', 'A4', 'F#4', 'G4', 'A4', 'D5', None]
    chords = [['D3', 'A3', 'F#4'], ['C3', 'G3', 'E4'], ['G2', 'D3', 'B3'], ['D3', 'A3', 'F#4']]
    bass = ['D2', 'C2', 'G1', 'D2']

    def section(t0, t1, lead='pluck', pulse=1, drums=True, brass=False, drone=0., gain=1.):
        bar = 8 * e
        k = 0
        t = t0
        while t < t1 - .05:
            ci = (k // 8) % 4
            if lead and motif[k % 16]:
                f = note(motif[k % 16])
                if lead == 'pluck':
                    add(m, pluck(f * 2, .7), t, .55 * gain, .25)
                elif lead == 'whistle':
                    add(m, whistle(f * 2, e * 1.9), t, .5 * gain, -.2)
                elif lead == 'brass':
                    add(m, saw(f, e * 1.9, att=.05, bright=1.5), t, .55 * gain, 0)
            if k % pulse == 0:
                ch = chords[ci]
                add(m, pluck(note(ch[(k // pulse) % 3]), .5, .7), t, .3 * gain, -.3)
            if k % 4 == 0:
                add(m, pluck(note(bass[ci]), 1.2, .5), t, .7 * gain, 0)
            if drums and k % 4 == 0:
                add(m, drum(), t, .55 * gain)
            if drums and k % 4 == 3:
                add(m, drum(.2, 200, 120), t, .22 * gain)
            if brass and k % 8 == 0:
                for n_ in chords[ci]:
                    add(m, saw(note(n_), bar * .95, att=.12, rel=.4), t, .32 * gain)
            if drone and k % 8 == 0:
                add(m, saw(note('D2'), bar + .1, nh=18, att=.2, rel=.2, bright=.6), t, drone * gain, -.1)
                add(m, saw(note('A2'), bar + .1, nh=18, att=.2, rel=.2, bright=.6), t, drone * .7 * gain, .1)
            t += e; k += 1

    section(0.0, 4.4, 'pluck', 2, True)
    section(4.4, 8.3, 'pluck', 2, True, drone=.25)
    section(8.3, 14.2, 'whistle', 2, False, drone=.3)
    section(14.2, 20.55, 'pluck', 1, True, gain=.9)
    add(m, pluck(note('A5'), 1.2), 20.25, .6)          # tease note on "right?"
    section(21.0, 29.3, None, 1, True, drone=.35, gain=.95)  # urgent pulse
    section(29.3, 34.6, 'pluck', 2, False, gain=.8)
    # held breath: music out, rising tension tone
    tens = sweep(110, 220, 2.3) * np.minimum(1, tt(2.3) / 1.5) * .12
    add(m, tens, 34.6, 1.)
    # payoff: full orchestration with brass theme
    section(36.85, 42.3, 'brass', 1, True, True, drone=.35, gain=1.)
    section(42.3, 47.6, 'whistle', 2, True, drone=.2, gain=.85)
    section(47.6, 49.9, 'brass', 1, True, True, drone=.3, gain=.9)
    # dry button: silence for "Eight teas", then the tag
    add(m, pluck(note('D5'), 1.4), 52.2, .6, .2)
    add(m, pluck(note('A4'), 1.4), 52.45, .5, -.2)
    # gentle fades between sections
    return m


# ------------------------------------------------------------------ sound effects
def effects():
    s = np.zeros((L, 2), 'f')
    # ambience: basin lapping + breeze, all through
    amb = bandnoise(END, 80, 700) * .05 + bandnoise(END, 1500, 5000) * .012
    lap = 1 + .5 * np.sin(2 * np.pi * .35 * tt(END)) * np.sin(2 * np.pi * .13 * tt(END))
    s[:, 0] += (amb * lap)[:L]; s[:, 1] += (np.roll(amb, 2400) * lap)[:L]
    # piano rolling on planks + bump onto deck
    roll = bandnoise(2.7, 60, 400) * (1 + .6 * np.sin(2 * np.pi * 9 * tt(2.7)))
    add(s, roll * np.minimum(1, tt(2.7) / .3) * .5, .3, .7)
    add(s, drum(.5, 90, 45), 2.95, .9)
    for f in ('D3', 'A3', 'F#4', 'D4'):
        add(s, pluck(note(f), 2.2, .4), 2.97, .18)
    # whooshes on fast camera moves
    for t0, d, g in [(5.55, 1.3, .55), (9.4, 1.2, .35), (12.0, 1.6, .45), (16.2, 1.3, .4), (21.0, .9, .35), (32.4, 1.5, .45),
                     (34.3, .9, .3), (37.2, 1.3, .5), (40.8, .9, .35), (42.5, 1.5, .45), (47.8, 1.0, .35), (50.6, .8, .35)]:
        add(s, whoosh(d), t0, g, .3 * np.sin(t0))
    # Angus' shout gets a little echo off the wheel
    # boat engine putt-putt while floating in and zooming out
    for t0, t1, rate, g in [(20.8, 25.8, 6.5, .35), (47.5, 50.0, 9, .3)]:
        t = t0
        while t < t1:
            add(s, drum(.12, 70, 40), t, g)
            t += 1 / rate
    # outflow gush and ghost block
    gush = bandnoise(3.8, 200, 2500) * np.sin(np.pi * np.minimum(1, tt(3.8) / 3.8)) * .45
    add(s, gush, 22.4, .8, .2)
    add(s, sweep(600, 1400, .8) * np.exp(-tt(.8) * 3) * .15, 23.5, 1.)
    add(s, sweep(300, 900, .18) * np.exp(-tt(.18) * 12) * .5, 28.3, 1.)     # bloop on "Piano included"
    spl = bandnoise(1.4, 150, 6000) * np.exp(-tt(1.4) * 3.5) * .8
    add(s, spl, 29.3, .9)
    add(s, drum(.6, 80, 40), 29.3, .7)
    # wink ding
    add(s, np.sin(2 * np.pi * 2093 * tt(.8)) * np.exp(-tt(.8) * 6) * .2, 32.0, 1., .4)
    # doors close: hydraulic hiss + clunk
    add(s, bandnoise(1.1, 2000, 9000) * np.exp(-tt(1.1) * 2) * .2, 34.0, 1.)
    add(s, drum(.6, 70, 35), 35.15, .9)
    # button click then the big release clunk
    add(s, bandnoise(.03, 1000, 8000) * .8, 36.02, 1.)
    add(s, drum(.8, 60, 30), 36.8, 1.1)
    # rotation: hydraulic hum + gear ticks speeding with the wheel
    hum_d = 10.8
    th = tt(hum_d)
    hum = (np.sin(2 * np.pi * 55 * th) + .5 * np.sin(2 * np.pi * 110 * th + 1)) * np.sin(np.pi * th / hum_d) ** .5 * .09
    add(s, hum, 36.8, 1.)
    t = 37.0
    while t < 47.3:
        f = (t - 36.75) / 10.6
        v = 30 * f * f * (f - 1) ** 2 * 3 + .4
        add(s, bandnoise(.02, 1500, 6000) * .25, t, .5, .3)
        t += 1 / max(1.5, v * 5)
    # kettles: eight whistles, rising, gathering after the line ends
    for i in range(8):
        t0 = 45.5 + .21 * i
        d = 49.5 - t0
        th = tt(d)
        f = (1900 + 120 * i) * (1 + .015 * np.sin(2 * np.pi * (5 + i * .3) * th))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * bandnoise(d, 1800, 4000)
        env = np.minimum(1, th / .6) * np.minimum(1, (d - th) / .3) * (.25 + .75 * np.clip((th + t0 - 47.6) / .5, 0, 1))
        add(s, y * env * .035, t0, 1., -.6 + .17 * i)
    # top door + tray clink
    add(s, drum(.5, 70, 35), 47.5, .7)
    for j in range(4):
        add(s, np.sin(2 * np.pi * (2600 + 300 * j) * tt(.4)) * np.exp(-tt(.4) * 14) * .12, 49.55 + .04 * j, 1., .3)
    # the sad piano plink
    th = tt(2.5)
    pk = sum(np.sin(2 * np.pi * note('E3') * h * (1 + .0006 * h * h) * th) / h for h in range(1, 7)) * np.exp(-th * 1.6) * .3
    add(s, pk, 51.3, 1.)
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
