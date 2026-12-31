"""Explorer: safari jacket with big pockets, green trousers, the purple boots."""
from outfits.kit import *
import heroine as H

TAN = Mat('#1c0e05', '#80491f', '#c68b4e', '#dfaa6c', '#f6dcb0')
CRM = Mat('#1c0e05', '#a87a48', '#e4c794', '#f6e2ba', '#fff6e0')
GRN = Mat('#0e1206', '#263714', '#4b6a28', '#64873a', '#a9c27c')
LTH = Mat('#170a08', '#2e1715', '#54302a', '#7a4c42', '#b48c80')
PATCH = Mat('#3a1a08', '#94501c', '#c07634', '#d89250', '#f0c090')


def stud(pen, x, y, r=8):
    o = oval(x, y, r, r); pen.line(o, GOLD.line, 5.5); pen.fill(o, GOLD.mid); pen.edge(o, GOLD.dark, -2.5, -3.5, 2, .9); pen.fill(oval(x - r * .25, y - r * .3, r * .4, r * .34), GOLD.rim)


def pouch(pen, body, flap, m, folds=(), stud_at=None, lw=6, r=8):
    """A bellows pocket: body with pressed folds, flap, stud."""
    q = rpoly(body, r); pen.line(q, m.line, lw); pen.fill(q, blend(m.mid, m.dark, .12)); pen.edge(q, m.dark, -6, -9, 7, .7); pen.edge(q, m.rim, 4, 2, 1, .7)
    for a, b in folds: pen.line(poly([a, b], False), m.dark, 4.5, .9); pen.line(poly([add(a, (4, 0)), add(b, (4, 0))], False), m.light, 2.5, .8)
    f = rpoly(flap, r * .8); pen.fill(moved(f, 0, 6), m.dark, .7, 4); pen.line(f, m.line, lw); pen.fill(f, m.mid); pen.edge(f, m.dark, -3, -8, 5, .7); pen.edge(f, m.rim, 4, 4, 1.2, .8)
    if stud_at: stud(pen, *stud_at)


