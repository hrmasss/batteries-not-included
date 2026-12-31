"""Cuts a toy into transparent pieces for the game and puts them back together to check.

The whole limb is painted straight, then cut at its joints. The upper piece ends in a disc with the
outline round it, the lower piece starts with the same disc without outline, so a bend shows no seam.
Author px, toy about 360 tall, rot clockwise. ship.py packs the pieces for the game (docs/art-in-game.md)."""
import json, os, sys, numpy as np
from body import *

K = 360 / 1255          # picture px to author px
TEX = 2                 # texture px per author px
STRAIGHT = dict(lean=0, head=0, near_arm=(0, 0), far_arm=(0, 0), near_leg=(0, 0, 0), far_leg=(0, 0, 0), hair=0)
CW, CH, OX, OY = 1500, 1700, 200, 150


# How a hanging piece moves. freq: swings per second. damp: 1 stops dead, .2 swings on. drag: degrees per 100 u/s of
# wind. limit: degrees either way. bend: 0 turns as one stiff piece, 1 bends all along its length.
SPRINGS = {
    'hair_back': dict(freq=2.4, damp=.38, drag=9, limit=[-26, 34], bend=.8),
    'skirt_back': dict(freq=3.6, damp=.45, drag=5, limit=[-14, 30], bend=.5, leg='back'),
    'skirt_front': dict(freq=3.6, damp=.45, drag=5, limit=[-46, 12], bend=.5, leg='front'),
    'ear_near': dict(freq=2.1, damp=.28, drag=9, limit=[-30, 30], bend=.6, up=True),
    'ear_far': dict(freq=2.5, damp=.28, drag=8, limit=[-26, 26], bend=.6, up=True),
}


def grab(fn, clip=None, ring=None, scale=K * TEX):
    """Paint fn alone. ring = (x, y, r, colour): the outline round a joint disc."""
    p = Pen(CW, CH, scale, (-OX, -OY))
    if ring: p.ink(oval(ring[0], ring[1], ring[2], ring[2]), ring[3])
    if clip:
        with p.clip(clip): fn(p)
    else: fn(p)
    a = p.image().toarray(colorType=skia.kRGBA_8888_ColorType)
    ys, xs = np.nonzero(a[..., 3] > 2)
    if not len(ys): return None
    x0, y0, x1, y1 = max(xs.min() - 2, 0), max(ys.min() - 2, 0), xs.max() + 3, ys.max() + 3
    return p.image().makeSubset(skia.IRect.MakeLTRB(int(x0), int(y0), int(min(x1, a.shape[1])), int(min(y1, a.shape[0])))), (x0 / scale - OX, y0 / scale - OY)


def above(y): return poly([(-600, -600), (2200, -600), (2200, y), (-600, y)])
def below(y): return poly([(-600, y), (2200, y), (2200, 2600), (-600, 2600)])


