"""The body plan all six toys share: joints, poses, battery pack, straps, fists, boots, eyes."""
import math
from ink import *

LINE = '#1b0710'
SKIN = Mat('#3b0f08', '#e98662', '#ffbd8f', '#ffd3aa', '#ffeadb')
GOLD = Mat('#2a0f06', '#b8620f', '#f7ac2e', '#ffd569', '#fff0b0')
LEATHER = Mat('#1d0a08', '#3a1a17', '#673530', '#925247', '#c39080')

# Angles: 0 hangs straight down, + swings forward (screen right).
# arm = (upper, fore), leg = (thigh, shin, foot turn; foot 0 is flat, + is toe down)
POSES = {
    'idle':  dict(lean=0, head=0, near_arm=None, far_arm=None, near_leg=None, far_leg=None, front=True, hair=0),
    'aim':   dict(lean=3, head=2, near_arm=(60, 98), far_arm=(18, 112), near_leg=(-40, -24, 0), far_leg=(34, 6, 0), front=True, hands=1, hair=5, hips=.9),
    'walk':  dict(lean=4, head=-1, near_arm=(-38, -8), far_arm=(34, 62), near_leg=(31, 8, -10), far_leg=(-14, -44, 26), hair=6, hips=.65),
    'run':   dict(lean=14, head=-8, near_arm=(-66, 24), far_arm=(44, 124), near_leg=(68, 12, -18), far_leg=(-26, -92, 76), hair=17, hips=.5, lift=34),
    'fly':   dict(lean=16, head=-10, near_arm=(-34, 12), far_arm=(48, 98), near_leg=(42, -30, 26), far_leg=(-12, -58, 60), hair=23, hips=.6, lift=60, flame=1),
    'kneel': dict(lean=5, head=0, near_arm=(60, 98), far_arm=(18, 112), near_leg=(0, -113, 100), far_leg=(108, -20, 0), hair=6, hips=.7, hands=1),
}
GROUND = 1306


