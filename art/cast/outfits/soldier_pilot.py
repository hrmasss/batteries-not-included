"""Pilot: leather straps, fleece collar, flying cap and goggles."""
from outfits.kit import *
import soldier as S

BLU = Mat('#0b0c18', '#122b62', '#1f4c9b', '#2f69c2', '#9cc4f6')
BRN = Mat('#160a05', '#3a1d0e', '#6a3c20', '#8d5836', '#d09c78')
SOL = Mat('#160a05', '#4a2712', '#7c4a28', '#a26a40', '#dcae84')
LTH = Mat('#1a0a05', '#4f230d', '#84451f', '#ab6535', '#eab694')
BRASS = Mat('#2a0f06', '#a85a0c', '#ee9f22', '#ffcb52', '#fff2b8')
SEW = '#e8c493'


class Look(dress(S.Soldier, GRN=BLU, BT=BRN, SO=SOL, STRAP=LTH, LOOP=BLU)):
    HEM = .708; LACE = ('#e8a548', '#ffdf98', '#d8913a')

    # cap ------------------------------------------------------------------
    def under(s, pen):
        h = S.BROWN; m = BLU
        nape = curve([(400, 440), (416, 474), (426, 482), (438, 484), (452, 495), (468, 494), (482, 502), (520, 502), (540, 440), (470, 400)])
        back = curve([(700, 235), (745, 265), (752, 300), (764, 340), (776, 396), (779, 436), (768, 468), (742, 482), (700, 470), (690, 300)])
        pen.ink(nape, h.line); pen.form(back, m, 12, 0, .2)
        if pen.phase != 'line':
            pen.fill(nape, h.dark); pen.edge(nape, h.light, 0, -7, 3, .6)
            for x in (430, 452, 476): pen.brush([(x + 10, 452), (x, 474), (x + 4, 492)], 5, h.line, .7)
        fleece(pen, [(742, 306), (750, 312), (762, 352), (769, 392), (767, 436), (755, 466), (732, 482), (722, 474), (746, 440), (750, 390)], r=10, seed=4)

    def helmet(s, pen):
        m = BLU
        cap = curve([(345, 380, 0), (345, 336), (337, 300), (339, 250), (352, 206), (378, 157), (416, 116), (462, 90), (530, 74), (600, 82), (662, 102), (720, 150), (748, 205, 0), (640, 198), (540, 226), (470, 270, 0), (446, 306), (408, 345, 0), (372, 354)])
        flap = curve([(343, 392), (352, 366), (380, 350), (408, 342, 0), (404, 372), (401, 410), (400, 440), (390, 456), (376, 460), (361, 446), (347, 418)])
        visor = curve([(450, 260), (490, 234), (550, 206), (615, 188), (680, 186), (728, 202), (757, 230), (764, 258, 0), (756, 268, 0), (738, 244), (712, 228), (672, 217), (620, 215), (560, 229), (505, 252), (462, 270)])
        wool = [(458, 274), (472, 272), (468, 308), (455, 342), (428, 364), (423, 400), (421, 436), (411, 460), (390, 471), (370, 462), (388, 454), (402, 430), (404, 384), (400, 356), (430, 334), (446, 308)]
        pen.ink(cap, m.line); pen.ink(flap, m.line); fleece(pen, wool, r=8, seed=2)
        if pen.phase == 'line': pen.ink(visor, m.line)
        else:
            pen.fill(cap, m.mid)
            with pen.clip(cap):
                pen.glow(500, 150, 190, 90, m.light, .75, -20); pen.fill(curve([(352, 340), (420, 262), (520, 222), (640, 190), (640, 230), (480, 290), (400, 360)]), m.dark, .55, 9)
                for a, b, c in (([(442, 92), (424, 124), (418, 170), (424, 200)], 4, 5), ([(526, 72), (566, 84), (598, 110)], 4, 5), ([(600, 130), (616, 160), (622, 188)], 4, 4)): pen.line(curve(a, False), m.line, b, .9); pen.line(moved(curve(a, False), -c, 2), m.light, 3.5, .7, .6)
                for q in ([(346, 330), (384, 286), (430, 254), (490, 226)], [(344, 372), (366, 330), (408, 292), (462, 262)]): pen.brush(q, 8, m.line, .85, .6); pen.brush([add(p, (6, 8)) for p in q], 9, m.light, .55, 2)
                pen.edge(cap, m.rim, 10, 6, 1.6, .9); pen.edge(cap, m.light, 0, 8, 3, .8)
            pen.line(flap, m.line, 8); pen.fill(flap, m.mid); pen.edge(flap, m.dark, -10, -14, 10, .9); pen.edge(flap, m.rim, 6, 4, 1.4, .85); pen.line(curve([(392, 352), (388, 400), (386, 432), (378, 448)], False), m.dark, 3.5, .7, .5)
            s.knob(pen, 374, 412, 13, 16)
        band = [(338, 296), (362, 252), (404, 216), (456, 190), (500, 178)]
        with pen.clip(cap): strap(pen, band, 23, LTH, 6)
        if pen.phase != 'line':
            fr = curve([(478, 268), (560, 222), (640, 206), (650, 226), (600, 246), (556, 262), (520, 272), (498, 292), (489, 336), (470, 316)]); pen.fill(fr, S.BROWN.dark); pen.edge(fr, S.BROWN.light, 0, -9, 5, .5); pen.line(curve([(489, 334), (498, 292), (520, 273), (556, 263)], False), S.BROWN.line, 5)
        s.goggles(pen)
        if pen.phase == 'line': return
        pen.line(visor, m.line, 11); pen.fill(moved(visor, 4, 9), '#0a0508', .0)
        pen.fill(visor, m.mid); pen.edge(visor, m.dark, -3, -13, 5, .95); pen.edge(visor, m.light, 0, 9, 4, .8)
        pen.line(curve([(470, 254), (540, 220), (615, 201), (680, 199), (724, 214), (750, 240)], False), m.rim, 5, .85, 1)

    def knob(s, pen, x, y, rx, ry):
        o = oval(x, y, rx, ry); pen.line(o, BRASS.line, 8); pen.fill(o, BRASS.mid); pen.edge(o, BRASS.dark, -3, -5, 3, .9); pen.edge(o, BRASS.rim, 2, 2, 1, .8); pen.glow(x - rx * .15, y - ry * .3, rx * .5, ry * .4, '#fff0b0', .8)

    def goggles(s, pen):
        g = BRASS
        cups = (((531, 139), (66, 56), (531, 131), (62, 45), (532, 133), (49, 34), -4), ((676, 141), (64, 42), (677, 133), (63, 37), (681, 129), (50, 23), 41))
        for c, r, *_, d in cups: pen.ink(oval(*c, *r, d), LTH.line, 6.5)
        if pen.phase == 'line': return
        for c, r, c1, r1, c2, r2, d in cups:
            o = oval(*c, *r, d); pen.fill(o, LTH.mid); pen.edge(o, LTH.dark, -6, -8, 5, .9); pen.edge(o, LTH.light, 5, 3, 2, .7)
        br = curve([(590, 110, 0), (604, 106), (622, 109, 0), (632, 132, 0), (612, 129), (594, 134, 0)]); pen.line(br, g.line, 9); pen.fill(br, g.mid); pen.edge(br, g.dark, 0, -9, 5, .9); pen.edge(br, g.rim, 0, 4, 1, .8)
        for c, r, c1, r1, c2, r2, d in cups:
            side = oval(c1[0], c1[1] + 9, r1[0], r1[1], d); o = oval(*c1, *r1, d); l = oval(*c2, *r2, d)
            pen.line(union(side, o), g.line, 8); pen.fill(side, g.dark); pen.fill(o, g.mid); pen.edge(o, g.dark, -4, -8, 5, .7); pen.edge(o, g.rim, 4, 4, 1.4, .95); pen.edge(o, g.light, 9, 9, 4, .6)
            pen.line(l, g.line, 7); pen.grad(l, '#1668a4', '#2b9ccb', (c2[0], c2[1] - 30), (c2[0], c2[1] + 34))
            with pen.clip(l):
                pen.edge(l, '#0c3f70', 7, 9, 6, .8)
                with pen.frame(c2, d * .6): pen.fill(poly([(r2[0] * .1, 40), (r2[0] * .75, -44), (r2[0] * 1.15, -44), (r2[0] * .5, 40)]), '#8ad4ee', .28); pen.fill(curve([(-r2[0] * .72, -r2[1] * .1), (-r2[0] * .4, -r2[1] * .68), (r2[0] * .2, -r2[1] * .8), (-r2[0] * .05, -r2[1] * .15), (-r2[0] * .5, r2[1] * .15)]), '#c4eefb', .85, .8)
        plate(pen, [(434, 165), (455, 152), (475, 191), (455, 206)], g, 5, hole=[(444, 170), (453, 164), (465, 188), (456, 194)], inside=LTH.dark)

    # flight suit ----------------------------------------------------------
    def shirt(s, pen):
        m = BLU
        pen.fill(curve([(520, 730), (720, 725), (720, 760), (520, 760)]), m.dark, .7, 7); pen.fill(curve([(500, 540), (560, 600), (585, 680), (560, 760), (500, 760)]), m.dark, .6, 9); pen.fill(curve([(560, 560), (640, 600), (690, 560), (700, 590), (640, 626), (570, 596)]), m.dark, .7, 6)
        s.chest_pockets(pen, m)
        for q in ([(578, 648), (598, 658), (618, 644)], [(580, 700), (612, 699)], [(684, 652), (702, 655)]): stitch(pen, q, SEW, 2.2, 3, .8)
        pen.line(curve([(654, 606), (662, 660), (660, 750)], False), m.dark, 5, .9, .6)
        z = [(637, 600), (643, 660), (642, 750)]; pen.line(curve(z, False), m.line, 11); r = resample(z, 26)
        for a, b in zip(r[::2], r[1::2]): pen.line(poly([a, b], False), BRASS.mid, 6.5); pen.line(poly([a, mixp(a, b, .4)], False), BRASS.rim, 3)

    def badge(s, pen, L, near):
        m = BLU if near else BLU.far(.12)
        r = soften(L.band(.285, .39, pad=8, bow=-.022, bow1=0), 12); pen.line(r, m.line, 9); pen.fill(r, m.mid); pen.edge(r, m.dark, -12, -8, 8, .8); pen.edge(r, m.rim, 5, 3, 1.2, .8)
        if not near: return
        z = -.28 + .36 * clamp(abs(s.p['near_arm'][0] + 24) / 70)
        with pen.frame(L.pt(.15, z), -24.4 - s.p['near_arm'][0]):
            q = rpoly([(-34, -6), (-46, 32), (10, 45), (24, 2)], 6); pen.line(q, m.line, 6); pen.fill(q, blend(m.mid, m.dark, .15)); pen.edge(q, m.light, -3, -3, 1, .8); stitch(pen, [(17, 6), (6, 38), (-38, 28)], SEW, 2.4, 6, .85)
            f = rpoly([(-32, 0), (-20, -34), (36, -20), (30, 4), (10, 12)], 6); pen.line(f, m.line, 6.5); pen.fill(f, m.mid); pen.edge(f, m.dark, 0, -8, 4, .7); pen.edge(f, m.rim, 4, 4, 1, .7); stitch(pen, [(-26, -4), (6, 5), (24, 0)], SEW, 2.4, 5, .85); s.button(pen, 14, -6, 7)

    def collar(s, pen):
        fleece(pen, [(494, 534), (506, 514), (528, 511), (548, 534), (584, 556), (612, 576), (636, 604), (612, 596), (584, 586), (556, 582), (536, 572), (512, 552)], r=11, seed=7)
        fleece(pen, [(630, 524), (656, 523), (680, 542), (687, 566), (670, 572), (652, 584), (643, 602), (636, 580), (634, 550)], r=11, seed=9)
        plate(pen, [(627, 598), (645, 596), (656, 640), (636, 644)], BRASS, 5, hole=[(637, 624), (645, 623), (648, 634), (639, 636)], inside=BLU.dark)

    def hip_detail(s, pen):
        super().hip_detail(pen); t = s.T; c = mixp(s.on, s.of, .5)
        stitch(pen, [t((556, 806)), t((534, 836)), t((490, 852))], SEW, 2.6, 7, .9); stitch(pen, [t((640, 808)), t((638, 840)), add(c, (12, 36))], SEW, 3, 6, .95)

    def pocket(s, pen, L, m, near):
        super().pocket(pen, L, m, near); a, b = (-1.12, .3) if near else (.62, 1.16)
        stitch(pen, [L.pt(.21, b - .13), L.pt(.395, b - .32), L.pt(.40, a + .3)] if near else [L.pt(.21, a + .16), L.pt(.39, a + .16)], SEW, 2.6, 8 if near else 6, .9)
        stitch(pen, [L.pt(.12, b - .12), L.pt(.185, b - .12), L.pt(.212, (a + b) / 2)] if near else [L.pt(.12, a + .12), L.pt(.2, a + .12)], SEW, 2.4, 5 if near else 3, .85)
        if not near: a, b = -.55, .8
        else: a, b = -.5, .72
        q = [L.pt(.535, a + .06), L.pt(.53, b), L.pt(.652, b - .06), L.pt(.645, a - .02)]; p = rpoly(q, 10); pen.line(p, m.dark, 6, .9); pen.fill(p, m.mid); pen.edge(p, m.dark, 0, -14, 12, .6); pen.edge(p, m.light, 3, 4, 2, .7)
        c = (sum(x for x, _ in q) / 4, sum(y for _, y in q) / 4); stitch(pen, [mixp(x, c, .13) for x in q for _ in (0, 1)], SEW, 2.6, 18, .9, closed=True)

    def ankle(s, pen, L, near):
        m = BLU if near else BLU.far(.12); w = 60 if near else 56; row = lambda t, b: [L.pt(t + b * (1 - v * v), v * w / L.r(t)) for v in [i / 5 - 1 for i in range(11)]]
        r = soften(poly(row(.67, 0) + row(.768, .012)[::-1]), 8); pen.form(r, m, 12, 6, .3)
        if pen.phase == 'line': return
        with pen.clip(r):
            pen.fill(L.band(.69, .73, pad=20), m.dark, .9, 5)
            for v in (-.95, -.62, -.28, .06, .4, .74): pen.line(poly([L.pt(.70, v * w / L.r(.70)), L.pt(.778, v * w / L.r(.778))], False), m.line, 3.5, .75); pen.line(poly([L.pt(.72, (v + .13) * w / L.r(.72)), L.pt(.768, (v + .13) * w / L.r(.768))], False), m.light, 5, .7, .8)
