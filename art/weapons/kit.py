"""Parts the guns, throwables and pickups are built from: hoops, muzzles, windows, grips, icons.

Drawn at 4 px per author px, so one gun is about the size it has on a loadout sheet. Every gun has its own
frame: (0, 0) is the middle of the trigger hand's fist, x points along the barrel, y down."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
from ink import *
from body import plate, seam, grain, bars, M_BLUE, M_GREY, M_GOLD

D = 4                       # drawing px per author px
LN = '#170a07'
LW, IN = 8.6, 5.2           # outline round the prop, lines inside it

GOLD = Mat(LN, '#b9690c', '#f4a81c', '#ffcb45', '#ffeb9e')
OLIVE = Mat(LN, '#364410', '#5e7726', '#7b9635', '#aac25c')
GUN = Mat(LN, '#272021', '#4b3f3d', '#685955', '#998881')
PLUM = Mat(LN, '#2d1337', '#583066', '#75447f', '#a878b6')
VIO = Mat(LN, '#44206e', '#7a429f', '#9c61bf', '#c99be0')
PINK = Mat(LN, '#a3175a', '#e23c86', '#ff66a8', '#ffb0d2')
CORAL = Mat(LN, '#9c1540', '#e8395f', '#ff6a86', '#ffb3bf')
RED = Mat(LN, '#8a1512', '#d92f22', '#f4523c', '#ff9d83')
CREAM = Mat(LN, '#bd9b77', '#eddabd', '#fbedd5', '#fffaf0')
BLUE = Mat(LN, '#1b3163', '#355a9d', '#4d78bf', '#94b4e4')
ORG = Mat(LN, '#ad3d08', '#ee6b14', '#ff9136', '#ffc88f')
STEEL = Mat(LN, '#7c7473', '#bab2af', '#dcd6d3', '#ffffff')
WOOD = Mat(LN, '#ad6521', '#e09b47', '#f3b968', '#ffe0a6')
BROWN = Mat(LN, '#4a220f', '#874a27', '#a6633b', '#d79a6e')
MAHO = Mat(LN, '#451310', '#803021', '#a2482f', '#d0805f')
LEAF = Mat(LN, '#4a7410', '#84b11f', '#a6cf38', '#d9ef82')
TEAL = Mat(LN, '#0b4f58', '#17878d', '#35acae', '#92dfdc')
CORK = Mat(LN, '#a8672f', '#d79a57', '#e9b679', '#ffdca6')
RUBBER = Mat(LN, '#171316', '#352d31', '#4e4549', '#7f7478')

CYAN = ('#0a4f78', '#12b5e8', '#6ff0ff', '#eaffff')     # dark, glow, bright, core
AMBER = ('#8a3606', '#ff9a12', '#ffd84c', '#fffbd8')
ROSE = ('#7a1460', '#f03cb4', '#ff8ede', '#fff0fc')
LIME = ('#2c5a08', '#84d414', '#d2ff5a', '#fbffe0')
AZURE = ('#0b2a6e', '#1c7cf0', '#5cc4ff', '#e8fbff')


def box(x0, y0, x1, y1, r=10): return rbox(x0, y0, x1 - x0, y1 - y0, r)


def solid(pen, path, m, shade=15, rim=5, lw=LW, glow=.3):
    """A moulded plastic part: outline, form, and a soft second light just inside the rim."""
    pen.form(path, m, shade, rim, glow, lw=lw, soft=shade * .42)
    if pen.phase == 'line': return
    b = path.getBounds(); h = b.height()
    with pen.clip(path):            # painted light: warm from above, deep below, a few soft strokes
        pen.fill(rbox(b.left() - 40, b.top() - h * .2, b.width() + 80, h * .5, 10), m.light, .42, h * .11 + 1)
        pen.fill(rbox(b.left() - 40, b.bottom() - h * .24, b.width() + 80, h * .5, 10), m.dark, .42, h * .1 + 1)
        r = random.Random(int(abs(b.left()) * 7 + h))
        for _ in range(int(b.width() * h / 5200)):
            x, y = r.uniform(b.left(), b.right()), r.uniform(b.top(), b.bottom()); L = r.uniform(18, 60)
            pen.brush([(x, y), (x + L * .5, y + r.uniform(-3, 3)), (x + L, y + r.uniform(-5, 5))], r.uniform(5, 13), r.choice((m.light, m.dark, m.light)), .16, 1.5)
    pen.edge(path, m.dark, 0, -5, 2.2, .55); pen.edge(path, m.rim, rim, rim * .5, .8, .7)


def inset(pen, path, m, lw=IN, shade=9, rim=3.5, glow=.3):
    """A part lying on another part: thinner line."""
    pen.form(path, m, shade, rim, glow, lw=lw, soft=shade * .4)


def dent(pen, path, m, a=1.0):
    """A pressed-in shape: dark at the top, lit at its lower lip."""
    pen.fill(moved(path, 2.4, 3), m.rim, .7 * a); pen.fill(path, blend(m.dark, m.line, .35), a); pen.edge(path, m.line, 3, 5, 2, .8 * a)


def cyl(pen, path, m, y0, y1, a=1.0):
    """Shade a shape as a tube lying along x between y0 and y1."""
    if pen.phase == 'line': return
    h = y1 - y0
    with pen.clip(path):
        for u, w, c, al, b in ((.93, .34, m.dark, .95, .10), (.70, .22, m.dark, .35, .10), (.27, .20, m.light, .75, .06), (.21, .075, m.rim, .85, .015)):
            pen.fill(rbox(-900, y0 + h * (u - w / 2), 2600, h * w, 1), c, al * a, max(.8, h * b))


def bow(x, y0, y1, b):
    """Points of a hoop's edge seen a little from the front: the middle bows back."""
    h = (y1 - y0) / 2; m = (y0 + y1) / 2
    return [(x + b * (1 - math.cos(math.radians(t))), m + h * math.sin(math.radians(t))) for t in range(-90, 91, 9)]