class Fig:
    """One toy in one pose: works out every joint, then asks the skin to draw the parts in order."""
    P = (632, 850); NECK = (607, 530)
    SN, SF = (527, 602), (705, 612)
    HN, HF = (590, 842), (682, 845)
    ARM_N, ARM_F = (112, 111), (110, 98)
    LEG_N, LEG_F = (177, 218), (157, 204)
    REST = dict(near_arm=(-25.9, -10.9), far_arm=(25, 18.4), near_leg=(-26.9, -13.8, 0), far_leg=(-4.4, -4.2, 0))
    SOLE = 90; FOOT_K = 1.0
    KNEE_R = 46
    HEADS = 2.8; HAIR_PIVOT = (560, 330); HAIR_SWING = True; ARM_LINE = LEG_LINE = BOOT_LINE = LINE; RIG_Y = 0; FACE_BOX = (170, 40, 760, 740); ANKLE_UP = 4; HAND = SKIN

    def __init__(s, pose='idle', face='happy', **over):
        p = dict(POSES.get(pose, {}) if isinstance(pose, str) else pose); p.update(over)
        s.pose, s.face, s.p = pose, face, p
        for k in s.REST:
            if p.get(k) is None: p[k] = s.REST[k]
        s.lean, s.sway = p.get('lean', 0), p.get('hair', 0)
        hw = p.get('hips', 1.0)
        mid = mixp(s.HN, s.HF, .5)
        s.hn, s.hf = mixp(mid, s.HN, hw), mixp(mid, s.HF, hw)
        sh = (0, 0)
        s._place(sh)
        lift = p.get('lift', 0)
        low = max(s.sole(s.an, p['near_leg'][2]), s.sole(s.af, p['far_leg'][2]), s.kn[1] + s.KNEE_R, s.kf[1] + s.KNEE_R)
        if pose != 'idle': s._place((p.get('dx', 0), GROUND - low - lift if not p.get('hang') else p.get('dy', 0)))
        s.lift = lift

    def sole(s, a, foot):
        return max(a[1] + turn((x, s.SOLE), foot)[1] for x in (-45 * s.FOOT_K, 145 * s.FOOT_K))

    def _place(s, sh):
        p = s.p; s.shift = sh; s.at = add(s.P, sh)
        s.sn, s.sf, s.neck = s.T(s.SN), s.T(s.SF), s.T(s.NECK)
        def chain(o, ang, ln):
            a = add(o, tuple(v * ln[0] for v in down(ang[0]))); return a, add(a, tuple(v * ln[1] for v in down(ang[1])))
        s.en, s.wn = chain(s.sn, p['near_arm'], s.ARM_N); s.ef, s.wf = chain(s.sf, p['far_arm'], s.ARM_F)
        s.on, s.of = add(s.hn, sh), add(s.hf, sh)
        s.kn, s.an = chain(s.on, p['near_leg'], s.LEG_N); s.kf, s.af = chain(s.of, p['far_leg'], s.LEG_F)

    def T(s, q): return add(turn(q, s.lean, s.P), s.shift)

    def torso(s, pen): return pen.frame(s.at, s.lean, s.P)
    def head(s, pen): return pen.frame(s.neck, s.lean * .55 + s.p.get('head', 0), s.NECK)

    def swing(s):
        """How far the back and the front of a skirt are pushed by the thighs, against the torso."""
        n, f = s.p['near_leg'][0], s.p['far_leg'][0]
        back = min(n - s.REST['near_leg'][0], f - s.REST['near_leg'][0]); front = max(n, f) - s.REST['far_leg'][0]
        return clamp(back + s.lean, -40, 30), clamp(front + s.lean, -8, 62)


    # the order everything is painted in, the same for all six -------------------
    EXTRA = []; SPRINGS = {}
    PACK = {}; PACK_CUT = [(330, 480), (500, 480), (484, 752), (330, 752)]; HARD_ARM = HARD_LEG = SHIN_UNDER = BARE_WRIST = False; KNEE_MAT = None; MERGE = False; HIP_R = 76; HAND_K = (.98, .92)
    def hair_back(s, pen): pass
    def strap_far(s, pen): pass
    def skirts(s, pen): pass
    def pelvis(s, pen): pass
    def hem_shadow(s, pen, which=(False, True)): pass
    def hip_detail(s, pen): pass
    def hip_disc(s, near): h = s.on if near else s.of; return oval(h[0], h[1], s.HIP_R, s.HIP_R)

    def hip_blend(s, pen, near):
        """Paint the shading away where the thigh runs into the hips."""
        h = s.on if near else s.of; m = s.HIP_MAT if near else s.HIP_MAT.far(.06)
        with pen.clip(union(s.leg(near).path(0, .3), s.pelvis_path())): pen.fill(oval(h[0], h[1] - 8, s.HIP_R * .66, s.HIP_R * .66), m.mid, 1, s.HIP_R * .2)

    def draw_hand(s, pen, near, c, ang, m):
        kind = s.p.get('hands') and ('trigger' if near else 'support') or ('fist' if near or ang > 45 else 'fist_far')
        hand(pen, kind, c, ang, m, s.HAND_K[0 if near else 1])

    def hand_kind(s, pen, kind, near, at): hand(pen, kind, at, 0, s.HAND, s.HAND_K[0 if near else 1])

    def strap_near(s, pen, pts, w, m=None, **k):
        """Over the near shoulder and in behind the battery pack."""
        pen.c.save(); pen.c.clipPath(poly(s.PACK_CUT), skia.ClipOp.kDifference, True)
        strap(pen, pts, w, m or LEATHER, **k); pen.c.restore()

    def draw(s, pen):
        with s.head(pen): s.hair_back(pen)
        with s.torso(pen): pack(pen, flame=s.p.get('flame', 0), **s.PACK)
        s.draw_arm(pen, False)
        with s.torso(pen): s.strap_far(pen)
        if s.MERGE:                 # trousers: hips and thighs are one cloth
            pen.two(lambda: (s.pelvis(pen), s.draw_leg(pen, False))); s.hip_blend(pen, False)
            with pen.bare(s.hip_disc(True)): s.draw_leg(pen, True)
            s.hip_blend(pen, True); s.hip_detail(pen)
        else:
            if s.HARD_LEG: s.pelvis(pen); s.draw_leg(pen, False)
            else: pen.two(lambda: (s.draw_leg(pen, False), s.pelvis(pen)))
            s.hem_shadow(pen, (False,))
            s.draw_leg(pen, True); s.hem_shadow(pen, (True,))
        with s.torso(pen): s.skirts(pen); s.torso_all(pen)
        s.draw_arm(pen, True)
        with s.head(pen): s.head_all(pen)


# ---------------------------------------------------------------- shared parts
def bars(pen, path, cols, x0, x1):
    """A polished cylinder: vertical bars of tone between x0 and x1. cols = [(u, colour)]."""
    if pen.phase == 'line': return
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], [hexc(c).toColor() for _, c in cols], [u for u, _ in cols])
    pen.c.drawPath(path, skia.Paint(Shader=sh, AntiAlias=True))


M_GOLD = [(0, '#ffd98a'), (.05, '#e88f1c'), (.09, '#c8740f'), (.2, '#e6951d'), (.3, '#f8bb45'), (.35, '#ffeaa0'), (.39, '#f4ab30'), (.6, '#e08c18'), (.8, '#b45f0c'), (1, '#6e330a')]
M_BLUE = [(0, '#8fa6e0'), (.07, '#3a57a6'), (.09, '#1f3a80'), (.28, '#22407f'), (.34, '#3a5aa6'), (.4, '#233f88'), (.62, '#172a66'), (.85, '#101a48'), (1, '#0a0f2e')]
M_GREY = [(0, '#f7f2f0'), (.08, '#b3a8a5'), (.25, '#cfc6c2'), (.36, '#f1ebe7'), (.5, '#b5aaa6'), (.75, '#867b7b'), (1, '#544a4e')]

M_TEAM = [(0, '#ffffff'), (.06, '#d8d8d8'), (.1, '#b4b4b4'), (.22, '#cfcfcf'), (.31, '#f4f4f4'), (.36, '#ffffff'), (.42, '#ededed'), (.62, '#cdcdcd'), (.82, '#9a9a9a'), (1, '#6a6a6a')]
M_MARK = [(0, '#fffaf0'), (.35, '#fffdf8'), (.7, '#e6dfd6'), (1, '#a89fa0')]


