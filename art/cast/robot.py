"""Retro robot, measured on 04-retro-robot.png. Stiff shells on pipes, so the pieces lose nothing."""
from body import *

ST = Mat('#1c0b06', '#4d6a78', '#8aa6af', '#a9c3c8', '#e6f2f2')
SIDE = Mat('#1c0b06', '#2c4452', '#4b6b7b', '#6b8d9b', '#b4d0da')
ORG = Mat('#260b03', '#b83c06', '#f0640f', '#ff8c33', '#ffc29a')
ORD = Mat('#260b03', '#8f2c08', '#c9460f', '#e2621f', '#ffb8a0')
PIPE = Mat('#1c0b06', '#5a4a46', '#a08e86', '#c9b9b0', '#ece0da')
WHT = Mat('#1c0b06', '#8a7c76', '#beb3ab', '#d8cfc7', '#fbf4ec')
STR = Mat('#1f0a04', '#5e210c', '#9a4319', '#c0622c', '#e39a68')
# which part is made of what: an outfit changes them one by one
DOME = EAR = CLAW = CAP = TOE = HEEL = BAND = KNOB = PORT = BAR = ORG; EARIN = ORD; SOLEM = WHT; NECKB = M_GREY; HOSE = PIPE; GLINT = '#ffd0a0'
FRAME = ARM = THIGH = SHIN = BODY = LOW = DISP = ST; HULL = HIP = KNEE = DISC = BSH = LSH = SIDE
HEAD = [(311, 330), (318, 286), (346, 246), (398, 211), (440, 192), (520, 174), (620, 165), (715, 168), (756, 193), (778, 240), (793, 320), (799, 395), (790, 440), (764, 472), (700, 500), (600, 521), (440, 526), (398, 512), (365, 480), (330, 420)]
PLATE = [(398, 240), (420, 203), (480, 184), (620, 167), (722, 172), (757, 200), (776, 270), (795, 390), (786, 436), (752, 468), (680, 489), (560, 501), (502, 498), (470, 476), (448, 430), (424, 340)]
SCREEN = [(454, 252), (472, 229), (520, 218), (620, 206), (700, 209), (738, 226), (756, 270), (772, 330), (781, 400), (771, 440), (738, 460), (640, 471), (532, 471), (505, 452), (485, 400), (462, 320)]


