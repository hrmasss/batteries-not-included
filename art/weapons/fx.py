"""Effects: flashes per kind of gun, flame, smoke, blast, sparks and the pop.
Hot shapes are drawn as they are (blend normal). Names ending in glow, and the tracer, are light and get added.
Each function draws round its origin. size and look follow the effects picture."""
from kit import *

ED = '#3a1206'
HOT = ('#f2540c', '#ff9a14', '#ffd23a', '#fff8cf')          # rim, body, inner, core
ICE = ('#1478d8', '#28c0f4', '#9af2ff', '#f4ffff')
SOL = ('#e0640a', '#ffb416', '#ffe45a', '#fffce0')


def star(n, r0, r1, seed=1, sx=1.0, sy=1.0, wob=.16, curved=.55, cx=0, cy=0, a0=0):
    """A burst with n points; its sides bow in."""
    r = random.Random(seed); p = skia.Path(); tip = []
    for i in range(n):
        a = a0 + 360 / n * (i + r.uniform(-.16, .16)); k = r1 * (1 + r.uniform(-wob, wob)); tip.append((a, k))
    pt = lambda a, k: (cx + math.cos(math.radians(a)) * k * sx, cy + math.sin(math.radians(a)) * k * sy)
    p.moveTo(*pt(*tip[0]))
    for (a, k), (b, l) in zip(tip, tip[1:] + [(tip[0][0] + 360, tip[0][1])]):
        m = (a + b) / 2; v = pt(m, r0); c1, c2 = pt(a + (m - a) * curved, r0 * 1.25), pt(b - (b - m) * curved, r0 * 1.25)
        p.quadTo(*c1, *v); p.quadTo(*c2, *pt(b, l))
    p.close(); return p


