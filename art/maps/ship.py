"""python ship.py [map ...]: draws every piece of the map kits and writes what the game loads:
assets/maps/<map>/*.webp and kit.json, with each prop's solid shapes and the texture memory of the map.

    uv run --no-project --python 3.12 --with skia-python --with numpy --with pillow python ship.py
"""
import glob, importlib, json, math, os, sys
from multiprocessing import Pool
from PIL import Image
from look import shot, bounds, put
from parts import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'maps')
MAPS = ['bedroom', 'kitchen', 'backyard']
TEX = dict(prop=.5, tile=.5, backdrop=.25, light=.0625)     # texture px per author px in the shipped files
BACK = .5                   # the backdrop's sheet is this much coarser than the props': it is soft anyway
SCREEN = 3                  # sheet texels per world unit on a 1080 px screen (ArtAtlas); an author px is 1/8 unit
LAYERS = dict(far=[.80, .88], mid=[.90, .94], near=[1, 1])


def soften_far(im, k, haze, blur):
    """The backdrop's air: pulled towards one colour, and slightly out of focus."""
    c, a = haze or ('#000000', 0); r, g, b, _ = (hexc(c).fR, hexc(c).fG, hexc(c).fB, 1); q = 1 - a
    m = skia.ColorFilters.Matrix([q, 0, 0, 0, r * a, 0, q, 0, 0, g * a, 0, 0, q, 0, b * a, 0, 0, 0, 1, 0])
    p = skia.Paint(ColorFilter=m)
    if blur: p.setImageFilter(skia.ImageFilters.Blur(blur * k, blur * k, skia.TileMode.kDecal))
    s = skia.Surface(im.width(), im.height()); s.getCanvas().clear(0); s.getCanvas().drawImage(im, 0, 0, skia.SamplingOptions(), p); return s.makeImageSnapshot()


def draw(job):
    """One piece: its picture, its size and where its (0, 0) is, in author px from the top-left."""
    kit, n = job; q = importlib.import_module(kit).PIECES[n]; k = q.get('tex') or TEX[q['kind']]; u = round(1 / k); fn = q['fn']; blur, haze = q.get('blur', 0), q.get('haze')
    if 'box' in q:
        x0, y0, x1, y1 = q['box'][0], q['box'][1], q['box'][0] + q['box'][2], q['box'][1] + q['box'][3]; pad = 8 * u if blur else 0
        both_ways = q.get('repeat') == 'both'
        def f(pen):             # what a blur reaches past a tile's edge is the tile again
            for dx in ((-1, 0, 1) if pad else (0,)):
                for dy in ((-1, 0, 1) if pad and both_ways else (0,)):
                    pen.c.save(); pen.c.translate(dx * (x1 - x0), dy * (y1 - y0)); pen.c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), False) if pad else None; fn(pen); pen.c.restore()
        im = shot(f, k, (x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
    else:
        b = bounds(fn); e = 3 * blur + 2; pad = 0; x0, y0 = math.floor((b[0] - e) / u) * u, math.floor((b[1] - e) / u) * u; x1, y1 = math.ceil((b[0] + b[2] + e) / u) * u, math.ceil((b[1] + b[3] + e) / u) * u; im = shot(fn, k, (x0, y0, x1 - x0, y1 - y0))
    if blur or haze: im = soften_far(im, k, haze, blur)
    if pad: im = im.makeSubset(skia.IRect.MakeXYWH(pad // u, pad // u, round((x1 - x0) * k), round((y1 - y0) * k)))
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType); W, H = x1 - x0, y1 - y0; assert a.shape[:2] == (round(H * k), round(W * k)), (n, a.shape, W, H)
    d = os.path.join(OUT, kit); os.makedirs(d, exist_ok=True); f = os.path.join(d, n + '.webp'); Image.fromarray(a, 'RGBA').save(f, quality=q.get('quality', 88), method=6, alpha_quality=95)
    open(f + '.import', 'w').write('[remap]\n\nimporter="keep"\n')
    e = dict(file=n + '.webp', kind=q['kind'], texels=k, size=[W, H], origin=[-x0, -y0])
    for w in ('layer', 'blend', 'repeat'):
        if w in q: e[w] = q[w]
    e['collision'] = [dict(type='solid', poly=[[round(x - x0, 1), round(y - y0, 1)] for x, y in p]) for p in q['solid']]
    if q.get('detail', DETAIL.get(q['kind'], 1)) != 1: e['detail'] = q.get('detail', DETAIL.get(q['kind']))
    if 'note' in q: e['note'] = q['note']
    return n, e


DETAIL = dict(light=.25)          # a glow has no edges to keep sharp

def memory(rows):
    """MB of the two sheets on a SCREEN texel phone, packed as src/art/art_atlas.gd packs them, mipmaps included."""
    t, pad = {}, 8
    for key, back in (('front', False), ('back', True)):
        im = []
        for e in rows.values():
            if (e['kind'] in ('backdrop', 'light')) == back: d = SCREEN / 8 * (BACK if back else 1) * e.get('detail', 1); im.append((math.ceil(e['size'][0] * d), math.ceil(e['size'][1] * d)))
        im.sort(key=lambda s: -s[1]); w = max(max(a + pad * 2 for a, b in im), int(math.sqrt(sum((a + pad) * (b + pad) for a, b in im)) * 1.15), 256); w = min((w + 3) // 4 * 4, 4096); x, y, row = pad, pad, 0
        for a, b in im:
            if x + a + pad > w: x, y, row = pad, y + row + pad, 0
            x += a + pad; row = max(row, b)
        t[key] = w * ((y + row + pad + 3) // 4 * 4) * 4 * 4 / 3 / 1e6
    return {k: round(v, 1) for k, v in {**t, 'total': t['front'] + t['back']}.items()}


def main(maps):
    for m in maps:
        P = importlib.import_module(m).PIECES
        with Pool(3) as pool: rows = dict(pool.map(draw, [(m, n) for n in P], 1))
        mem = memory(rows); assert mem['total'] <= 27, (m, mem)
        head = dict(units='author px, 8 per world unit; a toy stands about 330 px', origin='px from the picture\'s top-left to the piece\'s own (0, 0): a prop\'s floor contact at its left end, unless its note says otherwise',
            collision='polygons in px from the picture\'s top-left. All are solid. Parts drawn darker, like table legs, stand behind and do not block',
            kinds='prop and tile are playable: crisp, strong in colour, outlined; what you see is what you stand on. backdrop is muted, soft and never collides. light is added',
            texels='texture px per author px in the file', detail='how much of the sheet\'s density the piece gets in the game, 1 when missing', layers={k: dict(scroll=v) for k, v in LAYERS.items()}, back_density=BACK,
            memory_mb=dict(mem, at=f'{SCREEN} texels per unit, a 1080 px tall screen, RGBA8 with mipmaps'))
        json.dump({**head, 'pieces': rows}, open(os.path.join(OUT, m, 'kit.json'), 'w'), indent='\t')
        keep = {e['file'] for e in rows.values()}
        for f in glob.glob(os.path.join(OUT, m, '*')):
            b = os.path.basename(f)
            if b != 'kit.json' and b.removesuffix('.import') not in keep: os.remove(f); print('removed', b)
        print(m, len(rows), 'pieces', mem, 'MB,', round(sum(os.path.getsize(f) for f in glob.glob(os.path.join(OUT, m, '*.webp'))) / 1e6, 2), 'MB on disk')


if __name__ == '__main__': main(sys.argv[1:] or [m for m in MAPS if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + '.py'))])
