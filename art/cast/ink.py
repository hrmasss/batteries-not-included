"""Drawing engine: paths, painted form, bendable limbs, hair sheets. Skia, no images in.

The idea of a cel renderer with a swept limb and tapered brush marks comes from
astra-6.3 in github.com/vastxie/pure-code-animation (MIT, (c) 2026 vastxie). No code copied.

Coordinates are pixels of the 1096 x 1435 target pictures. y points down.
"""
import math, random
import skia

W, H = 1096, 1435


def hexc(c, a=1.0):
    if isinstance(c, str):
        c = int(c.lstrip('#'), 16)
    return skia.Color4f((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255, a)


def blend(a, b, f):
    a, b = (int(x.lstrip('#'), 16) for x in (a, b))
    f = max(0, min(1, f))
    return '#%02x%02x%02x' % tuple(round((a >> s & 255) * (1 - f) + (b >> s & 255) * f) for s in (16, 8, 0))


def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mixp(a, b, t): return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
def down(a): return (math.sin(math.radians(a)), math.cos(math.radians(a)))   # 0 = down, + = to the right


def turn(p, deg, o=(0, 0)):
    """Clockwise on screen, about o."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)


def key(k, t):
    """Smooth interpolation through (t, value) pairs."""
    if t <= k[0][0]: return k[0][1]
    for (a, va), (b, vb) in zip(k, k[1:]):
        if t <= b: return lerp(va, vb, smooth((t - a) / (b - a)))
    return k[-1][1]


def catmull(pts, t):
    """Point on a Catmull-Rom curve, t in 0..1 over the whole list."""
    n = len(pts) - 1
    x = clamp(t) * n; i = min(int(x), n - 1); u = x - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
    return tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


def resample(pts, n):
    """n+1 points at even spacing along the curve through pts."""
    fine = [catmull(pts, i / 160) for i in range(161)]
    acc = [0]
    for a, b in zip(fine, fine[1:]): acc.append(acc[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n + 1):
        d = acc[-1] * i / n
        while j < 159 and acc[j + 1] < d: j += 1
        seg = acc[j + 1] - acc[j] or 1
        out.append(mixp(fine[j], fine[j + 1], clamp((d - acc[j]) / seg)))
    return out


def curve(pts, closed=True, path=None, tension=1.0):
    """Smooth path through points. A point given as (x, y, 0) is a sharp corner."""
    p = path or skia.Path()
    n = len(pts)
    at = lambda i: pts[i % n] if closed else pts[clamp(i, 0, n - 1)]
    p.moveTo(*pts[0][:2])
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        s = tension / 6
        c1 = b[:2] if len(b) > 2 else (b[0] + (c[0] - a[0]) * s, b[1] + (c[1] - a[1]) * s)
        c2 = c[:2] if len(c) > 2 else (c[0] - (d[0] - b[0]) * s, c[1] - (d[1] - b[1]) * s)
        p.cubicTo(*c1, *c2, *c[:2])
    if closed: p.close()
    return p


def poly(pts, closed=True):
    p = skia.Path(); p.addPoly([skia.Point(*q[:2]) for q in pts], closed); return p


def oval(x, y, rx, ry, deg=0):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    if deg:
        m = skia.Matrix(); m.setRotate(deg, x, y); p.transform(m)
    return p


def rbox(x, y, w, h, r):
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return p


def union(*ps):
    b = skia.OpBuilder()
    for p in ps: b.add(p, skia.kUnion_PathOp)
    try: return b.resolve()
    except RuntimeError: pass
    out = ps[0]                 # the solver sometimes gives up on near-touching edges: go one by one, nudged
    for i, p in enumerate(ps[1:]):
        for d in (0, .013, .037, .11):
            try: out = skia.Op(out, moved(p, d, d * .7), skia.kUnion_PathOp); break
            except RuntimeError: continue
    return out


def _op(a, b, k):
    for d in (0, .013, .037, .11):
        try: return skia.Op(a, moved(b, d, d * .7), k)
        except RuntimeError: continue
    return a


def cut(a, b): return _op(a, b, skia.kDifference_PathOp)
def both(a, b): return _op(a, b, skia.kIntersect_PathOp)


def rpoly(pts, r=6):
    """Polygon with rounded corners."""
    p = skia.Path(); n = len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        u = mixp(b, a, min(.5, r / max(1, math.dist(a, b)))); v = mixp(b, c, min(.5, r / max(1, math.dist(b, c))))
        (p.lineTo if i else p.moveTo)(*u); p.quadTo(*b, *v)
    p.close(); return p


def soften(path, r=6):
    """Round the outer corners of any shape."""
    pt = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2 * r, StrokeJoin=skia.Paint.kRound_Join)
    s = skia.Path(); pt.getFillPath(path, s); inner = cut(path, s)
    s = skia.Path(); pt.getFillPath(inner, s); return union(inner, s)


def moved(p, dx, dy):
    q = skia.Path(p); q.offset(dx, dy); return q


class Mat:
    """A material: line, dark, mid, light, rim."""
    def __init__(s, line, dark, mid, light, rim): s.line, s.dark, s.mid, s.light, s.rim = line, dark, mid, light, rim
    def far(s, f=.22, to='#1a0a18'):
        return Mat(s.line, *(blend(c, to, f) for c in (s.dark, s.mid, s.light)), blend(s.rim, s.mid, .55))


class Pen:
    """Draws on a Skia canvas. phase 'line' draws outlines only, 'fill' everything else."""
    def __init__(s, w=W, h=H, scale=1.0, origin=(0, 0)):
        s.surface = skia.Surface(max(1, round(w * scale)), max(1, round(h * scale)))
        s.c = s.surface.getCanvas(); s.c.clear(0)
        s.c.scale(scale, scale); s.c.translate(-origin[0], -origin[1])
        s.phase = 'both'; s.ang = 0.0; s.lw = 7.8; s.noink = None

    def image(s): return s.surface.makeImageSnapshot()

    # frames -----------------------------------------------------------
    def frame(s, at=(0, 0), deg=0, o=(0, 0), sx=1, sy=1):
        """with pen.frame(at, deg, o): local point o lands on `at`, turned by deg."""
        pen = s
        class F:
            def __enter__(f):
                pen.c.save(); pen.c.translate(*at); pen.c.rotate(deg); pen.c.scale(sx, sy); pen.c.translate(-o[0], -o[1])
                f.a = pen.ang; pen.ang += deg
            def __exit__(f, *_): pen.c.restore(); pen.ang = f.a
        return F()

    def clip(s, path):
        pen = s
        class F:
            def __enter__(f): pen.c.save(); pen.c.clipPath(path, True)
            def __exit__(f, *_): pen.c.restore()
        return F()

    def two(s, fn):
        """All outlines of fn first, then all its fills: no line at a joint."""
        if s.phase != 'both': return fn()
        s.phase = 'line'; fn(); s.phase = 'fill'; fn(); s.phase = 'both'

    # marks ------------------------------------------------------------
    def ink(s, path, col='#1b0710', w=None):
        """Outline outside a silhouette. Draw the fill after it."""
        if s.phase == 'fill': return
        if s.noink:
            m = s.c.getTotalMatrix(); s.c.save(); s.c.resetMatrix(); s.c.clipPath(s.noink, skia.ClipOp.kDifference, True); s.c.setMatrix(m)
        s.c.drawPath(path, skia.Paint(Color4f=hexc(col), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                     StrokeWidth=2 * (w or s.lw), StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap))
        if s.noink: s.c.restore()

    def bare(s, path):
        """No outline inside this shape: for places where two parts run into each other."""
        pen = s; path = skia.Path(path); path.transform(s.c.getTotalMatrix())      # held in canvas pixels, so inner frames do not move it
        class F:
            def __enter__(f): f.o = pen.noink; pen.noink = path
            def __exit__(f, *_): pen.noink = f.o
        return F()

    def fill(s, path, col, a=1.0, blur=0):
        if s.phase == 'line': return
        p = skia.Paint(Color4f=hexc(col, a), AntiAlias=True)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.c.drawPath(path, p)

    def grad(s, path, c0, c1, p0, p1, a=1.0):
        if s.phase == 'line': return
        sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [hexc(c0, a).toColor(), hexc(c1, a).toColor()])
        s.c.drawPath(path, skia.Paint(Shader=sh, AntiAlias=True))

    def glow(s, x, y, rx, ry, col, a=1.0, deg=0):
        if s.phase == 'line': return
        c = hexc(col)
        sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), 1, [hexc(col, a).toColor(), hexc(col, a * .5).toColor(), hexc(col, 0).toColor()], [0, .5, 1])
        s.c.save(); s.c.translate(x, y); s.c.rotate(deg); s.c.scale(rx, ry)
        s.c.drawCircle(0, 0, 1, skia.Paint(Shader=sh, AntiAlias=True)); s.c.restore()

    def line(s, path, col, w=4.0, a=1.0, blur=0):
        if s.phase == 'line': return
        p = skia.Paint(Color4f=hexc(col, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                       StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.c.drawPath(path, p)

    def brush(s, pts, w, col, a=1.0, blur=0, n=24, peak=.5):
        """A mark with pointed ends."""
        if s.phase == 'line': return
        c = resample(pts, n); L, R = [], []
        for i, p in enumerate(c):
            q, r = c[min(i + 1, n)], c[max(i - 1, 0)]
            dx, dy = q[0] - r[0], q[1] - r[1]; d = math.hypot(dx, dy) or 1
            u = i / n; u = u / peak * .5 if u < peak else .5 + (u - peak) / (1 - peak) * .5
            k = w / 2 * math.sin(math.pi * clamp(u)) ** .7
            L.append((p[0] - dy / d * k, p[1] + dx / d * k)); R.append((p[0] + dy / d * k, p[1] - dx / d * k))
        s.fill(poly(L + R[::-1]), col, a, blur)

    def edge(s, path, col, dx, dy, blur, a, mul=False):
        """Colour the band of the shape that a copy moved by (dx, dy) on screen leaves uncovered. mul: tint what is there."""
        if s.phase == 'line' or a <= 0: return
        dx, dy = turn((dx, dy), -s.ang)
        b = path.getBounds(); b.outset(60, 60)
        s.c.save(); s.c.clipPath(path, True); s.c.saveLayer(b, skia.Paint(BlendMode=skia.BlendMode.kMultiply) if mul else None)
        s.c.drawRect(b, skia.Paint(Color4f=hexc(col, a)))
        q = moved(path, dx, dy)
        p = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.c.drawPath(q, p); s.c.restore(); s.c.restore()

    def form(s, path, m, shade=16, rim=5, glowx=.35, soft=None, sa=.95, ra=.85, ink=True, lw=None):
        """A painted solid: outline, base, soft shadow away from the light, crisp rim to the light."""
        if ink: s.ink(path, m.line, lw)
        if s.phase == 'line': return
        s.fill(path, m.mid)
        soft = soft if soft is not None else shade * .55
        if glowx: s.edge(path, m.light, shade * .9, shade * .5, shade * .8, glowx)
        s.edge(path, m.dark, -shade, -shade * .7, soft, sa)
        s.edge(path, m.dark, -shade * .35, -shade * .35, soft * .3, sa * .45)
        if rim: s.edge(path, m.rim, rim, rim * .45, .8, ra)


def ramp(k, t):
    """Colour at t along [(t, colour), ...]."""
    if t <= k[0][0]: return k[0][1]
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return blend(p, q, smooth((t - a) / (b - a)))
    return k[-1][1]


class Limb:
    """A bent tube: joints a, b, c, a radius along it and a sideways shift of its middle.
    t: 0 = first joint, .5 = middle joint, 1 = last joint. side: -1 .. 1 across."""
    def __init__(s, a, b, c, r, off=None, n=48, bend=.16):
        s.r = (lambda t: key(r, t)); s.off = (lambda t: key(off, t)) if off else (lambda t: 0)
        s.n, s.j = n, (a, b, c)
        # round the middle joint: the spine cuts the corner a little
        def spine(t):
            lo, hi = .5 - bend, .5 + bend
            if t <= lo: return mixp(a, b, t * 2)
            if t >= hi: return mixp(b, c, t * 2 - 1)
            p, q, u = mixp(a, b, lo * 2), mixp(b, c, hi * 2 - 1), (t - lo) / (hi - lo)
            m = b
            return mixp(mixp(p, m, u), mixp(m, q, u), u)
        s.spine = spine
        d1 = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])); d2 = math.degrees(math.atan2(c[0] - b[0], c[1] - b[1]))
        s.fold = (d1 - d2 + 180) % 360 - 180   # + when the lower half swings back

    def normal(s, t):
        p, q = s.spine(clamp(t - .012)), s.spine(clamp(t + .012))
        dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy) or 1
        return (dy / d, -dx / d)            # points to screen right when the limb hangs down

    def pt(s, t, side=0.0, k=1.0):
        u = clamp(t); p, n, r = s.spine(u), s.normal(u), s.r(u)
        over = (t - u)
        x, y = p[0] + n[0] * (side * r * k + s.off(u)), p[1] + n[1] * (side * r * k + s.off(u))
        if over:
            L = 2 * math.dist(s.j[1], s.j[2] if over > 0 else s.j[0]); x += -n[1] * over * L; y += n[0] * over * L
        return (x, y)

    def path(s, t0=0.0, t1=1.0, pad=0.0, cap0=True, cap1=True, flare=None):
        """Silhouette of the stretch t0..t1. pad widens it."""
        m = max(6, int(s.n * (t1 - t0)))
        ts = [lerp(t0, t1, i / m) for i in range(m + 1)]
        rs = [s.r(t) + pad + (flare((t - t0) / (t1 - t0)) if flare else 0) for t in ts]
        def e(t, r, side):
            p, n = s.spine(clamp(t)), s.normal(clamp(t)); w = side * r + s.off(t); return (p[0] + n[0] * w, p[1] + n[1] * w)
        L = [e(t, r, -1) for t, r in zip(ts, rs)]; R = [e(t, r, 1) for t, r in zip(ts, rs)]
        if abs(s.fold) < 14:
            out = [poly(L + R[::-1])]
        else:
            out = [poly([L[i], L[i + 1], R[i + 1], R[i]]) for i in range(m)]
            out += [oval(*mixp(L[i], R[i], .5), rs[i], rs[i]) for i in range(1, m) if abs(ts[i] - .5) < .17]
        if cap0: out.append(oval(*mixp(L[0], R[0], .5), rs[0], rs[0]))
        if cap1: out.append(oval(*mixp(L[-1], R[-1], .5), rs[-1], rs[-1]))
        return union(*out)

    def band(s, t0, t1, s0=-1.0, s1=1.0, pad=0.0, bow=0.0, n=14, bow1=None):
        """A strip across or along the limb. bow curves its ends like a ring seen from above."""
        def q(t, side):
            r = s.r(clamp(t)); k = 1 + pad / r; bw = bow if bow1 is None else lerp(bow, bow1, (t - t0) / (t1 - t0))
            return s.pt(t + bw * (1 - side * side), side, k)
        A = [q(t0, lerp(s0, s1, i / n)) for i in range(n + 1)]
        B = [q(lerp(t0, t1, i / n), s1) for i in range(1, n)]
        C = [q(t1, lerp(s1, s0, i / n)) for i in range(n + 1)]
        E = [q(lerp(t1, t0, i / n), s0) for i in range(1, n)]
        return poly(A + B + C + E)

    def along(s, side, t0, t1, n=10): return [s.pt(lerp(t0, t1, i / n), side) for i in range(n + 1)]
    def across(s, t, bow=0.0, s0=-1.0, s1=1.0, pad=0.0, n=10):
        return [s.pt(t + bow * (1 - (v := lerp(s0, s1, i / n)) ** 2), v, 1 + pad / s.r(clamp(t))) for i in range(n + 1)]


class Hair:
    """line, deep, dark, mid, light, rim."""
    def __init__(s, line, deep, dark, mid, light, hot, rim): s.line, s.deep, s.dark, s.mid, s.light, s.hot, s.rim = line, deep, dark, mid, light, hot, rim


class Sheet:
    """Hair as a surface: guide curves run with the flow, strands are drawn between them."""
    N = 100
    def __init__(s, guides, warp=None):
        s.g = [resample([warp(p) for p in g] if warp else g, s.N) for g in guides]

    def at(s, side, t):
        x = clamp(t) * s.N; i = min(int(x), s.N - 1); u = x - i
        return catmull([mixp(g[i], g[i + 1], u) for g in s.g], side) if len(s.g) > 2 else \
            mixp(mixp(s.g[0][i], s.g[0][i + 1], u), mixp(s.g[1][i], s.g[1][i + 1], u), side)

    def outline(s):
        k = [i / 8 for i in range(1, 8)]
        return poly(s.g[0] + [s.at(v, 1) for v in k] + s.g[-1][::-1] + [s.at(1 - v, 0) for v in k])

    def strand(s, side, w, t0, t1, n=40):
        L, R = [], []
        for i in range(n + 1):
            u = i / n; k = w * math.sin(math.pi * clamp(u * .96 + .02)) ** .6; t = lerp(t0, t1, u)
            L.append(s.at(clamp(side - k), t)); R.append(s.at(clamp(side + k), t))
        return poly(L + R[::-1])

    def patch(s, s0, s1, t0, t1, n=10):
        A = [s.at(lerp(s0, s1, i / n), t0) for i in range(n + 1)]; B = [s.at(s1, lerp(t0, t1, i / n)) for i in range(1, n)]
        return poly(A + B + [s.at(lerp(s1, s0, i / n), t1) for i in range(n + 1)] + [s.at(s0, lerp(t1, t0, i / n)) for i in range(1, n)])

    def draw(s, pen, h, tone=0.0, hot=(.5, .5), rim=0.0, seed=1, locks=None, lw=None, hotw=.4, ink=True, ends=(.0, .0), side=0.0):
        """Hair as locks lying side by side, each lit on one flank and dark on the other.
        tone < 0 is darker. hot = (side, t) of the shine. rim = pink back light along side 0.
        ends = how dark the root and the tip go. side = how dark side 1 goes."""
        path = s.outline()
        if ink: pen.ink(path, h.line, lw)
        if pen.phase == 'line': return
        rnd = random.Random(seed)
        d = lambda c: blend(c, h.deep, -tone) if tone < 0 else c
        width = max(math.dist(s.at(0, t), s.at(1, t)) for t in (.2, .35, .5, .65, .8))
        n = locks or max(2, round(width / 26))
        cuts = [0]
        for i in range(n): cuts.append(cuts[-1] + rnd.choice((.45, .8, 1.1, 1.6)))
        cuts = [c / cuts[-1] for c in cuts]; px = 1 / width
        near = lambda v: math.exp(-((v - hot[0]) / hotw) ** 2)
        pen.fill(path, d(h.mid))
        with pen.clip(path):
            # the big form: one soft shine, dark towards side 1
            for k, c, al in ((1.0, h.light, .55), (.6, h.light, .6), (.32, h.hot, .4)):
                pen.fill(s.strand(hot[0], hotw * k, hot[1] - .42 * k - .1, hot[1] + .42 * k + .1), d(c), al, 9)
            pen.fill(s.strand(1, .30, -.1, 1.1), d(h.dark), .6, 10)
            for i in range(n * 2):          # broad soft strands
                v = rnd.random(); w = rnd.uniform(3, 8) * px; q = rnd.uniform(-.1, .45)
                pen.fill(s.strand(v, w, q, q + rnd.uniform(.45, .8)), d(blend(h.dark, h.mid, rnd.uniform(0, .5))), .5, 2.2)
            for a, b in zip(cuts, cuts[1:]):    # locks: a dark fold beside a lit crest
                w = b - a; m = (a + b) / 2; g = near(m); q = rnd.uniform(-.08, .12); e = rnd.uniform(.72, 1.05)
                pen.fill(s.strand(b - w * .12, w * .2, q, e), d(h.dark), .85, 2)
                t = hot[1] + rnd.uniform(-.1, .1)
                pen.fill(s.strand(m - w * .12, w * .26, t - .34, t + .34), d(h.light), .3 + .5 * g, 2)
                pen.fill(s.strand(m - w * .2, min(w * .12, 4 * px), t - .24, t + .2), d(h.hot), .2 + .75 * g, 1.3)
            for i in range(n * 2):          # thin lights
                v = clamp(rnd.gauss(hot[0], hotw * .7)); t = hot[1] + rnd.uniform(-.16, .16); l = rnd.uniform(.1, .26)
                pen.fill(s.strand(v, rnd.uniform(.8, 2) * px, t - l, t + l), d(h.hot), .75 * near(v), .7)
            if side: pen.fill(s.strand(1, side, -.1, 1.1), d(h.deep), .7, 7)
            if ends[0]: pen.fill(s.patch(-.1, 1.1, -.05, ends[0]), d(h.deep), .75, 9)
            if ends[1]: pen.fill(s.patch(-.1, 1.1, 1 - ends[1], 1.05), d(h.deep), .75, 9)
            for a in cuts[1:-1]:
                q = rnd.uniform(-.05, .25); pen.fill(s.strand(a, 1.9 * px, q, q + rnd.uniform(.45, .85)), d(h.line), .75, .5)
            if rim:
                pen.fill(s.strand(0, .10 * rim, .02, .93), h.rim, .95, .7)
                pen.fill(s.strand(.17 * rim, .034 * rim, .12, .75), h.rim, .85, .6)
                pen.fill(s.strand(.27 * rim, .02 * rim, .2, .6), h.rim, .55, .6)