def battery(pen, x, y, deg, L=200, w=78, mark='A', line='#120910', lw=6.5, skin=None):
    """A cell standing on end, top centre at (x, y).
    skin: None is the copper top. 'team' is only the wrap in greys, for the game to tint. 'stripes', 'dots' and
    'chevrons' are only the pattern a team lays over that wrap."""
    r, e = w / 2, 10
    def tube(y0, y1, k=1.0):
        p = skia.Path(); q = r * k
        p.moveTo(-q, y0); p.lineTo(-q, y1); p.cubicTo(-q, y1 + e * 1.3, q, y1 + e * 1.3, q, y1); p.lineTo(q, y0)
        p.cubicTo(q, y0 - e * 1.3, -q, y0 - e * 1.3, -q, y0); p.close(); return p
    def ring(y0): return curve([(-r, y0), (-r * .6, y0 + e * .8), (0, y0 + e), (r * .6, y0 + e * .8), (r, y0)], False)
    with pen.frame((x, y), deg):
        g, b = L * .36, L * .8
        nub = rbox(-20, -22, 40, 20, 6)
        if skin:
            if pen.phase == 'line': return
            pen.c.drawPath(union(tube(-4, L), nub), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))     # this cell hides the one behind it
            wrap = cut(tube(4, b), oval(0, 2, r - 1, e))
            if skin == 'team':
                bars(pen, wrap, M_TEAM, -r, r); pen.line(ring(4), '#ffffff', 2.2, .8); pen.line(ring(g), line, 4); pen.line(ring(b), line, 4)
                return
            with pen.clip(wrap):
                if skin == 'stripes':
                    for t in (.3, .72): bars(pen, both(tube(b * t - 12, b * t + 12), tube(4, b)), M_MARK, -r, r)
                elif skin == 'dots':
                    for t in (.28, .74): bars(pen, oval(-r * .08, b * t + 4, w * .25, w * .25), M_MARK, -r, r)
                else:
                    for t in (.16, .56): bars(pen, poly([(-r, b * t + 26), (0, b * t), (r, b * t + 26), (r, b * t + 50), (0, b * t + 24), (-r, b * t + 50)]), M_MARK, -r, r)
            return
        pen.ink(union(tube(0, L), nub), line, lw)
        bars(pen, tube(b - 4, L), M_GREY, -r, r); bars(pen, tube(g - 4, b), M_BLUE, -r, r); bars(pen, tube(4, g), M_GOLD, -r, r)
        pen.edge(tube(b, L), '#4a3f45', 0, -9, 4, .7)
        pen.fill(oval(0, 2, r - 1, e), '#f6b540'); pen.fill(oval(0, -1, 25, 6), '#b9b0b2'); pen.line(ring(4), '#ffe59a', 2.2, .8)
        pen.line(ring(g), line, 4); pen.line(ring(b), line, 4)
        bars(pen, nub, M_GREY, -20, 20); pen.fill(oval(0, -18, 18, 5), '#e9e4e4'); pen.line(oval(0, -10, 25, 6), '#7d7478', 0.1)
        if mark == 'A':
            for q in ([(-9, 34), (0, -2), (9, 34)], [(-5.5, 21), (5.5, 21)]): pen.line(curve([(a * .72 - 6, g + 26 + c * .72, 0) for a, c in q], False), '#d9cdd2', 2.8)
        elif mark == '+':
            for q in ([(-10, 0), (10, 0)], [(0, -10), (0, 10)]): pen.line(curve([(a - 6, g * .62 + c, 0) for a, c in q], False), '#3a2410', 4.5)


def nozzle(pen, x, y, deg, h=62, r0=22, r1=38, line='#120910', lw=6.5):
    with pen.frame((x, y), deg):
        p = skia.Path(); p.moveTo(-r0, 0); p.cubicTo(-r0 - 2, h * .4, -r1, h * .7, -r1, h * .88)
        p.cubicTo(-r1 * .9, h * 1.12, r1 * .9, h * 1.12, r1, h * .88); p.cubicTo(r1, h * .7, r0 + 2, h * .4, r0, 0); p.close()
        pen.ink(p, line, lw); bars(pen, p, M_GREY, -r1, r1)
        pen.edge(p, '#3c3238', 0, 12, 6, .7)
        pen.line(curve([(-r1 + 2, h * .8), (0, h * .97), (r1 - 2, h * .8)], False), '#f4eeea', 2.5, .7)


def flame(pen, x, y, deg, k):
    if pen.phase == 'line' or k <= 0: return
    with pen.frame((x, y), deg):
        for w, h, c, a, b in ((34, 170, '#ff7a1c', .55, 12), (26, 140, '#ff9a2a', 1, 2.5), (16, 100, '#ffd552', 1, 2), (8, 60, '#fffbe0', 1, 2)):
            pen.fill(curve([(-w * .8, 0), (-w, h * .28 * k), (-w * .4, h * .66 * k), (3 * math.sin(k * 40), h * k, 0), (w * .4, h * .66 * k), (w, h * .28 * k), (w * .8, 0)]), c, a, b)


