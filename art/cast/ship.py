"""Writes the toys as the game loads them. The format is in docs/art-in-game.md, "Toys and looks".

python ship.py                      every toy: its poses and every look in its toy.json
python ship.py <toy>                that toy
python ship.py <toy> <look> [...]   only those looks
python ship.py --sheet <out.png> <toy> [look ...]   looks side by side from the shipped files, no writing

A look drawn by its own code lives in outfits/<toy>_<look>.py as class Look (a subclass of the toy).
A look with "of" and "recolour" in its row is made from the other look's picture.
A look with "of": "base" and "dye" is the toy drawn again with some materials in another colour."""
import colorsys, importlib, json, os, sys, tempfile
import numpy as np
import rig as R
from body import *
from clips import run_pose, run_heights, fly_pose
from look import load
from bits import BITS
from outfits.kit import dress

HERE = os.path.dirname(os.path.abspath(__file__))
TOYS = os.path.normpath(HERE + '/../../assets/toys')
TEX = 2                 # px of the shipped picture per author px
EDGE = 6.0              # width of the team outline, author px
EDGE_TEX = .5           # px of the outline pieces per author px
SCALE = .92             # drawn size in the game: what puts the heads inside the shared head circle (T-18)
HEAD_R, HEAD_UP, U = 10.5, 29.0, 8.0        # T-18: head circle radius, its centre above the feet, author px per u
SAME = ('torso', 'head', 'face', 'pack', 'pelvis', 'near_upper_arm', 'near_forearm', 'near_hand', 'far_upper_arm', 'far_forearm', 'far_hand',
        'near_thigh', 'near_shin', 'near_foot', 'far_thigh', 'far_shin', 'far_foot')      # every look has these, with the base look's joints
FACES = ('happy', 'angry', 'hurt', 'ko')
NO_EDGE = ('face', 'strap_far', 'hip_lines')


def rows(toy): return json.load(open(f'{TOYS}/{toy}/toy.json'))
def cast(): return json.load(open(TOYS + '/cast.json'))['toys']


def dyed(m, col):
    """A material with its middle tone moved to col, the other tones along with it."""
    hsv = lambda c: colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))); h, s, v = hsv(col); h0, s0, v0 = hsv(m.mid); o = []
    for c in (m.dark, m.mid, m.light, m.rim):
        a, b, d = hsv(c); q = colorsys.hsv_to_rgb((h + ((a - h0 + .5) % 1 - .5) * .6) % 1, clamp(b * s / max(s0, .02)), clamp(d * v / v0) if d <= v0 else lerp(v, 1, (d - v0) / max(1 - v0, .02))); o.append('#%02x%02x%02x' % tuple(round(x * 255) for x in q))
    return Mat(m.line, *o)


def drawer(toy, look):
    if look == 'base': return load(toy)
    dye = next((r['dye'] for r in rows(toy)['looks'] if r['id'] == look and 'dye' in r), None)
    if dye:
        T = load(toy); mod = vars(sys.modules[T.__module__]); new = {}
        for name, col in dye.items(): m = col if isinstance(mod[name], str) else dyed(mod[name], col); new.update({k: m for k, v in mod.items() if v is mod[name]})
        return dress(T, **new)
    return importlib.import_module(f'outfits.{toy}_{look}').Look


def shrink(im, k):
    s = skia.Surface(max(1, math.ceil(im.width() * k)), max(1, math.ceil(im.height() * k))); s.getCanvas().clear(0)
    s.getCanvas().drawImageRect(im, skia.Rect.MakeWH(im.width() * k, im.height() * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))
    return s.makeImageSnapshot()


