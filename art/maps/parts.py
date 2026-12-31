"""Parts the map props are built from: boards, balls, cloth, books, jars, leaves, pots, grass, stone.

Everything is drawn in author px (8 per world unit; a toy stands about 330 tall). A prop's (0, 0) is where it
touches the floor, at its left end; x goes right, y goes down, so a prop stands in negative y."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
from ink import *
from body import grain

LN = '#260d06'              # the outline
LW, IN = 6.6, 3.6           # round a prop, inside it

OAK = Mat(LN, '#ad5c16', '#e39230', '#f9b44c', '#ffdc94')
HONEY = Mat(LN, '#b86a17', '#ec9f33', '#ffc45c', '#ffe6a6')
WALNUT = Mat(LN, '#5a2a10', '#94501f', '#b9702f', '#e3a25c')
DARK = Mat(LN, '#3d1a0b', '#6b3616', '#854a20', '#b4743c')
GOLD = Mat(LN, '#b56a0a', '#f2a81e', '#ffcb45', '#fff0ae')
RED = Mat(LN, '#8f1a16', '#d5352b', '#ee5a45', '#ffa48c')
BLUE = Mat(LN, '#1a4180', '#2f6fc0', '#559ae0', '#a9d4fb')
GREEN = Mat(LN, '#3c6414', '#699c24', '#8dbf3c', '#cde88a')
YELLOW = Mat(LN, '#c07808', '#f7b51c', '#ffd34a', '#fff2b0')
CREAM = Mat(LN, '#c79f6d', '#f0d9af', '#fbecca', '#fffaf0')
WHITE = Mat(LN, '#b9a893', '#efe6d8', '#fbf6ec', '#ffffff')
PAPER = Mat(LN, '#c99b62', '#f3dcb2', '#fdeecf', '#fffaf0')
CLAY = Mat(LN, '#9a4018', '#d0672c', '#e98a4a', '#ffc08a')
STEEL = Mat(LN, '#6d6d73', '#b3b3b8', '#d8d8dc', '#ffffff')
IRON = Mat(LN, '#26252b', '#45444d', '#63626d', '#a09fab')
LEAF = Mat('#17330a', '#2f6d14', '#57a321', '#8bcb3c', '#d3f08a')
OLIVE = Mat(LN, '#3f5c17', '#6a8c2c', '#88a945', '#c2d987')
STONE = Mat(LN, '#6b5f59', '#a0948c', '#c3b8b0', '#ece4dc')
PINK = Mat(LN, '#b23a63', '#ee7ba0', '#ffa6c0', '#ffe0ea')
TOAST = Mat(LN, '#a35e20', '#d9964a', '#efb870', '#ffe2ae')

PLAIN = {m.mid for m in (GOLD, RED, BLUE, GREEN, YELLOW, CREAM, WHITE, STEEL, IRON)}     # not wood: no grain



def box(x0, y0, x1, y1, r=10): return rbox(x0, y0, x1 - x0, y1 - y0, r)
def line_on(pen): return pen.phase == 'line'


def soft(pen, path, m, shade=12, rim=4, lw=LW, glow=.3, band=.34):
    """A moulded solid: outline, form, a lit band along the top, a crisp light edge."""
    pen.form(path, m, shade, rim, glow, lw=lw, soft=shade * .4)
    if line_on(pen): return
    b = path.getBounds(); h, w = b.height(), b.width()
    with pen.clip(path):
        if band: pen.fill(rbox(b.left() - 30, b.top() - 20, w + 60, h * band + 20, 1), m.light, .55, h * .07 + .8)
        pen.fill(rbox(b.left() - 30, b.bottom() - h * .16, w + 60, h * .3, 1), m.dark, .45, h * .06 + .8)
    pen.edge(path, m.rim, rim, rim * .8, .7, .8)


def woodgrain(pen, path, m, along='x', n=None, a=.5, seed=0):
    """Painted grain: pointed strokes along the board, a few pale ones, small nicks."""
    if line_on(pen): return
    b = path.getBounds(); L, T = (b.width(), b.height()) if along == 'x' else (b.height(), b.width())
    r = random.Random(int(L * 3 + T * 7 + seed)); n = n or int(clamp(L * T / 5200, 3, 90))
    q = (lambda u, v: (b.left() + u, b.top() + v)) if along == 'x' else (lambda u, v: (b.left() + v, b.top() + u))
    with pen.clip(path):
        for i in range(n):
            u, v = r.uniform(-.05, .95) * L, r.uniform(.12, .95) * T; k = r.uniform(.6, 1.4) * clamp(L * .16, 40, 170); w = r.uniform(2, 5.2)
            pen.brush([q(u, v), q(u + k * .5, v + r.uniform(-3, 3)), q(u + k, v + r.uniform(-4, 4))], w, r.choice((m.dark, m.dark, m.light)), a * r.uniform(.5, 1), .8)
        for i in range(max(1, n // 7)):
            u, v = r.uniform(.05, .95) * L, r.uniform(.3, .8) * T; pen.brush([q(u, v), q(u + 2, v + r.uniform(12, 24))], 3, m.dark, .8, .5)


def board(pen, x0, y0, x1, y1, m=OAK, r=12, along=None, lw=LW, top=True, seed=0, joints=()):
    """A plank or a post."""
    p = box(x0, y0, x1, y1, r); along = along or ('x' if x1 - x0 >= y1 - y0 else 'y'); t = min(x1 - x0, y1 - y0)
    soft(pen, p, m, clamp(t * .14, 6, 18), clamp(t * .05, 3, 5), lw, band=.3 if along == 'x' else 0)
    if line_on(pen): return p
    if m.mid not in PLAIN: woodgrain(pen, p, m, along, seed=seed)
    with pen.clip(p):
        if along == 'x' and top:        # the lit top edge, broken here and there
            q = random.Random(int(x0 + x1 + seed)); x = x0 + 12
            while x < x1 - 20:
                k = q.uniform(60, 260); pen.line(poly([(x, y0 + 6), (min(x + k, x1 - 16), y0 + 6)], False), m.rim, 5, .95, .6); x += k + q.uniform(14, 60)
        if along == 'y':
            w = x1 - x0; pen.fill(rbox(x0 + w * .12, y0 + 8, w * .2, y1 - y0 - 16, w * .1), m.light, .6, w * .05); pen.fill(rbox(x1 - w * .26, y0, w * .3, y1 - y0, 1), m.dark, .4, w * .06)
        for j in joints:
            pen.line(poly([(j, y0), (j, y1)], False), LN, IN); pen.line(poly([(j + IN, y0 + 5), (j + IN, y1 - 5)], False), m.rim, 2.4, .7, .4)
    return p


def shape(pen, path, m, along='x', shade=12, lw=LW, rim=4, seed=0, band=.25):
    """Any wooden outline."""
    soft(pen, path, m, shade, rim, lw, band=band); woodgrain(pen, path, m, along, seed=seed)


def inlay(pen, path, m, lw=IN, shade=7, rim=3, glow=.3):
    """A part lying on another: thinner line."""
    pen.form(path, m, shade, rim, glow, lw=lw, soft=shade * .45)


def sunk(pen, path, m, a=1.0):
    """A pressed-in shape."""
    if line_on(pen): return
    pen.fill(moved(path, 1.6, 2.4), m.rim, .7 * a); pen.fill(path, blend(m.mid, m.dark, .35), a); pen.edge(path, m.dark, 3, 4, 1.6, .9 * a)
    pen.line(path, blend(m.dark, LN, .35), 2.2, .8 * a)


def ball(pen, x, y, r, m, lw=LW, ry=None):
    """A turned knob or sphere."""
    p = oval(x, y, r, ry or r); pen.ink(p, m.line, lw)
    if line_on(pen): return p
    pen.fill(p, m.mid); pen.edge(p, m.dark, -r * .3, -r * .34, r * .2, .95); pen.edge(p, m.dark, -r * .1, -r * .12, r * .06, .6); pen.edge(p, m.light, r * .4, r * .36, r * .24, .8); pen.edge(p, m.rim, 2.6, 2.6, .7, .8)
    pen.fill(oval(x - r * .34, y - r * .4, r * .24, r * .16, -35), '#ffffff', .85, max(.5, r * .04)); return p


def tubeshade(pen, path, m, x0, x1, a=1.0):
    """Shade a shape as a round body standing up between x0 and x1."""
    if line_on(pen): return
    w = x1 - x0; b = path.getBounds()
    with pen.clip(path):
        for u, k, c, al, bl in ((.93, .34, m.dark, .9, .07), (.74, .16, m.dark, .3, .05), (.26, .22, m.light, .7, .05), (.17, .07, m.rim, .85, .012)):
            pen.fill(rbox(x0 + w * (u - k / 2), b.top() - 30, w * k, b.height() + 60, 1), c, al * a, max(.8, w * bl))


def can(pen, path, m, lw=LW, a=1.0):
    pen.ink(path, m.line, lw)
    if line_on(pen): return
    b = path.getBounds(); pen.fill(path, m.mid); tubeshade(pen, path, m, b.left(), b.right(), a); pen.edge(path, m.dark, 0, -6, 4, .5)


def shine(pen, path, col='#ffffff', a=.6, blur=1.2):
    if not line_on(pen): pen.fill(path, col, a, blur)


STAR = [(math.sin(math.pi * i / 5) * (1 if i % 2 == 0 else .52), -math.cos(math.pi * i / 5) * (1 if i % 2 == 0 else .52)) for i in range(10)]
def star(x, y, r, rr=.14): return rpoly([(x + a * r, y + b * r) for a, b in STAR], r * rr)
def heart(x, y, r): return curve([(x, y - r * .45, 0), (x + r * .5, y - r * .85), (x + r * .95, y - r * .3), (x + r * .55, y + r * .35), (x, y + r * .85, 0), (x - r * .55, y + r * .35), (x - r * .95, y - r * .3), (x - r * .5, y - r * .85)])
def moon(x, y, r): return cut(oval(x, y, r * .9, r * .9), oval(x + r * .5, y - r * .22, r * .72, r * .72))


def book(pen, x, y, w, h, m, lw=LW, bands=(.13, .47), flip=False):
    """A book lying down: spine to the left, pages to the right. y is its underside."""
    with pen.frame((x + (w if flip else 0), y), 0, sx=-1 if flip else 1):
        p = curve([(w * .06, -h, 0), (w * .96, -h * .98, 0), (w, -h * .9), (w * .985, -h * .80, 0), (w * .955, -h * .5), (w * .985, -h * .2, 0), (w, -h * .1), (w * .96, 0, 0), (w * .06, 0, 0), (0, -h * .22), (-w * .012, -h * .5), (0, -h * .8)])
        pen.ink(p, m.line, lw)
        if line_on(pen): return
        pen.fill(p, m.mid)
        with pen.clip(p):
            pen.fill(rbox(-9, -h * .92, w + 20, h * .3, 1), m.light, .85, h * .03 + .6); pen.fill(rbox(-9, -h * .82, w * .6, h * .1, 3), m.rim, .7, 1.2); pen.fill(rbox(-9, -h * .28, w + 20, h * .4, 1), m.dark, .8, h * .05 + .6)
            c = w * .56; pg = curve([(w * 1.02, -h * .80, 0), (c + 14, -h * .80, 0), (c, -h * .7), (c, -h * .3), (c + 14, -h * .17, 0), (w * 1.02, -h * .17, 0), (w * .955, -h * .5)])
            pen.line(pg, m.line, IN * 1.6); pen.fill(pg, PAPER.mid); pen.edge(pg, PAPER.dark, 6, h * .12, 4, .85); pen.edge(pg, PAPER.rim, -2, -h * .1, 3, .5)
            with pen.clip(pg):
                for i in range(1, max(3, int(h / 16))): pen.line(poly([(c, -h * .8 + h * .63 * i / max(3, int(h / 16))), (w, -h * .8 + h * .63 * i / max(3, int(h / 16)) + 1)], False), PAPER.dark, 2, .75)
            for u in bands:
                q = box(w * u, -h - 4, w * u + clamp(h * .2, 9, 24), 4, 1); pen.line(q, m.line, 3, .7); pen.fill(q, GOLD.mid)
                with pen.clip(q): pen.fill(box(0, -h * .92, w, -h * .64, 1), GOLD.rim, .8, h * .03 + .5); pen.fill(box(0, -h * .26, w, 4, 1), GOLD.dark, .85, h * .04 + .5)
        pen.edge(p, m.rim, 2.6, 3.2, .7, .9)


def tome(pen, x, y, w, h, m, deg=0, lw=LW, side=None):
    """A book standing up, seen from its spine. side: width of the cover seen beside the spine."""
    with pen.frame((x, y), deg):
        if side:
            q = rpoly([(w - 6, -h + 6), (w + side, -h + 16), (w + side, 0), (w - 6, 0)], 5); soft(pen, q, Mat(m.line, blend(m.dark, LN, .2), m.dark, m.mid, m.mid), 8, 3, lw)
        p = rpoly([(0, 0), (0, -h + 4), (w * .5, -h - 5), (w, -h + 4), (w, 0)], 9); can(pen, p, m, lw)
        if line_on(pen): return
        with pen.clip(p):
            for v in (.14, .80):
                t = clamp(h * .07, 9, 26); q = curve([(-2, -h * (1 - v), 0), (w * .5, -h * (1 - v) + 5), (w + 2, -h * (1 - v), 0), (w + 2, -h * (1 - v) + t, 0), (w * .5, -h * (1 - v) + t + 5), (-2, -h * (1 - v) + t, 0)])
                pen.line(q, m.line, 3, .75); pen.fill(q, GOLD.mid)
                with pen.clip(q): pen.fill(rbox(w * .16, -h, w * .2, h, 1), GOLD.rim, .85, w * .04); pen.fill(rbox(w * .74, -h, w * .4, h, 1), GOLD.dark, .75, w * .05)
        pen.edge(p, m.rim, 2.4, 2.6, .7, .8)


def doily(pen, x0, x1, y, h, m, n=5, lw=IN, stitch='#a97b48'):
    """A cloth over a board's front, with a scalloped hem."""
    w = (x1 - x0) / n; pts = [(x0, y, 0), (x1, y, 0), (x1 - 4, y + h * .5, 0)]; hem = []
    for i in range(n):
        a = x1 - 4 - (x1 - x0 - 8) * i / n; b = x1 - 4 - (x1 - x0 - 8) * (i + 1) / n
        for t in (.12, .3, .5, .7, .88): pts.append((lerp(a, b, t), y + h * (.56 + .44 * math.sin(math.pi * t) ** .8)))
        pts.append((b, y + h * .52, 0)); hem.append([(lerp(a, b, t), y + h * (.36 + .42 * math.sin(math.pi * t) ** .8)) for t in (0, .15, .35, .5, .65, .85, 1)])
    p = curve(pts); pen.ink(p, LN, lw)
    if line_on(pen): return
    pen.fill(moved(p, 0, 7), LN, .28, 4); pen.fill(p, m.mid); pen.edge(p, m.dark, 0, -7, 4, .8); pen.fill(box(x0 + 3, y, x1 - 3, y + 8, 2), m.rim, .8, 1.4)
    r = random.Random(int(x0 + y))
    with pen.clip(p):
        for _ in range(int((x1 - x0) / 9)):
            x = r.uniform(x0, x1); q = y + r.uniform(6, h); pen.brush([(x, q), (x + 1, q + r.uniform(6, 15))], 2.4, r.choice((m.dark, m.rim)), .4, .5)
    for s in hem:
        c = resample(s, 12)
        for i in range(0, 12, 3): pen.line(poly(c[i:i + 3], False), stitch, 3, .95)