def pack(pen, far=(388, 552), near=(454, 556), deg=4.5, noz=(377, 742), L=172, w=80, mark='A', flame=0, skin=None):
    if flame: globals()['flame'](pen, noz[0] - 5, noz[1] + 64, deg, flame)
    if not skin: nozzle(pen, *noz, deg)
    battery(pen, *far, deg, L, w, mark, skin=skin); battery(pen, *near, deg, L + 8, w + 2, mark, skin=skin)


def strap(pen, pts, w, m, lw=6, stitch=False, hole=False):
    """A leather band seen as a tube: pts is its middle."""
    c = resample(pts, 40)
    def off(k):
        o = []
        for i, p in enumerate(c):
            q, r = c[min(i + 1, 40)], c[max(i - 1, 0)]; dx, dy = q[0] - r[0], q[1] - r[1]; d = math.hypot(dx, dy) or 1
            ww = w[0] + (w[1] - w[0]) * i / 40 if isinstance(w, tuple) else w
            o.append((p[0] - dy / d * k * ww, p[1] + dx / d * k * ww))
        return o
    p = poly(off(-1) + off(1)[::-1])
    pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    pen.fill(p, m.mid); pen.fill(poly(off(.35) + off(1)[::-1]), m.dark, .95, 1.2)
    pen.fill(poly(off(-.72) + off(-.45)[::-1]), m.light, .95, .8)
    pen.edge(p, m.dark, 0, -14, 12, .6); pen.edge(p, m.rim, 4, 5, 1.5, .7)
    if stitch:
        q = off(-.62); 
        for i in range(1, 39, 2): pen.line(poly(q[i:i + 2], False), m.dark, 2.2, .9)


FIST = [(424, 806), (408, 838), (405, 872), (419, 896), (433, 902), (447, 907), (470, 904), (487, 892, 0), (499, 889), (506, 868), (501, 836), (486, 806)]
FIST_FAR = [(757, 812), (747, 845), (744, 872), (748, 895), (760, 906), (783, 908), (806, 897), (823, 868), (816, 838), (798, 806)]


def hand(pen, kind, at, ang, m, scale=1.0, lw=7.5):
    """Hands on the end of an arm that comes in at ang.
    fist: hanging, near side. fist_far: hanging, far side. trigger and support: holding a gun."""
    l, d = blend(m.line, m.dark, .12), blend(m.line, m.dark, .6)
    if kind in ('fist', 'swing'):
        with pen.frame(at, -ang - 10.9, (457, 812), scale, scale):
            p = curve(FIST); pen.form(p, m, 17, 5, .3, lw=lw)
            if pen.phase == 'line': return
            with pen.clip(p):
                pen.glow(447, 848, 38, 34, m.light, .8)
                pen.fill(curve([(480, 858), (470, 874), (455, 892), (480, 900), (490, 892)]), m.dark, .7, 5)
                pen.glow(494, 862, 12, 22, m.light, .7)
                pen.brush([(484, 855), (475, 868), (478, 880), (490, 895)], 7.5, l, .95, .2, peak=.55)
                pen.brush([(438, 888), (444, 898), (454, 909)], 4, d, .9, .3, peak=.7); pen.brush([(419, 880), (424, 890), (434, 904)], 3.6, d, .8, .3, peak=.7)
    elif kind == 'fist_far':
        with pen.frame(at, 18.4 - ang, (783, 805), scale, scale):
            p = curve(FIST_FAR); pen.form(p, m, 14, 4, .3, lw=lw)
            if pen.phase == 'line': return
            with pen.clip(p):
                pen.fill(curve([(740, 855), (752, 860), (762, 877), (775, 884), (770, 912), (735, 905)]), m.dark, .8, 3)
                pen.brush([(753, 855), (759, 872), (772, 881), (786, 872), (795, 852)], 6.5, l, .95, .2, peak=.4)
                pen.brush([(786, 868), (794, 866), (802, 868)], 3.5, d, .9, .3)
                pen.brush([(763, 878), (761, 892), (772, 905)], 5, l, .9, .2)
    elif kind == 'trigger':
        k = .235 * scale
        with pen.frame(at, 90 - ang, (225, 395), k, k):
            p = curve([(190, 290, 0), (290, 235), (400, 150), (560, 130), (780, 122), (862, 150), (874, 200), (836, 246), (730, 250), (640, 262, 0), (692, 300), (700, 352), (652, 392, 0), (662, 432), (622, 474, 0), (612, 512), (562, 545), (480, 532), (400, 548), (310, 526), (190, 545, 0)])
            pen.ink(p, m.line, lw / k * scale)
            if pen.phase == 'line': return
            pen.fill(p, m.mid)
            with pen.clip(p):
                pen.edge(p, m.dark, -30, -55, 34, .9); pen.edge(p, m.rim, 12, 16, 5, .7); pen.glow(430, 290, 190, 120, m.light, .9)
                for x, y in ((640, 300), (600, 415), (560, 500)): pen.glow(x - 30, y, 60, 34, m.light, .8)
                pen.brush([(560, 225), (610, 256), (700, 262)], 26, l, .95, 1, peak=.8)
                pen.brush([(560, 352), (610, 384), (670, 396)], 22, l, .9, 1, peak=.8); pen.brush([(540, 448), (585, 470), (640, 478)], 20, l, .9, 1, peak=.8)
    else:
        k = .235 * scale
        with pen.frame(at, 100 - ang, (470, 625), k, k):
            palm = curve([(440, 545, 0), (560, 540), (640, 560), (740, 640), (690, 690), (600, 700), (520, 690), (440, 690, 0)])
            fs = []
            for (x0, y0, x1, y1, r) in ((650, 560, 745, 632, 36), (700, 480, 815, 555, 38), (735, 405, 865, 470, 38), (795, 335, 905, 382, 35)):
                q = skia.Path(); ang2 = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.dist((x0, y0), (x1, y1))
                q.addRoundRect(skia.Rect.MakeXYWH(-r, -r, L + 2 * r, 2 * r), r, r); mt = skia.Matrix(); mt.setRotate(ang2); mt.postTranslate(x0, y0); q.transform(mt); fs.append(q)
            pen.ink(palm, m.line, lw / k * scale)
            for q in fs: pen.ink(q, m.line, lw / k * scale)
            if pen.phase == 'line': return
            pen.form(palm, m, 50, 0, .2, ink=False, soft=30)
            for q in fs:
                pen.line(q, m.line, 20); pen.fill(q, m.mid); pen.edge(q, m.dark, -14, -26, 16, .95); pen.edge(q, m.light, 20, 24, 12, .8)