def edge(im):
    """The piece's silhouette, grown by EDGE, in white. Laid under all pieces it is the team outline."""
    r = EDGE * TEX; pad = math.ceil(r) + 2; q = im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3]
    src = np.pad(q, pad); out = src.copy()
    for i in range(32):
        for k in (1.0, .5): out = np.maximum(out, np.roll(src, (round(math.sin(math.tau * i / 32) * r * k), round(math.cos(math.tau * i / 32) * r * k)), (0, 1)))
    return shrink(_img(np.dstack([np.full((*out.shape, 3), 255, np.uint8), out])), EDGE_TEX / TEX), pad / TEX


def _img(a):
    """numpy RGBA, straight alpha, to an image."""
    pre = a.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255.0; pre = np.ascontiguousarray(pre.round().astype(np.uint8))
    s = skia.Surface(a.shape[1], a.shape[0]); s.writePixels(skia.Pixmap(skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), pre, a.shape[1] * 4)); return s.makeImageSnapshot()


def head_spot(T):
    """Where the shared head circle sits on the drawn head, in the head's frame, author px, and how much of the head it covers."""
    s = T('rig', 'happy', **R.STRAIGHT); p = Pen(1500, 1700, .5, (-200, -150)); s.head_all(p)
    ys, xs = np.nonzero(p.image().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3] > 128)
    x, y = (xs * 2 - 200 - s.neck[0]) * R.K, (ys * 2 - 150 - s.neck[1]) * R.K; r = HEAD_R * U / SCALE; best = []
    for cx in np.arange(x.min(), x.max(), 4):
        for cy in np.arange(y.min(), y.max(), 4): best.append((((x - cx) ** 2 + (y - cy) ** 2 <= r * r).mean(), cx, cy))
    top = max(b[0] for b in best); near = [b for b in best if b[0] > top - .002]
    return [round(float(np.mean([b[1] for b in near])), 1), round(float(np.mean([b[2] for b in near])), 1)], round(float(top), 3)


def pack_rects(sizes, width=1024):
    """Shelves, tallest first."""
    at, x, y, h = {}, 2, 2, 0
    for f in sorted(sizes, key=lambda f: -sizes[f][1]):
        w, hh = sizes[f]
        if x + w + 2 > width: x, y, h = 2, y + h + 2, 0
        at[f] = [x, y, w, hh]; x += w + 2; h = max(h, hh)
    return at, (width, y + h + 2)


def ship_look(toy, look):
    T = drawer(toy, look); base = load(toy)
    with tempfile.TemporaryDirectory() as tmp: rig, _, img = R.build(T, tmp)
    img = dict(img); pieces, parts = {}, []

    def piece(name, q, grow=True):
        im = img[q['file']]; e = dict(size=q['size'], pivot=q['pivot']); pieces[name] = e; pics[name] = im
        if grow:
            o, pad = edge(im); pics[name + ':edge'] = o; e['edge'] = dict(size=[round(o.width() / EDGE_TEX, 1), round(o.height() / EDGE_TEX, 1)], pivot=[round(q['pivot'][0] + pad, 1), round(q['pivot'][1] + pad, 1)])
        return name
    pics = {}
    for q in rig['parts']:
        n = q['name']; p = dict(name=n, parent=q['parent'], pos=q['pos'], z=q['z'], piece=n); sw = rig['swaps'].get(n)
        if sw:
            p['swap'] = {k: piece(f'{n}_{k}', v, n not in NO_EDGE) for k, v in sw.items()}; p['piece'] = next(iter(p['swap'].values()))
        else: piece(n, q, n not in NO_EDGE)
        parts.append(p)
    team = {k: piece('pack_' + k, v, False) for k, v in rig['team'].items()}
    at, size = pack_rects({k: (v.width(), v.height()) for k, v in pics.items()}); s = skia.Surface(*size); c = s.getCanvas(); c.clear(0)
    for k, (x, y, _, _) in at.items(): c.drawImage(pics[k], x, y)
    for k, r in at.items():
        if k.endswith(':edge'): pieces[k[:-5]]['edge']['rect'] = r
        else: pieces[k]['rect'] = r
    spot, share = head_spot(base)
    for n, q in rig['springs'].items():
        if 'leg' in q: q['rest'] = -T.REST['near_leg' if q['leg'] == 'back' else 'far_leg'][0]
    out = dict(toy=toy, look=look, px_per_author=TEX, size=list(size), parts=parts, pieces=pieces, team=team, springs=rig['springs'], sockets=rig['sockets'], head=dict(spot=spot, inside=share))
    d = f'{TOYS}/{toy}/looks'; os.makedirs(d, exist_ok=True)
    save(s.makeImageSnapshot(), f'{d}/{look}.webp')
    row = next(r for r in rows(toy)['looks'] if r['id'] == look)
    if 'of' in row:         # the game reads the other look's rig, so every piece has to be where it is there
        assert {k: p['rect'] for k, p in pieces.items()} == {k: p['rect'] for k, p in json.load(open(f'{d}/{row["of"]}.json'))['pieces'].items()}, f'{toy} {look}: pieces moved'
    else: dump(out, f'{d}/{look}.json')
    return out