class Look(dress(H.Heroine, PUR=TAN, LEG=GRN, HIP=GRN.far(.2), BLT=LTH)):
    LEG_LINE = GRN.line
    def pocket(s, pen, L, m, near):
        if near: pouch(pen, [L.pt(.15, -1.12), L.pt(.15, .12), L.pt(.40, .04), L.pt(.415, -1.02)], [L.pt(.115, -1.14), L.pt(.115, .24), L.pt(.22, .2), L.pt(.25, -.42), L.pt(.225, -1.14)], m, [(L.pt(.25, -.66), L.pt(.40, -.64)), (L.pt(.25, -.26), L.pt(.40, -.26))], L.pt(.195, -.45))

    def shoulder(s, pen, L, m, near):
        if not near: return
        z = -.55 + .5 * clamp(abs(s.p['near_arm'][0] + 26) / 70)
        with pen.frame(L.pt(.13, z), 18): o = oval(0, 0, 18, 26); pen.line(o, m.line, 5); pen.fill(o, PATCH.mid); pen.edge(o, PATCH.dark, -4, -6, 5, .8); pen.edge(o, m.rim, 3, 3, 1, .8); pen.line(oval(0, 0, 13, 20), PATCH.dark, 2.5, .8)

    def cuff(s, pen, L, near, C0, C1):
        k = 1 if near else .88; m = TAN if near else TAN.far(.12)
        cu = soften(L.band(C0, C1, pad=11 * k, bow=-.03, bow1=.02), 7); pen.form(cu, m, 15, 8 if near else 5, .35)
        if pen.phase == 'line': return
        for t, b in ((C0 + .07, -.022), (C0 + .2, .004), (C1 - .05, .014)): pen.line(poly(L.across(t, b, pad=9 * k), False), m.dark, 4, .85); pen.line(poly(L.across(t + .016, b, pad=9 * k), False), m.light, 2.5, .8)
        a, b = (-.62, -.2) if near else (.5, .95); tm = .5 * (C0 + C1) - .01
        q = rpoly([L.pt(tm - .07, a), L.pt(tm - .07, b), L.pt(tm + .075, b), L.pt(tm + .075, a)], 6); pen.line(q, m.line, 5); pen.fill(q, m.mid); pen.edge(q, m.light, 3, 3, 1, .8); stud(pen, *L.pt(tm, (a + b) / 2), 7 * k)

    def skirt(s, pen, which):
        w = s.skirt_warp(which); m = TAN; back = which == 'back'
        P = [(560, 712, 0), (541, 760), (516, 802), (497, 833, 0), (530, 846), (580, 862), (648, 873, 0), (658, 800), (662, 712, 0)] if back else [(672, 712, 0), (676, 800), (686, 873, 0), (724, 866), (757, 846, 0), (744, 800), (718, 712, 0)]
        W_ = lambda q: [(*w(p), 0) if len(p) > 2 else w(p) for p in q]; p = curve(W_(P)); pen.form(p, m, 13, 6, .3)
        if pen.phase == 'line': return
        with pen.clip(p):
            pen.fill(curve(W_([(500, 712), (760, 712), (760, 746), (500, 748)])), m.dark, .8, 6)
            hem = [(500, 824), (540, 838), (590, 853), (650, 862)] if back else [(682, 862), (720, 856), (756, 836)]
            pen.line(curve(W_(hem), False), m.dark, 3.5, .8, .5); pen.line(curve(W_([(x, y + 4) for x, y in hem]), False), m.light, 2.5, .8, .5)
            e = [(645, 740), (641, 800), (634, 866)] if back else [(690, 740), (694, 800), (703, 866)]
            pen.line(curve(W_(e), False), m.dark, 4, .8, .5); pen.line(curve(W_([(x + 4, y) for x, y in e]), False), m.light, 2.5, .7, .5)
        if back: pouch(pen, [w(q) for q in ((556, 776), (622, 788), (612, 842), (536, 820))], [w(q) for q in ((562, 746), (632, 756), (625, 786), (588, 796), (549, 772))], m, [(w((580, 790)), w((566, 826))), (w((602, 792)), w((590, 834)))], w((586, 779)))
        else: pouch(pen, [w(q) for q in ((718, 776), (742, 776), (750, 816), (728, 828))], [w(q) for q in ((706, 758), (727, 748), (744, 774), (734, 786), (714, 782))], m, [(w((732, 788)), w((738, 822)))], w((728, 771)), r=5)

    def chest(s, pen):
        m = TAN
        t = curve([(545, 545, 0), (600, 540), (665, 548, 0), (704, 572), (724, 606), (734, 636), (722, 664), (713, 692, 0), (714, 736), (560, 738, 0), (548, 690), (528, 640), (528, 590)])
        def go():
            pen.form(t, m, 20, 0, .3)
            if pen.phase == 'line': return
            with pen.clip(t):
                pen.fill(curve([(590, 676), (640, 690), (700, 676), (720, 660), (724, 740), (560, 740)]), m.dark, .55, 9); pen.fill(curve([(520, 560), (590, 590), (600, 660), (570, 740), (510, 740)]), m.dark, .5, 9)
                for q, c, w in (([(664, 628), (669, 660), (668, 700)], m.line, 4), ([(684, 620), (688, 660), (686, 700)], m.line, 4), ([(690, 624), (693, 660), (691, 700)], m.light, 2.5)): pen.line(curve(q, False), c, w, .85)
                pouch(pen, [(602, 646), (650, 646), (649, 683), (599, 683)], [(603, 621), (648, 618), (655, 642), (628, 657), (601, 650)], m, [((616, 658), (615, 682)), ((634, 658), (633, 682))], (627, 637), 5, 6)
                pouch(pen, [(704, 640), (728, 646), (722, 680), (704, 680)], [(699, 620), (726, 615), (736, 636), (722, 650), (706, 642)], m, [((715, 656), (713, 680))], (722, 633), 5, 5)
                stud(pen, 676, 634, 5.5); stud(pen, 678, 674, 4)
            s.neck_skin(pen)
        pen.two(go)

    def collar(s, pen):
        c, m = CRM, TAN
        def go():
            sh = curve([(556, 520, 0), (594, 534), (634, 566), (668, 596, 0), (672, 560), (682, 566), (681, 626, 0), (640, 594), (600, 568), (566, 548, 0)]); pen.ink(sh, c.line, 5); pen.fill(sh, c.mid); pen.edge(sh, c.dark, -3, 7, 6, .7); pen.edge(sh, c.rim, 2, 4, 1, .8)
            for q in ([(645, 513, 0), (680, 519), (708, 536, 0), (696, 556), (689, 580), (681, 626, 0), (676, 590), (668, 562), (648, 542, 0)], [(532, 517, 0), (574, 505, 0), (577, 524), (604, 540), (634, 562), (681, 628, 0), (640, 606), (606, 582), (590, 560), (560, 540)]):
                p = curve(q); pen.ink(p, m.line, 6); pen.fill(p, m.mid); pen.edge(p, m.dark, -7, 8, 9, .8); pen.edge(p, c.mid, 3, 4, 1.2, .95)
            for q in ([(604, 556, 0), (616, 568), (612, 590, 0), (646, 606), (680, 630, 0), (652, 588)], [(692, 558, 0), (712, 580, 0), (698, 600), (683, 628, 0), (686, 596)]):
                p = curve(q); pen.line(p, m.line, 9); pen.fill(p, m.mid); pen.edge(p, m.dark, -5, -5, 5, .7); pen.edge(p, m.rim, 2, 3, 1, .8)
        pen.two(go)
