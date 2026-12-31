"""Wooden boy, measured on 06-wooden-boy.png. Turned pieces on pegs, like the robot underneath."""
from body import *

WD = Mat('#1f0a04', '#bf672a', '#f1a254', '#ffbd6e', '#ffdcb4')
FC = Mat('#1f0a04', '#e08a45', '#fdbb72', '#ffd08c', '#ffe3c4')
SHOE = Mat('#1c0804', '#5a2410', '#8d441f', '#b0623a', '#e0a68c')
SOLE = Mat('#1c0804', '#7a3512', '#b8642a', '#d98a48', '#ffc890')
STR = Mat('#1c0804', '#421a0d', '#744028', '#96593d', '#c08870')
COL = Mat('#1f0a06', '#8f3a2e', '#c05c4b', '#d67864', '#e89a88')
HR = Hair('#1c0804', '#3f1a08', '#652c10', '#a05828', '#bb6e38', '#dd9558', '#e8a68c')
G = '#c96f2b'
UPPER = FORE = THIGH = SHIN = BODY = WD        # which part is made of what: an outfit changes them one by one


class Wooden(Fig):
    name = 'wooden'; title = 'Wooden boy'; picture = '06-wooden-boy.png'
    P = (612, 900); NECK = (606, 528); SN, SF = (495, 628), (722, 628); HN, HF = (540, 925), (672, 925)
    ARM_N, ARM_F = (122, 112), (116, 110); LEG_N, LEG_F = (134, 150), (130, 142)
    REST = dict(near_arm=(-28, -15), far_arm=(15, 23), near_leg=(-14, -17, 0), far_leg=(0, -4, 0))
    SOLE = 104; KNEE_R = 52; HARD_ARM = HARD_LEG = SHIN_UNDER = True; HAIR_SWING = False; HAND = WD; HAND_K = (1.2, 1.14); HEADS = 2.7; FACE_BOX = (260, 90, 580, 740)
    PACK = dict(far=(330, 556), near=(410, 564), deg=6, noz=(322, 768), L=200, w=88, mark='')
    TRUNK = [(548, 556), (640, 580), (690, 566), (712, 606), (736, 700), (752, 820), (766, 906, 0), (762, 928, 0), (680, 944), (580, 945), (468, 926, 0), (466, 896, 0), (486, 800), (506, 680), (520, 590)]
    PACK_CUT = [(230, 480), (464, 480), (458, 566), (438, 770), (438, 850), (230, 850)]

    # head -----------------------------------------------------------------
    def head_all(s, pen, part=None):
        h = HR
        if part in (None, 'head'):
            nape = curve([(400, 480), (440, 512), (490, 524), (540, 522), (520, 480)]); pen.ink(nape, h.line); pen.fill(nape, h.dark); pen.edge(nape, h.mid, 0, -8, 4, .5)
            tail = Sheet([[(345, 232), (308, 268), (293, 328), (302, 374), (328, 402)], [(345, 250), (322, 285), (312, 335), (315, 375), (328, 402)], [(350, 262), (343, 300), (335, 345), (328, 402)]])
            side = Sheet([[(362, 296), (328, 345), (317, 392), (330, 446), (372, 482)], [(400, 300), (370, 350), (360, 390), (365, 430), (385, 470)], [(450, 296), (440, 350), (430, 390), (425, 430), (410, 470)]])
            right = Sheet([[(690, 178), (720, 212), (745, 262), (760, 305), (764, 332)], [(690, 160), (735, 196), (762, 245), (772, 295), (764, 332)], [(682, 146), (735, 172), (768, 218), (780, 270), (764, 332)]])
            ear = curve([(456, 482), (425, 492), (394, 484), (370, 460), (361, 430), (370, 404), (396, 392), (425, 402), (446, 424), (462, 450)])
            f = curve([(452, 300), (500, 240), (600, 200), (692, 180), (730, 232), (754, 290), (766, 345), (776, 392), (774, 424), (752, 462), (712, 492), (650, 512), (572, 514), (504, 502), (458, 478), (446, 430), (446, 360)])
            for q in (tail, side, right): pen.ink(q.outline(), h.line)
            tail.draw(pen, h, -.05, (.35, .45), rim=.9, seed=4, ink=False, locks=3); side.draw(pen, h, -.55, (.55, .4), rim=.4, seed=9, ink=False, locks=5); right.draw(pen, h, -.05, (.55, .4), seed=6, ink=False, locks=4)
            if pen.phase != 'line': pen.line(curve([(350, 262), (343, 300), (333, 345), (328, 398)], False), h.line, 5, .9)
            pen.two(lambda: (pen.form(ear, FC, 12, 5, .3, lw=6.5), pen.form(f, FC, 26, 0, .5, soft=20, sa=.8, lw=6.5)))
            if pen.phase == 'line': return
            pen.fill(curve([(376, 436), (386, 416), (404, 412), (418, 424), (421, 438), (430, 456), (414, 458), (396, 456), (384, 450)]), '#d9713c', .8, 1.5); pen.fill(curve([(402, 428), (416, 426), (420, 440), (430, 457), (412, 456), (402, 444)]), '#a8481f', .8, 1)
            with pen.clip(f):
                pen.glow(470, 400, 46, 110, FC.dark, .45); pen.glow(620, 330, 100, 90, '#ffd796', .5)
                grain(pen, [[(600, 270), (612, 330), (606, 390)], [(640, 240), (655, 290), (672, 340)], [(470, 330), (464, 390), (478, 450)], [(486, 400), (490, 450), (520, 495)], [(560, 480), (620, 496), (690, 488)], [(740, 440), (715, 470), (680, 485)]], '#ec9d54', 4, .5)
                pen.fill(curve([(452, 300), (480, 296), (510, 280), (600, 268), (672, 236), (698, 196), (740, 262), (780, 330), (760, 200), (680, 140), (460, 200)]), '#c06a30', .75, 6)
            burn = Sheet([[(420, 330), (404, 350), (410, 385), (428, 412), (450, 420)], [(452, 300), (440, 345), (438, 380), (445, 405), (450, 420)]]); burn.draw(pen, h, -.15, (.6, .5), seed=5, ink=False, locks=3)
            pen.line(curve([(452, 302), (441, 345), (439, 380), (447, 408), (450, 420, 0), (434, 416), (414, 396), (402, 372)], False), h.line, 6)
        if part in (None, 'face'): s.features(pen)
        if part in (None, 'front'):
            roll = Sheet([[(344, 236), (376, 262), (430, 270), (496, 264)], [(338, 248), (352, 290), (410, 300), (496, 266)], [(336, 254), (340, 290), (368, 316), (408, 322), (452, 304), (496, 268)]])
            top = Sheet([[(540, 111), (460, 121), (396, 150), (354, 200), (342, 230), (352, 250)], [(590, 112), (510, 150), (450, 196), (410, 236), (396, 268)], [(625, 118), (585, 165), (545, 215), (510, 250), (488, 269)], [(655, 128), (650, 170), (620, 212), (585, 242), (560, 260)], [(672, 138), (690, 160), (690, 188), (664, 218), (628, 241)]])
            pen.ink(roll.outline(), h.line); pen.ink(top.outline(), h.line)
            roll.draw(pen, h, 0, (.45, .55), seed=3, ink=False, locks=3, rim=.3)
            if pen.phase != 'line': pen.line(top.outline(), h.line, 11)
            top.draw(pen, h, 0, (.55, .38), seed=12, ink=False, locks=8, rim=.42, hotw=.45, ends=(.0, .12))

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face; k = dict(mode=e, lash=0, rim=7.5, cols=('#1d0a05', '#4d2009', '#9c4d12'), pupil=(.58, .6), slant=.72)
        for x, y, w, h_ in ((534, 433, 33, 31), (758, 402, 18.5, 29)): c = oval(x, y, w, h_); pen.fill(c, '#fb6d4e', .95, .8); pen.edge(c, '#e2503a', -5, -6, 6, .5)
        pen.fill(oval(538, 410, 6, 3.5), '#ffb79c', .9); pen.fill(oval(762, 381, 4, 3), '#ffb79c', .9)
        eye(pen, (552, 350), 41, 45, (31, 41), (10, 2), 0, nose=1, **k); eye(pen, (723, 340), 25, 42, (18.5, 36), (-6, 0), -5, nose=-1, **k)
        a = e != 'happy'; brow(pen, [(496, 300), (508, 282), (530, 273), (552, 270), (572, 268)] if not a else [(505, 300), (517, 288), (538, 279), (562, 278), (584, 286)], 24 if a else 12, '#5e2c12', e, 1, '#1c0804'); brow(pen, [(x, y + (17 if e == 'angry' else 0)) for x, y in [(737, 268), (727, 253), (712, 244), (700, 245), (691, 254)]], 21, '#5e2c12', e, -1, '#1c0804')
        n = oval(675, 377, 12.5, 10.5); pen.fill(n, '#ffa066'); pen.edge(n, '#d06a35', -3, -5, 4, .85); pen.glow(677, 371, 8, 5, '#fff0da', .95)
        if e == 'happy': smile(pen, [(612, 413, 0), (660, 416), (706, 404, 0), (698, 434), (678, 458), (656, 466), (634, 458), (619, 436)], [(618, 416, 0), (660, 418), (694, 409, 0), (682, 422), (656, 428), (630, 424)], (654, 464, 27))
        elif e in ('angry', 'hurt'): grit(pen, (656, 437), 40, 17, -9)
        else: mouth(pen, 'ko', (658, 440))

    # limbs ----------------------------------------------------------------
    def arm(s, near): return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(0, 48), (.5, 42), (1, 46)], bend=.1)
    def leg(s, near): return Limb(*((s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)), [(0, 60), (.5, 50), (1, 56)], bend=.1)

    def draw_arm(s, pen, near, hand=True, part=None):
        f = (lambda m: m) if near else (lambda m: m.far(.1)); m, m2 = f(UPPER), f(FORE); k = 1 if near else .84; w = s.wn if near else s.wf
        at, el = (s.sn, s.en) if near else (s.sf, s.ef); a, b = s.p['near_arm' if near else 'far_arm']
        up = curve([(-49 * k, 10), (-38 * k, -28), (0, -42), (38 * k, -28), (50 * k, 10), (47 * k, 60), (40 * k, 104, 0), (20, 112), (-20, 112), (-42 * k, 104, 0), (-47 * k, 60)])
        fo = curve([(-40 * k, 6), (-25 * k, -12), (0, -16), (25 * k, -12), (40 * k, 6), (50 * k, 45), (47 * k, 104, 0), (20, 113), (-20, 113), (-49 * k, 104, 0), (-54 * k, 45)])
        if part != 'upper':
            pen.form(oval(*el, 36 * k, 36 * k), m2, 10, 0, .2)
            if hand and not part: s.draw_hand(pen, near, w, b, f(WD))
            seg(pen, el, b, fo, m2, 15, 9 if near else 5, deco=lambda: s.fore_marks(pen, near, m2, k)); s.over_fore(pen, near, el, b, f, k)
        if part != 'fore': seg(pen, at, a, up, m, 15, 9 if near else 5, deco=lambda: s.arm_marks(pen, near, m, k)); s.over_arm(pen, near, at, a, f, k)

    def over_arm(s, pen, near, at, a, f, k): """What sits on the upper arm: an epaulette."""
    def over_fore(s, pen, near, el, b, f, k): """What sits on the forearm: a cuff."""

    def arm_marks(s, pen, near, m, k):
        grain(pen, [[(24 * k, -30), (30 * k, 30), (22 * k, 100)], [(8, -36), (10, 20), (4, 104)], [(-14 * k, 40), (-14 * k, 70), (-20 * k, 106)], [(36 * k, 10), (40 * k, 50), (34 * k, 90)]], G, 5, .7)
        pen.line(curve([(-46, 90), (-20, 98), (20, 98), (46, 90)], False), m.dark, 5, .95); pen.line(curve([(-46, 95), (-20, 103), (20, 103), (46, 95)], False), m.light, 3, .7)
        if near: s.peg(pen, -12, 10, 21)

    def fore_marks(s, pen, near, m, k):
        grain(pen, [[(-30 * k, 0), (-34 * k, 50), (-30 * k, 104)], [(-6, -10), (-4, 40), (-10, 106)], [(14 * k, -8), (22 * k, 50), (14 * k, 106)], [(32 * k, 10), (38 * k, 50), (30 * k, 100)]], G, 5, .7)
        pen.fill(curve([(-60, -30), (60, -30), (50, 6), (0, 0), (-50, 6)]), m.dark, .8, 4); pen.line(curve([(-52, 95), (-20, 103), (20, 103), (50, 95)], False), m.light, 4, .7, .7)

    def peg(s, pen, x, y, r):
        o = oval(x, y, r, r * 1.05); pen.line(o, '#a5531d', 5); pen.fill(o, WD.mid); pen.edge(o, WD.dark, -4, -5, 4, .8); pen.edge(o, WD.light, 4, 5, 3, .8); pen.line(oval(x, y, r * .62, r * .64), '#c9722f', 3, .8); pen.fill(oval(x, y, r * .3, r * .36), '#7a3410'); pen.fill(oval(x + 1.5, y + 2, r * .13, r * .15), '#c9722f')

    def draw_leg(s, pen, near, boot=True, part=None):
        f = (lambda m: m) if near else (lambda m: m.far(.1)); m, m2 = f(THIGH), f(SHIN); h, kn = (s.on, s.kn) if near else (s.of, s.kf); a, b = s.p['near_leg' if near else 'far_leg'][:2]; k = 1 if near else .94; rim = 9 if near else 7
        th = curve([(-62 * k, 0), (-40, -40), (40, -40), (62 * k, 0), (60 * k, 50), (50 * k, 108), (30, 132), (0, 138), (-34 * k, 130), (-52 * k, 106), (-60 * k, 50)])
        sh = curve([(-54 * k, 18), (-44 * k, -4), (-20, -2), (0, 6), (24, 0), (44 * k, -4), (53 * k, 16), (57 * k, 80), (56 * k, 168, 0), (0, 176), (-58 * k, 168, 0), (-60 * k, 80)])
        if part != 'thigh':
            sh2 = union(sh, oval(0, 0, 46, 46)) if part or abs(a - b) > 25 else sh
            seg(pen, kn, b, sh2, m2, 18, rim, deco=lambda: s.shin_marks(pen, near, m2, k))
            if boot and not part: s.draw_foot(pen, near)
        if part != 'shin':
            seg(pen, h, a, th, m, 18, rim, deco=lambda: s.thigh_marks(pen, near, m, k)); s.over_thigh(pen, near, h, a, f, k)
            with pen.frame(kn, -a): c = oval(6, 0, 26, 27); pen.fill(c, WD.line) if pen.phase != 'line' else None; pen.ink(c, WD.line, 5); s.peg(pen, 6, 0, 24)

    def over_thigh(s, pen, near, h, a, f, k): """What sits on the thigh: the leg of a pair of shorts."""

    def shin_marks(s, pen, near, m, k):
        (grain(pen, [[(-34, 10), (-38, 80), (-32, 160)], [(-12, 20), (-14, 90), (-6, 165)], [(12, 30), (18, 90), (8, 165)], [(34, 14), (42, 80), (30, 160)]], G, 5, .7), pen.fill(oval(0, -6, 60, 36), m.dark, .85, 4), pen.line(curve([(-52, 14), (-24, 26), (0, 38), (24, 30), (52, 12)], False), m.light, 6, .8, 1))

    def thigh_marks(s, pen, near, m, k):
        grain(pen, [[(-34, -20), (-38, 40), (-28, 118)], [(-8, 0), (-10, 60), (2, 130)], [(20, -10), (26, 50), (18, 96)], [(42, 0), (46, 50), (36, 110)]], G, 5, .7); pen.fill(curve([(-70, -50), (70, -50), (64, 30), (20, 42), (-30, 38), (-66, 24)]), m.dark, .8, 6)

    def draw_foot(s, pen, near, shaft=None):
        far = lambda m: m if near else m.far(.1); at = s.an if near else s.af; foot = s.p['near_leg' if near else 'far_leg'][2]; m = far(SHOE)
        front = near and s.p.get('front'); o = (460, 1198) if front else (660, 1196)
        if front: do = [(376, 1286, 0), (383, 1246), (402, 1212), (436, 1192), (470, 1190), (506, 1204), (532, 1236), (541, 1286, 0), (520, 1308), (400, 1308)]; so = [(370, 1278, 0), (410, 1296), (460, 1301), (510, 1296), (546, 1282, 0), (546, 1312, 0), (510, 1325), (460, 1328), (405, 1324), (370, 1308, 0)]
        else: do = [(592, 1268, 0), (596, 1236), (610, 1200, 0), (640, 1206), (680, 1196), (712, 1182), (738, 1192), (770, 1204), (798, 1234), (807, 1276, 0)]; so = [(588, 1258, 0), (650, 1270), (730, 1277), (811, 1265, 0), (811, 1294, 0), (770, 1303), (700, 1304), (662, 1300, 0), (650, 1291, 0), (642, 1299, 0), (588, 1287, 0)]
        with pen.frame(at, foot, o):
            d = curve(do); pen.form(d, m, 18, 9, .35)
            if pen.phase != 'line':
                with pen.clip(d):
                    if front: pen.line(curve([(386, 1262), (404, 1226), (444, 1212), (490, 1216), (526, 1240), (542, 1270)], False), m.line, 4.5, .9); pen.line(curve([(390, 1268), (408, 1232), (446, 1219), (488, 1222), (520, 1244)], False), m.light, 5, .7, 1); pen.glow(480, 1243, 26, 15, m.rim, .9); pen.fill(oval(480, 1243, 14, 9, 8), m.rim, .7, 2)
                    else: pen.line(curve([(682, 1290), (682, 1250), (696, 1220), (738, 1192)], False), m.line, 4.5, .9); pen.line(curve([(690, 1290), (690, 1252), (704, 1224), (746, 1198)], False), m.light, 5, .7, 1); pen.glow(748, 1224, 26, 14, m.rim, .9, 8); pen.fill(oval(748, 1224, 14, 8, 10), m.rim, .7, 2)
            q = curve(so); pen.form(q, far(SOLE), 9, 6, .3); n = 5 if front else 4; pen.line(curve([(x + (3 if i == 0 else -3 if i == n - 1 else 0), y + 6) for i, (x, y) in enumerate(p[:2] for p in so[:n])], False), SOLE.rim, 4.5, .8, .8)

    # body -----------------------------------------------------------------
    def pelvis(s, pen):
        t = s.T; pen.form(curve([t((490, 880)), t((730, 880)), t((726, 940)), t((640, 962)), t((560, 962)), t((484, 940))]), THIGH.far(.35), 12, 0, 0)

    def strap_far(s, pen): strap(pen, [(664, 560), (704, 578), (734, 630), (746, 700), (744, 760)], 15, STR)

    def torso_all(s, pen):
        m = BODY; nk = curve([(552, 500, 0), (643, 500, 0), (643, 550, 0), (650, 575), (644, 604, 0), (596, 588), (552, 556, 0)])
        bd = curve(s.TRUNK)
        pen.form(bd, m, 20, 0, .3, soft=16)
        if pen.phase == 'line': return
        s.front(pen, bd, m); s.button(pen); s.neck_skin(pen, nk); s.collar(pen); s.pack_strap(pen)

    def front(s, pen, bd, m):
        with pen.clip(bd):
            pen.fill(curve([(400, 560), (580, 560), (600, 660), (560, 760), (500, 830), (400, 840)]), m.dark, .55, 12); pen.glow(640, 780, 110, 130, m.light, .5)
            rings(pen, 690, 900, 6, 25, G, 6, .7); grain(pen, [[(500, 800), (520, 850), (500, 910)], [(548, 760), (540, 840), (560, 916)], [(580, 700), (570, 800), (584, 880)], [(606, 640), (610, 700), (600, 780)], [(708, 620), (724, 700), (734, 780)], [(690, 700), (700, 730), (716, 790)]], G, 6, .6)
            pen.line(curve([(460, 897), (560, 915), (670, 917), (770, 893)], False), m.dark, 5, .95); pen.line(curve([(460, 904), (560, 922), (670, 924), (770, 900)], False), m.rim, 6, .95, .7)

    def button(s, pen, m=WD):
        o = oval(660, 670, 25, 27); pen.fill(oval(657, 675, 29, 29), m.dark, .7, 5); pen.line(o, '#7a3410', 7); pen.fill(o, '#ffc56a'); pen.edge(o, '#d98a35', -4, -5, 2, .9); pen.edge(o, '#ffe9b8', 3, 4, 1, .9); pen.line(oval(660, 669, 19, 20.5), '#e09a45', 3, .8)
        for x, y in ((653, 662), (664, 660), (656, 674), (667, 672)): pen.fill(oval(x, y, 4.2, 5), '#7a3410')

    def neck_skin(s, pen, nk):
        pen.form(nk, FC, 14, 0, .3, lw=6)
        with pen.clip(nk): pen.fill(oval(600, 512, 70, 26), '#c06a30', .85, 8); pen.brush([(640, 546), (646, 566), (640, 578)], 4, '#a5531d', .8)

    def collar(s, pen):
        def col():
            for q in ([(540, 556, 0), (552, 548, 0), (590, 572), (645, 601, 0), (640, 622), (622, 634), (596, 628), (576, 606)], [(646, 552, 0), (670, 566), (690, 596), (690, 616), (676, 625), (658, 616), (645, 601, 0), (654, 580)]): p = curve(q); pen.form(p, COL, 9, 4, .3, lw=6)
        pen.two(col)

    def pack_strap(s, pen):
        s.strap_near(pen, [(424, 604), (452, 574), (500, 562), (546, 586), (571, 640), (566, 706), (534, 764), (488, 796), (436, 812)], 23, STR, lw=7, stitch=True)
