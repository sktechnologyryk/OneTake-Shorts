"""One-command OneTake pipeline (Windows laptop setup). Run from the project root.

  python onetake-shorts/scripts/make.py new "Topic title" --mechanism some-mechanism
      reserve the episode + copy the proven scene template from episode 1 (engine, rigs, director, sound, sheets...)
  python onetake-shorts/scripts/make.py EPISODE_DIR STAGE [STAGE ...]
      stages (in order):  voice art sheets env sound subs   -> preproduction + audio
                          draft scan                        -> 360 px draft + auto glitch scan (fix flight.py until clean)
                          master check scanm board blend    -> final 1440x2560 render, checks, storyboard, packed .blend
      shortcuts:  pre = voice art sheets env sound subs   |   final = master check scanm board blend   |   all = pre draft scan final
Each stage prints its result; the run stops at the first failure. Existing outputs are versioned (master_v1, v2, ...)."""
import json, os, re, shutil, subprocess as sp, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VENV = Path(os.environ.get('ONETAKE_PY') or ROOT.parent / '.venv' / 'Scripts' / 'python.exe')
TTS = Path(os.environ.get('ONETAKE_TTS_PY') or ROOT.parent / '.venv-tts' / 'Scripts' / 'python.exe')
os.environ.setdefault('ONETAKE_MODELS', str(ROOT.parent / 'models'))
TEMPLATE = ROOT / 'episodes' / 'why-a-giant-wheel-can-lift-a-grand-piano-using-kettle-power' / 'scene'
# reusable as-is; world.py / flight.py / lines.json are copied as the starting point to rewrite for the new topic
KEEP = ['engine.py', 'actors.py', 'art.py', 'director.py', 'voice.py', 'sound.py', 'subs.py', 'sheets.py', 'env_sheet.py',
        'test_world.py', 'boardsheet.py', 'project.py', 'world.py', 'flight.py', 'lines.json', 'Poppins-ExtraBold.ttf', 'OFL.txt']
GROUPS = {'pre': ['voice', 'art', 'sheets', 'env', 'sound', 'subs'], 'final': ['master', 'check', 'scanm', 'board', 'blend']}
GROUPS['all'] = GROUPS['pre'] + ['cam', 'draft', 'scan'] + GROUPS['final']


def run(cmd, cwd, py=VENV):
    cmd = [str(py)] + [str(c) for c in cmd] if py else [str(c) for c in cmd]
    print('  $', ' '.join(cmd[-4:]), flush=True)
    r = sp.run(cmd, cwd=cwd, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, encoding='utf8', errors='replace')
    tail = '\n'.join(r.stdout.strip().splitlines()[-6:])
    print('   ', tail.replace('\n', '\n    '))
    return r.returncode, r.stdout


def next_version(d, stem):
    n = 1
    while (d / f'{stem}_v{n}.mp4').exists():
        n += 1
    return d / f'{stem}_v{n}.mp4'


def latest(d, stem):
    v = sorted(d.glob(f'{stem}_v*.mp4'), key=lambda p: int(re.findall(r'_v(\d+)', p.name)[0]))
    if not v:
        raise SystemExit(f'no {stem}_v*.mp4 in {d}')
    return v[-1]


def loudnorm(snd):
    src, dst = snd / 'mixed_raw.wav', snd / 'mixed.wav'
    if dst.exists():
        dst.unlink()
    f = 'loudnorm=I=-14:TP=-1.5:LRA=7'
    r = sp.run(['ffmpeg', '-hide_banner', '-i', str(src), '-af', f + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    f2 = f + ':measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % (
        m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset'])
    sp.run(['ffmpeg', '-v', 'error', '-i', str(src), '-af', f2, '-ar', '48000', str(dst)], check=True)
    r = sp.run(['ffmpeg', '-hide_banner', '-i', str(dst), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1]; p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)[-1]
    print('    mixed.wav  %s LUFS, true peak %s dBFS' % (i, p))


def stage(name, ep):
    sc, dl, snd = ep / 'scene', ep / 'delivery', ep / 'sound'
    t = time.time(); print(f'== {name}', flush=True)
    if name == 'voice':
        code, _ = run(['voice.py'], sc, TTS)
    elif name == 'art':
        code, _ = run(['art.py'], sc)
    elif name == 'sheets':
        code, _ = run(['sheets.py'], sc)
    elif name == 'env':
        code, _ = run(['env_sheet.py'], sc)
    elif name == 'sound':
        code, _ = run(['sound.py'], sc)
        if code == 0:
            loudnorm(snd)
    elif name == 'subs':
        code, _ = run(['subs.py'], sc)
    elif name == 'cam':
        code, _ = run([ROOT / 'onetake-shorts/scripts/camcheck.py', ep, '--fps', 15], ROOT)
        code = 0  # review the listed ranges; fix INSIDE/GRAZE before rendering anything
    elif name == 'draft':
        out = next_version(dl, '_draft')
        code, _ = run(['director.py', 360, out], sc)
    elif name == 'scan':
        code, _ = run([ROOT / 'onetake-shorts/scripts/scan.py', latest(dl, '_draft'), '--fps', 20, '--sheet', ep / 'boards' / '_scan.jpg'], ROOT)
        code = 0  # flags are for review, not a hard stop (0.1 s foreground wipes are allowed)
    elif name == 'master':
        code, _ = run(['director.py', 1440, next_version(dl, 'master')], sc)
    elif name == 'check':
        code, _ = run([ROOT / 'onetake-shorts/scripts/check.py', latest(dl, 'master')], ROOT)
    elif name == 'scanm':
        run([ROOT / 'onetake-shorts/scripts/scan.py', latest(dl, 'master'), '--fps', 20], ROOT); code = 0
    elif name == 'board':
        code, _ = run(['boardsheet.py', latest(dl, 'master')], sc)
    elif name == 'blend':
        code, _ = run(['project.py'], sc)
    else:
        raise SystemExit('unknown stage ' + name)
    print(f'   {name}: {"OK" if code == 0 else "FAILED"} in {time.time() - t:.0f} s', flush=True)
    if code:
        raise SystemExit(code)


def new(topic, mechanism):
    r = sp.run([str(VENV), str(ROOT / 'onetake-shorts/scripts/episode.py'), topic, '--mechanism', mechanism],
               cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    ep = Path(r.stdout.strip())
    for f in KEEP:
        shutil.copy2(TEMPLATE / f, ep / 'scene' / f)
    print(ep)
    print('Template copied. Now rewrite: brief.json, scene/lines.json, scene/world.py, scene/flight.py, cue times in scene/sound.py,')
    print('mouth/prop textures in scene/art.py, sheet captions in sheets.py, beats in boardsheet.py, OUT name in project.py.')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__); raise SystemExit
    if a[0] == 'new':
        mech = a[a.index('--mechanism') + 1]
        new(a[1], mech)
    else:
        ep = Path(a[0]).resolve()
        todo = []
        for s in a[1:]:
            todo += GROUPS.get(s, [s])
        for s in todo:
            stage(s, ep)