def hoop_path(x0, x1, y0, y1, b=14, r=5):
    p = poly(bow(x0, y0, y1, b) + bow(x1, y0, y1, b)[::-1]); return soften(p, r) if r else p


def hoop(pen, x0, x1, y0, y1, m, b=14, lw=LW, facets=True, open_=True):
    """A ring round the barrel: its band, and the front face the next part comes out of."""
    h, my = (y1 - y0) / 2, (y0 + y1) / 2; rx = b * .8
    face = oval(x1 + b, my, rx, h); p = union(hoop_path(x0, x1, y0, y1, b), face) if open_ else hoop_path(x0, x1, y0, y1, b); pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    pen.fill(p, m.mid); cyl(pen, p, m, y0, y1)
    with pen.clip(p):
        w = x1 - x0
        pen.line(poly([add(q, (3.2, 0)) for q in bow(x0, y0, y1, b)], False), m.rim, 4, .85, .7)
        if facets and w > 24: pen.line(poly([add(q, (w * .30, 0)) for q in bow(x0, y0, y1, b)], False), m.light, w * .16, .55, 2)
        if not open_: pen.line(poly([add(q, (-3, 0)) for q in bow(x1, y0, y1, b)], False), m.dark, 6, .7, 2); return
        pen.fill(face, blend(m.mid, m.dark, .45)); pen.edge(face, m.dark, -2, -h * .3, h * .2, .8)
        pen.line(poly([add(q, (b * .2, 0)) for q in bow(x1, y0 + 1, y1 - 1, b * .8)], False), m.rim, 3.4, .9, .5)


def tube(pen, x0, x1, y0, y1, m, b=12, lw=LW, r=5):
    """A length of barrel."""
    p = hoop_path(x0, x1, y0, y1, b, r); pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    pen.fill(p, m.mid); cyl(pen, p, m, y0, y1)


