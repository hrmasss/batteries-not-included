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
