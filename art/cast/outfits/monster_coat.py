"""What the monster's coats share: its own shapes painted all over in another skin. A coat fills in skin()."""
import monster as M
from outfits.kit import *


def coat(ink, tint, rim, ra=.6, sh=(18, 11), **new):
    """The monster to paint a coat on. tint: the shadow, multiplied. rim: the light edge."""
    class Coat(dress(M.Monster, LN=ink, WARM=tint, COOL=tint, **new)):
        WRIST = False; HIP_AT = (26, 60, 12)
        HIP = '#000000'                 # the one colour round the hip, where leg and body run into each other

        def skin(s, pen, path, name, L=None): raise NotImplementedError

        def wrap(s, pen, path, name, L=None, ink=None, ra=ra, sh=sh): M.flow(pen, path, lambda: s.skin(pen, path, name, L), sh, tint, rim, ink=ink, ra=ra)
        def tube(s, pen, L, path, name, tint, ink, extra=None): s.wrap(pen, path, name, L, ink)

        def coat(s, pen, path, name):
            s.skin(pen, path, name); a = -pen.ang; pen.edge(path, tint, -16, -11, 11, .7, mul=True); pen.edge(path, rim, 7, 3.5, 1.4, ra)

        def hip_blend(s, pen, near):
            if near:
                with pen.clip(s.leg(True).path(0, 1)): pen.fill(oval(s.on[0], s.on[1] - 6, 74, 66), s.HIP, 1, 12)

        def pelvis(s, pen): pen.fill(s.pelvis_path(), blend(s.HIP, ink, .25))

        def head_all(s, pen, part=None):
            H = s.HAIR
            if part in (None, 'head'):
                f = curve(s.FACE)
                with pen.bare(oval(600, 574, 92, 26)): pen.ink(union(f, *[curve(q) for q in H.values()]), ink)
                if pen.phase == 'line': return
                for n in ('violet1', 'red', 'gold', 'lime', 'green'): s.wrap(pen, curve(H[n]), n)
                with pen.clip(f): s.skin(pen, f, 'face')
                pen.edge(f, tint, -18, -14, 13, .7, mul=True); v = curve(H['violet2'])
                with pen.clip(union(*[curve(H[n]) for n in ('violet1', 'violet2')], f)): s.curls(pen)
                s.wrap(pen, v, 'violet2')
                for n, d in (('small', 6), ('swoop', 9)): q = curve(H[n]); pen.fill(moved(q, 3, d), blend(tint, ink, .4), .45, 6); s.wrap(pen, q, n)
                s.whorl(pen)
            if part in (None, 'face'): s.features(pen)

        def curls(s, pen): """The place where the cheek runs into the hair at the back."""
        def whorl(s, pen): """The turn of the big curl."""

        def torso_all(s, pen):
            bd = curve([(498, 540), (506, 600), (520, 700), (506, 800), (482, 890), (486, 950), (530, 992), (590, 1000), (640, 984), (704, 962), (752, 912), (772, 850), (764, 770), (734, 684), (706, 616), (692, 580), (680, 540)])
            hp = turn(add(s.on, (-s.shift[0], -s.shift[1])), -s.lean, s.P); d = turn(down(s.p['near_leg'][0]), -s.lean); hole = union(*[oval(hp[0] + d[0] * k, hp[1] + d[1] * k, r, r) for k, r in ((0, 84), (45, 92), (95, 96))])
            with pen.bare(hole): pen.ink(bd, ink)
            if pen.phase == 'line': return
            with pen.clip(bd): s.skin(pen, bd, 'torso')
            pen.edge(bd, tint, -16, 0, 11, .7, mul=True)
            with pen.clip(bd): pen.fill(oval(600, 545, 110, 34), tint, .3, 10); pen.fill(oval(hp[0], hp[1] + s.HIP_AT[0], 62, s.HIP_AT[1]), s.HIP, .95, s.HIP_AT[2])
            s.strap_near(pen, [(456, 680), (474, 636), (510, 602), (554, 606), (586, 644), (596, 700), (580, 756), (540, 800), (484, 824), (440, 828)], 23, M.STR, lw=7, stitch=True)
    return Coat