def build(T, out):
    os.makedirs(out, exist_ok=True)
    s = T('rig', 'happy', **STRAIGHT); parts, img = [], {}
    pivots = {'root': ((s.on[0] + s.of[0]) / 2, GROUND)}

    def put(name, z, parent, pivot, fn, clip=None, ring=None, alt=None):
        g = grab(fn, clip, ring)
        if not g: return
        im, (x, y) = g; f = f'{alt or name}.png'; im.save(f'{out}/{f}', skia.kPNG); img[f] = im
        q = dict(file=f, pivot=[round((pivot[0] - x) * K, 1), round((pivot[1] - y) * K, 1)], size=[round(im.width() / TEX, 1), round(im.height() / TEX, 1)])
        if alt: return q
        pivots[name] = pivot; o = pivots[parent]
        parts.append(dict(name=name, **q, parent=parent, pos=[round((pivot[0] - o[0]) * K, 1), round((pivot[1] - o[1]) * K, 1)], rot=0, z=z)); return q

    def onhead(f): return lambda p: f(p)
    P, N = s.at, s.neck; H = lambda f: (lambda p: _in(s.head(p), f, p)); B = lambda f: (lambda p: _in(s.torso(p), f, p))
    def _in(frame, f, p):
        with frame: f(p)
    j = lambda q: add(q, s.shift)
    put('torso', 15, 'root', P, B(s.torso_all)); put('head', 20, 'torso', N, H(lambda p: s.head_all(p, 'head')))
    swaps = {}
    for f in ('happy', 'angry', 'hurt', 'ko'):
        s.face = f; q = put('face', 21, 'head', N, H(lambda p: s.head_all(p, 'face')), alt='face_' + f)
        if q: swaps.setdefault('face', {})[f] = q
    s.face = 'happy'
    if 'face' in swaps:
        q = swaps['face']['happy']; pivots['face'] = N; parts.append(dict(name='face', **q, parent='head', pos=[0, 0], rot=0, z=21))
    put('hair_front', 22, 'head', N, H(lambda p: s.head_all(p, 'front')))
    if not hasattr(s, 'ear'): put('hair_back', 0, 'head', j(s.HAIR_PIVOT), H(s.hair_back))
    if hasattr(s, 'ear'):
        for n in ('ear_near', 'ear_far'): put(n, 0, 'head', j(s.EARS[n]), H(lambda p: s.ear(p, n)))
    put('pack', 1, 'torso', P, B(lambda p: pack(p, **s.PACK))); put('strap_far', 5, 'torso', P, B(s.strap_far))
    put('pelvis', 9 if not s.MERGE else 5.5, 'torso', P, s.pelvis, None if s.MERGE else above(s.of[1] + 34))
    if s.MERGE: put('hip_lines', 12.5, 'torso', P, s.hip_detail)
    # an outfit's own hanging things: a cape, a scarf, a ponytail
    LIMBS = ('near_thigh', 'far_thigh', 'near_upper_arm', 'far_upper_arm')
    for e in s.EXTRA:
        if e.get('parent') not in LIMBS: put(e['name'], e['z'], e.get('parent', 'torso'), j(e['pivot']), (H if e.get('parent') == 'head' else B)(getattr(s, e['draw'])))
    team = {}
    for k_ in ('team', 'stripes', 'dots', 'chevrons'): team[k_] = put('t', 0, '', P, B(lambda p: pack(p, skin=k_, **s.PACK)), alt='pack_' + k_)
    if getattr(s, 'skirt', None):
        put('skirt_back', 13, 'torso', j(s.SKIRT[0]), B(lambda p: s.skirt(p, 'back'))); put('skirt_front', 14, 'torso', j(s.SKIRT[1]), B(lambda p: s.skirt(p, 'front')))
    for near, side in ((False, 'far'), (True, 'near')):
        z = 17 if near else 2; L = s.arm(near); e, r = L.pt(.5), L.r(.5); w = s.wn if near else s.wf; sh = s.sn if near else s.sf
        arm = lambda p: s.draw_arm(p, near, hand=False)
        line = s.ARM_LINE
        if s.HARD_ARM:      # the sleeve or shell covers the joint: two whole pieces, the lower one tucked under
            put(side + '_upper_arm', z + 2, 'torso', sh, lambda p: s.draw_arm(p, near, part='upper')); put(side + '_forearm', z + 1, side + '_upper_arm', e, lambda p: s.draw_arm(p, near, part='fore'))
        else:
            put(side + '_upper_arm', z + 1, 'torso', sh, arm, union(above(e[1] + .5), oval(*e, r, r)), (*e, r, line))
            fore = arm; cl = union(below(e[1] - 1), oval(*e, r - 9, r - 9))
            if s.BARE_WRIST:        # skin runs into the hand: no line at the wrist
                cl = both(cl, above(w[1] + 12))
                def fore(p):
                    with p.bare(below(w[1] - 4)): arm(p)
            put(side + '_forearm', z + 2, side + '_upper_arm', e, fore, cl)
        for kind in (('fist', 'trigger') if near else ('fist', 'fist_far', 'support', 'trigger')):
            q = put('h', z, '', w, lambda p: s.hand_kind(p, kind, near, w), alt=f'{side}_hand_{kind}'); swaps.setdefault(side + '_hand', {})[kind] = q
        q = swaps[side + '_hand']['fist']; pivots[side + '_hand'] = w
        parts.append(dict(name=side + '_hand', **q, parent=side + '_forearm', pos=[round((w[0] - e[0]) * K, 1), round((w[1] - e[1]) * K, 1)], rot=0, z=z))
        z = 10 if near else 6; L = s.leg(near); k, r = L.pt(.5), L.r(.5); a = s.an if near else s.af; hip = s.on if near else s.of
        def leg(p):
            if not s.MERGE: return (s.draw_leg(p, near), s.hem_shadow(p, (near,)))
            with p.bare(s.hip_disc(near)): s.draw_leg(p, near)
            s.hip_blend(p, near)
        line = s.LEG_LINE
        if s.HARD_LEG:
            put(side + '_thigh', z + s.SHIN_UNDER, 'torso', hip, lambda p: s.draw_leg(p, near, part='thigh')); put(side + '_shin', z + 1 - s.SHIN_UNDER, side + '_thigh', k, lambda p: s.draw_leg(p, near, part='shin'))
            foot = lambda p: s.draw_foot(p, near); q = put(side + '_foot', z + 2, side + '_shin', a, foot)
            if near: s.p['front'] = True; fr = put('f', z, '', a, foot, alt='near_foot_front'); s.p['front'] = False; swaps['near_foot'] = {'side': {k_: q[k_] for k_ in ('file', 'pivot', 'size')}, 'front': fr}
            continue
        put(side + '_thigh', z, 'torso', hip, leg, union(above(k[1] + .5), oval(*k, r, r)), (*k, r, line))
        # the shin runs on under the foot; the foot has no line across its top. The knee disc is a little
        # smaller than the thigh's, so its light edge does not show as a crescent when the knee bends.
        shin = lambda p: s.draw_leg(p, near, boot=False)
        def foot(p):
            with p.bare(above(a[1] - s.ANKLE_UP)): p.two(lambda: s.draw_foot(p, near))
        cs = union(below(k[1] - 1), oval(*k, r - 12, r - 12)); rs = cf = None
        for n_, z_, par, piv, fn, cl, ri in ((side + '_shin', z + 1, side + '_thigh', k, shin, cs, rs), (side + '_foot', z + 2, side + '_shin', a, foot, cf, None)):
            put(n_, z_, par, piv, fn, cl, ri); q = parts[-1]
            if near:
                s.p['front'] = True; fr = put('f', z_, '', piv, fn, cl or below(a[1] - 12), ri, alt=n_ + '_front'); s.p['front'] = False
                swaps[n_] = {'side': {k_: q[k_] for k_ in ('file', 'pivot', 'size')}, 'front': fr}
    for e in s.EXTRA:       # and what sits on a limb: a pocket on the thigh
        if e.get('parent') in LIMBS: put(e['name'], e['z'], e['parent'], pivots[e['parent']], getattr(s, e['draw']))
    parts.sort(key=lambda q: q['z'])
    pk = dict(far=(388, 552), near=(454, 556), deg=4.5, noz=(377, 742), L=172); pk.update({k_: v for k_, v in s.PACK.items() if k_ in pk})
    jets = [add(pk['noz'], turn((0, 60), pk['deg'])), add(pk['near'], turn((0, pk['L'] + 40), pk['deg']))]
    hand_at = lambda k_: [round(2 * k_, 1), round(22 * k_, 1)]
    rig = dict(toy=T.name, units='author px, 4 per game px at 720p; the toy stands about 360 tall; textures are %d px per author px' % TEX, texture_scale=TEX,
               facing='right; mirror the root on x to face left', root='ground contact point, between the feet', rot='degrees, clockwise, applied about the pivot',
               pivot="the joint, in author px from the file's top-left", pos="where the pivot sits in the parent's frame", z='draw order, low first; the weapon goes in at 16',
               heads_tall=T.HEADS, parts=parts, swaps=swaps, faces={k: v['file'] for k, v in swaps.get('face', {}).items()},
               sockets=dict(weapon_grip=dict(parent='near_hand', pos=hand_at(s.HAND_K[0]), note='centre of the trigger hand'), weapon_support=dict(parent='far_hand', pos=hand_at(s.HAND_K[1]), note='centre of the other hand'),
                            thrust=[dict(parent='pack', pos=[round((x - T.P[0]) * K, 1), round((y - T.P[1]) * K, 1)]) for x, y in jets]),
               team=team, springs={n: v for n, v in {**SPRINGS, **s.SPRINGS, **{e['name']: e['spring'] for e in s.EXTRA if e.get('spring')}}.items() if v and any(q['name'] == n for q in parts)})
    atlas(rig, img, out)
    T.RIG_Y = s.shift[1]
    poses = {p: pose_of(T(p)) for p in POSES}
    json.dump(rig, open(out + '/rig.json', 'w'), indent=1); json.dump(poses, open(out + '/poses.json', 'w'), indent=1)
    return rig, poses, img