def cone(pen, x0, x1, a0, a1, y, m, b0=12, b1=16, lw=LW):
    """A flared length: half-height a0 at x0, a1 at x1."""
    p = soften(poly(bow(x0, y - a0, y + a0, b0) + bow(x1, y - a1, y + a1, b1)[::-1]), 4); pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    k = max(a0, a1); pen.fill(p, m.mid); cyl(pen, p, m, y - k, y + k)


def mouth(pen, x, y, rx, ry, m, glow=None, wall=.62, lw=LW, dark='#22100c', lens=False):
    """The open front end of a barrel: rim, inner wall, and light or darkness inside."""
    o, i = oval(x, y, rx, ry), oval(x + rx * .06, y, rx * wall, ry * (wall + .1))
    pen.ink(o, m.line, lw)
    if pen.phase == 'line': return
    pen.fill(o, m.mid); pen.edge(o, m.dark, -3, -ry * .16, ry * .1, .85); pen.edge(o, m.rim, 3.5, 4.5, 1.2, .95); pen.edge(o, m.light, rx * .2, ry * .2, ry * .12, .55)
    pen.line(i, m.line, IN * 1.5); pen.fill(i, dark)
    if not glow:
        pen.edge(i, blend(m.dark, dark, .25), -rx * .4, 3, 3, .95); return
    d, g, br, co = glow
    pen.fill(i, d)
    with pen.clip(i):
        pen.glow(x + rx * .1, y, rx * 1.0, ry * 1.0, g, 1); pen.fill(oval(x + rx * .12, y, rx * wall * .74, ry * (wall + .1) * .76), g, .9, 2.5)
        pen.fill(oval(x + rx * .1, y - ry * .04, rx * wall * .5, ry * wall * .62), br, .95, 3); pen.fill(oval(x + rx * .05, y - ry * .12, rx * wall * .26, ry * wall * .34), co, .95, 2.5)
        pen.edge(i, br, -2.5, -3, 1.2, .8)


def window(pen, path, glow, slats=(), lw=IN, slant=0, bar=.6):
    """A lit window: dark glass with glowing bars. slats = [(x, half width)], drawn over the path's height."""
    d, g, br, co = glow; b = path.getBounds(); y0, y1 = b.top(), b.bottom(); h = y1 - y0
    if pen.phase == 'line': return
    pen.line(path, LN, lw * 2); pen.fill(path, blend(d, '#04060c', .15)); pen.edge(path, '#04060c', 4, 6, 4, .7)
    with pen.clip(path):
        for x, w in slats:
            q = [(x - w + slant / 2, y0 + h * .08), (x + w + slant / 2, y0 + h * .08), (x + w - slant / 2, y1 - h * .08), (x - w - slant / 2, y1 - h * .08)]
            pen.fill(rpoly(q, w * .7), g, .85, 7); pen.fill(rpoly(q, w * .7), g); p = rpoly(q, w * .7)
            pen.edge(p, blend(g, d, .5), -3, -4, 3, .8); pen.fill(rpoly([(x + (a[0] - x) * .72, (y0 + y1) / 2 + (a[1] - (y0 + y1) / 2) * .84) for a in q], w * .5), br, .95, 1.6)
            pen.fill(rpoly([(x + (a[0] - x) * .38 - w * .12, (y0 + y1) / 2 + (a[1] - (y0 + y1) / 2) * .6 - h * .05) for a in q], w * .4), co, .9, 1.8)
    pen.line(moved(path, 1.5, 2.5), g, 2.2, .35, 1)


def shine(pen, path, y, h, a=.5, col='#ffffff'):
    """A long highlight across glass."""
    if pen.phase == 'line': return
    b = path.getBounds()
    with pen.clip(path): pen.fill(rbox(b.left() + 8, y, b.width() - 16, h, h / 2), col, a, 1.2)


def screw(pen, x, y, r, m=GOLD):
    p = oval(x, y, r, r)
    if pen.phase == 'line': return
    pen.fill(oval(x, y, r + 3.4, r + 3.4), m.line, .95); pen.fill(p, m.mid); pen.edge(p, m.dark, -r * .3, -r * .35, r * .25, .9); pen.fill(oval(x - r * .25, y - r * .3, r * .42, r * .36), m.rim, .95, r * .1)