def leaf(pen, a, b, w, m=LEAF, lw=IN * 1.2, bend=0.0, heart_=False):
    """One leaf from stalk end a to tip b."""
    L = math.dist(a, b); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    with pen.frame(a, deg):
        s = [(0, 0, 0), (-L * .06, -w * .55), (L * .2, -w), (L * .58, -w * .72 + bend), (L, 0, 0), (L * .58, w * .72 + bend), (L * .2, w), (-L * .06, w * .55)] if heart_ else \
            [(0, 0, 0), (L * .22, -w * .8), (L * .5, -w + bend), (L * .82, -w * .5 + bend * .4), (L, 0, 0), (L * .82, w * .5 + bend * .4), (L * .5, w + bend), (L * .22, w * .8)]
        p = curve(s); pen.ink(p, m.line, lw)
        if line_on(pen): return
        up = turn((-.5, -.9), -deg - pen.ang + deg); hi = -1 if up[1] < 0 else 1      # the half that faces the light
        rib = [(L * .02, 0), (L * .5, bend * .8), (L * .93, 0)]; half = curve([(0, 0), (L * .5, bend * .8), (L, 0, 0), (L, hi * w * 2, 0), (0, hi * w * 2, 0)])
        pen.fill(p, blend(m.mid, m.dark, .35))
        with pen.clip(p):
            pen.fill(half, m.mid, 1, .6); pen.fill(moved(half, 0, hi * w * .28), m.light, .85, w * .1)
        pen.edge(p, m.dark, -w * .12, -w * .16, w * .1, .7); pen.edge(p, m.rim, 2, 2.4, .6, .75)
        pen.brush(rib, clamp(w * .16, 2.4, 6), m.rim, .85, .4, peak=.3)
        for u in (.28, .48, .66):
            for q in (-1, 1): pen.brush([(L * u, bend * .7), (L * (u + .13), q * w * .55 + bend * .6)], 2, m.rim if q == hi else m.dark, .5, .4)


