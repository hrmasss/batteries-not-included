"""Bunny adventurer, measured on 03-bunny-adventurer.png."""
from body import *

TAN = Mat('#1d0b05', '#a9632f', '#e5a868', '#f8cc90', '#fff0dc')
PNK = Mat('#200a08', '#b03c54', '#ea7088', '#f8979f', '#ffd4d2')
INN = Mat('#200a08', '#8c2f3e', '#cf566a', '#e87482', '#f0a0a4')
BLU = Mat('#10162a', '#33608f', '#5f9ac8', '#83b8de', '#bcd9ee')
YEL = Mat('#1d0b05', '#c48436', '#efbe6a', '#ffd488', '#ffeac0')
GRN = Mat('#141005', '#4f5f12', '#85931f', '#a6b13a', '#d8dc98')
BTN = Mat('#170b04', '#5a3012', '#99622f', '#bd8448', '#ecc8a8')
CAP = Mat('#1d0b05', '#c46a1c', '#f2a03c', '#ffbe62', '#ffe3b0')
BTG = Mat('#120f03', '#4c5a10', '#7f8d1d', '#a4ae38', '#e0e4a8')
CAPG = Mat('#120f03', '#948f14', '#cfc22e', '#e8de58', '#faf5b0')
SOLE = Mat('#1d0b05', '#6b3a22', '#a86844', '#c98a62', '#f0c4a8')
STRP = Mat('#1a0a04', '#48230f', '#7d4a28', '#a56c42', '#cf9c74')
DARK = Mat('#150a08', '#3a2622', '#5d4640', '#7b625a', '#a89088')
SLV = BDY = LEG = TAN; LIN = DARK        # sleeves, body, trousers, the lining of the collar: an outfit changes them one by one
SK = Mat('#3b0f08', '#e87c50', '#ffb583', '#ffcf9f', '#ffe8d4')
HR = Hair('#1c0804', '#3f1a08', '#6e2f10', '#ac5c28', '#c8763a', '#e8a05c', '#eab088')