BOLT = [(12, -44), (-26, 6), (-5, 6), (-14, 44), (27, -10), (5, -10), (21, -44)]
def bolt(pen, x, y, k, m=GOLD, deg=0, lw=IN, glow=None):
    p = rpoly([turn((a * k, b * k), deg) for a, b in BOLT], 3 * k + 1); p.offset(x, y)
    if pen.phase == 'line': return
    if glow:
        d, g, br, co = glow
        pen.fill(p, g, .8, 10 * k + 3); pen.line(p, g, 7 * k, .95, 1); pen.fill(p, br); pen.edge(p, co, 0, 0, .1, 0); pen.fill(p, co, .55, 3); return
    pen.line(p, m.line, lw * 1.7); pen.fill(p, m.mid); pen.edge(p, m.dark, -3.5 * k - 1, -3 * k - 1, 1.5, .8); pen.edge(p, m.rim, 2.5 * k + 1, 2 * k + 1, .8, .9)


def badge(pen, x, y, r, m=GOLD, inner='#33262a', w=.27, lw=IN * 1.25):
    """A round boss: raised ring round a dark dish."""
    o, i = oval(x, y, r, r), oval(x, y, r * (1 - w), r * (1 - w))
    if pen.phase == 'line': return
    pen.fill(oval(x, y, r + lw, r + lw), m.line); pen.fill(o, m.mid); pen.edge(o, m.dark, -5, -7, 4, .9); pen.edge(o, m.rim, 4, 5, 1.2, .95)
    pen.line(i, m.line, lw); pen.fill(i, inner); pen.edge(i, '#0c0708', 5, 7, 4, .6)


def lens(pen, x, y, r, glow):
    """A round glowing glass."""
    if pen.phase == 'line': return
    d, g, br, co = glow; p = oval(x, y, r, r)
    pen.fill(p, d); pen.edge(p, g, -r * .5, -r * .6, r * .5, .95); pen.glow(x + r * .1, y + r * .2, r * .9, r * .8, g, .9); pen.fill(oval(x + r * .05, y + r * .25, r * .5, r * .42), br, .7, r * .2)
    pen.fill(oval(x - r * .3, y - r * .36, r * .3, r * .22, -30), co, .95, 1.2); pen.edge(p, br, -2, -2, 1, .7)


def ribs(pen, pts, w, h, n, m, deg, gap=6, lw=IN * .8):
    """Pads up the side of a grip, from pts[0] to pts[1]."""
    for i in range(n):
        x, y = mixp(pts[0], pts[1], i / max(1, n - 1)); k = 1 - .05 * i
        with pen.frame((x, y), deg):
            p = rbox(-w * k / 2, -h / 2 + gap / 2, w * k, h - gap, 8); pen.line(p, m.line, lw * 2); pen.fill(p, m.mid); pen.edge(p, m.dark, -4, -5, 3, .85); pen.edge(p, m.rim, 3, 3.5, 1.2, .85)