def local(path, at, deg, o, k):
    """A path drawn on the page, as seen inside pen.frame(at, deg, o, k, k)."""
    m = skia.Matrix(); m.preTranslate(*o); m.preScale(1 / k, 1 / k); m.preRotate(-deg); m.preTranslate(-at[0], -at[1])
    q = skia.Path(path); q.transform(m); return q


def foot_side(pen, at, deg, m, sole, k=1.0, lw=7, cap=True, notch=True, heel=True, shaft=None, toem=None):
    """Boot foot seen from the side, toe to the right. Origin is the ankle, sole at y = 88."""
    with pen.frame(at, deg, (0, 0), k, k):
        up = curve([(-38, -10, 0), (-45, 14), (-48, 50, 0), (147, 60, 0), (142, 30), (122, 8), (94, 0), (70, -8), (48, -28, 0), (30, -20, 0)])
        up = union(up, oval(0, 0, 40, 40))
        if shaft: up = union(up, local(shaft, at, deg, (0, 0), k))
        so = curve([(-49, 41, 0), (20, 48), (70, 56), (110, 60), (149, 55, 0), (151, 82, 0), (118, 90), (72, 91), (38, 87, 0), (30, 76, 0), (19, 76, 0), (17, 86, 0), (-18, 85), (-49, 78, 0)]) if notch else \
            curve([(-49, 41, 0), (20, 48), (70, 56), (110, 60), (149, 55, 0), (151, 82, 0), (110, 91), (30, 90), (-49, 80, 0)])
        pen.ink(union(up, so), m.line, lw)
        if pen.phase == 'line': return
        pen.form(up, m, 17, 7, .3, ink=False)
        with pen.clip(up):
            if heel:
                pen.edge(curve([(-60, -8), (-30, 4), (-12, 26), (-6, 60), (-60, 70)]), m.rim, 7, 3, 2, .8)
                pen.line(curve([(-46, -4), (-24, 8), (-9, 30), (-5, 56)], False), m.line, 4)
            toe = curve([(64, 60, 0), (64, 36), (76, 14), (100, 2), (130, 6), (160, 40), (150, 66, 0)])
            if cap:
                tm = toem or m; pen.fill(toe, tm.mid); pen.edge(toe, tm.dark, -12, -12, 9, .85); pen.edge(toe, tm.light, 10, 9, 8, .8)
                pen.line(curve([(64, 60), (64, 36), (76, 14), (100, 1)], False), m.line, 4)
            pen.glow(112, 24, 20, 12, (toem or m).rim, .95, 12); pen.glow(112, 23, 9, 6, (toem or m).rim, .8, 12)
        pen.form(so, sole, 9, 4, .25, ink=False)
        pen.line(curve([(-49, 41), (20, 48), (70, 56), (110, 60), (149, 55)], False), m.line, 4.5)
        pen.line(curve([(-46, 47), (20, 54), (70, 62), (110, 66), (147, 61)], False), sole.rim, 2.6, .8)


