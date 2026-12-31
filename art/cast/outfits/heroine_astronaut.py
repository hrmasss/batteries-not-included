"""Astronaut: white suit with coral panels, ring collar, porthole and knee pads. No skirt."""
from outfits.kit import *
import heroine as H

WHT = Mat('#1d1012', '#ab9aa6', '#eae0e0', '#faf5f3', '#ffffff')
COR = Mat('#2c0c0e', '#b9383e', '#f0605a', '#ff8278', '#ffbcb0')
GRY = Mat('#1d1414', '#8d8080', '#cdc3bf', '#ebe4e0', '#ffffff')
STRP = Mat('#170d0b', '#33241f', '#5a463f', '#7e675d', '#b5a096')
SEAM = '#8c4348'


def pad(pen, pts, ribs, lw=5):
    """A ribbed coral pad."""
    p = curve(pts); pen.line(p, COR.line, lw + 3); pen.fill(p, COR.mid); pen.edge(p, COR.dark, -8, -9, 8, .8); pen.edge(p, COR.rim, 4, 4, 1.2, .8)
    with pen.clip(p):
        for q in ribs: pen.line(curve(q, False), COR.dark, 5, .95); pen.line(moved(curve(q, False), 0, 5), COR.rim, 3, .7, .6)


class Look(dress(H.Heroine, PUR=WHT, LEG=WHT, HIP=WHT, BOOT=WHT, SOLE=COR, CUF=COR, TOE=COR, BKL=GRY, LEATHER=STRP)):
    skirt = None; MERGE = True; HIP_MAT = KNEE_MAT = WHT; HIP_R = 60
    def skirts(s, pen): pass
    def strap_near(s, pen, pts, w, m=None, **k): super().strap_near(pen, pts, w, m or STRP, **k)
    def hem_shadow(s, pen, which=(False, True)): pass

    # legs -----------------------------------------------------------------
    def pelvis_path(s):
        t = s.T; c = mixp(s.on, s.of, .5)
        return curve([t((566, 720)), t((716, 720)), t((728, 790)), add(s.of, (54, 6)), add(s.of, (36, 40)), add(c, (4, 26)), add(s.on, (10, 44)), add(s.on, (-50, 16)), t((548, 790))])

    def stripe(s, pen, q, lw=4):
        p = curve(q); pen.line(p, SEAM, lw); pen.fill(p, COR.mid); pen.edge(p, COR.dark, -5, -4, 5, .6); pen.edge(p, COR.rim, 3, 2, 1, .6)

    def pelvis(s, pen):
        p = s.pelvis_path(); pen.form(p, WHT, 14, 0, .3)
        if pen.phase == 'line': return
        t = s.T
        with pen.clip(p):
            pen.fill(curve([t((540, 726)), t((730, 726)), t((730, 776)), t((540, 780))]), WHT.dark, .7, 7)
            s.stripe(pen, [t((602, 730)), t((628, 730)), t((624, 772)), t((596, 806)), add(s.on, (8, 10)), add(s.on, (-32, 6)), t((568, 800)), t((594, 766))]); s.stripe(pen, [t((706, 740)), t((722, 740)), add(s.of, (50, -10)), add(s.of, (54, 30)), add(s.of, (32, 24)), t((716, 790))])

    def hip_blend(s, pen, near):
        super().hip_blend(pen, near); L = s.leg(near)
        if pen.phase == 'line': return
        with pen.clip(L.path(0, .3)): s.stripe(pen, [L.pt(t, v) for t, v in (((-.06, -.7), (.03, -1.0), (.13, -1.1), (.16, .1), (.05, .12), (-.06, .3)) if near else ((-.05, .5), (.05, .45), (.15, .5), (.15, 1.05), (-.05, 1.05)))])
        s.pouch(pen, L, WHT if near else WHT.far(.1), near)

    def hip_detail(s, pen):
        if pen.phase == 'line': return
        t = s.T; c = mixp(s.on, s.of, .5)
        for d, col in ((0, SEAM), (10, SEAM)): pen.line(curve([t((670 + d, 756)), t((668 + d, 790)), add(c, (22 + d * .6, -4 + d * .4))], False), col, 3.2, .8)
        pen.brush([add(c, (0, 30)), add(c, (20, 14)), add(c, (50, -8))], 6, WHT.dark, .7, 1); pen.brush([add(c, (-4, 26)), add(c, (-26, 4)), add(c, (-40, -4))], 7, WHT.dark, .6, 2)

    def pouch(s, pen, L, m, near):
        a, b = (-1.1, -.12) if near else (.62, 1.12); w = .34 if near else -.42
        s.stripe(pen, [(*L.pt(t, v), 0) if i in (0, 3) else L.pt(t, v) for i, (t, v) in enumerate(((.10, a), (.10, b + w), (.26, b + w * 1.15), (.405, b + w * .6), (.425, (a + b) / 2), (.42, a)) if near else ((.10, b), (.10, a + w), (.26, a + w), (.385, a + w * .8), (.41, a + .1), (.40, b)))], 5)
        q = rpoly([L.pt(.15, a), L.pt(.15, b - .04), L.pt(.35, b - .06), L.pt(.375, a + .06)], 9); pen.line(q, SEAM, 6); pen.fill(q, m.mid); pen.edge(q, m.dark, -6, -8, 6, .7); pen.edge(q, m.rim, 4, 2, 1, .8)
        f = rpoly([L.pt(.115, a - .02), L.pt(.115, b + .08), L.pt(.205, b + .02), L.pt(.235, (a + b) / 2), L.pt(.215, a)], 8); pen.line(f, SEAM, 6); pen.fill(f, m.light); pen.edge(f, m.dark, 0, -7, 5, .6)
        x, y = L.pt(.185, (a * .5 + b * .5)); o = oval(x, y, 9 if near else 7, 9); pen.line(o, WHT.line, 5); pen.fill(o, '#9d9698'); pen.edge(o, '#d8d2d2', 3, 3, 2, .9)

    def pocket(s, pen, L, m, near):
        c = L.pt(.535, .12 if near else .2); r = L.r(.53); with_ = -s.p['near_leg' if near else 'far_leg'][1]
        with pen.frame(c, with_ * .7):
            w = r * .76; pad(pen, [(-w, -8), (-w * .7, -36), (0, -44), (w * .7, -36), (w, -6), (w * .8, 28), (0, 40), (-w * .8, 28)], [[(-w * 1.1, y - 4), (0, y + 5), (w * 1.1, y - 4)] for y in (-22, 0, 21)])
        pen.line(curve([L.pt(t, v) for t, v in ((.44, -.55), (.54, -.72), (.72, -.62))], False), SEAM, 3, .7)

    def on_shaft(s, pen, L, near):
        a, b = (-.5, .6) if near and s.p.get('front') else (.0, .92)
        q = poly([L.pt(.85, a), L.pt(.85, b), L.pt(.97, b + .1), L.pt(.97, a - .06)]); pen.line(q, SEAM, 5); pen.fill(q, COR.mid if near else COR.far(.12).mid); pen.edge(q, COR.dark, -5, 0, 5, .7)

    def on_cuff(s, pen, L, near, cuff):
        m = WHT if near else WHT.far(.1); b = both(cuff, L.band(.80, .9, pad=16, bow=.006)); pen.line(b, COR.line, 4); pen.fill(b, m.mid); pen.edge(b, m.dark, -12, -5, 8, .8); pen.edge(b, m.rim, 5, 2, 1, .8)

    # arms -----------------------------------------------------------------
    def shoulder(s, pen, L, m, near):
        if not near:
            pad(pen, [L.pt(t, v) for t, v in ((.1, .3), (.1, 1.1), (.36, 1.1), (.34, .6))], [[L.pt(t, .3), L.pt(t + .01, 1.1)] for t in (.18, .26)]); return
        z = .42 * clamp(abs(s.p['near_arm'][0] + 26) / 70)
        pad(pen, [L.pt(t, v + z) for t, v in ((.09, -.55), (.075, .02), (.13, .4), (.24, .36), (.345, .1), (.365, -.5), (.34, -.95), (.2, -.98))], [[L.pt(t, -1.0 + z), L.pt(t + .012, -.3 + z), L.pt(t - .005, .45 + z)] for t in (.15, .22, .29)])

    def cuff(s, pen, L, near, C0, C1):
        k = 1 if near else .88; m = COR if near else COR.far(.12)
        cu = soften(L.band(C0, C1, pad=11 * k, bow=-.03, bow1=.02), 7); pen.form(cu, m, 15, 8 if near else 5, .35)
        if pen.phase == 'line': return
        if not near:
            b = both(cu, L.band(C0 + .1, C0 + .2, pad=14)); pen.line(b, SEAM, 4); pen.fill(b, GRY.mid); pen.edge(b, GRY.dark, -8, 0, 6, .7)
        else:
            for t, b in ((C0 + .15, -.012), (C1 - .05, .014)): pen.line(poly(L.across(t, b, pad=9 * k), False), m.dark, 4.5, .9); pen.line(poly(L.across(t + .018, b, pad=9 * k), False), m.rim, 2.5, .7)
            q = both(cu, L.band(C0 + .11, C0 + .19, .72, 1.2, pad=12)); pen.fill(q, GRY.mid)

    # body -----------------------------------------------------------------
    def chest(s, pen):
        m = WHT
        t = curve([(545, 545, 0), (600, 540), (665, 548, 0), (704, 572), (724, 606), (734, 636), (722, 664), (713, 692, 0), (716, 752), (560, 754, 0), (548, 690), (528, 640), (528, 590)])
        def go():
            pen.form(t, m, 20, 0, .3)
            if pen.phase == 'line': return
            with pen.clip(t):
                pen.fill(curve([(600, 640), (630, 668), (680, 676), (724, 656), (724, 690), (680, 700), (620, 696)]), m.dark, .5, 8); pen.fill(curve([(520, 560), (580, 590), (590, 660), (560, 740), (510, 740)]), m.dark, .5, 9)
                s.stripe(pen, [(590, 560), (612, 590), (621, 622), (612, 655), (632, 680), (636, 720), (636, 760), (604, 760), (600, 715), (578, 690), (580, 640), (584, 600)], 5); s.stripe(pen, [(736, 640), (722, 666), (710, 690), (706, 760), (726, 760), (740, 680)], 5)
                for x in (676, 688): pen.line(curve([(x, 640), (x - 2, 690), (x - 3, 750)], False), SEAM, 3.4, .85)
            o, i = oval(681, 624, 31, 32), oval(682, 624, 20, 21); pen.line(o, COR.line, 10); pen.fill(o, COR.mid); pen.edge(o, COR.dark, -5, -6, 4, .9); pen.edge(o, COR.rim, 4, 4, 1.4, .8); pen.line(i, COR.line, 7); pen.fill(i, '#a9a8b0'); pen.edge(i, '#6f6d78', -6, -8, 6, .8); pen.glow(679, 615, 14, 11, '#ffffff', .95)
            s.neck_skin(pen)
        pen.two(go)

    def neck_skin(s, pen):
        back = oval(621, 527, 74, 25, 6); pen.line(back, COR.line, 12); pen.fill(back, '#5a4448'); pen.edge(back, COR.mid, 0, 9, 2, 1); pen.edge(back, '#2c1c20', 0, 14, 8, .7)
        with pen.clip(poly([(400, 400), (800, 400), (800, 552), (400, 552)])): super().neck_skin(pen)

    def collar(s, pen):
        hole = oval(621, 524, 66, 20, 6); ring = cut(curve([(541, 524), (540, 552), (566, 576), (614, 588), (664, 588), (698, 572), (704, 544), (698, 526), (660, 542), (610, 542), (566, 530)]), hole)
        pen.ink(ring, WHT.line, 6.5)
        if pen.phase == 'line': return
        pen.fill(ring, GRY.mid)
        with pen.clip(ring):
            pen.edge(ring, GRY.dark, -8, -7, 7, .7); b = curve([(530, 524), (560, 546), (612, 556), (664, 556), (712, 536), (712, 556), (668, 575), (612, 575), (556, 560), (530, 540)]); pen.line(b, COR.line, 5); pen.fill(b, COR.mid); pen.edge(b, COR.dark, -8, -4, 6, .7); pen.edge(b, COR.rim, 0, 3, 1, .7)
            pen.line(curve([(546, 526), (580, 541), (620, 547), (664, 546), (698, 530)], False), '#ffffff', 4, .9, .8)
        plate(pen, [(610, 558), (623, 559), (623, 572), (610, 571)], GRY, 3, r=3); plate(pen, [(689, 554), (699, 549), (699, 562), (690, 567)], GRY, 3, r=3)

    def belt(s, pen):
        with pen.frame((0, 24)):
            b = curve([(552, 690, 0), (600, 697), (660, 698), (723, 688, 0), (726, 728, 0), (660, 737), (600, 737), (549, 728, 0)]); pen.form(b, GRY, 11, 0, .3, lw=6)
            if pen.phase != 'line':
                with pen.clip(b): q = poly([(628, 680), (640, 680), (640, 744), (627, 744)]); pen.line(q, COR.line, 5); pen.fill(q, COR.mid); pen.line(poly([(604, 684), (602, 744)], False), GRY.line, 4, .85); pen.line(poly([(608, 690), (606, 736)], False), '#ffffff', 3, .7); pen.line(poly([(712, 684), (713, 744)], False), GRY.line, 4, .85)
            plate(pen, [(650, 684), (704, 680), (706, 738), (651, 742)], GRY, 6, r=8); q = rpoly([(662, 695), (694, 692), (695, 726), (663, 729)], 4); pen.line(q, COR.line, 5); pen.fill(q, COR.mid); pen.edge(q, COR.dark, 5, 5, 3, .7); o = oval(679, 710, 10, 10); pen.line(o, COR.line, 5); pen.fill(o, GRY.mid); pen.edge(o, '#ffffff', 3, 3, 1.5, .9)

    def torso_all(s, pen):
        super().torso_all(pen); plate(pen, [(574, 594), (606, 593), (609, 627), (576, 629)], GRY, 5, hole=[(582, 602), (599, 601), (601, 619), (584, 620)], inside=STRP.mid, r=6)