def save(im, f):
    open(f, 'wb').write(bytes(im.encodeToData(skia.kWEBP, 90)))
    if not os.path.exists(f + '.import'): open(f + '.import', 'w').write('[remap]\n\nimporter="keep"\n')


def dump(o, f):
    """One line per part and piece, so a change reads well in a diff."""
    def v(x, d):
        if isinstance(x, dict) and d < 2: return '{\n' + ',\n'.join('\t' * (d + 1) + json.dumps(k) + ': ' + v(y, d + 1) for k, y in x.items()) + '\n' + '\t' * d + '}'
        if isinstance(x, list) and d < 2 and x and isinstance(x[0], (dict, list)): return '[\n' + ',\n'.join('\t' * (d + 1) + json.dumps(y) for y in x) + '\n' + '\t' * d + ']'
        return json.dumps(x)
    open(f, 'w').write(v(o, 0) + '\n')


def recolour(toy, row):
    """A colour variant: the other look's picture with hues moved. The battery pack and the outline stay as they are."""
    src = json.load(open(f'{TOYS}/{toy}/looks/{row["of"]}.json')); im = skia.Image.open(f'{TOYS}/{toy}/looks/{row["of"]}.webp')
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) / 255; rgb = a[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1); d = np.where(mx - mn < 1e-6, 1e-6, mx - mn); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0); val = mx
    H, S_, V = h.copy(), sat.copy(), val.copy()
    for q in row['recolour']:
        m = np.zeros(h.shape, np.float32)
        for n, p in src['pieces'].items():
            part = next((x['name'] for x in src['parts'] if x['piece'] == n or n in x.get('swap', {}).values()), n)
            if n.startswith('pack') or (q.get('parts') and part not in q['parts']) or part in q.get('not', []): continue
            x, y, w, hh = p['rect']; m[y:y + hh, x:x + w] = 1
        lo, hi = q.get('hue', [0, 360]); mid, half = (lo + hi) / 2, (hi - lo) / 2
        away = np.abs((h - mid + 180) % 360 - 180); m *= np.clip((half + 8 - away) / 8, 0, 1)      # a soft edge of 8 degrees
        smin, smax = q.get('sat', [0, 1]); m *= np.clip((sat - smin) / .06 + 1, 0, 1) * np.clip((smax - sat) / .06 + 1, 0, 1)
        if 'to' in q: H = np.where(m > 0, h + ((q['to'] - mid + 180) % 360 - 180) * m, H)
        S_ = np.where(m > 0, np.clip(sat * (1 + (q.get('sat_x', 1) - 1) * m) + q.get('sat_add', 0) * m, 0, 1), S_); V = np.where(m > 0, np.clip(val * (1 + (q.get('val_x', 1) - 1) * m) + q.get('val_add', 0) * m, 0, 1), V)
    H = (H % 360) / 60; i = np.floor(H); f = H - i; p, q_, t = V * (1 - S_), V * (1 - S_ * f), V * (1 - S_ * (1 - f)); i = i.astype(int) % 6
    out = np.stack([np.choose(i, c) for c in ((V, q_, p, p, t, V), (t, V, V, q_, p, p), (p, p, t, V, V, q_))], -1)
    save(_img(np.concatenate([out * 255, a[..., 3:] * 255], -1).round().astype(np.uint8)), f'{TOYS}/{toy}/looks/{row["id"]}.webp')