def tongue(L, w, tips, back=0, seed=1):
    """A jet of flame to the right: tips = [(angle, length share)] fans from the muzzle."""
    q = [(back, -w * .42, 0)]
    for i, (a, k) in enumerate(tips):
        x, y = math.cos(math.radians(a)) * L * k, math.sin(math.radians(a)) * L * k
        if i: b, l = tips[i - 1]; m = math.radians((a + b) / 2); d = L * min(k, l) * .52; q.append((math.cos(m) * d, math.sin(m) * d * 1.05, 0))
        q.append((x, y, 0))
    q.append((back, w * .42, 0)); p = skia.Path(); p.moveTo(*q[0][:2])
    for a, b in zip(q, q[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; out = math.copysign(L * .018, my or 1); p.quadTo(mx, my + out, *b[:2])
    p.close(); return p


def hot(pen, fn, cols=HOT, ks=(1, .8, .56, .32), line=6.5):
    """The same shape four times, smaller and hotter."""
    pen.ink(fn(1), ED, line)
    if pen.phase == 'line': return
    for k, c in zip(ks, cols): p = fn(k); pen.fill(p, c); 
    pen.edge(fn(1), cols[1], 5, 5, 3, .5)


def chips(pen, pts, cols=HOT, w=11, L=34):
    for x, y, a, k in pts:
        with pen.frame((x, y), a):
            p = curve([(-L * k / 2, 0, 0), (0, -w * k / 2), (L * k / 2, 0, 0), (0, w * k / 2)]); pen.ink(p, ED, 5); pen.fill(p, cols[1]); pen.fill(curve([(-L * k * .3, 0, 0), (0, -w * k * .22), (L * k * .3, 0, 0), (0, w * k * .22)]), cols[2])


def scaled(p, k, ky=None):
    m = skia.Matrix(); m.setScale(k, ky if ky is not None else k); q = skia.Path(p); q.transform(m); return q


# flashes: x = 0 is the muzzle ------------------------------------------------
def flash_small(pen):
    p = union(star(8, 30, 74, 3, 1.15, .95, cx=0), tongue(120, 50, [(-20, .7), (0, 1), (22, .66)]))
    p.offset(24, 0); hot(pen, lambda k: moved(scaled(moved(p, -24, 0), k), 24 + (1 - k) * 6, 0)); chips(pen, [(96, -66, -36, .9), (92, 64, 36, .8)])
def flash_long(pen):
    t = [(-34, .52), (-19, .8), (-7, .92), (3, 1.06), (14, .9), (27, .66), (40, .42)]
    p = tongue(250, 70, t); hot(pen, lambda k: scaled(p, k, k * .92 if k < 1 else 1)); chips(pen, [(70, -92, -48, 1.2), (150, -92, -28, .9), (78, 92, 50, 1.1)])
def flash_beam(pen):
    p = union(tongue(330, 58, [(-9, .55), (0, 1), (9, .55)]), star(6, 26, 92, 5, .55, 1.15, cx=22)); hot(pen, lambda k: scaled(p, k, k * .95), ICE)
    for x, r, w in ((96, 56, 7), (168, 40, 6)):         # rings the shot leaves behind
        pen.ink(cut(oval(x, 0, r * .34, r), oval(x, 0, r * .34 - w, r - w)), ED, 4); pen.fill(cut(oval(x, 0, r * .34, r), oval(x, 0, r * .34 - w, r - w)), ICE[2])
def flash_wide(pen):
    t = [(-58, .5), (-43, .84), (-27, .82), (-13, 1.02), (2, .94), (16, 1.04), (30, .8), (46, .86), (60, .5)]
    p = tongue(215, 100, t); hot(pen, lambda k: scaled(p, k)); chips(pen, [(196, -110, -30, 1.1), (222, -44, -12, 1), (226, 40, 12, 1), (188, 112, 32, 1.1), (120, -148, -52, .9), (116, 148, 52, .9)])
def flash_boom(pen):
    puff(pen, [(30, -74, 44), (96, -84, 38), (30, 76, 44), (100, 82, 38), (150, -34, 36), (152, 40, 34)], HOT[0], '#a82c06', '#ff8a30')
    p = star(9, 62, 138, 9, 1.05, .95, cx=56); hot(pen, lambda k: moved(scaled(moved(p, -56, 0), k), 56, 0), line=5)
def flash_spark(pen):       # a goo gun's flash: round drops
    p = union(star(7, 34, 86, 11, 1.2, .9, curved=.3, cx=38), oval(30, 0, 46, 38)); hot(pen, lambda k: moved(scaled(moved(p, -38, 0), k), 38, 0), ('#e8395f', '#ff8a24', '#ffd83a', '#fffbe0'))
    for x, y, r, c in ((112, -58, 13, '#5ccc3e'), (136, 8, 11, '#24b4d8'), (104, 60, 14, '#8a5ad0')): pen.ink(oval(x, y, r, r), ED, 5); pen.fill(oval(x, y, r, r), c); pen.fill(oval(x - r * .3, y - r * .35, r * .36, r * .28), '#ffffff', .95)


def light(pen, rx, ry, col, core, x=0, y=0, a=.85):
    pen.glow(x, y, rx, ry, col, a); pen.glow(x, y, rx * .5, ry * .5, core, a * .8)
def muzzle_flash_glow(pen): light(pen, 170, 120, '#ff8a1e', '#ffd070', 34)
def flash_ice_glow(pen): light(pen, 190, 110, '#1e8cff', '#8ae4ff', 50)
def thrust_glow(pen): light(pen, 104, 168, '#ff7a14', '#ffc25a', 0, 96, .8)
def frag_blast_glow(pen): light(pen, 420, 420, '#ff7412', '#ffd98a', 0, 0, .9)
def spark_glow(pen): light(pen, 60, 60, '#ff9a30', '#ffe8b0')
def tracer(pen):
    """Head at (0, 0), tail to the left."""
    for w, L, c, a, b in ((17, 300, '#ff7a14', .55, 7), (9, 280, '#ffb43a', .9, 2.5), (4.5, 220, '#fff4c8', 1, .8)):
        pen.fill(curve([(6, 0), (-14, -w), (-L * .4, -w * .5), (-L, 0, 0), (-L * .4, w * .5), (-14, w)]), c, a, b)


# flame and smoke -------------------------------------------------------------
def fire(pen, w, h, seed):
    r = random.Random(seed)
    def f(k, s=1):
        W, H = w * k, h * (.25 + .75 * k) if k < 1 else h
        j = lambda v: v + r.uniform(-.0, .0)
        return curve([(-W * .62, 0, 0), (-W, H * .24), (-W * .86, H * .56), (-W * .94 * s, H * .72, 0), (-W * .5, H * .66), (-W * .36, H * .8), (W * .06 * s, H, 0), (W * .34, H * .78), (W * .46, H * .62), (W * .92 * s, H * .74, 0), (W * .88, H * .5), (W, H * .22), (W * .62, 0, 0)], tension=.9)
    p = f(1); pen.ink(p, ED, 6); pen.grad(p, '#ff8a16', '#ee4408', (0, 0), (0, h)); pen.edge(p, '#ffb640', 5, 0, 3, .6)
    pen.fill(f(.72), '#ffb01e'); pen.fill(f(.5), '#ffdc4a', 1, 1); pen.fill(f(.3), '#fffbe0', 1, 1.5)
def thrust_flame(pen): fire(pen, 48, 250, 1)
def thrust_flame_b(pen):
    with pen.frame((0, 0), sx=-1, sy=.9): fire(pen, 44, 250, 2)


def puff(pen, balls, mid, dark, light_, rim=None, ink=True, lw=6.5, line=ED):
    """A cloud of balls, each shaded, back to front."""
    if ink: pen.ink(union(*[oval(x, y, r, r) for x, y, r in balls]), line, lw)
    if pen.phase == 'line': return
    al = union(*[oval(x, y, r, r) for x, y, r in balls])
    pen.fill(al, mid)
    with pen.clip(al):
        for x, y, r in balls:
            b = oval(x, y, r, r); pen.fill(oval(x + r * .08, y + r * .12, r * 1.06, r * 1.06), dark, .55, r * .1); pen.fill(b, mid); pen.edge(b, dark, -r * .3, -r * .38, r * .26, .9); pen.edge(b, light_, r * .22, r * .26, r * .2, .85); pen.fill(oval(x - r * .38, y - r * .46, r * .24, r * .15, -32), rim or '#ffffff', .8, r * .05)
SMOKE = ('#cdc0a6', '#8f8169', '#eee5d0')
def smoke_puff(pen): puff(pen, [(-46, 18, 40), (44, 24, 38), (0, 40, 42), (26, -26, 44), (-26, -22, 46), (4, 6, 40)], *SMOKE, lw=5, line='#5a4c3c')
def blast_smoke(pen): puff(pen, [(-92, 30, 58), (92, 36, 56), (-20, 66, 60), (56, -52, 66), (-56, -44, 70), (4, 4, 74), (52, 52, 46)], '#a3937c', '#5f5140', '#d8ccb4', lw=6, line='#3f3226')
def smoke_ring(pen):
    n = 16; b = [(math.cos(math.radians(a)) * 120, math.sin(math.radians(a)) * 36, 32 + 9 * math.sin(math.radians(a))) for a in [360 / n * i - 90 for i in range(n)]]
    b.sort(key=lambda q: q[1]); puff(pen, b, *SMOKE, lw=5, line='#5a4c3c')


# blast and pop ---------------------------------------------------------------
def frag_blast(pen):
    R = random.Random(4); chips(pen, [(math.cos(math.radians(a)) * 262, math.sin(math.radians(a)) * 262, a, 1.6 + R.uniform(-.3, .3)) for a in (12, 47, 74, 110, 141, 168, 201, 232, 262, 293, 318, 346)], w=15, L=40)
    puff(pen, [(math.cos(math.radians(a)) * 138, math.sin(math.radians(a)) * 132, r) for a, r in ((20, 78), (65, 70), (112, 80), (160, 74), (205, 82), (250, 72), (292, 84), (335, 72))], '#f4600e', '#b42c04', '#ff9a34', '#ffd9a0', lw=8)
    puff(pen, [(math.cos(math.radians(a)) * 78, math.sin(math.radians(a)) * 74, r) for a, r in ((0, 62), (72, 60), (140, 64), (215, 62), (288, 64))], '#ffb41a', '#f07a0a', '#ffde58', '#fff6c8', ink=False)
    st = star(8, 74, 236, 7, wob=.14, a0=22); pen.fill(st, '#ffc626'); pen.edge(st, '#f58a0c', -5, -7, 6, .7); pen.edge(st, '#fff0a0', 4, 5, 2, .7); pen.fill(star(9, 52, 104, 12, a0=8), '#fff9d8')


def pop_burst(pen):
    st = star(13, 150, 232, 21, 1.12, .84, wob=.1, curved=.6); pen.ink(st, LN, 9)
    if pen.phase == 'line': return
    pen.fill(st, '#ffb818'); pen.edge(st, '#e87808', -9, -12, 9, .85); pen.edge(st, '#ffec90', 6, 7, 2, .9); i = scaled(st, .8); pen.fill(i, '#ffe04a'); pen.fill(scaled(st, .62), '#fff6c0', .95, 5)


def letters():
    """P O P !, cut out of round blocks."""
    def P(x): return union(cut(union(rbox(x, -60, 34, 122, 9), rbox(x, -60, 84, 78, 34)), rbox(x + 31, -34, 24, 26, 11)))
    O = cut(oval(0, 0, 53, 63), oval(0, 0, 19, 28))
    bang = [soften(rpoly([(-21, -66), (21, -66), (12, 16), (-12, 16)], 9), 3), oval(0, 44, 17, 17)]
    out = [(P(-186), -7), (moved(O, -46, -4), 0), (P(14), 5), (moved(bang[0], 134, -4), 9), (moved(bang[1], 128, -2), 9)]
    res = []
    for p, d in out: b = p.getBounds(); m = skia.Matrix(); m.setRotate(d, b.centerX(), b.centerY()); q = skia.Path(p); q.transform(m); res.append(q)
    return res
def pop_text(pen):
    L = letters()
    for q in L: pen.ink(moved(q, 5, 8), LN, 13)
    for q in L: pen.ink(q, LN, 13)
    for q in L: pen.ink(q, '#ffffff', 5)
    if pen.phase == 'line': return
    for q in L:
        pen.fill(q, '#f03a2c'); pen.edge(q, '#a81410', -6, -9, 5, .9); pen.edge(q, '#ff8a6c', 4, 5, 1.6, .95); b = q.getBounds()
        with pen.clip(q): pen.fill(rbox(b.left() + 10, b.top() + 9, b.width() * .42, 9, 4), '#ffffff', .8, 1.2)


def pop_snap(pen):
    st = star(8, 27, 66, 31, a0=11); hot(pen, lambda k: scaled(st, k), SOL, (1, .82, .6, .4)); 
def spark(pen):
    """One hot chip, flying right."""
    p = curve([(30, 0, 0), (6, -9), (-42, 0, 0), (6, 9)]); pen.ink(p, ED, 4.5); pen.fill(p, HOT[1]); pen.fill(scaled(p, .66, .5), HOT[3])
def hit_star(pen):
    st = star(8, 40, 92, 17, wob=.2, a0=4); hot(pen, lambda k: scaled(st, k), SOL, (1, .8, .62, .5)); chips(pen, [(math.cos(math.radians(a)) * 112, math.sin(math.radians(a)) * 112, a, .9) for a in (-52, 28, 130, 214)], SOL, w=13)
def shell(pen):
    """The spent case a gun throws out."""
    b = rbox(-26, -11, 52, 22, 5); pen.ink(b, LN, 6)
    if pen.phase != 'line': pen.fill(b, GOLD.mid); cyl(pen, b, GOLD, -11, 11); pen.fill(rbox(-26, -13, 9, 26, 3), GOLD.dark); pen.fill(oval(24, 0, 4.5, 9), '#3a1a08')


ADD = {'muzzle_flash_glow', 'flash_ice_glow', 'thrust_glow', 'frag_blast_glow', 'spark_glow', 'tracer'}
NAMES = '''flash_small flash_long flash_spark flash_wide flash_beam flash_boom muzzle_flash_glow flash_ice_glow thrust_flame thrust_flame_b thrust_glow smoke_ring smoke_puff
tracer spark spark_glow hit_star shell frag_blast blast_smoke frag_blast_glow pop_burst pop_text pop_snap'''.split()
FX = {n: globals()[n] for n in NAMES}
