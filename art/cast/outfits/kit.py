"""What outfits share: a toy in other materials, fleece, stitches, reflective tape."""
import sys, types
from body import *


def dress(base, **new):
    """The toy with some of its module's materials swapped, as a class to build an outfit on.
    dress(Soldier, GRN=BLUE) draws everything that used GRN in BLUE."""
    mod = vars(sys.modules[base.__module__]); g = {**mod, **new}
    for k in new: assert k in mod, f'{base.__module__} has no {k}'
    def again(f):
        q = types.FunctionType(f.__code__, g, f.__name__, f.__defaults__, f.__closure__); q.__kwdefaults__ = f.__kwdefaults__; return q
    for k, v in mod.items():
        if isinstance(v, types.FunctionType) and v.__module__ == base.__module__: g[k] = again(v)
    same = {id(mod[k]): v for k, v in new.items() if mod[k] is not None}; line = {mod[k].line: v.line for k, v in new.items() if isinstance(mod[k], Mat)}
    d = {}
    for k, v in vars(base).items():
        if isinstance(v, types.FunctionType): d[k] = again(v)
        elif id(v) in same: d[k] = same[id(v)]
        elif k in ('ARM_LINE', 'LEG_LINE', 'BOOT_LINE') and v in line: d[k] = line[v]
    return type(base.__name__, (base,), d)


WOOL = Mat('#1d0d06', '#b98f5c', '#ecd3a4', '#fbeccb', '#fff8e6')


def fleece(pen, pts, m=WOOL, r=9, seed=1, lw=6.5, n=None):
    """Woolly trim: a closed shape with a bumpy edge, filled with small soft balls."""
    rnd = random.Random(seed); base = curve(pts); q = [p[:2] for p in pts] + [pts[0][:2]]
    size = sum(math.dist(a, b) for a, b in zip(q, q[1:])); k = n or max(8, round(size / (r * 1.35)))
    rim = [oval(*p, r * rnd.uniform(.75, 1.05), r * rnd.uniform(.75, 1.05)) for p in resample(q, k)[:-1]]
    p = union(base, *rim); pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    pen.fill(p, m.mid); b = p.getBounds()
    with pen.clip(p):
        y = b.top()
        while y < b.bottom() + r:
            x = b.left() + rnd.uniform(-r, 0)
            while x < b.right() + r:
                e = r * rnd.uniform(.8, 1.15); o = oval(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2), e, e)
                pen.fill(moved(o, 2, 3.5), m.dark, .9, 1.4); pen.fill(o, m.mid); pen.edge(o, m.dark, -2, -3, 2, .35); pen.edge(o, m.light, 4, 5, 2.5, 1); x += r * 1.25
            y += r * 1.05
    pen.edge(p, m.dark, -7, -8, 6, .75); pen.edge(p, m.rim, 3, 3, 1.2, .8)


def stitch(pen, pts, col='#e7c08a', w=3, n=8, a=.95, closed=False):
    """A dashed seam."""
    if pen.phase == 'line': return
    if closed: pts = list(pts) + [pts[0]]
    r = resample([p[:2] for p in pts], n * 5)
    for i in range(0, n * 5, 5): pen.line(poly(r[i:i + 4], False), col, w, a)


def tape(pen, at, clip=None, yellow='#ffd60a', grey='#b9b2ae', line='#1a0503'):
    """Reflective tape. at(u) gives a list of points across the cloth at height u, 0 top to 1 bottom."""
    if pen.phase == 'line': return
    st = lambda a, b: poly(at(a) + at(b)[::-1])
    def go():
        pen.fill(st(0, 1), yellow); pen.fill(st(0, .14), '#fff07a', .8); pen.fill(st(.34, .66), grey); pen.fill(st(.34, .42), '#e9e4e1', .85); pen.fill(st(.6, .66), '#8d8583', .8); pen.fill(st(.86, 1), '#e0a800', .8)
        for u in (.34, .66): pen.line(poly(at(u), False), '#8a6a08', 1.8, .7)
    if clip:
        with pen.clip(clip): go()
    else: go()


def trim(pen, pts, w=9, m=GOLD, closed=False):
    """A raised cord or braid along a line."""
    if pen.phase == 'line': return
    q = curve(pts, closed) if not isinstance(pts, skia.Path) else pts
    pen.line(q, m.line, w + 7); pen.line(q, m.dark, w); pen.line(moved(q, -.8, -1), m.mid, w - 2.5); pen.line(moved(q, -1.6, -2.2), m.rim, 2.2, .85)


def button(pen, x, y, r, m=GOLD, cross=None, lw=5):
    """A sewn button: a raised disc, a ring, and a thread cross when a colour is given."""
    if pen.phase == 'line': return
    o = oval(x, y, r, r); pen.fill(oval(x + 1, y + r * .3, r, r), '#1a0a04', .5, 4); pen.line(o, m.line, lw * 2); pen.fill(o, m.mid); pen.edge(o, m.dark, -r * .2, -r * .28, r * .2, .9); pen.edge(o, m.rim, 2.5, 2.5, 1, .9)
    pen.line(oval(x, y, r * .66, r * .66), m.dark, max(2, r * .11), .9)
    if cross:
        for d in (45, -45): a = turn((r * .38, 0), d); q = poly([(x - a[0], y - a[1]), (x + a[0], y + a[1])], False); pen.line(q, m.line, r * .34); pen.line(q, cross, r * .17)