GRIP = [(-46, -78), (56, -78), (50, -40), (34, 4), (22, 48), (18, 74), (-74, 74), (-84, 58), (-72, 20), (-54, -30)]
def grip(pen, m, pad=None, foot=None, pads=3, k=1.0, style='ribs', top=-36):
    """The handle the trigger hand closes round. Same size on every gun, so one hand pose fits all."""
    p = soften(rpoly([(x * k, y * k) for x, y in GRIP], 16), 7)
    solid(pen, p, m, 16, 5)
    if pen.phase != 'line' and pad:
        if style == 'ribs': ribs(pen, ((-6 - (top + 36) * .33, top), (-32, 42)), 62, 31, pads, pad, 17)
        elif style == 'panel':
            q = rpoly([(-22, -54), (32, -54), (22, -14), (0, 50), (-58, 50), (-42, -4)], 12); pen.line(q, pad.line, IN * 1.6); pen.fill(q, pad.mid); pen.edge(q, pad.dark, -6, -8, 6, .85); pen.edge(q, pad.rim, 4, 4, 1.3, .8)
            for x, y in ((4, -26), (-10, 4), (-24, 32)):
                d = moved(rbox(-19, -6, 38, 12, 6), x, y); pen.fill(moved(d, 2, 3.5), pad.dark, .9, 1.5); pen.fill(d, pad.light); pen.edge(d, pad.rim, 1, 3, 1, .8)
        elif style == 'plank':
            q = rpoly([(-20, -56), (34, -56), (22, -14), (2, 56), (-62, 56), (-44, -4)], 14); pen.line(q, pad.line, IN * 1.6); pen.fill(q, pad.mid); pen.edge(q, pad.dark, -7, -8, 7, .85); pen.edge(q, pad.rim, 4, 4, 1.4, .85)
            with pen.clip(q): grain(pen, [[(-60 + i * 4, 40 - i * 26), (-14, 12 - i * 27), (32, -26 - i * 22)] for i in range(4)], pad.dark, 6, .6)
            screw(pen, -28, 34, 9)
    if foot: solid(pen, soften(rpoly([(-88, 52), (26, 52), (24, 82), (-80, 82)], 10), 5), foot, 9, 4)


def trigger(pen, m, trig=GOLD, x=52, y=-78, w=92, h=62, t=15):
    """Guard and trigger, in front of the grip."""
    o = soften(rpoly([(x - 26, y - 14), (x + w + 14, y - 14), (x + w - 2, y + h * .62), (x + w - 24, y + h), (x - 26, y + h)], 15), 6)
    i = soften(rpoly([(x + 2, y + 2), (x + w - 8, y + 2), (x + w - 17, y + h * .5), (x + w - 32, y + h - t), (x + 2, y + h - t)], 11), 5)
    g = cut(o, i); pen.ink(g, m.line, LW)
    tr = curve([(x + 10, y - 6, 0), (x + 40, y - 6, 0), (x + 35, y + 14), (x + 40, y + 36, 0), (x + 18, y + 38, 0), (x + 13, y + 14)])
    pen.ink(tr, m.line, IN)
    if pen.phase == 'line': return
    pen.fill(g, m.mid); pen.edge(g, m.dark, -5, -7, 4, .9); pen.edge(g, m.rim, 3, 4, 1.2, .8)
    pen.fill(tr, trig.mid); pen.edge(tr, trig.dark, -6, -4, 4, .9); pen.edge(tr, trig.rim, 4, 2, 1.2, .9)


def slots(pen, xs, y, w, h, m, slant=0):
    for x in xs:
        p = rpoly([(x - w / 2 + slant, y - h / 2), (x + w / 2 + slant, y - h / 2), (x + w / 2 - slant, y + h / 2), (x - w / 2 - slant, y + h / 2)], min(w, h) * .45); dent(pen, p, m)


def bulge(pen, path, m, shade=8):
    """A raised panel in the body's own colour."""
    if pen.phase == 'line': return
    pen.line(path, blend(m.dark, m.line, .55), 4.5, .95); pen.fill(path, m.mid); pen.edge(path, m.dark, -shade * .7, -shade, shade * .6, .85); pen.edge(path, m.light, 3, 4, 1.4, .95)


def flat(pen, path, m):
    """The top facet of a body: lighter, with a crisp lower edge."""
    if pen.phase == 'line': return
    pen.fill(path, m.light, .8); pen.edge(path, m.rim, 0, 4, 1.2, .9)


def scene(w, h, bg='#4a4642'):
    s = skia.Surface(int(w), int(h)); s.getCanvas().clear(hexc(bg).toColor()); return s


SMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def put(s, im, x, y, k=1.0):
    s.getCanvas().drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(x, y, im.width() * k, im.height() * k), SMP, skia.Paint(AntiAlias=True))
