"""python ship.py [name...]: makes every sound and both tunes and writes what the game loads: assets/audio/*.wav
and *.ogg. A name (`pistol`, `pop_`, `menu`) makes only what starts with it.

    uv run --no-project --python 3.12 --with numpy --with scipy python ship.py
    ... python ship.py --sheet /tmp/sounds.png      a page of every sound's shape and pitch, to judge by eye
Needs ffmpeg for the tunes.
"""
import os, re, subprocess, sys, wave
from multiprocessing import Pool
from synth import *
import guns, toys, world, ui, music

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'assets', 'audio')
RATE = 44100


def reload_times():
    text = open(os.path.join(ROOT, 'data', 'rulesets', 'standard', 'weapons.cfg')).read()
    return {m[1]: float(re.search(r'^reload=([\d.]+)', text[m.end():], re.M)[1]) for m in re.finditer(r'^\[(\w+)\]$', text, re.M) if m[1] != 'spawn_kit'}


def plan():
    """name -> (maker, level)."""
    p = {}
    for g, (fn, k, lv) in guns.FIRE.items():
        for v in range(k): p[f'fire_{g}_{v + 1}'] = (lambda fn=fn, v=v: fn(v), lv)
    for g, sec in reload_times().items(): p[f'reload_{g}'] = (lambda g=g, sec=sec: guns.RELOAD[g](sec), -20)
    for g, fn in guns.EMPTY.items(): p[f'empty_{g}'] = (fn, -19)
    for t, fn in toys.POP.items(): p[f'pop_{t}'] = (fn, -9.5)
    for t, fn in toys.HIT.items():
        for v in range(2): p[f'hit_{t}_{v + 1}'] = (lambda fn=fn, v=v: fn(v), -14)
    for t, q in toys.VOICE.items():
        for k, fn in q.items(): p[f'voice_{t}_{k}'] = (fn, -17)
    for s in world.STEP:
        for v in range(3): p[f'step_{s}_{v + 1}'] = (lambda s=s, v=v: world.STEP[s](v), -27)
        p[f'land_{s}'] = (lambda s=s: world.LAND[s](1), -18)
    for w, (fn, k, lv) in world.WORLD.items():
        for v in range(k): p[f'{w}_{v + 1}' if k > 1 else w] = (lambda fn=fn, v=v: fn(v), lv)
    for u, (fn, lv) in ui.UI.items(): p[f'ui_{u}'] = (fn, lv)
    return p


def save(path, x, stereo=False):
    a = np.clip(np.round((x.T if stereo else x) * 32767), -32768, 32767).astype('<i2')
    with wave.open(path, 'wb') as w: w.setnchannels(2 if stereo else 1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(a.tobytes())


def settings(name, tune):
    """How Godot takes it in: tunes loop, loops loop, everything else is packed small (QOA)."""
    p = os.path.join(OUT, name + ('.ogg' if tune else '.wav') + '.import')
    if os.path.exists(p): return
    body = 'importer="oggvorbisstr"\n\n[params]\n\nloop=true\nloop_offset=0\n' if tune else f'importer="wav"\n\n[params]\n\ncompress/mode=2\nedit/loop_mode={2 if name in world.LOOPS else 1}\n'
    open(p, 'w').write('[remap]\n\n' + body)


def make(name):
    if name in world.LOOPS:
        fn, lv = world.LOOPS[name]; x = fn(); x = x - x.mean(); x *= db(lv - loud(x))
    elif name in music.MUSIC:
        x = music.MUSIC[name](); tmp = os.path.join(OUT, name + '.tmp.wav'); save(tmp, x, True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', os.path.join(OUT, name + '_tune.ogg')], check=True); os.remove(tmp); settings(name + '_tune', True)
        return name, x.shape[1] / RATE, float(np.abs(x).max()), 0, x[0]
    else:
        fn, lv = plan()[name]; x = finish(fn(), lv)
    save(os.path.join(OUT, name + '.wav'), x); settings(name, False); return name, len(x) / RATE, float(np.abs(x).max()), loud(x), x


def sheet(rows, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    cols = 8; k = math.ceil(len(rows) / cols); fig, ax = plt.subplots(k * 2, cols, figsize=(cols * 2.6, k * 2.5)); ax = ax.reshape(k * 2, cols)
    for a in ax.flat: a.axis('off')
    for i, (name, sec, peak, lv, x) in enumerate(rows):
        a, b = ax[i // cols * 2, i % cols], ax[i // cols * 2 + 1, i % cols]; a.plot(x, lw=.4); a.set_ylim(-1, 1); a.set_title(f'{name} {sec:.2f}s {lv:.0f}', fontsize=7)
        b.specgram(np.pad(x, (0, max(0, 512 - len(x)))), NFFT=512, Fs=RATE, noverlap=384, vmin=-150); b.set_ylim(0, 10000)
    fig.tight_layout(pad=.3); fig.savefig(path, dpi=70)


def main():
    a = sys.argv[1:]; page = None
    if '--sheet' in a: i = a.index('--sheet'); page = a[i + 1]; del a[i:i + 2]
    os.makedirs(OUT, exist_ok=True)
    names = [m for m in [*plan(), *world.LOOPS, *music.MUSIC] if not a or any(m.startswith(q) for q in a)]
    with Pool(3) as pool: rows = pool.map(make, names, 1)
    for name, sec, peak, lv, _ in rows: print(f'{name:28} {sec:6.2f} s  peak {peak:.2f}  loud {lv:6.1f}')
    if page: sheet(rows, page)


if __name__ == '__main__': main()
