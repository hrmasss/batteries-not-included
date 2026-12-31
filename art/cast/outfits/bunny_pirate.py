"""Pirate captain: red coat with gold braid and swinging tails, striped hood and ears, the patched trousers."""
from outfits.kit import *
import bunny as B

CRM = Mat('#1d0b05', '#c49666', '#f3d9ae', '#fdebcd', '#fff8ec')
RED = Mat('#1c0507', '#7c0f18', '#b5202a', '#cf3238', '#ff9ca0')
STR = Mat('#5a1018', '#a01f33', '#d23a4c', '#e4586a', '#ffa8b8')
LTH = Mat('#170a05', '#3f2013', '#6b3c26', '#8c563a', '#c08f70')
LACE = Mat('#2a1208', '#c9a98a', '#f2e2cc', '#fdf4e6', '#ffffff')
CLOTH = ('#6d2a22', '#a85a40')


def stripes(pen, shape, bands):
    """Red bands sewn across cream cloth. Each band: its upper edge, then its lower edge, both left to right."""
    for a, b in bands:
        q = curve([(*a[0], 0), *a[1:-1], (*a[-1], 0), (*b[-1], 0), *b[1:-1][::-1], (*b[0], 0)]); pen.fill(q, STR.mid)
        for e in (a, b): seam(pen, e, max(2, round(math.dist(e[0], e[-1]) / 24)), 15, 2.4, cols=CLOTH)
    pen.edge(shape, '#5e1420', -16, -14, 16, .42); pen.edge(shape, '#ffffff', 9, 6, 3, .4)


