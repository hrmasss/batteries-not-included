"""Rainbow monster, measured on 05-rainbow-monster.png. No clothes: every colour runs into the next."""
from body import *

RED = Mat('#2a0810', '#cf2c50', '#fb566c', '#ff8488', '#ffb4d6')
VIO = Mat('#190a28', '#562a8c', '#9560cc', '#b88ce8', '#dcc6ff')
STR = Mat('#1c0804', '#4a200e', '#8a4c2a', '#b5703f', '#e0a880')
LN = '#26100c'; WARM, COOL = '#d8685c', '#6a70c4'
NOSE = ('#d8860e', '#6e2c08', '#ffe45a'); CHEEK = ('#ff5c26', '#e03c14', '#ffb088'); LIPS = '#5a1c08'; UNDER = '#c86a10'       # nostrils, cheeks, mouth line, shadow round the eyes
ARM_C = dict(near=[(0, '#ffab1a'), (.2, '#ff9428'), (.33, '#ff6a50'), (.42, '#fd5668'), (1, '#fb566c')], far=[(0, '#46c8e4'), (.45, '#40b0e4'), (.75, '#5c9ae8'), (1, '#8a72dc')])
LEG_C = dict(near=[(0, '#ffbb10'), (.34, '#ffb212'), (.52, '#ff9a1e'), (.66, '#ff6c3e'), (.8, '#fb5560'), (1, '#fb566c')], far=[(0, '#40c4de'), (.42, '#34a8d6'), (.58, '#6496e4'), (.74, '#8c62cc'), (1, '#9560cc')])


def flow(pen, path, paint, sh=(16, 11), tint=WARM, rim='#ffffff', ink=None, ra=.55, lw=None):
    """A painted solid with free colour inside: paint() lays the colours, then shadow and rim go on top."""
    if ink: pen.ink(path, ink, lw)
    if pen.phase == 'line': return
    with pen.clip(path): paint()
    pen.edge(path, tint, -sh[0], -sh[1], sh[0] * .7, .75, mul=True); pen.edge(path, tint, -sh[0] * .4, -sh[1] * .5, sh[0] * .25, .4, mul=True)
    pen.edge(path, '#ffffff', sh[0], sh[1], sh[0] * .8, .16); pen.edge(path, rim, 7, 3.5, 1.2, ra)


def lobe(pen, pts, c, d, l, spin=None, shadow=True):
    """One ball of hair: colours light to dark, with the turning strokes that show it is round."""
    p = curve(pts)
    if pen.phase == 'line': return p
    if shadow: pen.fill(moved(p, 5, 7), d, .55, 7)
    pen.fill(p, c); pen.edge(p, d, -15, -14, 13, .85); pen.edge(p, l, 13, 12, 12, .7); pen.edge(p, blend(l, '#ffffff', .55), 5, 4, 1.4, .8)
    if spin:
        with pen.clip(p):
            for q, w, k in spin: pen.brush(q, w, l if k > 0 else d, .55, 2.5)
    return p