def foot_front(pen, at, deg, m, sole, k=1.0, lw=7, shaft=None, toem=None):
    """The near boot of the picture: toe towards us and a little left."""
    with pen.frame(at, deg, (458, 1215), k, k):
        up = curve([(424, 1160, 0), (414, 1195), (404, 1225), (391, 1250), (385, 1292, 0), (514, 1292, 0), (509, 1258), (500, 1225), (502, 1175, 0)])
        if shaft: up = union(up, local(shaft, at, deg, (458, 1215), k))
        so = curve([(381, 1272, 0), (396, 1286), (448, 1294), (500, 1287), (517, 1274, 0), (517, 1302, 0), (490, 1314), (448, 1318), (404, 1313), (381, 1299, 0)])
        pen.ink(union(up, so), m.line, lw)
        if pen.phase == 'line': return
        pen.form(up, m, 14, 7, .3, ink=False)
        toe = curve([(387, 1296), (389, 1262), (408, 1236), (446, 1226), (486, 1236), (507, 1262), (513, 1296)])
        with pen.clip(up):
            tm = toem or m; pen.fill(toe, tm.mid); pen.edge(toe, tm.dark, -10, -16, 12, .8); pen.edge(toe, tm.rim, 7, 7, 3, .75)
            pen.line(toe, m.line, 4.5); pen.glow(470, 1257, 24, 13, tm.rim, .95, -6); pen.glow(470, 1256, 11, 6, tm.rim, .8, -6)
        pen.form(so, sole, 9, 6, .2, ink=False)
        pen.line(curve([(381, 1272), (396, 1286), (448, 1294), (500, 1287), (517, 1274)], False), m.line, 4.5)
        pen.line(curve([(386, 1282), (400, 1292), (448, 1300), (498, 1293), (514, 1281)], False), sole.rim, 3, .85)


def plate(pen, pts, m=GOLD, lw=4.5, hole=None, inside='#2a0f14', r=5):
    """A small raised plate or buckle."""
    p = rpoly(pts, r) if not isinstance(pts, skia.Path) else pts
    r = skia.Path(p); 
    if hole: r = cut(p, rpoly(hole, 2))
    pen.line(p, m.line, 2 * lw)
    if pen.phase == 'line': return
    pen.fill(p, m.dark if not hole else inside)
    pen.fill(r, m.mid)
    pen.edge(r, m.dark, -4, -4, 1.5, .9); pen.edge(r, m.rim, 3, 3, .8, .9)
    if hole: pen.line(poly(hole), m.line, 3)


def eye(pen, c, w, h, iris, look=(0, 0), tilt=0, mode='happy', nose=1, lash=0, rim=5.0, cols=('#1a0610', '#5a2350', '#a24b88'),
        white='#fdf5f4', line='#170609', pupil=(.5, .62), slant=.55, glint=1.0, thin=0):
    """One big eye. nose=+1 when the nose is to its right. lash = length of the outer lashes."""
    x, y = c
    with pen.frame(c, tilt, c):
        ball = oval(x, y, w, h)
        if mode in ('hurt', 'ko'):
            k = w * .8
            if mode == 'hurt':       # squeezed shut: a > pointing at the nose
                q = [(x - nose * k, y - h * .42, 0), (x + nose * k * .75, y + h * .05, 0), (x - nose * k, y + h * .5, 0)]
                pen.line(curve(q, False), line, rim * 2.1)
            else:
                for a in (-1, 1): pen.line(curve([(x - k * .8, y - a * h * .5, 0), (x + k * .8, y + a * h * .5, 0)], False), line, rim * 2.2)
            return
        lid = None
        if mode == 'angry':          # the upper lid drops towards the nose
            yo, yi = y - h * .72, y - h * .72 + h * slant * 1.35
            lid = poly([(x - nose * w * 2, yo - (yi - yo) * .5), (x + nose * w * 2, yi + (yi - yo) * .5), (x + nose * w * 2, y - h * 4), (x - nose * w * 2, y - h * 4)])
        shape = cut(ball, lid) if lid else ball
        lo, li = (.62, -.12) if lash else (.3, .1)
        top = cut(oval(x - nose * lash * .33, y - rim * .45, w + rim * (.8 + lash * .05) - thin, h + rim * 1.05), poly([(x - nose * w * 2, y + h * (lo + (lo - li) * .5)), (x + nose * w * 2, y + h * (li - (lo - li) * .5)), (x + nose * w * 2, y + 400), (x - nose * w * 2, y + 400)]))
        if lid: top = cut(top, moved(lid, 0, -rim * 1.6))
        pen.line(ball if not lid else shape, blend(line, '#8a4a3a', .3), rim * .6, .9)
        pen.fill(top, line)
        for i in range(3 if lash else 0):
            a = (-16, 6, 28)[i]; g = (.85, 1.0, .8)[i]
            px, py = x - nose * (lash * .33 + math.cos(math.radians(a)) * (w + rim)), y - math.sin(math.radians(a)) * (h + rim)
            pen.fill(curve([(px + nose * 9, py - 6), (px - nose * lash * .45 * g, py - 1), (px - nose * lash * 1.35 * g, py - lash * (.35 + .22 * i) * g, 0), (px - nose * lash * .5 * g, py + 6), (px + nose * 9, py + 8)]), line)
        pen.fill(shape, white)
        if pen.phase == 'line': return
        ix, iy = x + look[0], y + look[1]; rx, ry = iris
        with pen.clip(shape):
            pen.edge(shape, '#b79fb4', 0, h * .3, h * .22, .8)
            ir = oval(ix, iy, rx, ry); pen.line(ir, line, 4.5); pen.grad(ir, cols[1], cols[2], (ix, iy - ry * .3), (ix, iy + ry))
            with pen.clip(ir):
                pen.fill(oval(ix, iy - ry * .62, rx * 1.3, ry * .85), cols[0], .85, ry * .16)
                pen.glow(ix + rx * .1, iy + ry * .75, rx * .8, ry * .45, blend(cols[2], '#ffffff', .35), .55)
                pen.fill(oval(ix + rx * .08, iy - ry * .06, rx * pupil[0], ry * pupil[1]), cols[0])
            pen.fill(oval(ix - rx * .5, iy - ry * .42, rx * .29 * glint, rx * .29 * glint), '#ffffff')
            pen.fill(oval(ix + rx * .38, iy - ry * .56, rx * .13 * glint, rx * .13 * glint), '#ffffff', .95)
            if lid: pen.fill(moved(lid, 0, rim * .8), line, .35, 3)