# ---------------------------------------------------------------- poses, shared by every look of a toy
FIELDS = ['near_thigh', 'near_shin', 'near_foot', 'far_thigh', 'far_shin', 'far_foot', 'near_upper_arm', 'near_forearm', 'far_upper_arm', 'far_forearm', 'lean', 'head', 'near_hip', 'far_hip', 'dy']


def frame(f):
    p = f.p; l = lambda n: (-p[n][0], -p[n][1], (0 if p.get('front') and n == 'near_leg' else p[n][2]))
    return [round(float(v), 1) for v in (*l('near_leg'), *l('far_leg'), *(-v for v in p['near_arm']), *(-v for v in p['far_arm']), f.lean, p.get('head', 0),
                                         (f.hn[0] - f.HN[0]) * R.K, (f.hf[0] - f.HF[0]) * R.K, (f.shift[1] - f.RIG_Y) * R.K)]


# Standing with a gun, low behind cover, and the two halves of a jump. Angles as in body.POSES.
GAME = {
    'stand': dict(lean=3, head=0, near_arm=(60, 98), far_arm=(18, 112), near_leg=(-38, -22, 0), far_leg=(32, 5, 0), front=True, hips=.9),
    'crouch': dict(lean=20, head=-12, near_arm=(60, 98), far_arm=(18, 112), near_leg=(22, -112, 78), far_leg=(112, -34, 0), hips=.7),
    'rise': dict(lean=4, head=-3, near_arm=(-38, -8), far_arm=(34, 62), near_leg=(52, -34, 24), far_leg=(-14, -40, 44), hips=.6, hang=True, dy=0),
    'drop': dict(lean=-2, head=4, near_arm=(60, 30), far_arm=(74, 88), near_leg=(38, -8, 6), far_leg=(8, -30, 26), hips=.6, hang=True, dy=0),
}


def ship_poses(toy):
    T = load(toy); T.RIG_Y = T('rig', 'happy', **R.STRAIGHT).shift[1]; RUN, FLY = 20, 12; up = run_heights(T, RUN)
    out = dict(fields=FIELDS, stand=[frame(T('stand', **GAME['stand']))], crouch=[frame(T('crouch', **GAME['crouch']))], rise=[frame(T('rise', **GAME['rise']))], drop=[frame(T('drop', **GAME['drop']))],
               run=[frame(T('run', **{**run_pose(i / RUN), 'dy': up[i]})) for i in range(RUN)], fly=[frame(T('fly', **{**fly_pose(i / FLY), 'dy': 0})) for i in range(FLY)])
    dump(out, f'{TOYS}/{toy}/clips.json')


BIT = 2.0      # the pieces are drawn this much over life size, or nobody sees them at 90 px