class Look(dress(B.Bunny, SLV=RED, BDY=RED, LEG=CRM, TAN=CRM, STRP=LTH)):
    skirt = True; SKIRT = [(575, 880), (735, 880)]; ARM_LINE = RED.line; HIP_MAT = KNEE_MAT = CRM

    # hood and ears ---------------------------------------------------------
    def ear_cloth(s, pen, n, c, E):
        near = [([(180, 398), (268, 372), (356, 404)], [(180, 462), (260, 432), (336, 456)]), ([(236, 262), (308, 250), (386, 290)], [(206, 330), (290, 306), (376, 342)]), ([(300, 150), (352, 147), (412, 178)], [(276, 204), (330, 193), (400, 222)]),
                ([(384, 100), (414, 122), (434, 156)], [(470, 108), (460, 130), (452, 162)]), ([(500, 140), (486, 160), (470, 180)], [(524, 178), (506, 192), (482, 208)]), ([(546, 214), (524, 228), (500, 240)], [(556, 268), (534, 268), (508, 270)]), ([(434, 240), (442, 250), (430, 276)], [(474, 262), (464, 276), (452, 296)])]
        far = [([(806, 280), (860, 233), (936, 226)], [(850, 330), (900, 300), (950, 260)]), ([(750, 200), (800, 150), (882, 126)], [(772, 246), (826, 192), (916, 172)]), ([(700, 116), (724, 88), (772, 58)], [(730, 150), (770, 106), (824, 86)]),
               ([(618, 92), (638, 106), (656, 134)], [(702, 48), (674, 78), (672, 108)]), ([(584, 158), (608, 160), (632, 166)], [(584, 204), (606, 205), (630, 205)]), ([(682, 186), (694, 190), (712, 194)], [(666, 212), (680, 218), (696, 226)])]
        stripes(pen, E, [(c(a), c(b)) for a, b in (near if n == 'ear_near' else far)])

    def ear_marks(s, pen, c, p, seams): pass

    def hood_cloth(s, pen, hood):
        stripes(pen, hood, [([(420, 330), (490, 286), (570, 266), (650, 256), (700, 266)], [(384, 408), (440, 372), (530, 330), (620, 288), (700, 274)]), ([(520, 366), (580, 326), (650, 300), (716, 294), (780, 330)], [(530, 400), (600, 350), (660, 330), (720, 330), (800, 372)]), ([(766, 318), (786, 336), (806, 350)], [(776, 360), (796, 368), (822, 374)]),
                            ([(796, 404), (810, 404), (826, 404)], [(796, 450), (810, 450), (830, 450)]), ([(372, 462), (430, 424), (540, 406)], [(374, 512), (430, 474), (530, 462)]), ([(384, 562), (440, 526), (520, 512)], [(420, 606), (470, 574), (540, 560)]), ([(450, 640), (500, 606), (590, 590)], [(500, 660), (560, 650), (620, 640)])])

    def hood_marks(s, pen): pass

    # sleeves ---------------------------------------------------------------
    def sleeve(s, pen, L, near, q, f, A):
        m = f(RED); pen.brush([L.pt(.36, -1), L.pt(.42, -.3), L.pt(.41, .3)], 8, m.dark, .8, 2); pen.brush([L.pt(.47, .9), L.pt(.44, .3), L.pt(.47, -.2)], 6, m.dark, .8, 2); pen.brush([L.pt(.2, -.7), L.pt(.36, -.74), L.pt(.44, -.7)], 7, m.light, .8, 3); pen.fill(L.band(A - .06, A + .02, pad=8, bow=-.02), m.dark, .8, 5)

    def cuff(s, pen, L, near, f, k, A, B):
        n = 9; w = [L.pt(B + (.09 if i % 2 else .055) + .02 * math.sin(math.pi * i / n), -1.32 + 2.64 * i / n, 1) for i in range(n + 1)]
        q = curve([L.pt(B - .06, -1.2), *w, L.pt(B - .06, 1.2)]); m = f(LACE); pen.form(q, m, 9, 4, .3, lw=6)
        if pen.phase != 'line':
            with pen.clip(q):
                for i in range(1, n, 1): a = w[i]; pen.brush([L.pt(B - .02, (-1.2 + 2.4 * i / n) * .96), a], 4, m.dark, .75, .8)
        r = soften(L.band(A - .01, B, pad=17 * k, bow=-.03, bow1=.03), 10); m = f(RED); pen.form(r, m, 15, 9 if near else 5, .4)
        if pen.phase == 'line': return
        with pen.clip(r):
            for t, b in ((A + .022, -.028), (B - .03, .028)): trim(pen, L.across(t, b, pad=20 * k), 10 * k)
        x, y = L.pt((A + B) / 2 + .005, -.35 if near else .55); button(pen, x, y, 14 * k, lw=4)
        a = L.pt((A + B) / 2 + .005, .25 if near else -.2); pen.brush([a, add(a, (16, 6))], 3.4, GOLD.dark, .9)

    def draw_arm(s, pen, near, hand=True, part=None):
        super().draw_arm(pen, near, hand, part)
        L = s.arm(near); z = (-.05 + .3 * clamp(abs(s.p['near_arm'][0] + 21) / 80)) if near else .25; c = L.pt(-.01, z) if near else L.pt(.02, .7); g = GOLD if near else GOLD.far(.1); k = 1 if near else .84
        with pen.frame(c, -s.p['near_arm' if near else 'far_arm'][0] * (.55 if near else .9) - (8 if near else -14)):
            n = 9; W = 46 * k
            def fringe():
                for i in range(n):
                    u = -1 + 2 * i / (n - 1); x = u * W * .96; y = 6 + 8 * (1 - u * u); l = 32 * k; q = rpoly([(x - 5.6 * k, y), (x + 5.6 * k, y), (x * 1.13 + 6 * k, y + l), (x * 1.13 - 6 * k, y + l)], 5); pen.ink(q, g.line, 5)
                    if pen.phase != 'line': pen.line(q, g.line, 4); pen.fill(q, g.mid); pen.edge(q, g.dark, -4, -6, 2, .8); pen.edge(q, g.rim, 2.5, 0, .8, .8)
                d = curve([(-W * 1.08, 12), (-W * .94, -8), (-W * .5, -25), (0, -30), (W * .5, -25), (W * .94, -8), (W * 1.08, 12), (W * .6, 21), (0, 25), (-W * .6, 21)]); pen.ink(d, g.line, 6)
                if pen.phase != 'line':
                    pen.fill(d, g.mid); pen.edge(d, g.dark, -5, -8, 6, .8); pen.edge(d, g.rim, 4, 4, 1.5, .9); pen.line(curve([(-W, 2), (-W * .5, 10), (0, 13), (W * .5, 10), (W, 2)], False), g.dark, 4, .95); pen.line(curve([(-W, 5), (-W * .5, 13), (0, 16), (W * .5, 13), (W, 5)], False), g.rim, 2.4, .9)
                    pen.line(oval(0, -10, W * .58, 11), g.dark, 3, .6)
            pen.two(fringe)

    def pant(s, pen, L, near, m, f):
        if near: seam(pen, [L.pt(.44, -.42), L.pt(.52, -.62), L.pt(.62, -.72), L.pt(.76, -.52)], 3, 26, 3.4); pen.brush([L.pt(.56, 1), L.pt(.61, .5), L.pt(.62, -.1)], 13, m.dark, .5, 4)
        else: super().pant(pen, L, near, m, f)

    # coat ------------------------------------------------------------------
    def skirt_warp(s, which):
        b, f = s.swing(); d = b if which == 'back' else f; o = s.SKIRT[0 if which == 'back' else 1]
        return lambda q: turn(q[:2], -d * .8 * clamp((q[1] - 880) / 190) ** .8, o)

    def skirts(s, pen): pen.two(lambda: (s.skirt(pen, 'back'), s.skirt(pen, 'front')))

    def skirt(s, pen, which):
        w = s.skirt_warp(which); m = RED; W_ = lambda q: [(*w(p), 0) if len(p) > 2 else w(p) for p in q]
        if which == 'back':
            tail = curve(W_([(660, 860, 0), (742, 860, 0), (724, 960, 0), (700, 956), (672, 962, 0)])); pen.form(tail, LACE, 8, 3, .3, lw=6); fl = W_([(630, 860, 0), (704, 870, 0), (686, 930), (655, 986, 0), (636, 986), (610, 978, 0)]); q = curve(fl); pen.form(q, m, 10, 0, .3, lw=6)
            if pen.phase != 'line':
                pen.brush([w((698, 890)), w((699, 950))], 4, LACE.dark, .8, 1)
                with pen.clip(q): pen.fill(curve(W_([(600, 850), (720, 850), (710, 892), (610, 900)])), m.dark, .8, 6); trim(pen, W_([(698, 866, 0), (680, 930), (652, 980, 0), (610, 974, 0)]), 11)
            P = [(545, 840, 0), (528, 890), (490, 950), (440, 1016), (399, 1066, 0), (470, 1068), (520, 1077), (573, 1090, 0), (606, 1020), (634, 940), (652, 840, 0)]; inn = [(399, 1066, 0), (422, 1094), (450, 1086), (480, 1068, 0)]
            edge = [(399, 1062, 0), (470, 1064), (520, 1073), (571, 1086, 0), (603, 1020), (630, 940), (648, 840, 0)]
        else:
            P = [(696, 840, 0), (712, 900), (736, 1000), (762, 1086, 0), (786, 1062), (826, 1050, 0), (816, 1000), (798, 940), (780, 890), (772, 840, 0)]; inn = [(762, 1080, 0), (768, 1112), (800, 1098), (826, 1052, 0)]
            edge = [(700, 840, 0), (716, 900), (740, 1000), (764, 1082, 0), (788, 1060), (824, 1048, 0)]
        i = curve(W_(inn)); pen.form(i, Mat(m.line, '#4c0a10', '#74131a', '#8c1c22', m.rim), 8, 0, .2); p = curve(W_(P)); pen.form(p, m, 18, 9 if which == 'back' else 0, .3)
        if pen.phase == 'line': return
        with pen.clip(p):
            pen.fill(curve(W_([(480, 840), (800, 840), (800, 878), (480, 884)])), m.dark, .3, 6)
            for f in ([(600, 880), (590, 940), (572, 1000)], [(560, 890), (530, 950), (498, 1000)]) if which == 'back' else ([(752, 880), (764, 930), (770, 960)],): pen.brush([w(q) for q in f], 9, m.dark, .5, 3)
            trim(pen, W_(edge), 13)
        g = lambda pts, k=7: pen.brush([w(q) for q in pts], k, GOLD.mid)
        def gold(fn):
            for c, e in ((GOLD.line, 5), (GOLD.mid, 0)): fn(c, e)
        c0, k = ((556, 966), 1) if which == 'back' else ((757, 966), .74)
        def sword(d, sgn):
            c = w(c0); a = lambda x, y: add(c, turn((x * k, y * k), 0))
            bl = curve([a(-sgn * 30, 26), a(sgn * 8, -6), a(sgn * 34, -40), a(sgn * 38, -46), a(sgn * 38, -30), a(sgn * 16, 4), a(-sgn * 24, 34)]); pen.line(bl, GOLD.line, 5); pen.fill(bl, GOLD.mid); pen.edge(bl, GOLD.rim, 2, 2, .8, .8)
            for q, wd in ((poly([a(-sgn * 26, 30), a(-sgn * 40, 41)], False), 8), (poly([a(-sgn * 34, 20), a(-sgn * 18, 42)], False), 6)): pen.line(q, GOLD.line, wd + 5); pen.line(q, GOLD.mid, wd)
            e = oval(*a(-sgn * 43, 43), 5.5, 5.5); pen.line(e, GOLD.line, 5); pen.fill(e, GOLD.mid)
        sword(0, 1); sword(0, -1)
        S_ = [[(462, 1034), (478, 1040), (496, 1026), (506, 1020), (510, 1034), (524, 1046), (546, 1044), (556, 1030), (548, 1016), (532, 1018), (530, 1032)], [(484, 1022), (500, 1032), (512, 1044)]] if which == 'back' else [[(766, 1036), (778, 1040), (786, 1026), (778, 1014), (768, 1020), (770, 1030)], [(786, 1010), (800, 1018), (794, 1032), (808, 1034)]]
        for q in S_: v = curve([w(z) for z in q], False); pen.line(v, GOLD.line, 8.5); pen.line(v, GOLD.mid, 4.5)

    def front(s, pen):
        with pen.clip(both(curve(s.BODY), poly([(400, 500), (900, 500), (900, 891), (400, 891)]))): s.cloth(pen)

    def cloth(s, pen):
        m = RED; L_ = LACE
        sh = curve([(630, 640, 0), (716, 640, 0), (738, 760), (740, 900, 0), (648, 900, 0), (664, 780)]); pen.fill(sh, L_.mid); pen.edge(sh, L_.dark, 14, 4, 8, .8); pen.edge(sh, L_.dark, -8, 0, 6, .7); pen.line(curve([(700, 740), (702, 800), (698, 850)], False), L_.dark, 3.5, .9)
        b = curve([(630, 838, 0), (700, 846), (756, 836, 0), (756, 872, 0), (700, 880), (630, 874, 0)]); pen.line(b, LTH.line, 10); pen.fill(b, LTH.mid); pen.edge(b, LTH.dark, 0, -9, 6, .8); pen.edge(b, LTH.rim, 0, 3, 1, .6); pen.fill(oval(662, 858, 3.4, 4), LTH.line)
        for q, t in (([(530, 640, 0), (600, 640, 0), (656, 694), (674, 730), (676, 770), (664, 820), (650, 860), (640, 910, 0), (520, 910, 0), (536, 780)], [(620, 660), (656, 694), (674, 730), (676, 770), (664, 820), (650, 860), (640, 910)]), ([(712, 650, 0), (770, 650, 0), (790, 760), (790, 910, 0), (752, 910, 0), (738, 840), (730, 760), (714, 700)], [(714, 700), (728, 750), (734, 820), (744, 870), (754, 910)])):
            p = curve(q); pen.line(p, m.line, 9); pen.fill(p, m.mid); pen.edge(p, m.dark, -14, -4, 10, .6); pen.fill(curve([(500, 640), (600, 660), (624, 750), (600, 812), (560, 836), (480, 840)]) if q[0][0] < 600 else oval(780, 800, 16, 90), m.dark, .55, 10)
            with pen.clip(p): trim(pen, t, 11)
        pen.brush([(556, 876), (590, 862), (640, 836)], 5, m.dark, .9, 1)
        strap(pen, [(742, 656), (716, 722), (690, 776), (648, 828)], 14, LTH, 5, stitch=True)
        with pen.frame((708, 748), 38): plate(pen, [(-24, -34), (24, -34), (24, 34), (-24, 34)], GOLD, 6, hole=[(-13, -23), (13, -23), (13, 23), (-13, 23)], inside=LTH.dark, r=8); pen.line(poly([(0, -30), (0, -8)], False), GOLD.line, 9); pen.line(poly([(0, -30), (0, -8)], False), GOLD.mid, 5)
        plate(pen, [(674, 830), (728, 828), (730, 886), (676, 888)], GOLD, 6, hole=[(686, 841), (717, 840), (718, 874), (687, 876)], inside=LTH.dark, r=9); pen.line(poly([(726, 857), (708, 857)], False), GOLD.line, 9); pen.line(poly([(726, 857), (708, 857)], False), GOLD.mid, 5)
        for x, y, r in ((636, 731, 14), (636, 780, 14), (624, 828, 14), (752, 778, 11), (757, 826, 11)): button(pen, x, y, r, lw=4)

    def collar(s, pen):
        m = RED; L_ = LACE
        def ruff():
            for q in ([(668, 690), (692, 684), (720, 690), (730, 712), (716, 724), (704, 716), (694, 728), (682, 718), (668, 716)], [(652, 646, 0), (668, 640), (694, 688), (692, 706), (676, 698), (664, 676)], [(694, 688), (700, 660), (690, 628, 0), (706, 630), (722, 652), (724, 682), (712, 700), (700, 706)]): p = curve(q); pen.form(p, L_, 8, 3, .3, lw=5)
        pen.two(ruff)
        for q in ([(664, 652), (678, 676), (690, 694)], [(712, 648), (710, 672), (698, 694)], [(684, 700), (682, 712)], [(698, 698), (696, 718)], [(712, 698), (716, 712)]): pen.brush(q, 4.4, L_.dark, .9, .6)
        for q, t in (([(536, 624, 0), (574, 616), (612, 628), (640, 650, 0), (612, 676, 0), (650, 694), (668, 722), (662, 690), (650, 660), (636, 640, 0), (600, 660), (560, 660)], [(536, 624, 0), (574, 616), (612, 628), (638, 650, 0), (612, 676, 0), (650, 694), (672, 730)]),):
            o = curve([(536, 624, 0), (574, 616), (612, 628), (640, 650, 0), (612, 676, 0), (648, 690), (674, 740, 0), (672, 700), (656, 662), (628, 632), (612, 600, 0), (540, 600, 0)]); pen.ink(o, m.line, 6); pen.fill(o, m.mid); pen.edge(o, m.dark, 0, 12, 10, .7)
            pen.line(curve(t, False), m.line, 20); trim(pen, t, 10)
        r = curve([(676, 614, 0), (712, 616), (758, 636, 0), (732, 656), (718, 684), (714, 704, 0), (706, 664), (694, 632)]); pen.ink(r, m.line, 6); pen.fill(r, m.mid); pen.edge(r, m.dark, 6, 8, 7, .7); t = [(676, 614, 0), (712, 616), (756, 636, 0), (732, 656), (718, 684), (714, 702)]; pen.line(curve(t, False), m.line, 19); trim(pen, t, 9)

    def brooch(s, pen): pass
    def pack_strap(s, pen): s.strap_near(pen, [(498, 712), (516, 676), (548, 657), (578, 672), (595, 716), (593, 774), (570, 824), (532, 852), (440, 874)], 20, LTH, lw=7, stitch=True)