LEAF = Mat('#2a4408', '#47741a', '#6f9f2c', '#94c648', '#c2e484')


def leaf(pen, x, y, deg, L=30, k=.36, lw=2.2):
    """A pointed leaf from its foot at x, y."""
    with pen.frame((x, y), deg):
        q = curve([(0, 0, 0), (L * .3, -L * k), (L * .72, -L * k * .72), (L, 0, 0), (L * .7, L * k * .7), (L * .28, L * k * .8)])
        pen.line(q, LEAF.line, lw * 2); pen.fill(q, LEAF.mid); pen.edge(q, LEAF.dark, -1, -L * .16, 3, .8); pen.line(poly([(L * .08, 0), (L * .8, 0)], False), LEAF.dark, lw * .8, .9)


PETAL = Mat('#8e1c3a', '#d9486c', '#f77d95', '#ffa6b4', '#ffd6da'); SUN = Mat('#8a4a08', '#e39a14', '#fcc52e', '#ffe06a', '#fff3b8')


def flower(pen, x, y, r, m=PETAL, n=5, deg=0, eye='#fcc52e', lw=2.8):
    """A flat printed flower."""
    ps = [oval(x + math.cos(a) * r * .58, y + math.sin(a) * r * .58, r * .46, r * (.40 if n < 7 else .24), math.degrees(a)) for a in [math.radians(deg - 90 + 360 * i / n) for i in range(n)]]
    for p in ps: pen.line(p, m.line, lw * 2)
    for p in ps: pen.fill(p, m.mid); pen.edge(p, m.dark, -r * .06, -r * .08, 3, .7); pen.edge(p, m.light, r * .07, r * .08, 3, .8)
    o = oval(x, y, r * .27, r * .27); pen.line(o, '#8a4a08', lw * 1.5); pen.fill(o, eye); pen.fill(oval(x - r * .06, y - r * .08, r * .1, r * .08), '#fff0b0', .9)


def stem(pen, pts, w=5): q = curve(pts, False); pen.line(q, LEAF.line, w + 2.5, .9); pen.line(q, LEAF.mid, w - 1)


def hose(pen, pts, w, m, lw=7):
    """A ribbed rubber hose worn as a strap."""
    strap(pen, pts, w, m, lw)
    if pen.phase == 'line': return
    c = resample(pts, 40); n = [(c[min(i + 1, 40)][0] - c[max(i - 1, 0)][0], c[min(i + 1, 40)][1] - c[max(i - 1, 0)][1]) for i in range(41)]
    off = lambda k: poly([(p[0] - d[1] / (math.hypot(*d) or 1) * k * w, p[1] + d[0] / (math.hypot(*d) or 1) * k * w) for p, d in zip(c, n)], False)
    for k in (-.1, .45): pen.line(off(k), m.line, 3.4, .55); pen.line(off(k - .1), m.light, 2.6, .7)
    pen.line(off(-.55), m.rim, 4, .75, 1)


def epaulette(pen, W, k=1.0, g=GOLD):
    """A gold shoulder board with a fringe, W half its width, centred on 0, 0."""
    n = 9
    def fringe():
        for i in range(n):
            u = -1 + 2 * i / (n - 1); x = u * W * .96; y = 6 + 8 * (1 - u * u); l = 32 * k; q = rpoly([(x - 5.6 * k, y), (x + 5.6 * k, y), (x * 1.13 + 6 * k, y + l), (x * 1.13 - 6 * k, y + l)], 5); pen.ink(q, g.line, 5)
            if pen.phase != 'line': pen.line(q, g.line, 4); pen.fill(q, g.mid); pen.edge(q, g.dark, -4, -6, 2, .8); pen.edge(q, g.rim, 2.5, 0, .8, .8)
        d = curve([(-W * 1.08, 12), (-W * .94, -8), (-W * .5, -25), (0, -30), (W * .5, -25), (W * .94, -8), (W * 1.08, 12), (W * .6, 21), (0, 25), (-W * .6, 21)]); pen.ink(d, g.line, 6)
        if pen.phase != 'line':
            pen.fill(d, g.mid); pen.edge(d, g.dark, -5, -8, 6, .8); pen.edge(d, g.rim, 4, 4, 1.5, .9); pen.line(curve([(-W, 2), (-W * .5, 10), (0, 13), (W * .5, 10), (W, 2)], False), g.dark, 4, .95); pen.line(curve([(-W, 5), (-W * .5, 13), (0, 16), (W * .5, 13), (W, 5)], False), g.rim, 2.4, .9)
            pen.line(oval(0, -10, W * .58, 11), g.dark, 3, .6)
    pen.two(fringe)


def swirl(pen, pts, w=6, m=GOLD):
    """Gold braid sewn on as a curl."""
    q = curve(pts, False); pen.line(q, m.line, w + 4.5); pen.line(q, m.mid, w); pen.line(moved(q, -1, -1.4), m.rim, 1.8, .7)
