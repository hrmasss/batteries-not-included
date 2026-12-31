"""Purple heroine. Numbers are measured on 02-purple-heroine.png by eye and ruler."""
from body import *

PUR = Mat('#1a0612', '#47193d', '#7b356c', '#954485', '#e0a0d4')
PURD = Mat('#1a0612', '#35122f', '#5b2852', '#713866', '#a7649c')
PINK = Mat('#22050f', '#a8234f', '#ee4a71', '#ff6f8c', '#ffa9b8')
BOOT = Mat('#1a0612', '#481a40', '#7d356e', '#a04c8c', '#e6a4d8')
SOLE = Mat('#1a0612', '#4c2038', '#86466a', '#a45f80', '#dc9fba')
HAIR = Hair('#230903', '#2a0b04', '#55200c', '#9f491d', '#cb6b34', '#f3a066', '#fbdbd3')
LEG, HIP, BLT, CUF, BKL, TOE = PUR, PURD, PURD, BOOT, GOLD, None      # trousers, hips, belt, boot cuff, buckles, toe cap: an outfit can change each
ARM_R = [(0, 38), (.2, 39), (.5, 35), (.8, 37), (1, 38)]


class Heroine(Fig):
    name = 'heroine'; title = 'Purple heroine'; picture = '02-purple-heroine.png'
    ARM_LINE = LEG_LINE = BOOT_LINE = PUR.line; SKIRT = ((600, 735), (706, 738))

    # hair -----------------------------------------------------------------
    def warp(s, k=1.0):
        a = s.sway * k
        def f(q):                       # wind from the right: the lower the hair, the more it swings and lifts
            d = smooth((q[1] - 170) / 420); o = (470, 300) if q[0] < 600 else (640, 330)
            x, y = turn(q, a * 1.15 * d, o); u = clamp((q[1] - 330) / 400)
            return (x - a * 1.5 * u, y - a * .5 * u + a * (.35 if a < 14 else .5) * u * math.sin(q[0] / 46 + s.p.get('flutter', 0)))
        return f

    def hair_back(s, pen):
        w = s.warp(); S = lambda *g: Sheet(g, w); h = HAIR
        base = curve([w(q) for q in [(400, 235), (310, 420), (345, 560), (400, 610), (520, 600), (735, 640), (790, 500), (765, 330), (600, 240)]])
        R3 = S([(735, 320), (742, 390), (734, 450), (712, 510), (718, 570), (738, 625), (744, 674), (785, 705), (822, 694), (832, 662)],
               [(750, 340), (776, 405), (784, 455), (780, 500), (812, 548), (822, 598), (794, 638), (768, 666), (774, 690), (800, 697), (824, 684), (832, 662)],
               [(770, 420), (800, 478), (852, 490), (888, 530), (890, 585), (852, 632), (812, 650), (802, 668), (812, 680), (826, 674), (832, 662)])
        R2 = S([(742, 310), (752, 400), (775, 456), (812, 484), (848, 478), (871, 448), (872, 412), (856, 384), (832, 370)],
               [(748, 312), (775, 385), (788, 430), (818, 452), (846, 446), (858, 420), (852, 392), (832, 370)],
               [(755, 315), (792, 352), (806, 378), (800, 402), (816, 419), (837, 410), (843, 390), (832, 370)])
        L3 = S([(400, 500), (330, 560), (318, 640), (300, 700), (322, 745), (352, 756)], [(420, 500), (380, 600), (360, 680), (352, 756)])
        L2 = S([(372, 438), (300, 436), (240, 457), (200, 502), (189, 548), (202, 588), (238, 611), (268, 627), (264, 642), (238, 650), (223, 682), (231, 716), (258, 742), (300, 751), (336, 728)],
               [(380, 450), (322, 462), (276, 494), (256, 540), (270, 588), (294, 618), (298, 645), (278, 666), (266, 692), (276, 720), (300, 736), (336, 728)],
               [(392, 470), (362, 500), (338, 545), (334, 590), (342, 628), (336, 658), (312, 682), (296, 702), (298, 718), (312, 727), (336, 728)])
        def go():
            pen.ink(base, h.line); pen.fill(base, h.deep)
            L3.draw(pen, h, -.45, (.3, .5), seed=9)
            R3.draw(pen, h, -.12, (.86, .62), seed=4, hotw=.34, ends=(.2, 0))
            R2.draw(pen, h, -.08, (.4, .74), seed=5, hotw=.5, ends=(.3, 0))
            L2.draw(pen, h, -.06, (.36, .55), rim=1, seed=6, hotw=.36, ends=(.12, 0), side=.18)
        pen.two(go)
        if pen.phase == 'line': return
        with pen.clip(R3.outline()):      # the head throws a shadow on the hair behind it
            pen.fill(oval(*w((690, 440)), 118, 190), h.deep, .78, 26)
        with pen.clip(L2.outline()): pen.fill(oval(*w((420, 560)), 82, 150), h.deep, .6, 26)
        pen.fill(curve([w(q) for q in [(222, 500), (209, 525), (208, 555), (220, 580), (242, 597), (230, 573), (221, 548), (219, 522)]]), h.line, .95)

    def hair_side(s, pen):
        """Over the ear, behind the face line."""
        w = s.warp(.35); S = lambda *g: Sheet(g, w); h = HAIR
        back = curve([w(q) for q in [(500, 250), (420, 340), (370, 430), (400, 520), (470, 545), (540, 530), (520, 400)]])
        S([(500, 290), (452, 345), (400, 385), (384, 420), (404, 470), (430, 520)], [(505, 300), (478, 360), (440, 390), (418, 430), (424, 480), (450, 530)]).draw(pen, h, -.6, (.3, .4), seed=3, ink=False)

    def hair_front(s, pen):
        w = s.warp(.35); S = lambda *g: Sheet(g, w); h = HAIR
        A = S([(549, 224), (480, 222), (420, 228), (366, 234), (322, 256), (286, 292), (268, 345), (274, 395), (292, 430), (304, 452)],
              [(549, 225), (495, 234), (445, 247), (390, 267), (346, 297), (316, 337), (306, 377), (312, 418), (330, 452)],
              [(549, 226), (508, 250), (482, 292), (440, 328), (392, 346), (352, 366), (334, 398), (334, 430), (352, 462)])
        Bw = S([(549, 226), (502, 258), (480, 303), (432, 336), (382, 349), (346, 370), (328, 402), (333, 437), (352, 463), (361, 485), (352, 499), (335, 497), (325, 482), (322, 463)],
               [(545, 228), (506, 250), (490, 300), (462, 338), (412, 360), (368, 380), (350, 408), (354, 436), (376, 462), (392, 490), (382, 516), (350, 522), (320, 512), (308, 490), (322, 463)],
               [(540, 226), (505, 240), (494, 282), (488, 325), (468, 352), (430, 370), (392, 387), (372, 408), (372, 432), (392, 458), (416, 482), (420, 510), (400, 535), (360, 545), (325, 535), (301, 511), (296, 487), (307, 468), (322, 463)])
        side = S([(494, 322), (470, 358), (452, 392), (462, 414), (480, 428), (498, 431), (509, 418)], [(493, 300), (482, 345), (481, 385), (492, 409), (502, 418), (509, 418)])
        bump = S([(450, 112), (398, 134), (366, 170), (361, 205), (374, 230), (400, 238), (432, 234), (470, 224), (510, 224)],
                 [(452, 112), (412, 140), (394, 175), (394, 205), (408, 222), (434, 226), (475, 221), (520, 224)],
                 [(456, 112), (436, 138), (427, 170), (434, 196), (455, 213), (490, 220), (520, 222), (549, 224)])
        pomp = S([(450, 112), (433, 140), (426, 170), (433, 195), (455, 213), (490, 220), (549, 224)],
                 [(500, 83), (470, 110), (460, 150), (470, 188), (500, 210), (530, 219), (549, 224)],
                 [(545, 71), (507, 100), (494, 145), (502, 185), (522, 208), (538, 218), (550, 224)],
                 [(592, 66), (550, 95), (534, 138), (534, 175), (540, 200), (546, 214), (552, 224)])
        arch = S([(552, 224), (538, 195), (540, 155), (562, 130), (605, 120), (642, 134), (668, 170)],
                 [(572, 224), (562, 195), (572, 165), (605, 148), (642, 154), (674, 192)],
                 [(588, 224), (588, 200), (605, 180), (640, 176), (680, 214)],
                 [(592, 222), (606, 214), (625, 211), (652, 217), (684, 240)])
        low = S([(560, 90), (604, 92), (654, 108), (690, 150), (704, 202), (728, 252), (768, 288), (808, 296), (838, 288), (857, 262), (862, 246)],
                [(540, 122), (600, 108), (648, 124), (678, 163), (690, 212), (708, 258), (748, 303), (800, 330), (845, 324), (870, 298), (868, 268), (858, 247)],
                [(533, 152), (560, 128), (605, 120), (645, 136), (668, 170), (678, 215), (690, 252), (720, 292), (765, 335), (810, 356), (852, 352), (886, 325), (898, 290), (884, 258), (858, 243)])
        top = S([(590, 66), (640, 69), (700, 92), (738, 130), (751, 175), (753, 205), (770, 235), (800, 249), (824, 238), (835, 220), (820, 204)],
                [(570, 80), (630, 88), (684, 115), (715, 160), (724, 205), (746, 248), (788, 274), (825, 268), (845, 246), (846, 222), (820, 204)],
                [(552, 98), (600, 98), (650, 113), (686, 155), (698, 205), (723, 254), (766, 288), (806, 296), (838, 283), (856, 255), (850, 218), (820, 204)])
        def go():
            A.draw(pen, h, 0, (.6, .24), rim=1, seed=11, hotw=.45, ends=(.05, .1), side=.08)
            Bw.draw(pen, h, 0, (.45, .3), rim=.35, seed=12, hotw=.5, side=.12, locks=4)
            side.draw(pen, h, -.15, (.6, .5), seed=13, lw=5)
            arch.draw(pen, h, -.55, (.2, .5), seed=14, lw=5, ends=(.2, .12))
            pomp.draw(pen, h, 0, (.55, .3), rim=0, seed=16, hotw=.6, ends=(0, .28), locks=7)
            bump.draw(pen, h, -.05, (.5, .4), rim=.9, seed=15, lw=5, ends=(0, .3), locks=4)
            low.draw(pen, h, 0, (.3, .5), seed=17, hotw=.5, side=.12, locks=4, ends=(.12, 0))
            top.draw(pen, h, .0, (.6, .36), seed=18, hotw=.55, locks=5)
        pen.two(go)
        if pen.phase == 'line': return
        for sh, sd in ((pomp, .02),):
            pen.fill(sh.strand(sd, .012, .02, .97), h.line, .9)
        for g in (A.g[2], bump.g[2], arch.g[0], Bw.g[0][:30], bump.g[0][24:]): pen.brush(g, 6.5, h.line, .95, peak=.4)
        pen.brush(top.g[2][8:], 5, h.dark, .9)
        pen.fill(top.strand(.03, .03, .0, .3), h.rim, .7, 1); pen.fill(pomp.strand(.62, .02, .02, .4), h.rim, .7, 1); pen.fill(pomp.strand(.12, .035, .02, .5), h.rim, .75, 1)

    # face -----------------------------------------------------------------
    def face_base(s, pen):
        m = SKIN
        ear = curve([(505, 440), (482, 420), (456, 411), (432, 413), (418, 435), (421, 460), (438, 478), (462, 484), (490, 478), (505, 470)])
        f = curve([(500, 300), (505, 260), (522, 238), (550, 218), (610, 205), (660, 212), (690, 250), (712, 285), (730, 320), (736, 358), (752, 385), (754, 415), (742, 448), (716, 482), (680, 502), (640, 508), (590, 504), (545, 493), (512, 476), (500, 440), (485, 390), (484, 345)])
        def go():
            pen.form(ear, m, 9, 3, .3, lw=6); pen.form(f, m, 26, 0, .5, soft=20, sa=.8, lw=6)
        pen.two(go)
        if pen.phase == 'line': return
        pen.fill(curve([(434, 425), (452, 424), (468, 437), (467, 447), (476, 455), (468, 460), (454, 456), (444, 458), (434, 447)]), '#cf5f43', .55, 1.5)
        pen.fill(curve([(449, 439), (460, 434), (468, 442), (466, 449), (476, 456), (466, 460), (454, 455)]), '#a63f2c', .9, .8)
        pen.line(curve([(430, 452), (430, 432), (444, 423), (460, 427), (470, 438)], False), '#c0563c', 3, .8, .6)
        with pen.clip(f):
            pen.glow(500, 330, 26, 80, m.dark, .5); pen.glow(505, 450, 40, 60, m.dark, .55)
            pen.fill(curve([(540, 230), (590, 224), (625, 214), (655, 222), (680, 262), (712, 318), (760, 300), (700, 190), (560, 190)]), '#d4694a', .75, 6)
            pen.fill(curve([(495, 340), (502, 280), (520, 245), (548, 226), (530, 215), (480, 270)]), '#e07a58', .8, 5)
            pen.glow(545, 432, 52, 36, '#ff7560', .9); pen.glow(733, 404, 34, 36, '#ff7560', .85)
            pen.glow(620, 270, 70, 50, '#ffd9b0', .5)
        ball = curve([(501, 440), (482, 422), (470, 416), (480, 480), (512, 478)])
        # earring
        o = oval(482, 480, 15, 15); pen.line(o, '#2a0f06', 9); pen.fill(o, '#f2a021'); pen.edge(o, '#a45a08', -4, -5, 3, .9); pen.glow(482, 476, 9, 9, '#fff6b8', 1)
        pen.fill(oval(482, 475, 5, 5.5), '#fff7c4', .95, 1)

    def features(s, pen):
        if pen.phase == 'line': return
        e = s.face; ey = dict(mode=e, lash=14, rim=7, cols=('#1c0813', '#4a1a3e', '#a04c86'), pupil=(.56, .66))
        BR = '#6b3116'
        if e in ('happy', 'angry'):
            for q, w in (([(511, 350), (528, 330), (555, 321), (580, 328), (593, 340)], 3.6), ([(669, 322), (675, 302), (690, 293), (708, 298)], 3.2)): pen.brush(q, w, '#a5432c', .9)
        eye(pen, (562, 374), 41, 37, (30, 34), (5, 3), 0, nose=1, **ey)
        eye(pen, (699, 346), 25, 34, (20, 31), (-5, 1), -7, nose=-1, **ey)
        brow(pen, [(499, 328), (512, 306), (535, 290), (558, 287), (576, 293)], 19, BR, e, 1)
        brow(pen, [(706, 270), (697, 263), (684, 261), (672, 265), (664, 278)], 17, BR, e, -1)
        pen.fill(oval(668, 390, 14, 12), '#ffa880'); pen.edge(oval(668, 390, 14, 12), '#d0583c', -4, -5, 4, .85); pen.glow(669, 385, 8, 5, '#fff0e0', .95)
        mouth(pen, e, (656, 440))
        for x, y in ((545, 421), (730, 384)): pen.fill(oval(x, y, 4.5, 3, -15), '#ffd2bd', .9)
        if e == 'hurt': 
            d = curve([(745, 330), (752, 346), (745, 356), (738, 346)]); pen.line(d, '#2a5d80', 3); pen.fill(d, '#bfe8ff')

    # clothes --------------------------------------------------------------
    def leg(s, near):
        a, b, c = (s.on, s.kn, s.an) if near else (s.of, s.kf, s.af)
        r = [(0, 44), (.18, 60), (.34, 53), (.49, 46), (.61, 52), (.72, 46), (.88, 44), (1, 42)] if near else [(0, 56), (.16, 56), (.34, 47), (.49, 41), (.62, 47), (.74, 43), (.88, 43), (1, 41)]
        o = [(0, 0), (.18, -7), (.32, -4), (.49, -5), (.62, -13), (.74, -10), (.9, -6), (1, 0)] if near else [(0, 0), (.4, 0), (.5, 2), (.62, -5), (.8, -4), (1, 0)]
        return Limb(a, b, c, r, o)

    def draw_leg(s, pen, near, t0=0.0, t1=1.0, boot=True):
        L = s.leg(near); P_ = LEG if near else LEG.far(.12); B = BOOT if near else BOOT.far(.12); So = SOLE if near else SOLE.far(.12)
        CU, CL = .735, .865
        def go():
            pant = L.path(t0, min(t1, CU + .02), cap1=t1 < CU)
            pen.ink(pant, P_.line)
            shaft = L.path(CU + .02, 1.0, cap0=False) if t1 > .9 else None
            if boot: s.draw_foot(pen, near, shaft)
            elif shaft: pen.form(shaft, B, 15, 6, .3)
            if pen.phase != 'line':
                pen.form(pant, P_, 20, 8, .3, ink=False, sa=1)
                with pen.clip(pant):
                    if t0 < .4:
                        pen.line(poly(L.along(-.62, .3, .74), False), P_.line, 2.6, .75)
                        kx = L.pt(.46, .3); pen.fill(L.band(.1, .44, -.25, .5), P_.light, .55, 9); pen.fill(L.band(.55, .7, -.35, .35), P_.light, .35, 9); pen.glow(*kx, 19, 15, P_.rim, .38); pen.fill(curve([L.pt(.5, -.12), L.pt(.545, .02), L.pt(.56, .3), L.pt(.5, .85), L.pt(.585, .45), L.pt(.59, .1)]), P_.dark, .8, 2.5)
                        pen.brush([L.pt(.485, -1.0), L.pt(.49, -.7), L.pt(.52, -.45)], 7, P_.rim, .65, .8)
                    if L.fold > 40:     # the back of the knee folds
                        pen.brush([L.pt(.5, -1.0), L.pt(.5, -.35), L.pt(.49, .1)], 8, P_.line, .9)
                        pen.fill(oval(*L.pt(.5, -.8), 34, 34), P_.dark, .75, 10)
                    pen.fill(L.band(CU - .035, CU + .02, pad=6), P_.dark, .6, 5)
                if t0 < .1: s.pocket(pen, L, P_, near)
            if shaft:
                with pen.clip(shaft): pen.fill(L.band(CL - .03, CL + .035, pad=8), B.dark, .9, 5)
                s.on_shaft(pen, L, near)
                cuff = soften(L.band(CU, CL, pad=12, bow=-.008, bow1=.016), 7); m2 = CUF if near else CUF.far(.12)
                pen.form(cuff, m2, 14, 7, .35)
                if pen.phase != 'line':
                    pen.line(poly(L.across(CU + .014, -.008, pad=9), False), m2.rim, 3, .75, .5)
                    pen.line(poly(L.across(CL - .012, .014, pad=9), False), m2.dark, 3, .8, .5); s.on_cuff(pen, L, near, cuff)
                f = lambda t, v: L.pt(t, v, 1 + 12 / L.r(t)); v0, v1 = (-.22, .72) if near and s.p.get('front') else (.08, .92)
                m = .5 * (CU + CL)
                plate(pen, [f(m - .05, v0), f(m - .047, v1), f(m + .053, v1), f(m + .055, v0)], hole=[f(m - .02, lerp(v0, v1, .26)), f(m - .018, lerp(v0, v1, .74)), f(m + .022, lerp(v0, v1, .74)), f(m + .024, lerp(v0, v1, .26))], inside=B.dark, m=BKL)
                for t in (.89, .933):
                    w0, w1 = (-.38, .5) if near and s.p.get('front') else (.1, .98)
                    z = .004 if near and s.p.get('front') else -.012; plate(pen, [L.pt(t - .014, w0), L.pt(t - .014 + z, w1), L.pt(t + .014 + z, w1), L.pt(t + .014, w0)], BKL, lw=3.5, r=4)
        pen.two(go)

    def on_shaft(s, pen, L, near): pass
    def on_cuff(s, pen, L, near, cuff): pass

    def draw_foot(s, pen, near, shaft=None):
        B, So = (BOOT, SOLE) if near else (BOOT.far(.12), SOLE.far(.12)); foot = s.p['near_leg' if near else 'far_leg'][2]
        if near and s.p.get('front'): foot_front(pen, s.an, foot, B, So, shaft=shaft, toem=TOE)
        else: foot_side(pen, s.an if near else s.af, foot, B, So, shaft=shaft, toem=TOE and (TOE if near else TOE.far(.12)))

    def pocket(s, pen, L, m, near):
        if not near: return
        q = rpoly([L.pt(.15, -1.1), L.pt(.15, .0), L.pt(.385, -.02), L.pt(.40, -.98)], 14)
        pen.line(q, m.line, 6); pen.fill(q, blend(m.mid, m.dark, .45)); pen.edge(q, m.rim, 7, 0, 1, .9); pen.edge(q, m.light, -4, -4, 1, .8)
        fl = rpoly([L.pt(.12, -1.12), L.pt(.12, .1), L.pt(.215, .08), L.pt(.235, -1.1)], 10)
        pen.line(fl, m.line, 6); pen.fill(fl, m.mid); pen.edge(fl, m.dark, 0, -9, 4, .8); pen.edge(fl, m.light, -4, -4, 1, .8); pen.edge(fl, m.rim, 6, 2, 1, .6)

    def arm(s, near):
        k = 1 if near else .88
        return Limb(*((s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf)), [(t, r * k) for t, r in ARM_R])

    def draw_arm(s, pen, near, t0=0.0, t1=1.0, hand=True):
        a, b, c = (s.sn, s.en, s.wn) if near else (s.sf, s.ef, s.wf); ang = s.p['near_arm' if near else 'far_arm'][1]
        k = 1 if near else .88
        L = s.arm(near); m = PUR if near else PUR.far(.12); pk = PINK if near else PINK.far(.15); sk = SKIN
        C0, C1 = .72, 1.03
        def go():
            if hand and t1 >= 1: s.draw_hand(pen, near, c, ang, sk)
            sl = L.path(t0, min(t1, C0 + .03), cap1=t1 < C0)
            pen.form(sl, m, 19, 8 if near else 5, .3, sa=1)
            if pen.phase != 'line':
                with pen.clip(sl):
                    if t0 < .1: s.shoulder(pen, L, m, near)
                    if t0 < .45 and t1 > .55:
                        f = clamp(abs(L.fold) / 90, .25, 1)
                        pen.brush([L.pt(.47, -.95), L.pt(.50, -.2), L.pt(.56, .55), L.pt(.6, .95)], 6, m.dark, .95); pen.brush([L.pt(.44, .95), L.pt(.5, .35), L.pt(.49, -.2)], 5 + 4 * f, m.dark, .9)
                        pen.brush([L.pt(.49, -.9), L.pt(.525, -.2), L.pt(.58, .5)], 5, m.rim, .5, 1)
                    pen.fill(L.band(C0 - .07, C0 + .03, pad=5), m.dark, .7, 4)
            if t1 >= 1:
                s.cuff(pen, L, near, C0, C1)
        pen.two(go)

    def shoulder(s, pen, L, m, near):
        if not near: return
        z = -.82 + .62 * clamp(abs(s.p['near_arm'][0] + 26) / 70); q = curve([L.pt(.10, z - .1), L.pt(.115, z + .45), L.pt(.18, z + .52), L.pt(.25, z + .2), L.pt(.28, z - .3), L.pt(.23, z - .55), L.pt(.14, z - .5)])
        pen.fill(q, blend(PINK.dark, m.mid, .35)); pen.line(q, PINK.light, 5)

    def cuff(s, pen, L, near, C0, C1):
        k = 1 if near else .88; m = PUR if near else PUR.far(.12); pk = PINK if near else PINK.far(.15)
        cu = soften(L.band(C0, C1, pad=10 * k, bow=-.03, bow1=.02), 7)
        pen.form(cu, m, 15, 8 if near else 5, .35)
        st = both(cu, L.band(C0 - .04, C0 + .085, pad=12 * k, bow=-.03))
        pen.fill(st, pk.mid); pen.line(poly(L.across(C0 + .085, -.03, pad=9 * k), False), m.line, 3.5)
        if pen.phase != 'line':
            with pen.clip(st): pen.edge(cu, pk.dark, -18, -6, 9, .9); pen.edge(cu, pk.rim, 7, 3, 1, .8); pen.fill(L.band(C0, C0 + .1, .35, .5, pad=9), pk.rim, .7, 1)
            pen.line(poly(L.across(C1 - .04, .015, pad=8 * k), False), m.dark, 3, .7, .4); pen.line(poly(L.across(C1 - .022, .017, pad=8 * k), False), m.light, 2.5, .8, .4)

    def pelvis(s, pen):
        m = HIP; t = s.T
        q = curve([t((560, 720)), t((716, 720)), t((728, 800)), add(s.of, (52, 20)), add(s.of, (0, 40)), add(mixp(s.on, s.of, .5), (-4, 28)), add(s.on, (0, 40)), add(s.on, (-54, 16)), t((550, 800))])
        pen.form(q, m, 14, 0, .2)
        if pen.phase != 'line':
            c = mixp(s.on, s.of, .5); pen.brush([t((664, 740)), t((666, 800)), add(c, (20, 14))], 4, m.line, .8); pen.brush([add(c, (0, 34)), add(c, (22, 22)), add(c, (54, -14))], 4.5, m.line, .8)

    def skirt_warp(s, which):
        """Moves a point of the skirt the way the thighs push it."""
        b, f = s.swing(); d = b if which == 'back' else f
        o = (562, 735) if which == 'back' else (708, 740)
        def w(q):
            u = clamp((q[1] - 735) / 120) ** .8
            x, y = turn(q, -d * u * (1 if which == 'back' else clamp((q[0] - 670) / 60, .35, 1)), o); return (x, y)
        return w

    def skirt(s, pen, which):
        w = s.skirt_warp(which)
        if which == 'back':
            p = [(560, 712, 0), (541, 760), (516, 802), (497, 833, 0), (530, 846), (580, 862), (636, 873, 0), (641, 800), (643, 712, 0)]
            pk = [(560, 712, 0), (540, 760), (516, 802), (497, 833, 0), (530, 846), (600, 865, 0), (616, 800), (628, 712, 0)]
        else:
            p = [(690, 712, 0), (692, 800), (696, 873, 0), (728, 866), (757, 850, 0), (744, 800), (718, 712, 0)]
            pk = [(703, 712, 0), (710, 800), (720, 868, 0), (740, 861), (757, 850, 0), (744, 800), (718, 712, 0)]
        W_ = lambda pts: curve([(*w(q), 0) if len(q) > 2 else w(q) for q in pts])
        pp, kk = W_(p), W_(pk)
        pen.form(pp, PUR, 10, 5, .3)
        if pen.phase == 'line': return
        with pen.clip(pp):
            pen.fill(kk, PINK.mid)
            with pen.clip(kk):
                sh = W_([(556, 728), (500, 835), (545, 850), (575, 790), (625, 728)] if which == 'back' else [(690, 720), (722, 720), (735, 775), (712, 800)])
                pen.fill(sh, PINK.dark, .95, 3); pen.edge(kk, PINK.rim, 5, 0, 1, .55)
            pen.line(kk, PUR.line, 3.5); hem = [w(q) for q in ([(506, 822), (545, 836), (632, 860)] if which == 'back' else [(697, 860), (728, 853), (752, 840)])]
            pen.line(curve(hem, False), PINK.rim, 2.5, .75); pen.fill(W_([(550, 722), (640, 722), (640, 744), (550, 744)] if which == 'back' else [(690, 722), (724, 722), (728, 746), (690, 746)]), PUR.line, .55, 4)

    def hem_shadow(s, pen, which=(False, True)):
        """The skirt darkens the top of the thighs."""
        for near in which:
            L = s.leg(near); m = LEG
            with pen.clip(L.path(0, .4)): pen.fill(L.band(-.1, .135 if near else .16, pad=12, bow=.02), m.dark, .85, 7)

    def chest(s, pen):
        t = curve([(545, 545, 0), (600, 540), (665, 548, 0), (704, 572), (724, 606), (734, 636), (722, 664), (713, 692, 0), (714, 736), (560, 738, 0), (548, 690), (528, 640), (528, 590)])
        def go():
            pen.form(t, PUR, 20, 0, .3)
            if pen.phase == 'line': return
            with pen.clip(t):
                cup = curve([(608, 606), (640, 610), (668, 626), (679, 645), (677, 700), (630, 692), (626, 640)]); pen.fill(cup, PURD.mid); pen.edge(cup, PURD.dark, -6, -14, 14, .95); pen.edge(cup, PUR.mid, 0, 14, 12, .7)
                pen.line(curve([(608, 606), (622, 630), (629, 660), (631, 700)], False), PUR.line, 4); pen.line(curve([(604, 610), (617, 632), (624, 662), (626, 696)], False), PUR.light, 3, .8)
                left = curve([(598, 545, 0), (640, 575), (681, 606, 0), (690, 640), (686, 700, 0), (674, 700, 0), (679, 655), (670, 632), (650, 618), (609, 606, 0)])
                right = curve([(664, 545, 0), (690, 565), (712, 590), (722, 618), (710, 650), (701, 700, 0), (686, 700, 0), (690, 640), (682, 606, 0), (678, 575)])
                for q in (left, right):
                    pen.line(q, PINK.line, 7); pen.fill(q, PINK.mid); pen.edge(q, PINK.dark, -4, -16, 16, .9); pen.edge(q, PINK.rim, 4, 5, 1.5, .7)
                pen.fill(curve([(684, 648), (715, 620), (712, 700), (684, 700)]), PINK.dark, .8, 8); pen.line(poly([(690, 640), (686, 700)], False), PINK.line, 4)
                pen.brush([(707, 575), (727, 612), (722, 650), (708, 690)], 10, PUR.light, .9, 1); pen.brush([(700, 572), (722, 612), (714, 650), (703, 690)], 5, PUR.line, .95)
            s.neck_skin(pen)
        pen.two(go)

    def neck_skin(s, pen):
        neck = curve([(574, 480, 0), (573, 530), (590, 552), (614, 575), (680, 612, 0), (680, 580), (664, 556), (645, 540), (638, 520), (641, 480, 0)])
        pen.line(neck, '#3b0f08', 8); pen.fill(neck, SKIN.mid)
        with pen.clip(neck):
            pen.fill(oval(612, 505, 60, 38), '#c4573c', .85, 9); pen.edge(neck, SKIN.dark, 10, -6, 8, .6); pen.edge(neck, SKIN.dark, -8, 0, 7, .7)
            pen.brush([(645, 545), (642, 556), (650, 566)], 3.5, '#a63f2c', .8)

    def collar(s, pen):
        def go():
            for inn, out in ((None, [(646, 514, 0), (680, 521), (712, 537, 0), (700, 552), (695, 571, 0), (671, 553), (648, 545, 0)]),
                             ([(531, 518, 0), (575, 507, 0), (573, 535, 0), (560, 530)], [(531, 519, 0), (560, 528), (590, 541, 0), (598, 562), (601, 592, 0), (586, 562), (556, 545), (541, 538, 0)])):
                if inn: 
                    q = curve(inn); pen.ink(q, PUR.line, 6); pen.fill(q, PURD.dark)
                q = curve(out); pen.ink(q, PUR.line, 6); pen.fill(q, PUR.mid); pen.edge(q, PUR.dark, -8, 8, 9, .8); pen.edge(q, '#c25fae', 0 if inn else -5, 5 if inn else 4, 1, .9)
        pen.two(go)

    def belt(s, pen):
        b = curve([(556, 690, 0), (600, 697), (660, 698), (719, 688, 0), (721, 728, 0), (660, 737), (600, 737), (553, 728, 0)])
        pen.form(b, BLT, 10, 0, .3, lw=6)
        if pen.phase != 'line':
            pen.line(curve([(558, 698), (600, 704), (660, 705), (716, 696)], False), BLT.rim, 2.5, .8); pen.line(curve([(558, 723), (600, 731), (660, 731), (716, 722)], False), BLT.rim, 2, .5)
            pen.glow(620, 705, 12, 14, BLT.rim, .6)
        plate(pen, [(651, 686), (703, 682), (705, 736), (652, 740)], lw=6, hole=[(666, 698), (692, 696), (693, 725), (666, 728)])
        if pen.phase != 'line': pen.line(poly([(664, 712), (674, 712)], False), GOLD.line, 9); pen.line(poly([(662, 712), (674, 712)], False), GOLD.light, 5)

    # what goes where in the shared draw order --------------------------------
    PACK = dict(w=75, L=170)
    def strap_far(s, pen): strap(pen, [(694, 556), (716, 580), (728, 612), (732, 650)], 9, LEATHER, 5)
    def skirts(s, pen): pen.two(lambda: (s.skirt(pen, 'back'), s.skirt(pen, 'front')))

    def torso_all(s, pen):
        s.chest(pen); s.collar(pen); s.belt(pen)
        s.strap_near(pen, [(478, 584), (500, 560), (530, 549), (562, 557), (586, 588), (590, 635), (572, 680), (546, 706), (512, 726), (460, 734)], 14)

    def head_all(s, pen, part=None):
        if part in (None, 'head'): s.hair_side(pen); s.face_base(pen)
        if part in (None, 'face'): s.features(pen)
        if part in (None, 'front'): s.hair_front(pen)
