"""python ship.py: draws every gun, throwable, pickup and effect and writes what the game loads:
assets/weapons, assets/pickups and assets/fx, one .webp each, and the points in weapons.json, pickups.json, fx.json.

    uv run --no-project --python 3.12 --with skia-python --with numpy --with pillow python ship.py
"""
import json, math, os
from multiprocessing import Pool
from PIL import Image
from look import shot
from kit import *
import guns, throwables, pickups, fx

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
TEX = 2                     # texture px per author px for things looked at closely; effects ship at 1, light at .5
BOX = (-560, -480, 1560, 1000)
FLASH = dict(pistol='flash_small', uzi='flash_small', smg='flash_spark', assault_rifle='flash_long', shotgun='flash_wide', sniper_rifle='flash_beam', rocket_launcher='flash_boom')
THROW_D = 3.2
PICK_D = dict(battery_pack=2.45, health_pack=2.9, ammo=2.9)
# drawing px per author px for each effect
FX_D = dict(flash_small=1.7, flash_long=2.1, flash_spark=1.8, flash_wide=2.0, flash_beam=2.1, flash_boom=1.8, muzzle_flash_glow=1.5, flash_ice_glow=1.5, thrust_flame=1.3, thrust_flame_b=1.3, thrust_glow=1.15,
            smoke_ring=1.5, smoke_puff=1.2, tracer=1.2, spark=2.2, spark_glow=1.2, hit_star=2.0, shell=2.6, frag_blast=1.3, blast_smoke=1.2, frag_blast_glow=1.3, pop_burst=1.5, pop_text=1.2, pop_snap=1.6)
NOTE = dict(flash='starts at the muzzle, points right', thrust='starts at the nozzle exit, points down (+y)', tracer='origin is the head; stretch along x with speed', frag='centred on the blast', smoke_ring='centred; spawn it at the nozzles on take-off', shell='the spent case, thrown out at a weapon\'s shell point')


def draw(fn, d, tex, folder, name):
    """Writes one prop. Returns its size and its own (0, 0), in author px from the top-left."""
    x, y, w, h = BOX; k = .5; im = shot(fn, k, BOX); a = im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3] > 2
    ys, xs = a.any(1).nonzero()[0], a.any(0).nonzero()[0]
    assert xs[0] > 0 and ys[0] > 0 and xs[-1] < w * k - 1 and ys[-1] < h * k - 1, name + ' runs out of the canvas'
    x0, y0 = math.floor((xs[0] / k + x) / d) - 2, math.floor((ys[0] / k + y) / d) - 2; W, H = math.ceil(((xs[-1] + 1) / k + x) / d) + 2 - x0, math.ceil(((ys[-1] + 1) / k + y) / d) + 2 - y0
    W += W % 2; H += H % 2
    img = shot(fn, tex / d, (x0 * d, y0 * d, W * d, H * d)); arr = img.toarray(colorType=skia.kRGBA_8888_ColorType)
    p = os.path.join(ASSETS, folder, name + '.webp'); Image.fromarray(arr, 'RGBA').save(p, quality=93, method=6, alpha_quality=100)
    open(p + '.import', 'w').write('[remap]\n\nimporter="keep"\n')
    assert (img.width(), img.height()) == (round(W * tex), round(H * tex)), (name, img.width(), W * tex)
    return [W, H], [-x0, -y0]


def pt(q, o, d): return [round(q[0] / d + o[0], 1), round(q[1] / d + o[1], 1)]


def dump(folder, head, key, rows):
    json.dump({**head, key: rows}, open(os.path.join(ASSETS, folder, folder + '.json'), 'w'), indent='\t'); print(folder, len(rows))


def job(j): return draw(j[0], *j[1:])


def main():
    G, T, P, F = guns.GUNS, throwables.THROWABLES, pickups.PICKUPS, fx.FX
    jobs = [(fn, D if n in G else THROW_D, TEX, 'weapons', n) for n, fn in {**G, **T}.items()] + [(fn, PICK_D[n], TEX, 'pickups', n) for n, fn in P.items()] \
        + [(fn, FX_D[n], .5 if n.endswith('_glow') else 1, 'fx', n) for n, fn in F.items()]
    with Pool(3) as pool: done = {(j[3], j[4]): r for j, r in zip(jobs, pool.map(job, jobs, 1))}
    rows = {}
    for n, fn in {**G, **T}.items():
        d = D if n in G else THROW_D; (size, o), m = done['weapons', n], fn.meta
        q = dict(file=n + '.webp', texels=TEX, size=size, grip=pt(m.get('grip', (0, 0)), o, d))
        for k in ('support', 'muzzle', 'shell', 'exhaust'):
            if k in m: q[k] = pt(m[k], o, d)
        if n in FLASH: q['flash'] = FLASH[n]
        rows[n] = dict(**q, hands=m['hands'], label=m['label'])
    dump('weapons', dict(units='author px, 8 per u; points are px from the picture\'s top-left; texels is texture px per author px', facing='right; mirror on y-axis to face left', grip="where the trigger hand's fist centre sits",
         support='where the other hand holds it; absent for guns made for one hand', muzzle='where bullets and the muzzle flash leave', shell='where spent cases fly out', flash='its muzzle flash in fx.json',
         projectiles='rocket is the launcher\'s projectile; exhaust is where its flame goes. A grenade in flight uses its own picture, turning about grip'), 'weapons', rows)
    rows = {}
    for n in P: size, o = done['pickups', n]; rows[n] = dict(file=n + '.webp', texels=TEX, size=size, origin=o)
    dump('pickups', dict(units='author px, 8 per u; origin is the floor contact, px from the top-left'), 'pickups', rows)
    rows = {}
    for n in F:
        tex = .5 if n.endswith('_glow') else 1; size, o = done['fx', n]; q = dict(file=n + '.webp', texels=tex, size=size, origin=o, blend='add' if n in fx.ADD else 'normal')
        for k, v in NOTE.items():
            if n.startswith(k) and not n.endswith('_glow'): q['note'] = v
        rows[n] = q
    dump('fx', dict(units='author px, 8 per u; origin is px from the picture\'s top-left', blend='normal: draw as is; add: additive blending (CanvasItemMaterial BLEND_MODE_ADD)'), 'fx', rows)


if __name__ == '__main__': main()