def pose_of(f):
    """The pose of a full figure as turns of the pieces."""
    p = f.p; L = f.lean; b, fr = f.swing() if getattr(f, 'skirt', None) else (0, 0); hd = L * .55 + p.get('head', 0) - L
    na, fa, nl, fl = p['near_arm'], p['far_arm'], p['near_leg'], p['far_leg']
    rot = dict(torso=L, head=hd, hair_back=f.sway * .8 if f.HAIR_SWING else 0, near_upper_arm=-na[0] - L, near_forearm=na[0] - na[1], far_upper_arm=-fa[0] - L, far_forearm=fa[0] - fa[1],
               near_thigh=-nl[0] - L, near_shin=nl[0] - nl[1], near_foot=nl[1] + nl[2], far_thigh=-fl[0] - L, far_shin=fl[0] - fl[1], far_foot=fl[1] + fl[2], pelvis=-L, skirt_back=-b * .75, skirt_front=-fr * .75, ear_near=-f.sway * .55, ear_far=-f.sway * .45)
    if p.get('front'): rot['near_foot'] = nl[1]
    aim = p.get('hands')
    shift = {n: [round((q[0] - o[0]) * K, 1), 0] for n, q, o in (('near_thigh', f.hn, f.HN), ('far_thigh', f.hf, f.HF))}
    return dict(face='happy' if f.pose in ('idle', 'walk') else 'angry', offset=[round(f.shift[0] * K, 1), round((f.shift[1] - f.RIG_Y) * K, 1)], lean=L, rot={k: round(v, 1) for k, v in rot.items() if v}, shift=shift,
                swap=dict(near_hand='trigger' if aim else 'fist', far_hand='support' if aim else ('fist' if fa[1] > 45 else 'fist_far'), near_foot='front' if p.get('front') else 'side', near_shin='front' if p.get('front') else 'side'))