class Monster(Fig):
    name = 'monster'; title = 'Rainbow monster'; picture = '05-rainbow-monster.png'
    P = (632, 905); NECK = (592, 560); SN, SF = (512, 668), (738, 686); HN, HF = (556, 928), (698, 928)
    ARM_N, ARM_F = (132, 84), (112, 76); LEG_N, LEG_F = (148, 138), (145, 125)
    REST = dict(near_arm=(-28, -5), far_arm=(26, 17), near_leg=(-12, -20, 0), far_leg=(-4, -5, 0))
    SOLE = 110; FOOT_K = 1.15; KNEE_R = 60; MERGE = BARE_WRIST = True; HIP_R = 94; HAIR_SWING = False; HEADS = 2.7; HAND_K = (1.36, 1.28); WRIST = True
    ARM_LINE = LEG_LINE = BOOT_LINE = LN; FACE_BOX = (220, 90, 660, 740)
    PACK = dict(far=(343, 566), near=(426, 578), deg=5, noz=(345, 778), L=200, w=87, mark='+')
    PACK_CUT = [(230, 500), (480, 500), (474, 580), (456, 780), (450, 880), (230, 880)]

    # head -----------------------------------------------------------------
    FACE = [(470, 250), (420, 330), (404, 420), (384, 480), (386, 515), (408, 536), (446, 542), (490, 558), (560, 566), (630, 566), (700, 558), (756, 534), (796, 494), (820, 446), (824, 408), (806, 384), (792, 370), (788, 320), (770, 274), (734, 236), (690, 210), (600, 190)]
    HAIR = dict(violet1=[(352, 298), (312, 314), (291, 356), (300, 398), (332, 418), (392, 420), (440, 370), (420, 300)], violet2=[(382, 375), (342, 392), (323, 438), (336, 474), (374, 490), (404, 476), (434, 430), (424, 388)],
                red=[(472, 120), (438, 138), (415, 184), (422, 214), (450, 226), (510, 190), (520, 160), (508, 128)], gold=[(592, 112), (560, 126), (540, 170), (600, 200), (652, 172), (636, 124)],
                lime=[(682, 150), (652, 168), (660, 222), (706, 222), (724, 182), (710, 156)], green=[(736, 198), (700, 214), (724, 262), (786, 304), (800, 262), (790, 220), (766, 202)],
                small=[(492, 246), (452, 258), (430, 288), (434, 318), (454, 328), (474, 314), (486, 292), (512, 272), (540, 256)], swoop=[(406, 194), (366, 213), (345, 260), (361, 299), (402, 311), (446, 296), (486, 262), (530, 249), (565, 244), (576, 262), (602, 276), (634, 275), (666, 252), (679, 216), (668, 180), (634, 152), (580, 141), (530, 152), (490, 182), (456, 214), (428, 228), (410, 214)])

    def head_all(s, pen, part=None):
        H = s.HAIR
        if part in (None, 'head'):
            f = curve(s.FACE)
            with pen.bare(oval(600, 574, 92, 26)): pen.ink(union(f, *[curve(q) for q in H.values()]), LN)
            if pen.phase == 'line': return
            lobe(pen, H['violet1'], '#8e52cc', '#54208a', '#bb86f0', [([(330, 330), (314, 360), (330, 396)], 12, 1), ([(420, 330), (370, 350), (350, 400)], 10, -1)])
            lobe(pen, H['red'], '#fb5560', '#c0243e', '#ff8c86', [([(500, 146), (476, 164), (492, 176), (512, 164)], 8, -1), ([(440, 160), (432, 190), (440, 210)], 10, 1)])
            pen.fill(oval(478, 136, 22, 12, -16), '#ffa49a', .6, 5); lobe(pen, H['gold'], '#ffc42a', '#ee9a10', '#ffe06a')
            lobe(pen, H['lime'], '#a4d82a', '#5f9c14', '#d0f060', [([(668, 176), (690, 164), (708, 180)], 9, 1)]); lobe(pen, H['green'], '#5fcf6c', '#2a8a4c', '#98ecA0', [([(716, 216), (756, 214), (780, 250)], 14, 1), ([(730, 250), (764, 262), (780, 290)], 10, -1)])
            def face():
                pen.fill(f, '#ffd21c')
                for x, y, rx, ry, c, a in ((400, 440, 130, 150, '#ee4488', 1), (392, 500, 90, 90, '#d04cc0', .9), (440, 350, 90, 110, '#ff6a6a', .8), (470, 440, 90, 110, '#ff8c30', .55), (530, 250, 130, 70, '#ff9f20', .95), (600, 575, 210, 56, '#f79a12', .95), (740, 250, 100, 90, '#b4e030', 1), (790, 310, 50, 90, '#5cc860', .8), (790, 530, 110, 80, '#8fb81c', .95), (690, 330, 60, 60, '#ffe23a', .7), (650, 420, 150, 70, '#ffdc20', .7)): pen.glow(x, y, rx * 1.25, ry * 1.25, c, a)
                for q, w, c, a in (([(440, 520), (520, 545), (620, 548), (720, 530)], 14, '#ffe04a', .35), ([(470, 540), (560, 556), (660, 556)], 10, '#e8820e', .5), ([(410, 520), (420, 480), (440, 440)], 16, '#ff7ab0', .4)): pen.brush(q, w, c, a, 4)
            flow(pen, f, face, (18, 14), WARM, '#ffe9b0', ra=.35)
            with pen.clip(union(f, curve(H['violet2']))): pen.fill(curve(H['violet1']), '#7a3cb8', 0)
            with pen.clip(union(f, curve(H['violet1']))):
                pen.glow(368, 350, 84, 90, '#8e52cc', 1); pen.glow(392, 372, 60, 70, '#a85ad0', .7); pen.glow(396, 505, 52, 62, '#9a50c4', .95); pen.brush([(330, 420), (352, 366), (400, 340), (440, 352)], 13, '#5a2496', .5, 5); pen.brush([(338, 330), (380, 316), (424, 330)], 14, '#b684ec', .5, 6); pen.brush([(404, 536), (392, 505), (398, 470)], 7, '#c892f0', .6, 3)
            lobe(pen, H['violet2'], '#8a4cc6', '#4c1c80', '#b27cec', [([(352, 408), (336, 440), (350, 474)], 13, 1), ([(424, 400), (384, 420), (376, 470)], 10, -1)], shadow=False)
            pen.glow(436, 420, 46, 70, '#e84a94', .85); b = oval(417, 444, 17, 17); pen.fill(moved(b, 2, 4), '#a01e60', .6, 4); pen.fill(b, '#f2508e'); pen.edge(b, '#ff9cc0', 5, 5, 4, .8); pen.edge(b, '#c02c6c', -4, -4, 4, .7)
            sm = curve(H['small']); pen.fill(moved(sm, 3, 6), '#d8481c', .6, 5)
            lobe(pen, H['small'], '#ff9238', '#e85a1c', '#ffc070', [([(500, 262), (460, 280), (446, 312)], 9, 1)])
            w = curve(H['swoop']); pen.fill(moved(w, 4, 11), '#d8700e', .75, 7)
            def paint():
                pen.c.drawPath(w, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(350, 270), skia.Point(660, 190)], [hexc(c).toColor() for c in ('#f84c98', '#ff5674', '#ff8a34', '#ffb21a', '#ffcc1c', '#ffd428')], [0, .22, .42, .6, .8, 1])))
                pen.brush([(364, 280), (420, 280), (480, 226), (560, 186), (640, 196)], 22, '#ffffff', .18, 7); pen.brush([(420, 296), (480, 250), (540, 224), (580, 216)], 16, '#d8501c', .4, 6); pen.brush([(500, 196), (560, 164), (630, 176), (656, 214)], 14, '#ffe870', .55, 5); pen.brush([(410, 210), (440, 238), (480, 210)], 9, '#c02450', .5, 3)
            flow(pen, w, paint, (13, 12), WARM, '#ffe8d8', ra=.6)
            sp = [(567, 246), (568, 224), (584, 207), (604, 203), (617, 214), (611, 227), (600, 222)]
            with pen.clip(w): pen.brush([add(q, (5, 6)) for q in sp], 13, '#e08a08', .55, 4); pen.brush([(600, 274), (574, 262)] + sp, 5.5, '#b06408', .9, .6, peak=.4); pen.brush([add(q, (-6, -5)) for q in sp[:5]], 7, '#ffe878', .7, 2)
        if part in (None, 'face'): s.features(pen)

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face
        for (x, y), (R1, R2), (bx, by, bw, bh), (ix, iy, rx, ry), t, c, n in (((545, 364), (72, 71), (552, 368, 58, 61), (563, 366, 39, 43), 0, ('#6e0f30', '#e8305e', '#ff7a9a'), 1), ((742, 330), (47, 61), (740, 332, 38, 50), (748, 330, 29, 40), -9, ('#0d5058', '#2fae9c', '#86e4cc'), -1)):
            ring = oval(x, y, R1, R2, t); ball = oval(bx, by, bw, bh, t); lid = None
            pen.fill(moved(ring, 3, 6), UNDER, .45, 6); pen.fill(ring, c[1]); pen.edge(ring, c[0], 4, 7, 4, .7); pen.edge(ring, c[2], -5, -6, 2, .9); pen.line(oval(bx, by, bw + 2, bh + 2, t), c[0], 5); pen.edge(ring, c[2], 14, 5, 5, .25)
            if e == 'angry':
                lid = poly([(x - n * 130, y - 105), (x + n * 130, y + 12), (x + n * 130, y - 300), (x - n * 130, y - 300)])
            pen.fill(ball, '#fff1d6'); pen.edge(ball, '#d9a877', -8, -9, 9, .75); pen.edge(ball, '#c9a080', 4, 12, 9, .5)
            if e in ('hurt', 'ko'):
                pen.fill(ball, c[1], 1); pen.edge(ball, c[0], 6, 12, 9, .7); k = bw * .72
                if e == 'hurt': pen.line(curve([(bx - n * k, by - bh * .42, 0), (bx + n * k * .8, by + 3, 0), (bx - n * k, by + bh * .5, 0)], False), '#2a0a16', 13)
                else: [pen.line(curve([(bx - k * .8, by - a * bh * .5, 0), (bx + k * .8, by + a * bh * .5, 0)], False), '#2a0a16', 14) for a in (-1, 1)]
                continue
            with pen.clip(ball):
                ir = oval(ix, iy, rx, ry, t); pen.line(ir, '#2c1008', 5); pen.grad(ir, '#4a1f52', '#ef8c14', (ix, iy - ry * .5), (ix, iy + ry * .7)); pen.glow(ix, iy + ry * .7, rx * .9, ry * .45, '#ffb83a', .8)
                pen.fill(oval(ix + 2, iy, rx * .63, ry * .62, t), '#1d0718'); pen.fill(oval(ix - rx * .5, iy - ry * .3, rx * .28, ry * .25), '#a05aa0', .55, 2); pen.fill(oval(ix + 3, iy - ry * .5, 10, 8.5, 12), '#ffffff')
                if lid: pen.fill(moved(lid, 0, 9), '#3a0f18', .5, 4)
            if lid:
                with pen.clip(ring): pen.fill(lid, c[1]); pen.edge(lid, c[0], 0, -9, 4, .7)
                a, b = (x - n * 66, y - 78), (x + n * 58, y - 18); m = mixp(a, b, .5); br = curve([(a[0] - n * 4, a[1] + 14), (a[0] + n * 12, a[1] - 12), (m[0], m[1] - 18), (b[0], b[1] - 6), (b[0] + n * 6, b[1] + 16), (b[0] - n * 12, b[1] + 24), (m[0], m[1] + 20)])
                pen.fill(moved(br, 0, 5), c[0], .8, 3); pen.fill(br, c[1]); pen.edge(br, c[2], 5, 9, 5, .8); pen.edge(br, c[0], -3, -6, 4, .7)
        for x, y, w, h, t in ((655, 386, 8, 10.5, 6), (686, 381, 7, 10.5, -4)): o = oval(x, y, w, h, t); pen.fill(moved(o, 0, 0), NOSE[0]); pen.fill(oval(x + 1, y + 1, w * .8, h * .85, t), NOSE[1]); pen.edge(o, NOSE[2], -2, -3, 1, .7)
        for x, y, w, h in ((500, 470, 37, 34), (800, 418, 20, 32)): o = oval(x, y, w, h); pen.fill(o, CHEEK[0], .92, 1); pen.edge(o, CHEEK[1], -6, -8, 7, .5); pen.fill(oval(x + w * .3, y - h * .62, w * .28, h * .16, 10), CHEEK[2], .7, 2)
        if e == 'hurt': return grit(pen, (672, 446), 52, 17, -10, n=6)
        q = [(593, 440), (604, 436), (645, 446), (700, 435), (738, 415), (750, 414), (740, 442), (704, 472), (658, 483), (614, 468)] if e == 'happy' else [(600, 432, 0), (650, 440), (704, 430), (750, 404, 0), (744, 446), (712, 478), (662, 490), (618, 474)] if e == 'angry' else [(628, 452), (650, 436), (682, 432), (704, 446), (700, 470), (672, 482), (642, 476)]
        p = curve(q); pen.line(p, LIPS, 8); pen.line(moved(p, 0, 5), '#ffe45a', 3, .0); pen.fill(p, '#6e0f14')
        with pen.clip(p):
            pen.fill(oval(680, 486, 52, 22, -10), '#d02a2c', 1, 3); pen.edge(p, '#3a0508', 0, 10, 6, .7)
            if e == 'ko': pen.fill(oval(668, 478, 24, 18), '#ff6a6a')
            else: t = rpoly([(629, 432), (675, 430), (674, 462), (660, 470), (636, 466)], 9); pen.line(t, '#5a1c08', 5); pen.fill(t, '#fff0cc'); pen.edge(t, '#d8a878', -4, -5, 4, .8)
        if e == 'ko': t = curve([(652, 466), (672, 460), (690, 466), (694, 490), (678, 504), (660, 494)]); pen.line(t, '#7a1a14', 5); pen.fill(t, '#ff7070'); pen.line(curve([(672, 468), (677, 488)], False), '#c03a3a', 3)

    # limbs ----------------------------------------------------------------
    def arm(s, near):
        k = 1 if near else .84; r = [(0, 47), (.2, 50), (.4, 46), (.5, 48), (.66, 57), (.84, 54), (1, 50)]
        return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(t, v * k) for t, v in r], bend=.14)

    def leg(s, near):
        r = [(0, 74), (.2, 80), (.4, 69), (.5, 66), (.68, 80), (.84, 73), (1, 68)]; k = 1 if near else .9
        return Limb(*((s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)), [(t, v * k) for t, v in r], [(0, 0), (.25, -6), (.5, -4), (.68, -8), (1, 0)] if near else None)

    def tube(s, pen, L, path, name, tint, ink, extra=None):
        cols = (ARM_C if 'arm' in name else LEG_C)[name.split('_')[0]]
        def paint():
            n = 40
            for i in range(n): pen.fill(L.band(i / n - (.3 if i == 0 else .002), (i + 1) / n + (.3 if i == n - 1 else .03), pad=26), ramp(cols, (i + .5) / n), 1, 4)
            if extra: extra()
        flow(pen, path, paint, (18, 11), tint, '#ffe6ee', ink=ink)

    def draw_arm(s, pen, near, hand=True, part=None):
        L = s.arm(near); w = 'near' if near else 'far'; c, m = (s.wn, RED) if near else (s.wf, VIO); ang = s.p[w + '_arm'][1]
        def x():
            v = ramp(ARM_C[w], .62); pen.glow(*L.pt(.66, -.1), 44, 50, blend(v, '#ffffff', .3), .55); pen.glow(*L.pt(.16, .1), 40, 40, blend(ramp(ARM_C[w], .1), '#ffff60', .3), .5)
            pen.brush([L.pt(.38, -1), L.pt(.44, -.3), L.pt(.45, .4), L.pt(.40, 1)], 10, blend(v, '#a01850' if near else '#1a3a90', .45), .5, 4); pen.brush(L.across(.9, .04), 9, blend(v, '#a01850' if near else '#4a2a90', .5), .45, 4)
        def go():
            s.tube(pen, L, L.path(0, 1.0), w + '_arm', WARM if near else COOL, LN, x)
            if hand:
                s.draw_hand(pen, near, c, ang, m); d = down(ang); k = 1 if near else .8
                if s.WRIST: pen.fill(oval(c[0] - d[0] * 4, c[1] - d[1] * 4, 44 * k, 26 * k, -ang), m.mid, 1, 9)
        pen.two(go)

    def draw_hand(s, pen, near, c, ang, m):
        if s.p.get('hands'): return hand(pen, 'trigger' if near else 'support', c, ang, m, 1.36 if near else 1.28)
        s.fist(pen, near or ang > 45, c, ang, m, 1 if near else .9 if ang > 45 else 1)

    def fist(s, pen, side, c, ang, m, k):
        """A soft fist: one curled roll over the fingers. side: seen from the thumb side, as the near hand is."""
        if side: o, r, q = (443, 866), -5, [(398, 846), (376, 884), (369, 922), (379, 966), (410, 990), (458, 994), (494, 976), (502, 950), (524, 936), (531, 900), (516, 868), (492, 848), (445, 836)]
        else: o, r, q = (809, 858), 17, [(778, 868), (775, 900), (769, 932), (775, 960), (802, 975), (842, 977), (873, 948), (883, 908), (872, 868), (850, 842), (812, 832)]
        with pen.frame(c, r - ang, o, k, k):
            p = curve(q); pen.form(p, m, 18, 0, .2, soft=14, sa=.85)
            if pen.phase == 'line': return
            ink = blend(m.line, m.dark, .25)
            with pen.clip(p):
                s.coat(pen, p, 'fist' if side else 'fist_far')
                if side:
                    pen.glow(456, 892, 60, 46, m.light, .8); pen.fill(curve([(500, 950), (478, 938), (468, 962), (484, 984), (505, 970)]), m.dark, .5, 6)
                    pen.brush([(504, 952), (486, 942), (476, 922), (482, 904), (500, 898)], 13, m.dark, .7, 5); pen.brush([(508, 953), (490, 943), (478, 924), (480, 910)], 9, ink, 1, .8, peak=.35)
                    for a, b in ((398, 962), (424, 976), (452, 984)): pen.brush([(a - 12, b - 34), (a - 8, b - 12), (a + 6, b + 8)], 6, m.dark, .75, 2)
                    pen.brush([(496, 880), (514, 890), (520, 910), (512, 926)], 10, m.light, .7, 4)
                else:
                    pen.glow(806, 880, 40, 40, m.light, .85); pen.brush([(832, 884), (840, 906), (828, 932), (800, 940), (778, 932)], 15, m.dark, .7, 5); pen.brush([(828, 882), (834, 906), (822, 930), (798, 938), (770, 928)], 8, ink, 1, .8, peak=.6)
                    pen.brush([(790, 940), (788, 956), (796, 970)], 6, ink, .9, .8); pen.brush([(860, 880), (864, 912), (846, 944), (816, 960)], 11, m.light, .6, 5)

    def hand_kind(s, pen, kind, near, at):
        if kind.startswith('fist'): return s.fist(pen, kind == 'fist', at, 0, RED if near else VIO, 1 if near or kind != 'fist' else .9)
        hand(pen, kind, at, 0, RED if near else VIO, dict(trigger=1.36, support=1.28)[kind])

    def draw_foot(s, pen, near, shaft=None):
        m = RED if near else VIO; at = s.an if near else s.af; foot = s.p['near_leg' if near else 'far_leg'][2]; front = near and s.p.get('front')
        if front: o = (478, 1198); q = [(412, 1190), (392, 1226), (374, 1278), (386, 1314), (430, 1326), (500, 1328), (562, 1318), (584, 1284), (574, 1248), (552, 1216), (544, 1186), (478, 1160)]; toe = (492, 1270, 84, 48, -4); g = (508, 1259)
        else: o = (680, 1200); q = [(618, 1186), (611, 1230), (607, 1266), (626, 1296), (700, 1308), (796, 1311), (842, 1296), (854, 1254), (832, 1216), (790, 1196), (756, 1186), (738, 1160), (680, 1150)]; toe = (762, 1250, 84, 46, 6); g = (786, 1236)
        with pen.frame(at, foot, o):
            p = curve(q); pen.form(p, m, 20, 0, .2, soft=16, sa=.8)
            if pen.phase == 'line': return
            with pen.clip(p):
                t = oval(*toe); pen.fill(moved(t, -6, -10), m.dark, .5, 9); pen.fill(t, m.mid, 1, 4); pen.glow(toe[0] + 4, toe[1] - 8, 70, 36, m.light, .85, toe[4]); pen.glow(*g, 24, 12, blend(m.light, '#ffffff', .45), .9)
                pen.edge(p, m.rim, 7, 1, 1.2, .55); pen.glow(o[0], o[1] - 34, 78, 44, m.mid, 1); pen.brush([(o[0] - 34, o[1] + 16), (o[0], o[1] + 4), (o[0] + 40, o[1] + 6)], 9, m.dark, .5, 5); s.coat(pen, p, 'foot_front' if front else 'foot' if near else 'foot_far')

    def coat(s, pen, path, name): """An outfit's own pattern on a fist or a foot."""

    def draw_leg(s, pen, near, boot=True):
        L = s.leg(near); w = 'near' if near else 'far'; warm = near
        def x():
            v = lambda t: ramp(LEG_C[w], t); D = '#b02a10' if warm else '#152a80'
            pen.glow(*L.pt(.22, .25), 56, 66, blend(v(.2), '#ffff80' if warm else '#a0f0ff', .35), .7)
            u = oval(*L.pt(.5), L.r(.5) * 1.06, 74, -(s.p[w + '_leg'][0] + s.p[w + '_leg'][1]) / 2); pen.fill(moved(u, 0, 7), blend(v(.66), D, .4), .6, 7); pen.fill(u, v(.46), .95, 3); pen.edge(u, blend(v(.5), D, .3), -5, -10, 9, .7)
            k = L.pt(.45, .25); b = oval(*k, 33, 32); pen.fill(moved(b, 4, 7), blend(v(.46), D, .4), .7, 6); pen.fill(b, blend(v(.4), '#ffe040' if warm else '#70d8f4', .3), 1, 2); pen.edge(b, blend(v(.46), D, .25), -7, -9, 8, .8); pen.glow(k[0] - 2, k[1] - 9, 20, 15, blend(v(.4), '#ffff90' if warm else '#b0f0ff', .6), .9)
            pen.brush(L.across(.63, .05), 14, blend(v(.62), D, .35), .5, 5); pen.brush(L.across(.86, .04), 12, blend(v(.86), D, .4), .45, 5); pen.glow(*L.pt(.74, .1), 50, 34, blend(v(.72), '#ffffff', .25), .5)
        def go():
            s.tube(pen, L, L.path(0, 1.0), w + '_leg', WARM if warm else COOL, LN, x)
            if boot: s.draw_foot(pen, near)
        pen.two(go)

    def hip_blend(s, pen, near):
        if near:
            with pen.clip(s.leg(True).path(0, 1)): pen.fill(oval(s.on[0], s.on[1] - 14, 60, 60), '#ffbb10', 1, 16)

    def strap_far(s, pen): strap(pen, [(672, 562), (712, 592), (744, 654), (760, 716), (764, 786)], (22, 7), STR)
    def pelvis_path(s): return oval(*mixp(s.on, s.of, .5), 80, 50)
    def pelvis(s, pen): pen.fill(s.pelvis_path(), '#e8980e')

    # body -----------------------------------------------------------------
    def torso_all(s, pen):
        bd = curve([(498, 540), (506, 600), (520, 700), (506, 800), (482, 890), (486, 950), (530, 992), (590, 1000), (640, 984), (704, 962), (752, 912), (772, 850), (764, 770), (734, 684), (706, 616), (692, 580), (680, 540)])
        hp = turn(add(s.on, (-s.shift[0], -s.shift[1])), -s.lean, s.P); d = turn(down(s.p['near_leg'][0]), -s.lean); hole = union(*[oval(hp[0] + d[0] * k, hp[1] + d[1] * k, r, r) for k, r in ((0, 84), (45, 92), (95, 96))])
        with pen.bare(hole): pen.ink(bd, LN)
        if pen.phase == 'line': return
        def paint():
            pen.fill(bd, '#ffc814')
            for x, y, rx, ry, c, a in ((500, 850, 90, 150, '#ff9d14', 1), (600, 580, 130, 36, '#e88a14', .95), (690, 590, 60, 60, '#a4c41c', .85), (720, 760, 70, 130, '#b4dc28', .9), (690, 950, 110, 70, '#5fae2c', 1), (762, 900, 46, 110, '#2aa8c4', 1), (560, 950, 100, 80, '#ffbb10', 1), (640, 650, 60, 50, '#ffe030', .8)): pen.glow(x, y, rx * 1.25, ry * 1.25, c, a)
            g = curve([(616, 690), (650, 668), (690, 680), (699, 702), (680, 714), (656, 726), (650, 752), (670, 776), (704, 781), (728, 764), (742, 780), (734, 816), (700, 846), (660, 848), (636, 822), (606, 804), (592, 774), (602, 722)])
            pen.fill(moved(g, 5, 8), '#5a9a14', .5, 8); pen.fill(g, '#8ed63a', 1, 2); pen.edge(g, '#4fa828', -10, -12, 11, .8); pen.edge(g, '#c4f268', 9, 10, 9, .6)
            pen.brush([(700, 704), (676, 718), (656, 742), (672, 772), (712, 778)], 6, '#3f8a18', .7, 1.6); pen.brush([(612, 740), (630, 790), (680, 812), (724, 796)], 12, '#b8ee58', .6, 5)
            t = curve([(560, 846), (586, 806), (640, 790), (656, 812), (650, 842), (684, 854), (728, 838), (752, 798), (776, 840), (756, 902), (700, 930), (644, 924), (612, 896), (584, 902), (562, 882)])
            pen.fill(moved(t, 3, 9), '#2f8a3c', .55, 9); pen.fill(t, '#42cc98', 1, 5); pen.edge(t, '#1f9a80', -9, -15, 12, .8); pen.edge(t, '#8ef0c4', 8, 11, 9, .6)
            pen.brush([(648, 800), (644, 826), (664, 850), (706, 850)], 6, '#2a8a50', .7, 1.8); pen.brush([(590, 850), (640, 866), (700, 884), (750, 850)], 14, '#9cf4cc', .45, 6)
        flow(pen, bd, paint, (15, 0), COOL, ra=0)
        with pen.clip(bd): pen.fill(oval(hp[0], hp[1] + 22, 58, 58), '#ffbb10', .95, 16)
        s.strap_near(pen, [(456, 680), (474, 636), (510, 602), (554, 606), (586, 644), (596, 700), (580, 756), (540, 800), (484, 824), (440, 828)], 23, STR, lw=7, stitch=True)