def mouth(pen, mode, at, deg=0, k=1.0, line='#4a0f0c', inner='#7a1218', tongue='#f4605c', skin=SKIN):
    """Template drawn around (656, 440)."""
    with pen.frame(at, deg, (656, 440), k, k):
        if mode in ('happy', 'angry'):
            q = [(617, 430, 0), (655, 425), (695, 412, 0), (693, 433), (683, 456), (664, 471), (644, 466), (628, 449)]
            if mode == 'angry': q = [(619, 432, 0), (655, 427), (697, 406, 0), (697, 430), (686, 452), (662, 462), (640, 456), (627, 446)]
            p = curve(q); pen.line(p, line, 6)
            pen.line(moved(p, 1, 2), skin.light, 2, .0)
            pen.fill(p, inner)
            if pen.phase == 'line': return
            with pen.clip(p):
                pen.fill(oval(664, 473, 27, 27, -12), tongue); pen.fill(oval(660, 466, 16, 9, -14), '#ff8a82', .7, 3)
                pen.edge(p, '#3c0508', 0, 12, 7, .55)
                d = 13 if mode == 'angry' else 9
                t = curve([(622, 432, 0), (655, 426), (688, 415, 0), (684, 428), (662, 432 + d * .5), (640, 434 + d * .5)])
                pen.fill(t, '#fffaf6'); pen.edge(t, '#c9b9bd', 0, -5, 3, .8)
            pen.brush([(612, 427), (616, 431), (624, 433)], 5, line); pen.brush([(691, 409), (696, 411), (698, 418)], 5, line)
        elif mode == 'hurt':
            p = curve([(620, 446), (630, 432), (656, 428), (684, 424), (694, 434), (688, 450), (658, 456), (632, 460)])
            pen.line(p, line, 7); pen.fill(p, '#fffaf6')
            if pen.phase == 'line': return
            with pen.clip(p):
                pen.edge(p, '#c9b0b4', 0, -7, 4, .8); pen.line(curve([(616, 449), (656, 442), (698, 436)], False), line, 3.5)
                for x in (638, 656, 675): pen.line(poly([(x - 1, 420), (x + 2, 466)], False), line, 3)
        else:
            p = curve([(634, 440), (640, 424), (658, 418), (674, 424), (679, 440), (672, 456), (656, 461), (640, 455)])
            pen.line(p, line, 7); pen.fill(p, inner)
            t = curve([(644, 448), (660, 443), (676, 448), (679, 468), (667, 480), (652, 474)])
            pen.line(t, line, 5); pen.fill(t, tongue); pen.line(curve([(661, 450), (665, 468)], False), '#b93238', 3)


def smile(pen, pts, teeth, tongue, line='#3f0f0a', inner='#6d1217', tc='#ee5a52', ticks=True):
    """An open mouth from measured points. The first and the corner points carry a 0."""
    p = curve(pts); pen.line(p, line, 6); pen.fill(p, inner)
    if pen.phase == 'line': return
    with pen.clip(p):
        x, y, r = tongue; pen.fill(oval(x, y, r * 1.25, r, -4), tc); pen.fill(oval(x - 2, y - r * .35, r * .7, r * .35, -8), '#ff8f86', .7, 3)
        pen.edge(p, '#360508', 0, 12, 7, .6)
        t = curve(teeth); pen.fill(t, '#fffaf4'); pen.edge(t, '#c9b9b4', 0, -6, 3, .8)
    if ticks:
        c = [q for q in pts if len(q) > 2][:2]
        for (x, y, _), k in zip(c, (-1, 1)): pen.brush([(x + k * 5, y - 5), (x + k, y), (x - k * 6, y + 5)], 5, line)


def grit(pen, at, w, h, deg=0, line='#3f0f0a', n=5):
    """Clenched teeth."""
    with pen.frame(at, deg):
        p = curve([(-w, -h * .1), (-w * .8, -h * .75), (0, -h * .8), (w * .85, -h), (w, -h * .55), (w * .85, h * .5), (0, h * .8), (-w * .85, h)])
        pen.line(p, line, 7); pen.fill(p, '#fffaf4')
        if pen.phase == 'line': return
        with pen.clip(p):
            pen.edge(p, '#c9b5b0', 0, -h * .5, 4, .8); pen.line(curve([(-w, h * .15), (0, 0), (w, -h * .15)], False), line, 3, .8)
            for i in range(1, n): x = lerp(-w, w, i / n); pen.line(poly([(x - 1, -h * 1.2), (x + 1, h * 1.2)], False), line, 2.5, .6)