class Bunny(Fig):
    name = 'bunny'; title = 'Bunny adventurer'; picture = '03-bunny-adventurer.png'
    P = (650, 890); NECK = (648, 612); SN, SF = (548, 700), (738, 706); HN, HF = (588, 915), (690, 915)
    ARM_N, ARM_F = (122, 90), (106, 88); LEG_N, LEG_F = (148, 154), (136, 142)
    REST = dict(near_arm=(-21, -17), far_arm=(24, 17), near_leg=(-24, -14, 0), far_leg=(-2, -9, 0))
    SOLE = 99; FOOT_K = 1.085; KNEE_R = 74; HAND = SK; HAND_K = (1.02, .98); MERGE = BARE_WRIST = True; HIP_MAT = KNEE_MAT = TAN; HIP_R = 84; HAIR_SWING = False
    ARM_LINE = LEG_LINE = BOOT_LINE = TAN.line; HEADS = 3.0; FACE_BOX = (175, 25, 800, 850); EARS = dict(ear_near=(498, 296), ear_far=(636, 268))
    PACK = dict(far=(376, 612), near=(450, 628), deg=5, noz=(376, 818), L=184, w=80, mark='')
    BODY = [(556, 650), (640, 640), (700, 660), (736, 650), (758, 700), (770, 780), (776, 900, 0), (536, 900, 0), (546, 820), (544, 720)]
    PACK_CUT = [(280, 560), (497, 560), (493, 640), (474, 830), (470, 900), (280, 900)]

    # head -----------------------------------------------------------------
    def bend(s, n):
        """The ears stream back: the stalk leans, the hanging part swings up behind the bend."""
        a = s.sway + 3 * math.sin(s.p.get('flutter', 0) * 1.0) * (s.sway > 8); o = s.EARS[n]; e = (405, 135) if n == 'ear_near' else (700, 75)
        def f(q):
            z = q[2:]; k = smooth((((395 - q[0]) if n == 'ear_near' else (q[0] - 735)) + (q[1] - e[1]) * .3) / 110)
            x = turn(q[:2], (a * .8 if n == 'ear_near' else -a * .5) * k, e); y = turn(x, -a * .5, o); return (*mixp(x, y, smooth((o[1] + 10 - x[1]) / 60)), *z)
        return f

    def ear(s, pen, n):
        w = s.bend(n); c = lambda pts: [w(q) for q in pts]
        if n == 'ear_near':
            o = [(556, 300), (540, 240), (516, 186), (478, 140), (430, 112), (388, 113), (348, 133), (304, 185), (254, 262), (215, 340), (193, 420), (202, 480), (236, 505), (285, 498), (326, 458), (360, 390), (382, 305), (390, 254), (430, 264), (480, 310)]
            i = [(390, 228), (398, 186), (420, 156), (448, 158), (490, 194), (514, 238), (528, 290), (500, 300), (440, 250)]; fold = [(387, 256), (393, 205), (408, 168), (432, 148), (452, 146)]
            p = [(253, 258), (300, 256), (336, 266), (349, 277), (340, 300), (328, 350), (294, 405), (242, 443), (210, 422), (204, 384), (224, 312)]
            seams = [([(396, 130), (366, 172), (350, 216), (338, 256)], 3), ([(440, 142), (486, 168), (516, 212), (532, 262)], 5)]; sh = (430, 200, 70, 90)
        else:
            o = [(592, 300), (587, 190), (599, 130), (634, 80), (680, 54), (730, 50), (792, 70), (860, 110), (910, 162), (934, 222), (928, 268), (894, 290), (850, 284), (800, 254), (766, 212), (738, 162), (710, 184), (690, 216), (676, 300)]
            i = [(624, 300), (623, 190), (638, 142), (662, 110), (690, 103), (722, 142), (698, 168), (672, 208), (656, 300)]; fold = [(738, 164), (722, 128), (700, 104), (672, 92)]
            p = [(768, 162), (786, 140), (820, 124), (860, 118), (898, 146), (926, 205), (922, 250), (880, 270), (826, 244), (788, 200)]
            seams = [([(712, 76), (742, 104), (758, 136), (770, 156)], 3), ([(606, 240), (608, 180), (628, 130), (658, 98)], 4)]; sh = (660, 170, 60, 90)
        E = curve(c(o)); pen.form(E, TAN, 22, 11, .35, soft=16)
        if pen.phase == 'line': return
        I = curve(c(i))
        with pen.clip(E):
            s.ear_cloth(pen, n, c, E)
            pen.line(I, TAN.dark, 16, .5, 4); pen.line(I, INN.line, 7); pen.fill(I, INN.mid); pen.edge(I, INN.dark, 14, 26, 20, .9)
            q = curve(c(fold), False); pen.line(q, TAN.line, 7)
            s.ear_marks(pen, c, p, seams)

    def ear_cloth(s, pen, n, c, E): """A print on the cloth of an ear. c moves points with the ear."""
    def ear_marks(s, pen, c, p, seams):
        patch(pen, c(p), PNK, 13, 24)
        for a, k in seams: seam(pen, c(a), k, 18, 3, dash=True)

    def hair_back(s, pen): s.ear(pen, 'ear_far'); s.ear(pen, 'ear_near')

    def head_all(s, pen, part=None):
        h = HR
        if part in (None, 'head'):
            hood = curve([(446, 304), (412, 356), (386, 428), (380, 500), (392, 556), (418, 596), (458, 624), (506, 637), (552, 634), (590, 616), (660, 600), (800, 520), (816, 420), (811, 376), (793, 330), (758, 290), (700, 262), (620, 250), (540, 256), (484, 278)])
            opening = curve([(478, 540), (489, 482), (510, 420), (550, 366), (600, 332), (660, 312), (720, 312), (770, 335), (800, 372), (811, 412), (830, 520), (770, 600), (690, 604), (600, 612), (560, 616), (500, 596)])
            # hair behind the face, and the curls that hang out on the right
            pen.form(hood, TAN, 30, 12, .4, soft=22)
            if pen.phase != 'line':
                with pen.clip(hood):
                    pen.line(opening, TAN.light, 44, .75, 5); s.hood_cloth(pen, hood); pen.line(opening, TAN.dark, 9, .6, 4)
                    s.hood_marks(pen)
                for (x, y), rx, ry, d in (((501, 337), 40, 37, -30), ((717, 277), 37, 11, 23)):
                    o = oval(x, y, rx, ry, d); pen.fill(oval(x - 4, y + 9, rx, ry, d), TAN.dark, .7, 5); pen.line(o, DARK.line, 10); pen.fill(o, DARK.mid); pen.edge(o, DARK.dark, -6, -7, 5, .9); pen.edge(o, DARK.rim, 3, 3, 1, .8)
                    if ry > 20:
                        pen.line(oval(x, y, rx - 9, ry - 9, d), DARK.dark, 4)
                        for a, b in (((488, 350), (513, 325)), ((489, 328), (511, 347))): pen.line(poly([a, b], False), '#4a2c08', 11); pen.line(poly([a, b], False), '#f2c33c', 7)
                pen.line(opening, TAN.line, 13); pen.fill(opening, h.dark)
            pen.two(lambda: (lock(pen, [(700, 606), (760, 588), (800, 540), (830, 546), (856, 548), (862, 572), (852, 598), (822, 620), (782, 634), (742, 632)], [[(722, 612), (780, 604), (826, 570), (838, 552)], [(730, 624), (790, 620), (838, 594), (852, 562)], [(716, 600), (770, 586), (806, 552)]], h),
                             lock(pen, [(782, 372), (806, 392), (822, 424), (846, 436), (874, 440), (894, 472), (888, 518), (862, 546), (832, 548), (806, 530), (798, 480), (796, 420)], [[(806, 408), (822, 450), (858, 456), (876, 486), (862, 522), (836, 530)], [(800, 420), (812, 474), (844, 476), (858, 496), (846, 512), (834, 502)], [(798, 450), (806, 510), (830, 536), (862, 534)]], h)))
            with pen.clip(union(opening, poly([(560, 560), (900, 400), (900, 700), (560, 700)]))):
                sd = Sheet([[(560, 380), (520, 430), (506, 480), (512, 530), (540, 580)], [(590, 380), (556, 430), (540, 480), (556, 530), (590, 590)]]); sd.draw(pen, h, -.4, (.4, .4), seed=8, ink=False, locks=5)
                f = curve([(533, 446), (546, 400), (600, 352), (680, 326), (740, 340), (780, 390), (794, 440), (803, 490), (790, 540), (752, 580), (700, 598), (640, 601), (592, 590), (570, 560), (556, 524), (537, 488)])
                pen.line(f, SK.line, 13); pen.form(f, SK, 24, 0, .5, soft=20, sa=.75, ink=False)
                if pen.phase != 'line':
                    with pen.clip(f):
                        pen.fill(oval(604, 532, 32, 24), '#fb6a58', .55, 6); pen.fill(oval(778, 484, 20, 24), '#fb6a58', .55, 5); pen.glow(690, 420, 80, 55, '#ffdcb2', .5)
                        pen.fill(curve([(530, 460), (560, 410), (620, 400), (680, 380), (700, 330), (760, 350), (800, 430), (820, 300), (600, 280), (500, 400)]), '#cf6a3f', .55, 7)
        if part in (None, 'face'): s.features(pen)
        if part in (None, 'front'):
            b0 = Sheet([[(596, 334), (560, 356), (520, 400), (500, 440)], [(606, 334), (590, 375), (550, 405), (500, 440)], [(613, 331), (612, 372), (576, 410), (500, 440)]]); b1 = Sheet([[(612, 330), (628, 356), (630, 382), (616, 404)], [(645, 316), (662, 345), (652, 380), (616, 404)], [(680, 312), (692, 345), (672, 385), (616, 404)]]); b2 = Sheet([[(690, 314), (738, 332), (774, 370), (792, 410), (806, 448)], [(720, 313), (770, 338), (798, 372), (811, 405), (810, 448)]])
            pen.two(lambda: lock(pen, [(540, 400), (516, 440), (500, 490), (494, 545), (506, 580), (530, 584), (538, 552), (527, 512), (524, 470)], [[(520, 446), (506, 500), (506, 560)], [(524, 440), (515, 500), (522, 560)]], h, 6))
            for b, q, k in ((b2, 16, 3), (b0, 17, 4), (b1, 18, 4)): pen.line(b.outline(), h.line, 11); b.draw(pen, h, 0, (.5, .45), seed=q, ink=False, locks=k)
            pen.two(lambda: (lock(pen, [(528, 540), (518, 520), (492, 513), (470, 524), (462, 546), (470, 566), (488, 578), (510, 574)], [[(522, 536), (506, 522), (484, 526), (476, 546), (488, 560), (502, 552), (496, 542)], [(500, 575), (486, 572), (474, 560)]], h, 8),
                             lock(pen, [(508, 554), (522, 546), (542, 541), (564, 543), (580, 553), (588, 577), (580, 602), (556, 617), (524, 613), (503, 594), (499, 568), (506, 550)], [[(516, 556), (536, 566), (558, 560), (572, 576), (562, 600), (534, 608)], [(508, 566), (524, 584), (546, 580), (554, 590), (540, 600), (518, 594)]], h, 8)))

    def hood_cloth(s, pen, hood): """A print on the cloth of the hood."""
    def hood_marks(s, pen):
        seam(pen, [(484, 388), (462, 440), (452, 500), (456, 550), (478, 590)], 4, 26, 3.4, dash=True); seam(pen, [(424, 372), (404, 420), (400, 455), (416, 490)], 3, 26, 3.2); seam(pen, [(545, 274), (580, 262), (620, 266), (650, 276)], 1, 20, 3, dash=True)
        for x, y, d in ((580, 314, -28), (536, 356, 50), (664, 294, 70), (706, 294, 70), (768, 318, 55)): tick(pen, (x, y), d, 16, 2.4)
        pen.line(poly([(566, 322), (598, 304)], False), THREAD[0], 3); q = curve([(614, 282), (634, 273), (650, 276), (660, 280), (640, 285), (618, 288)]); pen.line(q, PNK.line, 4); pen.fill(q, PNK.mid)

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face; k = dict(mode=e, rim=8, cols=('#1a0706', '#54190c', '#a84c22'), pupil=(.55, .6), slant=.72)
        eye(pen, (600, 468), 40, 44, (32, 38), (8, -1), -4, nose=1, lash=17, thin=4, **k); eye(pen, (746, 429), 26, 40, (21, 34), (-6, 0), -6, nose=-1, lash=13, thin=3, **k)
        a = 12 if e != 'happy' else 0; brow(pen, [(552, 402 + a), (566, 391 + a), (586, 384 + a), (608, 383 + a)], 19, '#5e2c12', e, 1, '#1c0804'); brow(pen, [(757, 364 + a), (744, 351 + a), (727, 347 + a), (711, 356 + a)], 20, '#5e2c12', e, -1, '#1c0804')
        n = curve([(700, 474), (706, 466), (716, 465), (724, 473), (722, 483), (711, 487), (702, 483)]); pen.fill(n, '#ff9d70'); pen.edge(n, '#d8603c', -4, -5, 4, .8); pen.glow(712, 470, 9, 5, '#fff0da', .95)
        if e == 'happy': smile(pen, [(664, 517, 0), (706, 513), (742, 497, 0), (738, 525), (722, 550), (704, 556), (686, 546), (673, 531)], [(669, 519, 0), (706, 515), (733, 502, 0), (724, 516), (700, 523), (680, 523)], (706, 556, 26))
        elif e == 'angry': pen.brush([(676, 548), (690, 534), (708, 530), (730, 536)], 9, '#3f0f0a', peak=.5); pen.brush([(694, 552), (706, 548), (716, 550)], 5, '#d9663f', .8, 1)
        elif e == 'hurt': grit(pen, (704, 532), 32, 14, -12, n=4)
        else: mouth(pen, 'ko', (706, 532), k=.95)
        for x, y in ((588, 522), (782, 463)): pen.fill(oval(x, y, 6, 3.6, -10), '#ffd9c0', .85)

    # body -----------------------------------------------------------------
    def arm(s, near):
        k = 1 if near else .86
        return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(t, r * k) for t, r in [(0, 46), (.2, 53), (.5, 52), (.7, 46), (.85, 37), (1, 35)]], bend=.14)

    def draw_arm(s, pen, near, hand=True, part=None):
        L = s.arm(near); f = (lambda m: m) if near else (lambda m: m.far(.1)); c = s.wn if near else s.wf; ang = s.p['near_arm' if near else 'far_arm'][1]; k = 1 if near else .86
        A, B = .545, .845
        def go():
            q = L.path(.75, 1.0); pen.form(q, SK, 13, 5, .3)
            if hand: s.draw_hand(pen, near, c, ang, SK)
            if pen.phase != 'line':
                with pen.clip(q): pen.fill(L.band(.8, .93, pad=8, bow=.02), SK.dark, .8, 5)
            q = L.path(0, .6); pen.form(q, f(SLV), 18, 9 if near else 5, .35)
            if pen.phase != 'line':
                with pen.clip(q):
                    s.sleeve(pen, L, near, q, f, A)
        pen.two(go)
        s.cuff(pen, L, near, f, k, A, B)

    def sleeve(s, pen, L, near, q, f, A):
        e = [L.pt(t, v, 1.1) for t, v in ((.36, -1), (.375, -.4), (.35, .2), (.38, .6), (.36, 1))] + [L.pt(.7, 1, 1.1), L.pt(.7, -1, 1.1)]
        p = curve(e); pen.fill(p, f(PNK).mid, 1, 1.5); pen.edge(q, f(PNK).dark, -14, -8, 9, .0); pen.fill(L.band(.38, .62, .35, 1.1), f(PNK).dark, .6, 7); pen.fill(L.band(A - .06, A + .02, pad=8, bow=-.02), f(PNK).dark, .8, 5)
        if near:
            z = -.42 + .45 * clamp(abs(s.p['near_arm'][0] + 21) / 80); o = [L.pt(.2 + .125 * math.sin(a), z + .62 * math.cos(a)) for a in [i * math.pi / 4 for i in range(8)]]; patch(pen, o, Mat(PNK.line, '#b8485a', '#dd7078', '#ee8e90', PNK.rim), 9, 18)

    def cuff(s, pen, L, near, f, k, A, B):
        r = soften(L.band(A, B, pad=13 * k, bow=-.03, bow1=.03), 16); m = f(PNK); pen.form(r, m, 15, 9 if near else 5, .4)
        if pen.phase != 'line':
            with pen.clip(r): pen.brush([L.pt(A + .05, -1.2), L.pt(A + .085, -.3), L.pt(A + .08, .4), L.pt(A + .05, 1.2)], 6, m.dark, .8, 1); pen.brush([L.pt(A + .15, -1.2), L.pt(A + .19, 0), L.pt(A + .16, 1.1)], 11, m.light, .7, 2); pen.brush([L.pt(B - .06, -.9), L.pt(B - .02, 0), L.pt(B - .06, .9)], 6, m.dark, .7, 1)

    def leg(s, near):
        r = [(0, 72), (.2, 77), (.36, 77), (.5, 82), (.64, 93), (.72, 92), (.78, 86), (.8, 58), (1, 52)] if near else [(0, 72), (.2, 74), (.36, 70), (.5, 74), (.64, 87), (.72, 87), (.78, 82), (.8, 56), (1, 50)]
        return Limb(*((s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)), r, [(0, 0), (.2, -6), (.4, -8), (.6, -14), (.72, -8), (1, 0)] if near else [(0, 0), (.4, 3), (.6, 6), (.72, 4), (1, 0)])

    def draw_foot(s, pen, near, shaft=None):
        f = (lambda m: m) if near else (lambda m: m.far(.08)); foot = s.p['near_leg' if near else 'far_leg'][2]; m, cap = (BTN, CAP) if near else (BTG, CAPG)
        if near and s.p.get('front'): foot_front(pen, s.an, foot, m, SOLE, 1.12, shaft=shaft, toem=cap)
        else: foot_side(pen, s.an if near else s.af, foot, f(m), f(SOLE), s.FOOT_K, shaft=shaft, toem=f(cap))

    def draw_leg(s, pen, near, boot=True):
        L = s.leg(near); f = (lambda m: m) if near else (lambda m: m.far(.1)); m = f(LEG); B = f(BTN if near else BTG); HEM = .78; front = near and s.p.get('front')
        def go():
            shaft = L.path(HEM + .03, 1.0)
            if boot: s.draw_foot(pen, near, shaft)
            else: pen.form(shaft, B, 15, 6, .3)
            if pen.phase != 'line':
                with pen.clip(shaft): pen.fill(L.band(HEM - .02, HEM + .05, pad=10), B.dark, .95, 6)
                v0, v1 = (-.45, .55) if front else (.2, 1.0)
                for t in (.85, .91):
                    a, b = L.pt(t, v0), L.pt(t + (.008 if front else -.012), v1); c = add(mixp(a, b, .5), (0, -4)); q = curve([a, c, b], False); pen.line(q, B.line, 17); pen.line(q, '#e9a326', 11); pen.line(moved(q, 0, -2), '#ffd45a', 4)
            pant = soften(L.path(0, HEM, cap1=False), 30); pen.form(pant, m, 26, 11 if near else 7, .4, soft=18)
            if pen.phase == 'line': return
            with pen.clip(pant):
                s.pant(pen, L, near, m, f)
                pen.brush([L.pt(.51, -1), L.pt(.55, -.6), L.pt(.6, -.35)], 9, m.dark, .5, 3)
        pen.two(go); s.over_leg(pen, L, near, f)

    def over_leg(s, pen, L, near, f): """What sits on top of a trouser leg: a turned hem, a pocket."""
    def pant(s, pen, L, near, m, f):
        E = lambda t, v, dt, dv, n=9: [L.pt(t + dt * math.sin(i * 2 * math.pi / n), v + dv * math.cos(i * 2 * math.pi / n)) for i in range(n)]
        if near:
            patch(pen, E(.305, -.02, .15, .72), YEL, 13, 26); seam(pen, [L.pt(.44, -.42), L.pt(.52, -.62), L.pt(.62, -.72), L.pt(.76, -.52)], 3, 26, 3.4)
            pen.brush([L.pt(.56, 1), L.pt(.61, .5), L.pt(.62, -.1)], 13, m.dark, .5, 4); pen.brush([L.pt(.69, .3), L.pt(.73, .15), L.pt(.77, .02)], 6, m.line, .75)
        else:
            patch(pen, [L.pt(t, v) for t, v in ((.16, -1.2), (.17, -.3), (.14, .5), (.12, 1.1), (.2, .85), (.32, .62), (.42, .1), (.46, -.4), (.46, -1.2))], f(GRN), 14, 24, skip=(10, 11, 12, 13)); patch(pen, E(.62, .78, .13, .56), f(PNK), 12, 24); seam(pen, [L.pt(.48, -.55), L.pt(.6, -.6), L.pt(.75, -.4)], 0, 3)

    def pelvis_path(s):
        t = s.T; c = mixp(s.on, s.of, .5)
        return curve([t((560, 850)), t((752, 850)), t((768, 890)), add(s.of, (74, 24)), add(s.of, (0, 60)), add(c, (4, 58)), add(s.on, (0, 66)), add(s.on, (-72, 24)), t((534, 890))])

    def pelvis(s, pen): pen.form(s.pelvis_path(), LEG, 16, 0, .3)

    def strap_far(s, pen): pass

    def torso_all(s, pen):
        m = BDY; bd = curve(s.BODY)
        with pen.bare(poly([(400, 868), (900, 868), (900, 1000), (400, 1000)])): pen.ink(bd, m.line)
        if pen.phase == 'line': return
        pen.c.save(); pen.c.clipPath(poly([(400, 500), (900, 500), (900, 890), (400, 890)]), True); pen.c.clipPath(bd, True)
        pen.fill(bd, m.mid); pen.edge(bd, m.dark, -16, 0, 12, .8); pen.fill(curve([(500, 640), (600, 660), (640, 750), (606, 812), (560, 836), (480, 840)]), m.dark, .55, 12); pen.glow(690, 760, 60, 60, m.light, .5); pen.c.restore()
        s.front(pen); s.neck_skin(pen); s.collar(pen); s.brooch(pen); s.pack_strap(pen)

    def front(s, pen):
        patch(pen, [(660, 804), (700, 800), (738, 790), (752, 822), (763, 862), (754, 904), (720, 934), (672, 950), (650, 934), (624, 900), (612, 866), (628, 828)], BLU, 17, 28, ('#4a2630', '#a8705a'), skip=(3,))
        pen.line(curve([(710, 768), (706, 800), (712, 836)], False), '#3a2414', 3.4, .8); pen.brush([(704, 884), (694, 918), (670, 946)], 5, '#1c3350', .9)
        strap(pen, [(724, 652), (748, 690), (760, 736), (756, 778)], 13, STRP, 5); strap(pen, [(552, 858), (610, 836), (650, 800), (690, 750)], 11, STRP, 5); strap(pen, [(714, 750), (740, 780), (766, 822)], (9, 6), STRP, 5)

    def neck_skin(s, pen):
        nk = curve([(610, 580, 0), (612, 630), (650, 660), (690, 694, 0), (684, 660), (676, 640), (680, 580, 0)]); pen.form(nk, SK, 12, 0, .3, lw=6)
        with pen.clip(nk): pen.fill(oval(646, 598, 60, 32), '#cf6a40', .85, 9)

    def collar(s, pen):
        m = TAN
        def col():
            for q in ([(540, 640, 0), (560, 624), (600, 624), (650, 652), (692, 696, 0), (674, 702), (620, 676), (570, 656)], [(690, 696, 0), (692, 660), (700, 630), (722, 612), (730, 640), (722, 672), (704, 696, 0)]): p = curve(q); pen.form(p, m, 9, 0, .5, lw=6)
        pen.two(col); pen.brush([(700, 690), (698, 656), (712, 624)], 11, LIN.mid, .8)

    def brooch(s, pen):
        o, i = oval(703, 725, 29, 29), oval(703, 725, 19, 19); pen.line(o, GOLD.line, 12); pen.fill(o, '#c08a42'); pen.edge(o, '#6e4214', -5, -6, 3, .9); pen.edge(o, '#f4cf8c', 4, 4, 1.5, .9); pen.line(i, '#3a1f10', 4); pen.fill(i, DARK.mid); pen.edge(i, DARK.dark, 5, 6, 4, .8)
        for a, b in (((694, 733), (713, 717)), ((695, 717), (712, 733))): pen.line(poly([a, b], False), '#4a2c08', 9); pen.line(poly([a, b], False), '#f7cc48', 5.5)

    def pack_strap(s, pen):
        s.strap_near(pen, [(498, 712), (520, 678), (556, 660), (592, 676), (612, 720), (610, 776), (586, 826), (544, 856), (492, 868)], 22, STRP, lw=7, stitch=True)