class Robot(Fig):
    name = 'robot'; title = 'Retro robot'; picture = '04-retro-robot.png'
    P = (612, 885); NECK = (598, 520); SN, SF = (462, 634), (740, 645); HN, HF = (532, 905), (674, 903)
    ARM_N, ARM_F = (92, 119), (88, 110); LEG_N, LEG_F = (108, 170), (106, 160)
    REST = dict(near_arm=(-32, -7), far_arm=(19, 25), near_leg=(-15, -12, 0), far_leg=(-1, -4, 0))
    SOLE = 96; KNEE_R = 40; HARD_ARM = HARD_LEG = True; HAIR_SWING = False; HEADS = 2.8; FACE_BOX = (260, 90, 580, 740)
    PACK = dict(far=(314, 562), near=(395, 566), deg=4, noz=(312, 766), L=196, w=77, mark='')
    PACK_CUT = [(230, 470), (440, 470), (436, 566), (422, 770), (422, 820), (230, 820)]

    # head -----------------------------------------------------------------
    def head_all(s, pen, part=None):
        if part in (None, 'head'):
            hd, pl, sc = curve(HEAD), curve(PLATE), curve(SCREEN)
            dome = curve([(419, 192, 0), (418, 150), (440, 126), (490, 112), (545, 112), (581, 130), (596, 166, 0), (500, 178)]); fe = curve([(772, 270), (790, 285), (803, 320), (803, 360), (795, 385), (780, 390)])
            pen.form(fe, EAR, 9, 0, .2); pen.form(dome, DOME, 12, 6, .3, sa=.8)
            if pen.phase != 'line':
                with pen.clip(dome):
                    pen.fill(poly([(428, 200), (440, 145), (470, 135), (478, 200)]), DOME.dark, .45, 4); pen.fill(poly([(498, 116), (505, 180), (540, 176), (530, 112)]), DOME.light, .45, 5); pen.fill(oval(532, 129, 14, 8, 4), '#ffe9cf', .95, 1)
            pen.form(hd, HULL, 20, 8, .4, soft=14)
            if pen.phase == 'line': return
            with pen.clip(hd):
                pen.fill(curve([(380, 505), (470, 495), (640, 505), (790, 470), (800, 530), (400, 540)]), HULL.dark, .8, 8); pen.brush([(410, 515), (470, 500), (520, 498)], 14, HULL.light, .5, 4)
                pen.line(pl, HULL.line, 7); pen.fill(pl, FRAME.mid)
                pen.edge(pl, FRAME.dark, 34, 6, 9, .8); pen.edge(pl, FRAME.dark, -5, -22, 9, .8); pen.edge(pl, FRAME.rim, 0, 9, 3, .85); pen.edge(pl, FRAME.rim, -9, 0, 3, .7); pen.edge(pl, '#d8ebee', 4, 1, 1, .9)
                pen.line(curve([(438, 300), (434, 252), (456, 222), (520, 203), (620, 190), (712, 192)], False), '#f2fafa', 6, .8, 1.5)
                pen.line(sc, '#51666f', 12, 1, 1); pen.line(sc, SIDE.line, 4, .9); pen.fill(sc, '#cbc7b8')
            with pen.clip(sc):
                pen.edge(sc, '#87959a', 14, 30, 24, .85); pen.edge(sc, '#a5a69c', -14, -12, 14, .6); pen.glow(640, 390, 190, 110, '#ece0bd', .8); pen.edge(sc, '#6e7d83', 5, 6, 3, .8)
            for x, y in ((472, 212), (720, 197)): pen.fill(oval(x, y, 7, 6), SIDE.line, .8); pen.fill(oval(x, y, 5.5, 4.8), ST.mid); pen.fill(oval(x - 1, y - 1.5, 2.5, 2), ST.rim)
            e = oval(352, 392, 64, 84, -9); i = oval(330, 395, 41, 68, -9); pen.ink(e, EAR.line)
            pen.fill(e, EAR.mid); pen.edge(e, EAR.dark, -10, -12, 9, .9); pen.edge(e, EAR.light, 0, 12, 6, .7)
            with pen.clip(e): pen.brush([(375, 345), (392, 352), (402, 375)], 22, EAR.rim, .7, 3); pen.line(i, EAR.line, 9); pen.fill(i, EARIN.mid); pen.edge(i, EARIN.dark, -8, -10, 9, .8); pen.edge(i, EARIN.rim, 5, 3, 1, .85); pen.edge(i, EARIN.light, 14, 12, 12, .7)
        if part in (None, 'face'): s.features(pen)

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face; B = '#5b2c14'
        for (x, y), (w, h), (ix, iy), (rx, ry), n in (((543, 339), (60, 67), (532, 337), (35, 54), 1), ((721, 324), (43, 66), (708, 318), (28, 52), -1)):
            sock = oval(x, y, w, h, -8); pen.glow(x, y, w * 1.75, h * 1.6, '#ffc24a', .75 if e != 'ko' else .25)
            if e in ('hurt', 'ko'):
                k = w * .85
                for c, lw in (('#f08a1c', 23), ('#fff3a0', 14)) if e == 'hurt' else (('#6e4a2a', 21), ('#d8a24a', 12)):
                    if e == 'hurt': pen.line(curve([(x - n * k, y - 34, 0), (x + n * k * .7, y + 4, 0), (x - n * k, y + 38, 0)], False), c, lw)
                    else: [pen.line(curve([(x - k * .8, y - a * 36, 0), (x + k * .8, y + a * 36, 0)], False), c, lw) for a in (-1, 1)]
                continue
            if e == 'angry': sock = cut(sock, poly([(x - n * 100, y - 88), (x + n * 100, y + 20), (x + n * 100, y - 300), (x - n * 100, y - 300)]))
            pen.fill(sock, '#ff9c2c', 1, 2); pen.edge(sock, '#ffb63c', 0, 0, 1, 1); inn = both(moved(sock, 0, 0), oval(x + n * 1.5, y - 2, w - 6, h - 8, -8)); pen.fill(inn, '#fff3a2', 1, 1.5); pen.edge(inn, '#ffd75a', 4, 5, 6, .7)
            with pen.clip(sock):
                ir = oval(ix, iy, rx, ry, -10); pen.line(ir, '#3a1603', 4); pen.grad(ir, '#6b2f06', '#c26a10', (ix, iy - ry * .2), (ix, iy + ry)); pen.fill(both(ir, oval(ix, iy - ry * .5, rx * 1.2, ry * .8)), '#5e2906', .8, 6)
                pen.fill(oval(ix + 1, iy, rx * .5, ry * .64, -8), '#341302'); pen.fill(oval(ix, iy - ry * .45, 9, 11), '#fff6d8')
            if e == 'angry': pen.brush([(x - n * 62, y - 72), (x - n * 10, y - 38), (x + n * 48, y - 12)], 19, '#3a1a0c', peak=.7)
        if e in ('happy', 'hurt', 'ko'):
            for q, n in (([(489, 278), (512, 253), (538, 246), (561, 254)], 1), ([(735, 250), (717, 235), (700, 230), (682, 245)], -1)):
                d = -12 * n if e != 'happy' else 0; c = q[1]
                with pen.frame(add(c, (0, 0 if e == 'happy' else -4)), d, c): pen.brush(q, 18, '#3a1a0c', peak=.6); pen.brush([mixp(a_, c, .06) for a_ in q], 11, '#7a4122', peak=.6)
        if e == 'happy': smile(pen, [(600, 397, 0), (650, 393), (691, 387, 0), (684, 416), (665, 440), (645, 447), (621, 433), (606, 412)], [(606, 398, 0), (645, 395), (678, 391, 0), (662, 402), (638, 406), (616, 404)], (646, 444, 27))
        elif e == 'angry': smile(pen, [(606, 440, 0), (608, 412), (630, 394), (664, 387), (690, 392, 0), (696, 412), (690, 432), (650, 430)], [(622, 402), (640, 390), (668, 386), (688, 392), (684, 402), (650, 404)], (650, 436, 24), ticks=False)
        elif e == 'hurt':
            z = [(604, 424), (620, 410), (636, 426), (652, 408), (668, 422), (684, 404)]; pen.line(poly(z, False), '#3f0f0a', 11)
        else: mouth(pen, 'ko', (645, 425), k=.95)

    # limbs ----------------------------------------------------------------
    def arm(s, near): return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(0, 31), (.5, 31), (1, 31)], bend=.2)
    def leg(s, near): return Limb(*((s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)), [(0, 40), (.5, 36), (1, 40)], bend=.1)

    def draw_arm(s, pen, near, hand=True, part=None):
        far = lambda m: m if near else m.far(.1); k = 1 if near else .92; w = s.wn if near else s.wf
        at, el = (s.sn, s.en) if near else (s.sf, s.ef); a, b = s.p['near_arm' if near else 'far_arm']
        up = curve([(-44 * k, 0), (-34 * k, -30), (0, -42), (34 * k, -30), (45 * k, 0), (46 * k, 58, 0), (24, 67), (-24, 67), (-46 * k, 58, 0)])
        fo = curve([(-43 * k, 14), (-26 * k, 4), (0, 1), (26 * k, 4), (43 * k, 14), (54 * k, 60), (61 * k, 114, 0), (30, 124), (-30, 124), (-61 * k, 114, 0), (-54 * k, 60)])
        if part != 'upper':
            L = s.arm(near); p = L.path(.28, .62, cap0=False, cap1=False) if not part else L.path(.42, .58)
            pen.form(p, far(HOSE), 11, 5, .4)
            if not part:
                pen.line(curve(L.across(.44, .03), False), HOSE.dark, 5, .8); pen.line(curve(L.across(.52, .03), False), HOSE.dark, 5, .8)
            if hand and not part: s.draw_hand(pen, near, w, b, None)
            seg(pen, el, b, fo, far(ARM), 14, 8, streaks=[([(12, 12), (17, 116)], 13, ARM.rim, .75), ([(-16, 12), (-22, 116)], 9, ARM.light, .7), ([(34, 18), (45, 116)], 12, ARM.dark, .35)], deco=lambda: s.fore_ring(pen, k, far))
        if part != 'fore':
            seg(pen, at, a, up, far(ARM), 12, 7, streaks=[([(10, -34), (12, 60)], 12, ARM.rim, .75), ([(-14, -34), (-15, 60)], 8, ARM.light, .7)], deco=lambda: s.arm_ring(pen, k, far))

    def fore_ring(s, pen, k, far): pen.line(curve([(-60 * k, 98), (-30, 108), (30, 108), (60 * k, 98)], False), ARM.dark, 17, .75, 1); pen.line(curve([(-58 * k, 90), (-30, 99), (30, 99), (58 * k, 90)], False), ARM.rim, 4, .8, .6)
    def arm_ring(s, pen, k, far): pen.line(curve([(-46, 48), (-20, 57), (20, 57), (46, 48)], False), ARM.dark, 13, .75, 1); pen.line(curve([(-46, 41), (-20, 50), (20, 50), (46, 41)], False), ARM.rim, 3.5, .8, .6)

    def draw_hand(s, pen, near, c, ang, m):
        if s.p.get('hands'): return hand(pen, 'trigger' if near else 'support', c, ang, CLAW, 1.12 if near else 1.05)
        s.claw(pen, near or ang > 45, c, ang)

    def hand_kind(s, pen, kind, near, at):
        if kind in ('trigger', 'support'): hand(pen, kind, at, 0, CLAW, 1.12 if near else 1.05)
        else: s.claw(pen, kind == 'fist', at, 0)

    def claw(s, pen, near, at, ang):
        if near: q, o, r = [(343, 850), (356, 826), (385, 809), (424, 811), (458, 830), (480, 862), (482, 890), (468, 905), (450, 903), (442, 890), (446, 870), (435, 854), (416, 851), (402, 865), (402, 885), (415, 899), (431, 905), (428, 924), (410, 932), (384, 930), (359, 912), (344, 884)], (407, 828), 7
        else: q, o, r = [(766, 872), (773, 846), (799, 826), (832, 825), (862, 849), (873, 880), (862, 909), (836, 925), (822, 921), (829, 900), (836, 880), (828, 862), (814, 861), (807, 880), (813, 899), (822, 913), (806, 925), (781, 912)], (806, 838), -25
        with pen.frame(at, -ang - r, o):
            p = curve(q); pen.form(p, CLAW, 14, 6, .35)
            if pen.phase == 'line': return
            with pen.clip(p):
                if near: pen.brush([(362, 862), (376, 842), (410, 828), (446, 842), (464, 872)], 13, CLAW.light, .9, 4); pen.glow(425, 832, 26, 10, CLAW.rim, .8, 10); pen.brush([(366, 896), (384, 912), (408, 916)], 5, CLAW.dark, .8, 1.5)
                else: pen.brush([(782, 866), (800, 846), (830, 842), (854, 872)], 12, CLAW.light, .9, 4); pen.glow(836, 846, 18, 9, CLAW.rim, .7, 30)

    def draw_leg(s, pen, near, boot=True, part=None):
        far = lambda m: m if near else m.far(.1); h, kn = (s.on, s.kn) if near else (s.of, s.kf); a, b = s.p['near_leg' if near else 'far_leg'][:2]; k = 1 if near else .94
        th = curve([(-49 * k, 24), (-30 * k, 10), (0, 6), (30 * k, 10), (49 * k, 24), (51 * k, 100, 0), (30 * k, 88), (12, 82), (-20 * k, 92), (-50 * k, 90, 0)])
        sh = curve([(-54 * k, 38, 0), (-30, 27), (0, 24), (30, 27), (55 * k, 38, 0), (64 * k, 100), (70 * k, 188, 0), (0, 196), (-73 * k, 188, 0), (-64 * k, 100)])
        if part != 'shin':
            if not part: pen.form(oval(*kn, 40, 40), far(KNEE), 12, 0, .2)
            seg(pen, h, a, curve([(-46, -30), (0, -46), (46, -30), (46, 40), (-46, 40)]), far(HIP), 14, 0)
            if part: pen.form(oval(*kn, 40, 40), far(KNEE), 12, 0, .2)
            seg(pen, h, a, th, far(THIGH), 14, 7, streaks=[([(8, 0), (8, 110)], 13, THIGH.rim, .7), ([(-22, 0), (-22, 110)], 10, THIGH.light, .6)], deco=lambda: pen.line(curve([(-46, 80), (-18, 82), (12, 72), (30, 78), (49, 90)], False), THIGH.dark, 9, .7, 1.5))
        if part != 'thigh':
            with pen.frame(kn, -b):
                d = oval(-38 * k, -2, 21, 28, 8); pen.form(d, far(DISC), 6, 6, .3); pen.edge(oval(-38 * k, -2, 12, 17, 8), DISC.line, 3, 2, 1, .8)
                o = oval(16, 6, 33, 33); pen.form(o, far(CAP), 13, 0, .4); pen.glow(16, -14, 12, 7, '#ffe0b0', 1)
            seg(pen, kn, b, sh, far(SHIN), 18, 9, streaks=[([(-8, 20), (-14, 190)], 13, SHIN.rim, .75), ([(-34, 24), (-44, 190)], 14, SHIN.dark, .4), ([(47, 34), (62, 190)], 9, SHIN.rim, .55)], deco=lambda: s.shin_rim(pen, k, far))
            if boot and not part: s.draw_foot(pen, near)

    def shin_rim(s, pen, k, far): """A trim round the top of the boot shaft."""

    def draw_foot(s, pen, near, shaft=None):
        far = lambda m: m if near else m.far(.1); at = s.an if near else s.af; foot = s.p['near_leg' if near else 'far_leg'][2]
        if near and s.p.get('front'):
            o = (471, 1181); he = [(374, 1238, 0), (378, 1195), (394, 1160), (404, 1190), (398, 1242, 0)]; do = [(397, 1246, 0), (404, 1212), (438, 1174), (484, 1159), (530, 1171), (560, 1202), (568, 1240, 0), (480, 1250)]
            so = [(370, 1236, 0), (400, 1250), (480, 1254), (571, 1243, 0), (570, 1276, 0), (530, 1287), (470, 1291), (400, 1285), (371, 1270, 0)]; gl = [(462, 1214, 0), (500, 1206), (546, 1212)]; tr = [(462, 1214), (452, 1230), (450, 1250)]
        else:
            o = (660, 1168); he = [(586, 1216, 0), (589, 1172), (600, 1155), (612, 1170), (618, 1222, 0)]; do = [(618, 1224, 0), (640, 1184), (680, 1156), (722, 1148), (762, 1161), (790, 1190), (799, 1228, 0), (700, 1236)]
            so = [(582, 1211, 0), (640, 1226), (720, 1233), (804, 1222, 0), (803, 1256, 0), (760, 1265), (700, 1266), (630, 1258), (583, 1243, 0)]; gl = [(722, 1199, 0), (750, 1190), (772, 1184)]; tr = [(722, 1199), (714, 1212), (712, 1232)]
        with pen.frame(at, foot, o):
            pen.form(curve(he), far(HEEL), 9, 5, .2)
            d = curve(do); pen.form(d, far(TOE), 17, 0, .45); 
            if pen.phase != 'line':
                with pen.clip(d): pen.glow(gl[0][0] - 10, gl[0][1] - 24, 70, 24, TOE.light, .8); pen.brush([q[:2] for q in gl], 8, GLINT, .95, .8, peak=.2); pen.line(curve(tr, False), TOE.light, 5, .8, 1)
            q = curve(so); pen.form(q, far(SOLEM), 9, 5, .3); pen.line(curve([(q_[0] + (3 if i == 0 else -3 if i == 3 else 0), q_[1] + 6) for i, q_ in enumerate(so[:4])], False), SOLEM.rim, 5, .8, .8)

    def pelvis(s, pen):
        t = s.T; pen.form(curve([t((500, 860)), t((735, 860)), t((724, 896)), t((690, 920)), t((640, 933)), t((592, 918)), t((566, 894))]), HIP, 14, 0, .2)

    # body -----------------------------------------------------------------
    def strap_far(s, pen): strap(pen, [(650, 566), (690, 556), (726, 580), (749, 626), (757, 680), (752, 730)], 13, STR)

    def torso_all(s, pen):
        pen.form(curve([(548, 500, 0), (644, 498, 0), (645, 545, 0), (548, 545, 0)]), Mat(PIPE.line, '#2a2024', '#5a4e50', '#7c7072', '#998c8c'), 10, 0, .3)
        bd = curve([(528, 562), (600, 576), (690, 564), (724, 578), (742, 630), (750, 720), (750, 830, 0), (478, 830, 0), (478, 740), (490, 640), (506, 580)]); lo = curve([(476, 828, 0), (560, 836), (650, 836), (750, 826, 0), (750, 862), (736, 886), (650, 893), (530, 889), (488, 874)])
        pen.form(bd, BODY, 14, 0, .2)
        if pen.phase == 'line': return
        with pen.clip(bd):
            pen.fill(curve([(400, 540), (560, 560), (566, 604), (556, 700), (549, 840), (400, 840)]), BSH.mid, .75, 3); pen.fill(curve([(400, 540), (520, 560), (500, 700), (505, 840), (400, 840)]), BSH.dark, .6, 12)
            pen.line(curve([(549, 840), (556, 700), (566, 612), (580, 600), (650, 597), (722, 598)], False), BODY.rim, 7, .85, 1.2); pen.fill(curve([(540, 560), (720, 555), (724, 592), (570, 594)]), BODY.light, .5, 4)
            pen.line(curve([(730, 610), (742, 700), (744, 820)], False), BODY.rim, 5, .6, 1); pen.fill(poly([(470, 806), (755, 802), (755, 832), (470, 832)]), BODY.dark, .7, 6)
        s.screws(pen); s.porthole(pen); s.knobs(pen); s.display(pen)
        s.low(pen, lo); s.neck_ring(pen); s.straps(pen)

    def screws(s, pen):
        for x, y in ((592, 629), (718, 628)): pen.fill(oval(x, y, 10, 10.5), BODY.line, .85); pen.fill(oval(x, y, 7.5, 8), BODY.dark); pen.fill(oval(x - 1.5, y - 2, 4.5, 4.5), BODY.rim)

    def porthole(s, pen):
        o = oval(663, 673, 47, 51); i = oval(664, 673, 34, 37); pen.line(o, PORT.line, 10); pen.fill(o, PORT.mid); pen.edge(o, PORT.dark, -5, -6, 3, .9); pen.edge(o, PORT.light, 5, 5, 2, .9); pen.line(i, PORT.line, 8); pen.fill(i, '#23635f'); pen.edge(i, '#0d2c30', 8, 10, 9, .8)
        with pen.clip(i): pen.glow(664, 672, 26, 24, '#58b89d', .95); pen.edge(i, '#5fae9f', -5, -6, 3, .5); pen.fill(oval(650, 646, 7, 5, -20), '#9fd0c4', .7, 1); pen.fill(oval(667, 660, 8, 8), '#e4fff4')

    def knob(s, pen, x, y, r, m=None):
        m = m or KNOB; q = oval(x, y, r, r * 1.05); pen.line(q, m.line, 7); pen.fill(q, m.mid); pen.edge(q, m.dark, -4, -5, 3, .9); pen.fill(oval(x - 2, y - 4, r * .45, r * .3), '#ffd9b0', .9, .8)

    def knobs(s, pen): s.knob(pen, 592, 707, 10.5); s.knob(pen, 730, 706, 8.5)

    def display(s, pen):
        f = rbox(580, 741, 152, 64, 12); g = rbox(589, 750, 135, 47, 5); pen.line(f, DISP.line, 7); pen.fill(f, DISP.mid); pen.edge(f, DISP.dark, -4, -5, 3, .8); pen.edge(f, DISP.rim, 3, 4, 1.5, .9); pen.line(g, DISP.line, 6); pen.grad(g, '#7fc7b4', '#4c9f95', (0, 750), (0, 797))
        with pen.clip(g):
            w = [(586, 784), (603, 772), (611, 780), (622, 777), (639, 755), (652, 773), (664, 782), (678, 772), (694, 757), (707, 776), (716, 776), (728, 772)]
            pen.fill(poly(w + [(728, 800), (586, 800)]), '#b9b431', .75); pen.line(poly(w, False), '#6e6a10', 6, .8); pen.line(poly(w, False), '#ffe833', 4); pen.edge(g, '#2f6c66', 4, 5, 4, .5)

    def low(s, pen, lo):
        pen.form(lo, LOW, 14, 0, .2)
        with pen.clip(lo): pen.fill(curve([(400, 820), (548, 830), (556, 900), (400, 900)]), LSH.mid, .8, 5); pen.line(curve([(480, 842), (560, 850), (650, 850), (748, 841)], False), LOW.rim, 4, .7, 1); pen.fill(poly([(470, 878), (755, 874), (755, 900), (470, 900)]), LOW.dark, .7, 7)
        bnd = curve([(478, 821, 0), (560, 829), (650, 829), (748, 820, 0), (748, 831, 0), (650, 840), (560, 840), (478, 832, 0)]); pen.line(bnd, BAND.line, 7); pen.fill(bnd, BAND.mid); pen.edge(bnd, BAND.dark, 0, -4, 1.5, .8)
        s.low_knobs(pen); b = rbox(619, 848, 80, 19, 6); pen.line(b, BAR.line, 7); pen.fill(b, BAR.mid); pen.edge(b, BAR.dark, -3, -6, 3, .85); pen.line(poly([(626, 853), (690, 852)], False), BAR.rim, 3, .7)

    def low_knobs(s, pen): s.knob(pen, 591, 858, 11.5); s.knob(pen, 719, 855, 9.5)

    def neck_ring(s, pen):
        nk = curve([(533, 536, 0), (590, 540), (655, 535, 0), (657, 562, 0), (640, 570), (595, 573), (552, 567), (534, 558, 0)]); pen.ink(nk, SOLEM.line); bars(pen, nk, NECKB, 531, 658); pen.edge(nk, '#6d6465', 0, -8, 5, .7)

    def straps(s, pen):
        s.strap_near(pen, [(396, 600), (424, 574), (468, 562), (514, 578), (546, 620), (548, 675), (524, 722), (480, 752), (428, 768)], 20, STR, lw=7, stitch=True)