THREAD = ('#5a2c10', '#a8662c')


def tick(pen, p, deg, L=22, w=3.2, cols=THREAD):
    """One stitch across a seam."""
    L *= .78
    d = turn((L / 2, 0), deg); a, b = add(p, (-d[0], -d[1])), add(p, d)
    pen.line(poly([a, b], False), cols[0], w + 2.6); pen.line(poly([a, b], False), cols[1], w)


def seam(pen, pts, n=4, L=22, w=3.4, skip=(), cols=THREAD, dash=False):
    """A sewn line: thin thread with stitches across it."""
    r = resample([p[:2] for p in pts], 40)
    if dash: [pen.line(poly(r[i:i + 3], False), cols[0], w) for i in range(0, 39, 5)]
    else: pen.line(poly(r, False), cols[0], w)
    for i in range(n):
        if i in skip: continue
        k = round((i + .5) / n * 40); a, b = r[max(k - 1, 0)], r[min(k + 1, 40)]
        tick(pen, r[k], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90 + (i * 37 % 23 - 11), L, cols=cols)


def patch(pen, pts, m, n=12, L=22, cols=THREAD, skip=()):
    """A sewn-on patch."""
    if pen.phase == 'line': return
    p = curve(pts); pen.fill(p, m.mid); pen.edge(p, m.dark, -9, -10, 10, .7); pen.edge(p, m.light, 8, 9, 9, .6); pen.line(p, cols[0], 4)
    q = [catmull([x[:2] for x in pts] + [pts[0][:2]], i / 120) for i in range(121)]
    for i in range(n):
        if i in skip: continue
        k = round((i + .5) / n * 120); a, b = q[max(k - 1, 0)], q[min(k + 1, 120)]
        tick(pen, q[k], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90 + (i * 37 % 29 - 14), L, cols=cols)


def lock(pen, pts, flows, h, w=9, line=5):
    """A fat painted curl: its outline and the lines that run round it."""
    p = curve(pts); pen.ink(p, h.line, 6.5)
    if pen.phase == 'line': return
    pen.fill(p, h.mid); pen.edge(p, h.dark, -13, -13, 12, .9)
    with pen.clip(p):
        for q in flows:
            pen.brush([add(x, (3, 4)) for x in q], w * 1.1, h.dark, .75, 1.6); pen.brush([add(x, (-4, -5)) for x in q], w, h.light, .85, 1.6); pen.brush([add(x, (-5, -7)) for x in q], w * .4, h.hot, .9, .8); pen.brush(q, w * .34, h.line, .8, .4)
        pen.edge(p, h.hot, 5, 6, 2, .6)


def grain(pen, lines, col, w=4, a=.55):
    """Wood grain: pointed strokes along the piece."""
    for q in lines: pen.brush(q, w, col, a, .7)


def rings(pen, x, y, n, step, col, w=4, a=.55, k=1.9):
    """The arched figure of a plank cut near the heart."""
    for i in range(n):
        r = step * (i + .6); pen.line(curve([(x - r * 1.15 - 6, y + 70), (x - r * .72, y - r * .35), (x, y - r * k * .62), (x + r * .62, y - r * .35), (x + r * .9 + 6, y + 70)], False), col, w, a, .7)


def seg(pen, at, ang, path, m, shade=14, rim=5, lw=None, streaks=(), glow=.3, sa=.95, deco=None):
    """A stiff piece of a limb: path is drawn hanging from (0, 0). streaks = [(points, width, colour, alpha)]."""
    with pen.frame(at, -ang):
        pen.form(path, m, shade, rim, glow, lw=lw, sa=sa)
        if pen.phase == 'line': return
        with pen.clip(path):
            for pts, w, c, a in streaks: pen.line(poly(pts, False), c, w, a, 1.2)
            if deco: deco()


def cheek(pen, x, y, r, a=.6, col='#ff7560'):
    pen.glow(x, y, r * 1.2, r, col, a)


def brow(pen, pts, w, col, mode, nose=1, line=None):
    """pts from the outer end to the inner end, for the happy face; other faces turn it."""
    c = mixp(pts[0], pts[-1], .5)
    deg, dy = {'happy': (0, 0), 'angry': (30 * nose, 13), 'hurt': (-20 * nose, 4), 'ko': (-14 * nose, -4)}[mode]
    with pen.frame(add(c, (nose * (4 if mode == 'angry' else 0), dy)), deg, c):
        n = 20; r = resample(pts, n); L, R = [], []
        for i, p in enumerate(r):
            q, s = r[min(i + 1, n)], r[max(i - 1, 0)]; dx, dy = q[0] - s[0], q[1] - s[1]; d = math.hypot(dx, dy) or 1
            k = w / 2 * min(1, .18 + 1.25 * (i / n) ** .8) * (1 if i < n - 1 else .72)
            L.append((p[0] - dy / d * k, p[1] + dx / d * k)); R.append((p[0] + dy / d * k, p[1] - dx / d * k))
        p = curve(L[::2] + R[::-2]); pen.line(p, line or blend(col, '#1b0502', .6), 3); pen.fill(p, col)
        pen.edge(p, blend(col, '#1b0502', .5), -2, -4, 2, .7)