def ship_bits(toy):
    """What flies out of this toy when it pops."""
    pics, pieces = {}, {}
    for n, fn in BITS[toy].items():
        p = Pen(240, 240, R.K * TEX * BIT, (-120, -120)); fn(p); a = p.image().toarray(colorType=skia.kRGBA_8888_ColorType); ys, xs = np.nonzero(a[..., 3] > 2)
        pics[n] = p.image().makeSubset(skia.IRect.MakeLTRB(int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    at, size = pack_rects({k: (v.width(), v.height()) for k, v in pics.items()}, 300); s = skia.Surface(*size); c = s.getCanvas(); c.clear(0)
    for k, r in at.items(): c.drawImage(pics[k], r[0], r[1]); pieces[k] = dict(size=[r[2] / TEX, r[3] / TEX], rect=r)
    save(s.makeImageSnapshot(), f'{TOYS}/{toy}/bits.webp'); dump(dict(toy=toy, pieces=pieces), f'{TOYS}/{toy}/bits.json')


# ---------------------------------------------------------------- checks and a sheet, from the shipped files
def read(toy, look):
    """A look as the game reads it: the rig and its pieces cut from the picture."""
    row = next(r for r in rows(toy)['looks'] if r['id'] == look); d = f'{TOYS}/{toy}/looks/'
    rig = json.load(open(d + row.get('of', look) + '.json')); im = skia.Image.open(d + look + '.webp')
    cut_ = lambda r: im.makeSubset(skia.IRect.MakeXYWH(*r))
    return rig, {**{n: cut_(p['rect']) for n, p in rig['pieces'].items()}, **{n + ':edge': cut_(p['edge']['rect']) for n, p in rig['pieces'].items() if 'edge' in p}}


def paint(c, rig, img, pose, face='happy', team=None, pattern=None, only=None, at=(0, 0), k=1.0):
    """Places the pieces the way toy_animator.gd does, without springs or guns. at: the feet."""
    v = dict(zip(FIELDS, pose)); P = {p['name']: p for p in rig['parts']}; L = v['lean']; smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    rot = {'torso': L, 'pelvis': -L, 'head': -L * .45 + v['head']}
    for s in ('near', 'far'):
        rot[s + '_thigh'] = v[s + '_thigh'] - L; rot[s + '_shin'] = v[s + '_shin'] - v[s + '_thigh']; rot[s + '_foot'] = v[s + '_foot'] - v[s + '_shin']
        rot[s + '_upper_arm'] = v[s + '_upper_arm'] - L; rot[s + '_forearm'] = v[s + '_forearm'] - v[s + '_upper_arm']
    M = {}
    def mat(n):
        if n not in M:
            m = skia.Matrix()
            if n == 'root': m.setTranslate(0, v['dy'])
            else:
                m.preConcat(mat(P[n]['parent'])); x, y = P[n]['pos']; m.preTranslate(x + {'near_thigh': v['near_hip'], 'far_thigh': v['far_hip']}.get(n, 0), y); m.preRotate(rot.get(n, 0))
            M[n] = m
        return M[n]
    def one(n, e, m, tint=None):
        im = img[n]; c.save(); c.concat(m); c.translate(-e['pivot'][0], -e['pivot'][1]); p = skia.Paint(AntiAlias=True)
        if tint: p.setColorFilter(skia.ColorFilters.Blend(hexc(tint).toColor(), skia.BlendMode.kModulate))
        c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeWH(*e['size']), smp, p); c.restore()
    c.save(); c.translate(*at); c.scale(k, k); order = sorted(rig['parts'], key=lambda p: p['z'])
    pick = lambda p: p['swap'].get(face, p['piece']) if p['name'] == 'face' else p['piece']
    if team:
        for p in order:
            e = rig['pieces'][pick(p)].get('edge')
            if e: one(pick(p) + ':edge', e, mat(p['name']), team)
    for p in order:
        n = pick(p); one(n, rig['pieces'][n], mat(p['name']), '#ff00ff' if only == p['name'] else ('#000000' if only else None))
        if p['name'] == 'pack' and team:
            one(rig['team']['team'], rig['pieces'][rig['team']['team']], mat('pack'), team)
            if pattern: one(rig['team'][pattern], rig['pieces'][rig['team'][pattern]], mat('pack'))
    c.restore()


def battery_share(toy, look):
    """Share of the base look's visible battery pack that this look still shows, worst pose."""
    poses = json.load(open(f'{TOYS}/{toy}/clips.json')); worst = 1; drawn = [read(toy, l) for l in ('base', look)]
    for n, i in (('stand', 0), ('run', 0), ('run', 10), ('fly', 0), ('crouch', 0)):
        seen = []
        for rig, img in drawn:
            s = skia.Surface(500, 500); s.getCanvas().clear(0); paint(s.getCanvas(), rig, img, poses[n][i], only='pack', at=(250, 440)); a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
            seen.append(((a[..., 0] > 40) & (a[..., 1] < 20)).sum())
        worst = min(worst, seen[1] / max(1, seen[0]))
    return worst


def check(toy, look):
    row = next(r for r in rows(toy)['looks'] if r['id'] == look); bad = []; rig, _ = read(toy, look); base, _ = read(toy, 'base'); P, Q = ({p['name']: p for p in r['parts']} for r in (rig, base))
    for n in SAME:
        if n not in P: bad.append(f'no {n}')
        elif max(abs(a - b) for a, b in zip(P[n]['pos'], Q[n]['pos'])) > .2: bad.append(f'{n} joint moved: a look keeps the toy\'s joints')
    for f in FACES:
        if f not in P.get('face', {}).get('swap', {}): bad.append('no face ' + f)
    if look != 'base':
        b = battery_share(toy, look)
        if b < .95: bad.append(f'hides the batteries: only {b:.0%} of what the base look shows (US-26.4)')
    if bad: print(toy, look, 'NOT OK:', '; '.join(bad))
    return not bad


def sheet(out, toy, looks, k=1.0, cols=('#2f7de1', None)):
    """Each look: stand, run, fly, crouch, the four faces, then 90 px."""
    poses = json.load(open(f'{TOYS}/{toy}/clips.json')); W_, H_ = 330, 430; s = skia.Surface(int(W_ * 6), H_ * len(looks)); c = s.getCanvas(); c.clear(hexc('#8a8f98').toColor())
    for j, l in enumerate(looks):
        rig, img = read(toy, l); y = H_ * j + 405
        for i, (p, n, f) in enumerate((('stand', 0, 'happy'), ('run', 0, 'angry'), ('run', 8, 'angry'), ('fly', 0, 'happy'), ('crouch', 0, 'hurt'))):
            paint(c, rig, img, poses[p][n], f, ('#2f7de1', '#ff8c1a', '#e0509e', '#f2d02b', None)[i], (None, 'stripes', 'dots', 'chevrons', None)[i], at=(W_ * i + 160, y - (30 if p == 'fly' else 0)))
        for i, f in enumerate(FACES): paint(c, rig, img, poses['stand'][0], f, at=(W_ * 5 + 45 + 80 * i, y - 220), k=.25)
        for i, (p, t, m) in enumerate((('stand', '#2f7de1', None), ('run', '#ff8c1a', 'stripes'), ('fly', '#e0509e', 'dots'))): paint(c, rig, img, poses[p][0], 'angry', t, m, at=(W_ * 5 + 50 + 100 * i, y - 20), k=.25)
    s.makeImageSnapshot().save(out, skia.kPNG)


def main(a):
    if a and a[0] == '--sheet': return sheet(a[1], a[2], a[3:] or [r['id'] for r in rows(a[2])['looks']])
    ok = True
    for toy in a[:1] or cast():
        if not a[1:]: ship_poses(toy); ship_bits(toy)
        todo = [r for r in rows(toy)['looks'] if r['id'] in a[1:] or not a[1:]]
        for r in sorted(todo, key=lambda r: ('of' in r, r['id'] != 'base')):
            recolour(toy, r) if 'recolour' in r else ship_look(toy, r['id'])
            good = check(toy, r['id']); ok &= good; f = f'{TOYS}/{toy}/looks/{r["id"]}.webp'; print(toy, r['id'], 'ok' if good else 'FAILED', os.path.getsize(f) // 1024, 'KB', flush=True)
    if not ok: sys.exit(1)


if __name__ == '__main__': main(sys.argv[1:])
