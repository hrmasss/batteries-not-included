"""python sheet.py out.png [folder of loadout sheets]: every prop from the shipped files, large, at game size and as outlines
50 px wide. With the folder, the loadout pictures go down the left side; that one never goes in the repo."""
import glob, json, os, sys
from kit import *
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
G = ['pistol', 'uzi', 'smg', 'assault_rifle', 'shotgun', 'sniper_rifle', 'rocket_launcher']
T = ['frag_grenade', 'gas_grenade', 'proximity_grenade', 'emp_grenade', 'rocket']
F = ['flash_small', 'flash_spark', 'flash_long', 'flash_wide', 'flash_beam', 'flash_boom', 'hit_star', 'smoke_puff', 'thrust_flame', 'frag_blast', 'blast_smoke', 'pop_burst', 'pop_text']


def rows(f): return json.load(open(f'{A}/{f}/{f}.json'))[f]
def pic(f, r): return skia.Image.open(f'{A}/{f}/{r["file"]}')


def main(out, refs=None):
    left = 760 if refs else 0; W, H = left + 1500, 1500; s = scene(W, H, '#3f3b38'); c = s.getCanvas()
    if refs:
        fs = sorted(glob.glob(refs + '/*-loadout.png'))
        for i, f in enumerate(fs):
            im = skia.Image.open(f); k = 370 / im.width(); b = skia.Surface(im.width(), im.height()); b.getCanvas().clear(hexc('#2a2422').toColor()); b.getCanvas().drawImage(im, 0, 0); put(s, b.makeImageSnapshot(), 6 + 376 * (i % 2), 10 + 260 * (i // 2), k)
        for i, n in enumerate(('pistol', 'assault-rifle', 'rocket', 'frag-and-gas', 'proximity-and-emp', 'pickups', 'effects')):
            f = os.path.join(refs, '..', '..', 'weapons', n + '.png')
            if os.path.exists(f): im = skia.Image.open(f); put(s, im, 6 + 376 * (i % 2), 800 + 175 * (i // 2), min(370 / im.width(), 170 / im.height()))
    w, p, x = rows('weapons'), rows('pickups'), rows('fx')
    def line(items, y, h, k, gap=26, at=24):
        for f, r in items: im = pic(f, r); q = k / r['texels']; put(s, im, left + at, y + (h - r['size'][1] * k) / 2, q); at += r['size'][0] * k + gap
    line([('weapons', w[n]) for n in G[:4]], 10, 230, 1.9); line([('weapons', w[n]) for n in G[4:]], 240, 220, 1.6)
    line([('weapons', w[n]) for n in T], 470, 200, 1.7, 20); line([('pickups', r) for r in p.values()], 470, 200, 1.45, 20, at=880)
    line([('fx', x[n]) for n in F[:9]], 690, 210, .98, 8); line([('fx', x[n]) for n in F[9:]], 900, 270, .62 * 1.05, 40)
    light = skia.Paint(Color=hexc('#cfdadd').toColor()); c.drawRect(skia.Rect.MakeXYWH(left, 1180, 1500, 320), light)
    line([('weapons', w[n]) for n in G + T] + [('pickups', r) for r in p.values()], 1195, 80, .25 * .92 * 1.5, 22)      # 1080p
    line([('weapons', w[n]) for n in G + T] + [('pickups', r) for r in p.values()], 1275, 60, .25 * .92, 34)            # 720p
    at = left + 24
    for n in G:         # outlines, 50 px wide, then the same three times larger
        im = pic('weapons', w[n]); k = 50 / im.width(); pt = skia.Paint(ColorFilter=skia.ColorFilters.Blend(0xff1b0710, skia.BlendMode.kSrcIn), AntiAlias=True)
        b = skia.Surface(50, 60); b.getCanvas().drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(0, 30 - im.height() * k / 2, 50, im.height() * k), SMP, pt)
        put(s, b.makeImageSnapshot(), at, 1390, 1); put(s, b.makeImageSnapshot(), at + 58, 1345, 2.4); at += 205
    s.makeImageSnapshot().save(out, skia.kPNG)


if __name__ == '__main__': main(*sys.argv[1:3])