def blade(pen, x, y, h, lean, w=16, m=LEAF, lw=IN * 1.1):
    """A blade of grass from (x, y) up."""
    p = curve([(x - w / 2, y, 0), (x - w * .4 + lean * .25, y - h * .5), (x + lean, y - h, 0), (x + w * .5 + lean * .35, y - h * .45), (x + w / 2, y, 0)]); pen.ink(p, m.line, lw)
    if line_on(pen): return
    pen.fill(p, m.mid); pen.edge(p, m.dark, -w * .3, 0, 1.5, .8); pen.edge(p, m.light, w * .3, 0, 1.2, .8); pen.fill(box(x - w, y - h * .22, x + w * 1.5, y + 4, 2), m.dark, 0)


def flower(pen, x, y, r, m, n=5, heart_=GOLD, deg=0, lw=IN * 1.1, squash=.9):
    """An open flower."""
    P = []
    for i in range(n):
        t = 360 * i / n + deg; c = turn((x, y - r * .62), t, (x, y)); c = (c[0], y + (c[1] - y) * squash)
        P.append((oval(*c, r * .44, r * .5, t), t))
    U = union(*[p for p, _ in P]); pen.ink(U, m.line, lw)
    if line_on(pen): return
    pen.fill(U, m.mid)
    for p, t in P:
        pen.edge(p, m.dark, -r * .1, -r * .12, r * .08, .55); pen.edge(p, m.rim, r * .12, r * .14, r * .1, .75); pen.line(p, blend(m.dark, m.line, .1), 2, .55)
        a = turn((x, y - r * .2), t, (x, y)); b = turn((x, y - r * .66), t, (x, y)); pen.brush([a, b], r * .1, m.dark, .6, .6)
    ball(pen, x, y, r * .25, heart_, 2.6)


