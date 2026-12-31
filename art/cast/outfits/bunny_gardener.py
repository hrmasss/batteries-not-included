"""Gardener: flower print hood and ears, green dungarees with a flower on the bib, glove and tools in the pockets."""
from outfits.kit import *
import bunny as B

CRM = Mat('#1d0b05', '#c69c68', '#f4dfb8', '#fdeed2', '#fffaf0')
SHR = Mat('#1d0b05', '#b58c5c', '#ecd0a0', '#f8e4c0', '#fff6e4')
GRN = Mat('#0d1606', '#2c4d10', '#4d7a20', '#689536', '#a8cf74')
LIM = Mat('#141805', '#5f7a1e', '#90a83c', '#abc258', '#dcea9c')
LTH = Mat('#1a0904', '#5c2b14', '#96512c', '#b87248', '#e0a884')
CLO = Mat('#241208', '#c9ad88', '#f4e8d2', '#fdf6e8', '#ffffff')
STEEL = Mat('#1c1a1c', '#6d7078', '#a9adb6', '#d4d8de', '#ffffff'); WOOD = Mat('#2a1004', '#a05418', '#d8823a', '#eea35c', '#ffd2a0')
YARN = '#e8c648'


class Look(dress(B.Bunny, SLV=SHR, BDY=SHR, LEG=GRN, TAN=CRM, STRP=LTH, LIN=Mat(SHR.line, SHR.dark, '#a87c4c', SHR.light, SHR.rim))):
    HIP_MAT = KNEE_MAT = GRN; LEG_LINE = GRN.line
    EXTRA = [dict(name='near_pocket', z=15.5, parent='near_thigh', draw='pocket_near'), dict(name='far_pocket', z=8.5, parent='far_thigh', draw='pocket_far')]

    # hood and ears ---------------------------------------------------------
    def printed(s, pen, c, stems, leaves, flowers, buds=()):
        for q in stems: stem(pen, c(q), 4.6)
        for x, y, d, l in leaves: a, b = c([(x, y), add((x, y), turn((l, 0), d))]); leaf(pen, *a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), l * .92)
        for x, y, d in buds: a, b = c([(x, y), add((x, y), turn((20, 0), d))]); q = curve([(*a, 0), add(mixp(a, b, .6), turn((0, 8), d)), (*b, 0), add(mixp(a, b, .6), turn((0, -8), d))]); pen.line(q, '#9a4a18', 4); pen.fill(q, '#f5a83c')
        for x, y, r, m, n, d in flowers: a = c([(x, y)])[0]; flower(pen, *a, r * .92, m, n, d, '#fcc52e' if m is PETAL else '#f08a3c')

    def ear_cloth(s, pen, n, c, E):
        P, Y = PETAL, SUN
        if n == 'ear_near': s.printed(pen, c, [[(350, 190), (342, 232), (362, 288)], [(284, 318), (250, 340), (214, 396)], [(320, 318), (336, 360), (342, 404)], [(256, 436), (238, 462), (242, 492)], [(396, 128), (430, 122), (450, 140)]],
                                    [(345, 236, -56, 36), (344, 236, -128, 38), (240, 350, -100, 36), (238, 356, -6, 40), (334, 360, -72, 36), (336, 372, 200, 40), (344, 392, -60, 26), (238, 478, -118, 44), (240, 482, -14, 46), (410, 122, 102, 28), (436, 124, 40, 22), (252, 284, -70, 24)],
                                    [(354, 163, 30, P, 5, 10), (302, 289, 42, P, 5, 0), (262, 406, 40, P, 5, 8), (291, 221, 23, Y, 8, 10), (317, 439, 19, Y, 7, 0)], [(366, 264, 96), (352, 320, 80), (212, 364, 110), (520, 170, 60), (534, 204, 64)])
        else: s.printed(pen, c, [[(776, 112), (796, 150), (786, 214)], [(874, 236), (904, 256), (900, 286)], [(664, 88), (690, 74), (708, 88)], [(608, 146), (602, 176), (602, 208)]],
                        [(794, 142, -50, 34), (792, 172, 214, 40), (790, 180, -20, 34), (904, 270, -72, 34), (900, 278, 186, 40), (696, 72, -24, 24), (700, 76, 62, 26), (604, 164, -62, 30), (602, 186, -30, 20)],
                        [(762, 90, 31, P, 5, 0), (857, 212, 42, P, 5, 6), (858, 142, 23, Y, 8, 0)], [(776, 200, 40), (890, 168, 60), (912, 210, 80), (806, 254, 40), (604, 214, 90), (634, 112, 100), (726, 118, 60)])

    def ear_marks(s, pen, c, p, seams): pass

    def hood_cloth(s, pen, hood):
        P, Y = PETAL, SUN
        s.printed(pen, lambda q: q, [[(430, 404), (408, 440), (406, 474)], [(425, 532), (440, 574), (482, 612)], [(500, 288), (530, 284), (556, 270)], [(560, 326), (580, 318), (600, 304)], [(660, 276), (690, 284), (716, 298)], [(462, 440), (466, 460), (470, 470)]],
                  [(408, 446, -40, 42), (406, 456, -118, 34), (448, 588, -78, 42), (450, 590, 196, 36), (432, 562, 206, 26), (516, 288, -26, 36), (566, 324, 176, 24), (584, 314, -36, 30), (680, 282, -34, 30), (700, 290, 20, 26)],
                  [(422, 382, 31, P, 5, 6), (425, 506, 34, P, 5, 0), (573, 281, 27, Y, 6, 0), (634, 268, 24, P, 5, 0), (466, 419, 25, Y, 8, 0)], [(470, 320, -40), (400, 510, 70), (400, 490, 96), (744, 300, 30), (762, 318, 40), (486, 604, 40)])
        pen.edge(hood, CRM.dark, -14, -12, 14, .4)

    def hood_marks(s, pen): pass

    # clothes ---------------------------------------------------------------
    def sleeve(s, pen, L, near, q, f, A):
        m = f(SHR); pen.brush([L.pt(.34, -1), L.pt(.41, -.3), L.pt(.4, .3)], 7, m.dark, .7, 2); pen.brush([L.pt(.46, 1), L.pt(.42, .4), L.pt(.46, -.1)], 6, m.dark, .7, 2); pen.fill(L.band(A - .06, A + .02, pad=8, bow=-.02), m.dark, .8, 5)

    def pant(s, pen, L, near, m, f):
        v = -.72 if near else -.5; stitch(pen, [L.pt(.05, v), L.pt(.3, v - .08), L.pt(.55, v - .06), L.pt(.68, v)], '#8a9a2c', 2.6, 12, .8); pen.brush([L.pt(.56, 1), L.pt(.61, .5), L.pt(.62, -.1)], 11, m.dark, .5, 3); pen.brush([L.pt(.64, -.8), L.pt(.67, -.2), L.pt(.65, .3)], 7, m.dark, .7, 2)

    def over_leg(s, pen, L, near, f):
        m = f(LIM); q = soften(L.band(.70, .80, pad=-3, bow=.012, bow1=.022), 12); pen.form(q, m, 15, 8 if near else 5, .35)
        if pen.phase != 'line':
            with pen.clip(q): pen.line(poly(L.across(.722, .012, pad=-3), False), m.dark, 5, .7, 1); pen.line(poly([L.pt(.705, -.45), L.pt(.79, -.42)], False), m.dark, 3, .8)

    def hip_blend(s, pen, near):
        super().hip_blend(pen, near)
        if s.pose != 'rig' and not near: s.pocket(pen, False)

    def draw_arm(s, pen, near, hand=True, part=None):
        if near and s.pose != 'rig': s.pocket(pen, True)
        super().draw_arm(pen, near, hand, part)

    def pocket_near(s, pen): s.pocket(pen, True)
    def pocket_far(s, pen): s.pocket(pen, False)

    def pocket(s, pen, near):
        """A patch pocket on the thigh with something in it."""
        L = s.leg(near); m = GRN if near else GRN.far(.08); W, H = (50, 78) if near else (38, 84)
        with pen.frame(L.pt(.28, -.04) if near else L.pt(.30, .3), -s.p['near_leg' if near else 'far_leg'][0] - (12 if near else 4)):
            (s.glove if near else s.tools)(pen)
            b = curve([(-W, 0, 0), (W, 0, 0), (W + 1, H * .55), (W * .72, H), (0, H * 1.08), (-W * .72, H), (-W - 1, H * .55)])
            f = curve([(-W - 6, -10, 0), (0, -2), (W + 6, -10, 0), (W + 5, 26), (W * .4, 32), (0, 48), (-W * .4, 32), (-W - 5, 26)])
            def go():
                pen.form(b, m, 12, 0, .3, lw=6)
                if pen.phase != 'line': stitch(pen, [(-W + 9, 20), (-W + 9, H * .55), (-W * .62, H - 9), (0, H * .97), (W * .62, H - 9), (W - 9, H * .55), (W - 9, 20)], YARN, 3, 13); pen.line(curve([(0, 40), (2, H * .9)], False), m.dark, 4, .8)
                pen.form(f, m, 8, 4, .4, lw=6)
                if pen.phase != 'line': stitch(pen, [(-W + 1, -2), (-W + 2, 20), (-W * .4, 24), (0, 40), (W * .4, 24), (W - 2, 20), (W - 1, -2)], YARN, 3, 11)
            pen.two(go); button(pen, 0, 23, 16 if near else 14, SUN, '#7a3c08', 4.5)

    def glove(s, pen):
        m = CLO
        with pen.frame((2, 0), 7):
            def go():
                for x, y, d, l, r in ((-46, -18, -16, 38, 10), (-27, -52, -7, 46, 12.5), (-2, -58, 1, 52, 13), (22, -54, 8, 48, 12.5), (42, -40, 15, 40, 10.5)):
                    with pen.frame((x, y), d):
                        q = rpoly([(-r, 24), (-r, -l), (r, -l), (r, 24)], r * .95); pen.ink(q, m.line, 6)
                        if pen.phase != 'line':
                            pen.line(q, m.line, 5); pen.fill(q, m.mid); pen.edge(q, m.dark, -5, 0, 4, .7)
                            with pen.clip(q): pen.fill(poly([(-20, -l + 22), (0, -l + 27), (20, -l + 22), (20, -80), (-20, -80)]), '#a87434'); pen.fill(poly([(4, -l + 26), (20, -l + 22), (20, -80), (4, -80)]), '#7c5020', .7, 3); pen.line(curve([(-20, -l + 22), (0, -l + 27), (20, -l + 22)], False), '#5a3412', 3)
                p = curve([(-44, 16, 0), (-46, -20), (-36, -56), (0, -64), (36, -56), (48, -30), (42, 16, 0)]); pen.ink(p, m.line, 6)
                if pen.phase != 'line': pen.fill(p, m.mid); pen.edge(p, m.dark, -8, -4, 7, .6)
            pen.two(go); stem(pen, [(-4, 4), (0, -14), (4, -28)], 5); leaf(pen, 0, -14, -152, 26, .5); leaf(pen, 0, -12, -24, 28, .5); leaf(pen, 4, -26, -74, 22, .5)

    def tools(s, pen):
        m = STEEL
        def go():
            for x, d in ((-19, -3), (17, 9)):
                with pen.frame((x, 0), d):
                    if x < 0: q = curve([(0, -98, 0), (18, -76), (21, -46), (20, -38, 0), (-20, -38, 0), (-21, -46), (-18, -76)]); sh = [poly([(0, -52), (0, -16)], False)]
                    else: q = None; sh = [poly([(0, -44), (0, -16)], False), curve([(-20, -92, 0), (-21, -60), (-10, -46), (10, -46), (21, -60), (20, -92, 0)], False), poly([(0, -94), (0, -46)], False)]
                    for c, w_ in ((m.line, 19), (m.mid, 9)):
                        if c == m.mid and pen.phase == 'line': continue
                        for h in sh: pen.line(h, c, w_)
                    if pen.phase != 'line':
                        for h in sh: pen.line(moved(h, -1.5, 0), m.rim, 2.6, .8)
                    if q:
                        pen.ink(q, m.line, 6)
                        if pen.phase != 'line': pen.fill(q, m.mid); pen.fill(curve([(0, -98, 0), (18, -76), (21, -38, 0), (0, -38, 0)]), m.dark, .8, 2); pen.edge(q, m.rim, 4, 2, 1.2, .9); pen.line(poly([(0, -62), (0, -20)], False), m.line, 13); pen.line(poly([(0, -62), (0, -20)], False), m.light, 7)
                    h = rpoly([(-9, -22), (9, -22), (10, 14), (-10, 14)], 4); pen.ink(h, WOOD.line, 6)
                    if pen.phase != 'line': pen.line(h, WOOD.line, 5); pen.fill(h, WOOD.mid); pen.edge(h, WOOD.dark, -6, 0, 3, .8); pen.edge(h, WOOD.rim, 3, 2, 1, .8)
        pen.two(go)

    def front(s, pen):
        with pen.clip(both(curve(s.BODY), poly([(400, 500), (900, 500), (900, 891), (400, 891)]))): s.cloth(pen)

    def cloth(s, pen):
        m = GRN
        sh = curve([(628, 640), (716, 640), (716, 730), (628, 730)]); pen.fill(sh, SHR.mid); pen.edge(sh, SHR.dark, 10, 6, 8, .7); pen.line(curve([(690, 696), (690, 728)], False), SHR.dark, 3.4); pen.line(curve([(706, 694), (706, 728)], False), SHR.dark, 3.4); button(pen, 697, 703, 5.5, SHR, lw=2)
        for q, st in (([(596, 640, 0), (628, 640, 0), (656, 700), (662, 745, 0), (624, 745, 0), (620, 700)], ([(612, 650), (632, 700), (636, 740)], [(626, 648), (646, 700), (651, 740)])), ([(706, 640, 0), (728, 640, 0), (744, 700), (750, 742, 0), (718, 745, 0), (712, 690)], ([(716, 650), (726, 700), (730, 740)],))):
            p = curve(q); pen.line(p, m.line, 9); pen.fill(p, m.mid); pen.edge(p, m.dark, -6, 0, 5, .7); pen.edge(p, m.rim, 4, 0, 1.5, .6)
            for a in st: stitch(pen, a, YARN, 2.8, 7)
        p = curve([(624, 728, 0), (690, 730), (752, 724, 0), (762, 790), (776, 910, 0), (520, 910, 0), (530, 868, 0), (580, 866), (612, 838), (624, 790)]); pen.line(p, m.line, 10); pen.fill(p, m.mid); pen.edge(p, m.dark, -12, 0, 12, .7); pen.edge(p, m.rim, 4, 4, 1.4, .8); pen.fill(curve([(530, 870), (600, 860), (620, 900), (560, 912)]), m.dark, .4, 8)
        stitch(pen, [(634, 740), (690, 742), (744, 738)], YARN, 3, 9); stitch(pen, [(634, 752), (634, 800), (620, 846), (584, 874), (536, 880)], YARN, 3, 16); stitch(pen, [(746, 752), (756, 800), (762, 870)], YARN, 3, 10); pen.line(poly([(696, 868), (694, 892)], False), m.dark, 3.5)
        k = curve([(648, 772, 0), (738, 768, 0), (742, 830), (730, 852), (692, 864), (656, 854), (645, 834)]); pen.line(k, m.line, 9); pen.fill(k, m.light); pen.fill(k, m.mid, .6); pen.edge(k, m.dark, -5, -7, 6, .7); stitch(pen, [(655, 781), (694, 778), (731, 776), (734, 828), (724, 846), (692, 855), (662, 847), (653, 830)], YARN, 3, 16, closed=True)
        stem(pen, [(697, 806), (698, 826), (696, 846)], 6); leaf(pen, 696, 844, -146, 32, .4); leaf(pen, 697, 844, -34, 32, .4); flower(pen, 696, 803, 24)
        for x, y, r in ((643, 740, 21), (737, 737, 18)): button(pen, x, y, r, SUN, '#7a3c08')

    def brooch(s, pen): pass
    def pack_strap(s, pen): s.strap_near(pen, [(498, 712), (516, 676), (548, 657), (578, 672), (595, 716), (593, 774), (570, 824), (532, 852), (440, 874)], 20, LTH, lw=7, stitch=True)
