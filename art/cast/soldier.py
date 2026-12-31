"""Green soldier, measured on 01-green-soldier.png."""
from body import *

GRN = Mat('#150f05', '#434a12', '#737c25', '#959f38', '#dfd89a')
HEL = Mat('#150f05', '#3f4710', '#737c25', '#959e38', '#e8dfac')
BT = Mat('#150e05', '#42330f', '#725d22', '#978038', '#decb98')
SO = Mat('#150e05', '#4a3511', '#7d6026', '#a8883e', '#e0c88c')
BELT = Mat('#1a0a05', '#3f1c0d', '#6a351b', '#8d5230', '#c08a60')
STRAP = Mat('#1a0a05', '#52270f', '#8d4e29', '#b97443', '#e2ae82')
SK = Mat('#3b0f08', '#e87b4c', '#ffb079', '#ffca97', '#ffe8d0')
LOOP = Mat('#150f05', '#4c5a16', '#7c8330', '#a0a548', '#c8c878')
COLLAR = '#a9b84c'
BROWN = Hair('#1a0804', '#260d06', '#3a170b', '#57270f', '#74381a', '#9a5a34', '#b98a6a')


class Soldier(Fig):
    name = 'soldier'; title = 'Green soldier'; picture = '01-green-soldier.png'
    P = (620, 845); NECK = (588, 520)
    SN, SF = (481, 608), (712, 616); HN, HF = (555, 845), (668, 848)
    ARM_N, ARM_F = (167, 90), (147, 87); LEG_N, LEG_F = (175, 206), (160, 190)
    REST = dict(near_arm=(-24.4, -12.2), far_arm=(17.8, 15.3), near_leg=(-19.4, -14.5, 0), far_leg=(-4.3, -3.2, 0))
    SOLE = 101; FOOT_K = 1.13; KNEE_R = 60; HAND = SK; HAND_K = (1.17, 1.12); HARD_ARM = True; MERGE = True; KNEE_MAT = GRN; HIP_MAT = GRN; HAIR_SWING = False
    ARM_LINE = LEG_LINE = BOOT_LINE = GRN.line; FACE_BOX = (220, 40, 640, 740); HEADS = 2.8
    CUFF = (.355, .515); HEM = .725; LACE = ('#dc9c5c', '#f6c48c', '#e0a468')
    PACK = dict(far=(313, 520), near=(404, 535), deg=10, noz=(316, 744), L=200, w=90, mark='')
    PACK_CUT = [(230, 480), (452, 480), (450, 545), (410, 770), (230, 770)]

    # head -----------------------------------------------------------------
    def head_all(s, pen, part=None):
        h = BROWN
        if part in (None, 'head'):
            s.under(pen)
            side = Sheet([[(505, 262), (440, 300), (385, 345), (365, 385), (378, 430), (400, 455)], [(510, 270), (470, 310), (430, 350), (400, 385), (395, 420), (410, 450)], [(512, 285), (496, 310), (482, 340), (470, 375), (440, 400), (420, 440)]])
            burn = Sheet([[(470, 310), (452, 350), (450, 385), (466, 414), (482, 424)], [(494, 288), (482, 338), (482, 375), (492, 405), (494, 418), (482, 424)]])
            right = Sheet([[(702, 222), (712, 252), (728, 285), (734, 315), (740, 345)], [(716, 222), (742, 244), (752, 275), (748, 310), (740, 345)], [(730, 222), (758, 245), (766, 275), (757, 305), (740, 345)]])
            ear = curve([(480, 445), (462, 415), (445, 396), (425, 385), (405, 388), (393, 403), (392, 430), (406, 455), (430, 471), (455, 471), (480, 462)])
            f = curve([(492, 300), (500, 250), (600, 220), (700, 225), (728, 262), (738, 320), (735, 368), (745, 400), (744, 440), (726, 480), (690, 503), (640, 513), (590, 511), (540, 500), (502, 484), (476, 462), (478, 400), (482, 345)])
            pen.ink(right.outline(), h.line); pen.ink(side.outline(), h.line)
            right.draw(pen, h, -.1, (.5, .4), seed=2, ink=False); side.draw(pen, h, -.2, (.6, .5), seed=3, ink=False, locks=5)
            pen.two(lambda: (pen.form(ear, SK, 10, 4, .3, lw=6), pen.form(f, SK, 26, 0, .5, soft=20, sa=.8, lw=6)))
            if pen.phase == 'line': return
            pen.fill(curve([(404, 412), (420, 402), (438, 408), (449, 424), (446, 435), (456, 446), (444, 451), (428, 446), (424, 430), (414, 420), (406, 424)]), '#d4643c', .75, 1.5)
            pen.fill(curve([(428, 422), (440, 416), (449, 427), (447, 436), (457, 447), (446, 451), (432, 446)]), '#a8421f', .85, .8)
            with pen.clip(f):
                pen.glow(500, 380, 34, 120, SK.dark, .5); cheek(pen, 545, 418, 34, .75, '#fb7a50'); cheek(pen, 728, 412, 26, .75, '#fb7a50'); pen.glow(630, 310, 80, 50, '#ffd2a2', .5)
                pen.fill(curve([(490, 300), (550, 262), (620, 250), (690, 268), (706, 250), (735, 300), (760, 250), (700, 200), (500, 220)]), '#c95f35', .8, 7)
            burn.draw(pen, h, .0, (.6, .5), seed=5, ink=False, locks=3); pen.line(curve([(494, 290), (482, 340), (483, 378), (493, 405), (494, 418), (482, 425), (466, 416), (452, 392)], False), h.line, 6)
            b1 = Sheet([[(545, 245), (560, 262), (590, 266), (616, 252)], [(560, 225), (585, 235), (605, 238), (622, 235)]]); b2 = Sheet([[(604, 270), (640, 279), (676, 268), (694, 248), (702, 222)], [(612, 262), (640, 250), (665, 235), (684, 222), (700, 214)], [(616, 255), (625, 235), (640, 218), (670, 205), (700, 208)]])
            for b, q in ((b1, 6), (b2, 7)): pen.line(b.outline(), h.line, 9); b.draw(pen, h, 0, (.4, .5), seed=q, ink=False, locks=4)
        if part in (None, 'face'): s.features(pen)
        if part in (None, 'front'): s.helmet(pen)

    def under(s, pen):
        """Behind the face: the inside of the helmet and the hair at the neck."""
        h = BROWN
        und = curve([(328, 350), (318, 405), (332, 434), (362, 450), (402, 456), (480, 452), (600, 470), (743, 376), (785, 342), (810, 300), (816, 262), (800, 228), (762, 200), (600, 180), (420, 260)])
        nape = curve([(400, 440), (416, 474), (426, 482), (438, 484), (452, 495), (468, 494), (482, 502), (520, 502), (540, 440), (470, 400)])
        pen.ink(und, HEL.line); pen.ink(nape, h.line); pen.fill(und, '#2c3509')
        if pen.phase != 'line':
            with pen.clip(und):
                pen.edge(und, HEL.mid, 9, -9, 1.2, 1); pen.edge(und, HEL.mid, -13, -7, 1.2, 1); pen.edge(und, HEL.rim, 4, -5, 1, .8); pen.edge(und, HEL.light, -4, -3, 1, .8)
                pen.fill(oval(600, 300, 175, 140, -20), '#161a04', .7, 24)
            pen.fill(nape, h.dark); pen.edge(nape, h.light, 0, -7, 3, .6)
            for x in (430, 452, 476): pen.brush([(x + 10, 452), (x, 474), (x + 4, 492)], 5, h.line, .7)

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face; k = dict(mode=e, lash=0, rim=7, cols=('#1d0a05', '#5a280c', '#b0601a'), pupil=(.55, .62), slant=.72)
        eye(pen, (571, 354), 38, 36, (25, 32), (7, 6), 0, nose=1, **k); eye(pen, (703, 350), 21, 35, (17, 30), (-5, 6), -4, nose=-1, **k)
        brow(pen, [(515, 314), (521, 298), (546, 285), (576, 282), (606, 294)], 27, '#3c1a0c', e, 1, '#1a0804'); brow(pen, [(728, 306), (720, 291), (706, 282), (694, 284), (684, 297)], 25, '#3c1a0c', e, -1, '#1a0804')
        n = curve([(648, 396), (652, 386), (668, 381), (683, 387), (686, 399), (676, 409), (660, 410), (650, 405)]); pen.fill(n, '#ff9e68'); pen.edge(n, '#cf5a30', -4, -5, 4, .85); pen.glow(672, 390, 11, 6, '#fff0da', .95)
        if e == 'happy': smile(pen, [(582, 424, 0), (637, 431), (694, 425, 0), (684, 446), (662, 466), (637, 473), (610, 464), (592, 444)], [(588, 428, 0), (637, 433), (686, 430, 0), (674, 443), (637, 447), (600, 442)], (637, 470, 24))
        elif e in ('angry', 'hurt'): grit(pen, (640, 445), 42, 16, -7)
        else: mouth(pen, 'ko', (640, 448))
        for x, y in ((541, 402), (727, 397)): pen.fill(oval(x, y, 5, 3, -10), '#ffd9b8', .9)

    def helmet(s, pen):
        m = HEL
        dome = curve([(326, 372, 0), (321, 300), (338, 212), (380, 146), (440, 99), (510, 74), (580, 67), (650, 80), (703, 110), (738, 152), (764, 204, 0), (720, 210), (650, 208), (560, 228), (440, 290), (360, 350)])
        band = curve([(327, 350), (372, 309), (432, 265), (500, 228), (580, 201), (650, 189), (720, 187), (760, 198), (795, 222), (816, 262, 0), (802, 262), (780, 243), (750, 227), (715, 218), (670, 220), (620, 229), (560, 248), (500, 271), (450, 299), (400, 335), (366, 368), (348, 402), (343, 430), (334, 436, 0), (322, 412), (318, 378)])
        with pen.bare(union(oval(817, 266, 15, 15), oval(338, 434, 15, 15))): pen.ink(union(dome, band), m.line)
        if pen.phase == 'line': return
        pen.fill(dome, m.mid)
        with pen.clip(dome):
            pen.glow(540, 160, 230, 120, m.light, .9, -20)
            pen.fill(curve([(500, 90), (468, 120), (458, 185), (476, 200), (478, 220), (468, 240), (520, 220), (440, 300), (300, 400), (300, 200), (400, 90)]), m.dark, .38, 3)
            pen.fill(curve([(410, 120), (380, 170), (372, 210), (400, 235), (418, 262), (380, 320), (300, 400), (310, 200)]), m.dark, .45, 4)
            pen.edge(dome, m.dark, 26, 26, 22, .35); pen.edge(dome, m.rim, 13, 10, 1.6, .9); pen.edge(dome, m.light, -10, 8, 3, .9); pen.edge(dome, m.rim, -5, 5, 1.2, .7)
            pen.line(curve([(327, 344), (372, 303), (432, 259), (500, 222), (580, 195), (650, 183), (720, 181), (760, 192)], False), m.dark, 9, .8, 3)
        pen.fill(band, m.mid)
        with pen.clip(band):
            pen.edge(band, m.dark, -6, -14, 5, .9); pen.line(curve([(326, 394), (350, 352), (400, 310), (450, 278), (510, 249), (580, 222), (650, 207), (720, 205), (766, 214), (800, 240)], False), m.rim, 5, .9, 1)
            pen.edge(band, m.rim, 9, 3, 1.5, .8)
        pen.line(curve([(330, 350), (372, 309), (432, 265), (500, 228), (580, 201), (650, 189), (720, 187), (762, 199)], False), m.line, 5)
        for q in ([(604, 92), (666, 120), (676, 143), (615, 116), (573, 159), (562, 139)], [(619, 123), (679, 149), (689, 173), (628, 147), (583, 188), (573, 168)]): plate(pen, q, lw=5, r=4)

    # body -----------------------------------------------------------------
    def arm(s, near):
        k = 1 if near else .84
        return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(t, r * k) for t, r in [(0, 50), (.12, 54), (.3, 55), (.45, 54), (.52, 46), (.7, 43), (1, 39)]], bend=.12)

    def draw_arm(s, pen, near, hand=True, part=None):
        L = s.arm(near); m = GRN if near else GRN.far(.12); c = s.wn if near else s.wf; ang = s.p['near_arm' if near else 'far_arm'][1]; k = 1 if near else .84
        A, B = s.CUFF
        if part != 'upper':
            def fore():
                q = L.path(.5, 1.0); pen.form(q, SK, 15, 6, .3)
                with pen.clip(q): pen.fill(L.band(.44, .57, pad=8, bow=.02), SK.dark, .8, 5)
                if hand and not part: s.draw_hand(pen, near, c, ang, SK)
                if pen.phase != 'line' and hand and not part:      # the wrist runs into the fist without a line
                    pen.fill(L.band(.95, 1.14, -.62, .5), SK.mid, .95, 7); pen.fill(L.band(.88, 1.0, -.6, .5), SK.mid, .95, 7)
            if part:        # as a game piece: open at the wrist, so the hand below it shows no line
                pen.c.save(); pen.c.clipPath(poly([(-900, -900), (2500, -900), (2500, c[1] + 10), (-900, c[1] + 10)]), True)
                with pen.bare(poly([(-900, c[1] - 4), (2500, c[1] - 4), (2500, 2900), (-900, 2900)])): pen.two(fore)
                pen.c.restore()
            else: pen.two(fore)
        if part != 'fore':
            q = L.path(0, B - .05, cap1=False); pen.form(q, m, 19, 9 if near else 5, .35)
            if pen.phase != 'line':
                with pen.clip(q):
                    pen.fill(L.band(A - .06, A + .03, pad=8), m.dark, .7, 5)
                    pen.brush([L.pt(.31, -.95), L.pt(.325, -.2), L.pt(.29, .5)], 7, m.dark, .7, 1); pen.brush([L.pt(.18, .98), L.pt(.24, .5), L.pt(.33, .35)], 10, m.dark, .7, 2)
                s.badge(pen, L, near)
            r = soften(L.band(A, B, pad=13 * k, bow=-.022, bow1=.02), 17); pen.form(r, m, 17, 9 if near else 6, .4)
            if pen.phase != 'line':
                with pen.clip(r):
                    pen.brush([L.pt(A + .03, -1.1), L.pt(A + .055, -.3), L.pt(A + .06, .5), L.pt(A + .05, 1.15)], 6, m.dark, .8, 1); pen.brush([L.pt(A + .1, -1.15), L.pt(A + .115, 0), L.pt(A + .09, 1.1)], 9, m.light, .7, 2)

    def badge(s, pen, L, near):
        if not near: return
        z = -.5 + .42 * clamp(abs(s.p['near_arm'][0] + 24) / 70)
        with pen.frame(L.pt(.175, z), -24.4 - s.p['near_arm'][0]):
            plate(pen, [(-28, -4), (-14, -26), (-4, -8), (22, -22), (30, 0), (-14, 30)], lw=4.5, r=3); pen.line(curve([(-19, 4), (-4, 8, 0), (22, -7)], False), GRN.dark, 6)

    def leg(s, near):
        r = [(0, 58), (.16, 70), (.34, 63), (.48, 57), (.56, 64), (.64, 78), (.70, 76), (.735, 62), (.76, 52), (.9, 50), (1, 47)]; o = [(0, 0), (.16, -8), (.5, -3), (.64, -10), (.72, -8), (.9, -2), (1, 0)]
        k = 1 if near else .94
        return Limb(*((s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)), [(t, v * k) for t, v in r], o if near else [(t, v * .4) for t, v in o])

    def draw_foot(s, pen, near, shaft=None):
        B, So = (BT, SO) if near else (BT.far(.12), SO.far(.12)); foot = s.p['near_leg' if near else 'far_leg'][2]
        if near and s.p.get('front'): foot_front(pen, s.an, foot, B, So, 1.16, shaft=shaft)
        else: foot_side(pen, s.an if near else s.af, foot, B, So, s.FOOT_K, shaft=shaft)

    def draw_leg(s, pen, near, boot=True):
        L = s.leg(near); m = GRN if near else GRN.far(.12); B = BT if near else BT.far(.12); HEM = s.HEM; front = near and s.p.get('front')
        def go():
            shaft = L.path(HEM + .03, 1.0)
            if boot: s.draw_foot(pen, near, shaft)
            else: pen.form(shaft, B, 15, 6, .3)
            if pen.phase != 'line':
                with pen.clip(shaft): pen.fill(L.band(HEM - .02, HEM + .045, pad=10), B.dark, .95, 6)
                v0, v1 = (-.42, .5) if front else (.22, .95); lace = lambda a, b: (pen.line(poly([a, b], False), B.line, 11), pen.line(poly([a, b], False), s.LACE[0], 6.5), pen.line(poly([add(a, (0, -1.5)), add(b, (0, -1.5))], False), s.LACE[1], 2.2))
                pen.line(poly([L.pt(HEM, v0 - .25), L.pt(.9, v0 - .28), L.pt(.97, v0 - .1)], False), B.line, 3, .7)
                for t in (.765, .825, .885):
                    lace(L.pt(t + .035, v0), L.pt(t, v1)); lace(L.pt(t, v0), L.pt(t + .035, v1 - .08))
                    for q in (L.pt(t, v0 - .04), L.pt(t, v1)): pen.fill(oval(*q, 6, 6), B.line); pen.fill(oval(*q, 4, 4), s.LACE[2])
            s.ankle(pen, L, near)
            pant = soften(L.path(0, HEM, cap1=False), 26)
            pen.form(pant, m, 24, 9 if near else 6, .4, sa=1)
            if pen.phase != 'line':
                with pen.clip(pant):
                    pen.fill(L.band(.12, .5, -.1, .55), m.light, .4, 10)
                    pen.brush([L.pt(.60, -1.0), L.pt(.64, -.3), L.pt(.645, .4), L.pt(.60, 1.0)], 22, m.dark, .75, 5); pen.brush([L.pt(.67, -.8), L.pt(.69, 0), L.pt(.67, .7)], 14, m.light, .8, 4)
                    pen.brush([L.pt(.5, 1.0), L.pt(.53, .3), L.pt(.57, -.1)], 9, m.dark, .7, 2); pen.brush([L.pt(.42, .95), L.pt(.47, .35), L.pt(.54, .0)], 8, m.dark, .6, 2); pen.brush([L.pt(.52, -1), L.pt(.56, -.55), L.pt(.62, -.3)], 7, m.dark, .7, 1.5)
                    if L.fold > 40: pen.brush([L.pt(.5, -1.0), L.pt(.5, -.4), L.pt(.49, .1)], 9, m.line, .9); pen.fill(oval(*L.pt(.5, -.8), 40, 40), m.dark, .7, 10)
                s.pocket(pen, L, m, near)
        pen.two(go)

    def ankle(s, pen, L, near): pass

    def pocket(s, pen, L, m, near):
        a, b = (-1.12, .3) if near else (.62, 1.16)
        q = rpoly([L.pt(.14, a + .05), L.pt(.14, b - .05), L.pt(.405, b - .2), L.pt(.42, a)], 13); pen.line(q, m.line, 7); pen.fill(q, blend(m.mid, m.dark, .2)); pen.edge(q, m.dark, -10, -10, 8, .7); pen.edge(q, m.rim if near else m.light, 6, 0, 1, .8); pen.edge(q, m.light, -4, -4, 1, .8)
        fl = rpoly([L.pt(.10, a - .02), L.pt(.105, b), L.pt(.20, b), L.pt(.235, (a + b) / 2), L.pt(.215, a - .04)], 9); pen.line(fl, m.line, 7); pen.fill(fl, m.mid); pen.edge(fl, m.dark, 0, -9, 4, .8); pen.edge(fl, m.light, -4, -4, 1, .9); pen.edge(fl, m.rim, 5, 2, 1, .6)
        for v in ((a * .55 + b * .45, a * .2 + b * .8) if near else ((a + b) / 2,)): s.button(pen, *L.pt(.185, v), 6)

    def button(s, pen, x, y, r):
        o = oval(x, y, r, r); pen.line(o, GOLD.line, 4); pen.fill(o, GOLD.mid); pen.edge(o, GOLD.dark, -2, -3, 1.5, .9); pen.fill(oval(x - r * .25, y - r * .3, r * .35, r * .3), GOLD.rim)

    def pelvis_path(s):
        t = s.T; c = mixp(s.on, s.of, .5)
        return curve([t((500, 770)), t((716, 770)), t((722, 820)), add(s.of, (54, 24)), add(s.of, (0, 46)), add(c, (-6, 42)), add(s.on, (0, 50)), add(s.on, (-64, 20)), t((486, 830))])

    def pelvis(s, pen): pen.form(s.pelvis_path(), GRN, 14, 0, .3)

    def hip_detail(s, pen):
        m = GRN; t = s.T; c = mixp(s.on, s.of, .5)
        with pen.clip(s.pelvis_path()):
            pen.fill(curve([t((480, 780)), t((720, 780)), t((720, 806)), t((600, 812)), t((490, 808))]), m.dark, .8, 5)
            pen.brush([t((642, 795)), t((640, 830)), add(c, (6, 16)), add(c, (-10, 44))], 5, m.line, .8); pen.brush([t((668, 795)), t((664, 830)), add(c, (26, 14)), add(c, (4, 34))], 4, m.dark, .9)
            pen.brush([t((548, 800)), t((525, 838)), t((484, 848))], 4, m.dark, .9)
        pen.brush([add(c, (-8, 40)), add(c, (-34, 26)), add(c, (-66, 22))], 7, m.dark, .8, 1.5); pen.brush([add(c, (-6, 40)), add(c, (22, 28)), add(c, (48, 26))], 6, m.dark, .8, 1.5)

    def torso_all(s, pen):
        m = GRN; SKN = SK
        t = curve([(505, 545, 0), (560, 530), (640, 530), (684, 545), (712, 590), (722, 650), (716, 700), (716, 760, 0), (520, 765, 0), (520, 700), (510, 620)])
        neck = curve([(539, 490, 0), (541, 520), (560, 545), (600, 575), (642, 606, 0), (640, 570), (624, 540), (621, 500, 0)])
        def go():
            pen.form(t, m, 22, 0, .3)
            if pen.phase == 'line': return
            with pen.clip(t):
                s.shirt(pen)
            pen.line(neck, '#3b0f08', 7); pen.fill(neck, SKN.mid)
            with pen.clip(neck):
                pen.fill(oval(580, 505, 66, 36), '#c4552e', .85, 9); pen.edge(neck, SKN.dark, 9, -6, 8, .6); pen.brush([(622, 540), (618, 552), (628, 562)], 3.5, '#a63f2c', .7)
        pen.two(go)
        strap(pen, [(676, 548), (702, 580), (717, 620), (722, 660), (714, 760)], 11, STRAP, 5); plate(pen, [(708, 619), (724, 616), (730, 654), (715, 658)], lw=4, r=5, hole=[(713, 627), (720, 625), (724, 646), (718, 648)], inside=STRAP.dark)
        s.collar(pen); s.belt(pen)
        s.strap_near(pen, [(405, 612), (436, 574), (470, 553), (505, 550), (535, 574), (555, 610), (560, 650), (546, 692), (515, 736), (470, 764), (415, 756)], 16, STRAP)
        plate(pen, [(538, 622), (572, 621), (575, 664), (541, 665)], lw=5, hole=[(549, 632), (563, 631), (565, 654), (551, 655)], r=7, inside=STRAP.dark)

    def shirt(s, pen):
        """What is on the cloth of the chest."""
        m = GRN
        pen.line(curve([(645, 606), (651, 660), (650, 750)], False), m.line, 5); pen.line(curve([(661, 612), (668, 670), (665, 750)], False), m.dark, 4); pen.line(curve([(656, 612), (660, 670), (658, 750)], False), m.light, 4, .7)
        pen.fill(curve([(520, 730), (720, 725), (720, 760), (520, 760)]), m.dark, .7, 7); pen.fill(curve([(500, 540), (560, 600), (585, 680), (560, 760), (500, 760)]), m.dark, .55, 9)
        s.chest_pockets(pen, m)

    def chest_pockets(s, pen, m):
        for bd, fl, bt in (([(569, 640), (626, 640), (625, 707), (568, 708)], [(572, 628), (622, 624), (629, 646), (600, 664), (572, 654)], (598, 651)), ([(678, 640), (714, 640), (712, 705), (684, 704)], [(672, 624), (704, 622), (716, 642), (704, 661), (682, 654)], (698, 646))):
            q = rpoly(bd, 9); pen.line(q, m.dark, 5); pen.fill(q, m.mid); pen.edge(q, m.light, -3, -3, 1, .8); pen.edge(q, m.dark, 0, 16, 9, .7)
            q = rpoly(fl, 6); pen.line(q, m.line, 5, .85); pen.fill(q, blend(m.mid, m.light, .25)); pen.edge(q, m.dark, 0, -7, 4, .7); pen.edge(q, m.light, 3, 4, 1, .9); s.button(pen, *bt, 6)

    def collar(s, pen):
        m = GRN
        def collar():
            for q in ([(503, 540, 0), (513, 517), (533, 509, 0), (560, 534), (600, 562), (642, 608, 0), (612, 590), (592, 572), (577, 570), (561, 587, 0), (532, 564)], [(625, 521, 0), (650, 527), (674, 546), (685, 577, 0), (664, 566), (656, 582), (645, 610, 0), (640, 575), (622, 545)]):
                p = curve(q); pen.ink(p, m.line, 6); pen.fill(p, m.mid); pen.edge(p, m.dark, -8, 10, 9, .8); pen.edge(p, COLLAR, 3, -4, 1, .9); pen.edge(p, m.light, 4, 5, 2, .6)
        pen.two(collar)

    def belt(s, pen):
        b = curve([(486, 746, 0), (560, 752), (650, 750), (717, 742, 0), (720, 790, 0), (650, 798), (560, 798), (484, 792, 0)]); pen.form(b, BELT, 11, 0, .3, lw=6)
        if pen.phase != 'line':
            pen.line(curve([(500, 756), (570, 760), (650, 758), (714, 750)], False), BELT.light, 3, .8)
            for x in (531, 557, 602, 695): pen.fill(oval(x, 772, 3.5, 4), BELT.line)
        for x, w in ((567, 24), (702, 18)): plate(pen, [(x, 741), (x + w, 741), (x + w - 1, 806), (x - 2, 806)], LOOP, lw=5, r=5)
        plate(pen, [(623, 739), (681, 736), (684, 801), (624, 804)], lw=6, hole=[(638, 753), (668, 751), (670, 787), (639, 789)], r=8, inside=BELT.mid)
        if pen.phase != 'line':
            for a, b_ in (((634, 771), (648, 771)), ((666, 770), (674, 769))): pen.line(poly([a, b_], False), GOLD.line, 9); pen.line(poly([a, b_], False), GOLD.light, 5)