def plank_star(pen, x, y, r, m):
    sunk(pen, star(x, y, r), m)


def pot(pen, x, y, w, h, m, rim_h=None, lw=LW, taper=.76, rimw=1.0):
    """A flower pot, x its middle, y its foot. w is its width at the rim."""
    rh = rim_h or h * .24; t = w * taper / 2; bw = w / 2 * .92
    b = curve([(x - bw, y - h + rh * .6, 0), (x + bw, y - h + rh * .6, 0), (x + t, y - 8, 0), (x + t - 10, y), (x, y + 0), (x - t + 10, y), (x - t, y - 8, 0)]); can(pen, b, m, lw)
    if not line_on(pen):
        with pen.clip(b): pen.fill(box(x - w, y - h + rh, x + w, y - h + rh + h * .12, 1), LN, .4, h * .03 + 1)
    r = box(x - w / 2 * rimw, y - h, x + w / 2 * rimw, y - h + rh, rh * .3); can(pen, r, m, lw)
    if not line_on(pen): pen.line(poly([(x - w / 2 * rimw + 10, y - h + 5), (x + w / 2 * rimw - 14, y - h + 5)], False), m.rim, 5, .9, .7)


def bush(pen, x, y, w, h, m=LEAF, seed=1, lw=IN * 1.2, fat=.30):
    """A potted plant's leaves: a tall fan behind, arms that droop to the sides, short ones in front. (x, y) is the crown."""
    r = random.Random(seed)
    def one(deg, reach, dim, droop=0.0):
        deg += r.uniform(-5, 5); t = math.radians(deg); reach *= r.uniform(.94, 1.06); k = Mat(m.line, *(blend(c, m.dark, dim) for c in (m.dark, m.mid, m.light, m.rim)))
        b = (x + math.sin(t) * w * .5 * reach, y - math.cos(t) * h * reach + droop * h); a = mixp((x, y), b, .16); L = math.dist(a, b)
        if not line_on(pen): pen.line(poly([(x, y), a], False), m.line, 9); pen.line(poly([(x, y), a], False), k.dark, 4)
        leaf(pen, a, b, L * fat, k, lw, bend=L * .10 * (1 if deg > 0 else -1))
    for d in (-62, 62, -34, 34, 2): one(d, 1, .42)
    for d in (-88, 88, -50, 50, -16, 20): one(d, .86, .1, .06)
    for d in (-72, 74, -26, 30): one(d, .56, 0, .10)