def atlas(rig, img, out):
    """All pieces on one texture, so a toy is one draw call."""
    names = sorted(img, key=lambda f: -img[f].height()); W_ = 1024; x = y = h = 2; at = {}
    for f in names:
        w, hh = img[f].width() + 2, img[f].height() + 2
        if x + w > W_: x, y, h = 2, y + h, 0
        at[f] = [x, y, w - 2, hh - 2]; x += w; h = max(h, hh)
    s = skia.Surface(W_, y + h + 2); c = s.getCanvas(); c.clear(0)
    for f, (ax, ay, _, _) in at.items(): c.drawImage(img[f], ax, ay)
    s.makeImageSnapshot().save(out + '/atlas.png', skia.kPNG); rig['atlas'] = dict(file='atlas.png', size=[W_, y + h + 2], rects=at)


def compose(rig, pose, img, scale=1.0, w=520, h=440, ground=400, cx=230, face=None, weapon=None):
    """What the game does: place every piece by its parent chain, draw by z."""
    P = {q['name']: q for q in rig['parts']}; M = {}
    rot, sw, sh = pose['rot'], pose.get('swap', {}), pose.get('shift', {})
    def mat(n):
        if n in M: return M[n]
        m = skia.Matrix()
        if n == 'root': m.setTranslate(cx + pose['offset'][0], ground + pose['offset'][1])
        else:
            m = skia.Matrix(); m.preConcat(mat(P[n]['parent'])); d = sh.get(n, (0, 0)); m.preTranslate(P[n]['pos'][0] + d[0], P[n]['pos'][1] + d[1]); m.preRotate(rot.get(n, 0) + P[n]['rot'])
        M[n] = m; return m
    s = skia.Surface(int(w * scale), int(h * scale)); c = s.getCanvas(); c.clear(0); c.scale(scale, scale)
    smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    for q in sorted(rig['parts'], key=lambda q: q['z']):
        n = q['name']; f = q
        if n == 'face': f = rig['swaps']['face'][face or pose['face']]
        elif n in sw and n in rig['swaps']: f = rig['swaps'][n][sw[n]]
        im = img[f['file']]; c.save(); c.concat(mat(n)); c.translate(-f['pivot'][0], -f['pivot'][1])
        c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeWH(*f['size']), smp, skia.Paint(AntiAlias=True)); c.restore()
    return s.makeImageSnapshot()


if __name__ == '__main__':
    from look import load, sheet, put, shot
    T = load(sys.argv[1]); base = os.path.abspath(__file__).rsplit('/', 2)[0] + '/out/' + sys.argv[1] + '/rig'
    rig, poses, img = build(T, base); print(len(rig['parts']), 'parts', rig['atlas']['size'])
    k = 1.7; s = sheet(int(6 * 340 * 1), 1500 // 1)
    for i, (n, p) in enumerate(poses.items()):
        put(s, shot(T, n, p['face'], .5, 1250, 1450, (30, 0)), i * 340 - 100, 0, .8)
        put(s, compose(rig, p, img, 2.0), i * 340 - 150, 640, .9)
    s.makeImageSnapshot().save(os.environ.get('LOOK', 'look.png'), skia.kPNG)