def vine(pen, pts, m=LEAF, size=62, n=7, lw=IN * 1.2, seed=3):
    """A hanging stem with heart leaves on both sides."""
    c = resample(pts, n * 2); s = curve(pts, False)
    if pen.phase != 'fill': pen.line(s, m.line, 11)
    pen.line(s, m.line, 11); pen.line(s, blend(m.mid, m.dark, .3), 5.5); r = random.Random(seed)
    for i in range(1, n * 2 + 1):
        if i % 2 and i < n * 2: continue
        p = c[i]; k = -1 if (i // 2) % 2 else 1; t = r.uniform(48, 72) if i < n * 2 else 90
        a = (p[0] + k * 7 * (i < n * 2), p[1]); b = (a[0] + k * math.cos(math.radians(t)) * size * 1.25, a[1] + math.sin(math.radians(t)) * size * 1.25); leaf(pen, a, b, size * .52 * r.uniform(.9, 1.1), m, lw, heart_=True)


def stone(pen, pts, m=STONE, lw=LW, seed=0):
    p = curve(pts); pen.ink(p, m.line, lw)
    if line_on(pen): return p
    b = p.getBounds(); w, h = b.width(), b.height(); pen.fill(p, m.mid); pen.edge(p, m.dark, -w * .12, -h * .22, h * .1, .9); pen.edge(p, m.light, w * .12, h * .22, h * .1, .8); pen.edge(p, m.rim, 3, 3.5, .8, .8)
    r = random.Random(int(w * h) + seed)
    with pen.clip(p):
        for _ in range(int(w / 26) + 1):
            x, y = b.left() + w * r.uniform(.15, .8), b.top() + h * r.uniform(.25, .8); pen.brush([(x, y), (x + r.uniform(10, 30), y + r.uniform(-4, 6))], r.uniform(3, 6), r.choice((m.dark, m.rim)), .55, .8)
    return p


def glass(pen, path, inner, lid, lw=LW):
    """A see-through jar: what is inside is drawn by inner(), between its back and its shine."""
    pen.ink(path, LN, lw)
    if line_on(pen): return
    b = path.getBounds(); w, h = b.width(), b.height()
    pen.fill(path, '#a8bfc9'); pen.edge(path, '#6d8a9a', -w * .06, -h * .05, w * .05, .9)
    with pen.clip(path):
        inner(); pen.edge(path, '#e9f6fb', w * .05, h * .03, 3, .8); pen.edge(path, '#5d7888', -5, -4, 3, .7)
        pen.fill(rbox(b.left() + w * .1, b.top() + h * .12, w * .09, h * .56, w * .04), '#ffffff', .8, 1.4); pen.fill(oval(b.left() + w * .15, b.top() + h * .76, w * .045, h * .05), '#ffffff', .75, 1); pen.fill(rbox(b.right() - w * .13, b.top() + h * .16, w * .04, h * .6, 3), '#ffffff', .4, 1.4)


# tiles and backdrops ------------------------------------------------------------------------------------------
def wrap(pen, w, fn, h=None):
    """Draw fn so that what leaves one side of a tile comes back in on the other."""
    for dy in ((-h, 0, h) if h else (0,)):
        for dx in (-w, 0, w):
            pen.c.save(); pen.c.translate(dx, dy); fn(); pen.c.restore()


def mute(m, to='#8f8a8c', f=.45, line=None):
    """The same material seen far away: paler, closer to the wall, with a soft brown line."""
    return Mat(line or blend(m.line, to, .55), *(blend(c, to, f) for c in (m.dark, m.mid, m.light, m.rim)))
