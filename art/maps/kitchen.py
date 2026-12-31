"""The kitchen: medium and tall. Cream tile tops, green cabinets, shelves to climb."""
from parts import *
import bedroom as bed

PIECES = {}
PLAIN.update(('#f6d98c', '#ecd2ac', '#668f2b', '#f2dcb2'))
rect, round_solid, foot = bed.rect, bed.round_solid, bed.foot
def piece(name, solid=(), kind='prop', **k):
    def deco(fn): PIECES[name] = dict(fn=fn, kind=kind, solid=[list(p) for p in solid], **k); return fn
    return deco

TILE = Mat(LN, '#d19c4e', '#f6d98c', '#fdeeb6', '#fffbe2')
PALE = Mat(LN, '#c09668', '#ecd2ac', '#f9e8cc', '#fffaf0')
CAB = Mat(LN, '#3b5a16', '#668f2b', '#83ab42', '#b6d67a')
ENAMEL = Mat(LN, '#c39a66', '#f2dcb2', '#fdefd2', '#fffdf2')
WOOD = Mat(LN, '#7a3a12', '#b8652a', '#d6843c', '#f3b877')


def tiles(pen, x0, x1, y0, y1, m=TILE, step=112, r=12):
    """A row of thick glazed tiles: the top you walk on."""
    p = box(x0, y0, x1, y1, r); pen.ink(p, LN, LW)
    if line_on(pen): return
    n = max(2, round((x1 - x0) / step)); q = random.Random(int(x1 - x0)); xs = [x0] + [x0 + (x1 - x0) * i / n + q.uniform(-.12, .12) * step for i in range(1, n)] + [x1]; h = y1 - y0
    pen.fill(p, m.dark)
    with pen.clip(p):
        for a, b in zip(xs, xs[1:]):
            t = box(a + 1, y0 - 1, b - 2, y1 + 1, 9); pen.fill(t, m.mid); pen.edge(t, m.dark, -6, -h * .22, h * .08, .85); pen.fill(box(a + 7, y0 + 3, b - 8, y0 + h * .34, 6), m.light, .95, 2); pen.fill(box(a + 9, y0 + 3, b - 12, y0 + 8, 2), m.rim, .95, .7); pen.edge(t, m.rim, 3, 2, .8, .7)
            pen.line(poly([(b, y0), (b, y1)], False), blend(m.dark, LN, .35), 2.6, .8)


def bracket(pen, x, y, w=62, h=80, m=WALNUT, arms=(1, 1)):
    """What holds a shelf up, with a curved arm to either side."""
    for k, on in zip((-1, 1), arms):
        if on: a = x + (w if k > 0 else 0); p = curve([(a - k * 8, y, 0), (a + k * 52, y, 0), (a + k * 22, y + 18), (a + k * 2, y + 46, 0), (a - k * 8, y + 46, 0)]); shape(pen, p, m, shade=6)
    p = rpoly([(x, y - 8), (x + w, y - 8), (x + w - 4, y + h * .62), (x + w - 12, y + h), (x + 12, y + h), (x + 4, y + h * .62)], 9); shape(pen, p, m, 'y', 9)


def tile_shelf(pen, w):
    for x in (max(70, w * .1), min(w - 132, w * .9 - 62)): bracket(pen, x, 80)
    if w > 700: bracket(pen, w / 2 - 31, 80)
    board(pen, 16, 44, w - 16, 84, WOOD, 11, seed=int(w)); 
    if not line_on(pen): pen.fill(box(22, 48, w - 22, 60, 2), LN, .4, 4)
    tiles(pen, 0, w, 0, 48)

for n, w in (('shelf_tile_small', 430), ('shelf_tile_long', 960)): piece(n, [rect(0, 0, w, 48), rect(16, 48, w - 16, 84)], note='origin is the top\'s left end; hang it on the wall')(lambda pen, w=w: tile_shelf(pen, w))

def wood_shelf(pen, w):
    for x in (w * .09, w * .91 - 62): bracket(pen, x, 46, h=74, arms=(x > w / 2, x < w / 2))
    board(pen, 0, 0, w, 52, WOOD, 13, seed=int(w))
for n, w in (('shelf_wood_small', 410), ('shelf_wood_long', 760)): piece(n, [rect(0, 0, w, 52)], note='origin is the board\'s top-left; hang it on the wall')(lambda pen, w=w: wood_shelf(pen, w))


@piece('stand', [rect(0, -420, 640, -372), rect(16, -372, 624, -336)], note='toys walk through, past the legs, which stand behind')
def _(pen):
    far = WALNUT.far(.3, '#3a1406')
    for x, k in ((52, 1), (516, -1)):
        board(pen, x, -350, x + 72, 0, far, 6, 'y', seed=x); a = x + 72 if k > 0 else x; shape(pen, curve([(a, -340, 0), (a + k * 80, -340, 0), (a + k * 24, -300), (a, -240, 0)]), far, shade=6)
    board(pen, 16, -376, 624, -336, WOOD, 11, seed=4); tiles(pen, 0, 640, -420, -372)


# counters ------------------------------------------------------------------------------------------------------
def cup(pen, x, y, w=62):
    """A brass cup handle."""
    p = curve([(x - w / 2, y + 10, 0), (x - w / 2, y - 4), (x - w * .3, y - 17), (x + w * .3, y - 17), (x + w / 2, y - 4), (x + w / 2, y + 10, 0), (x, y + 6)]); soft(pen, p, GOLD, 8, 3, IN * 1.4, band=.3)


def panel(pen, x0, y0, x1, y1, m=CAB, planks=0):
    """A cabinet door or drawer front: raised frame, sunk field."""
    if line_on(pen): return
    p = box(x0, y0, x1, y1, 7); pen.line(p, LN, IN * 2, .9); pen.fill(p, m.mid); pen.edge(p, m.dark, -6, -7, 5, .8); pen.edge(p, m.light, 9, 9, 6, .7); pen.edge(p, m.rim, 3, 3, .8, .8)
    t = clamp(min(x1 - x0, y1 - y0) * .13, 11, 26); q = box(x0 + t, y0 + t, x1 - t, y1 - t, 4); pen.line(q, blend(m.dark, LN, .3), 4, .9); pen.fill(q, blend(m.mid, m.dark, .12)); pen.edge(q, m.dark, 5, 6, 4, .75); pen.edge(q, m.light, -4, -5, 3, .6)
    for i in range(1, planks + 1):
        x = lerp(x0 + t, x1 - t, i / (planks + 1)); pen.line(poly([(x, y0 + t + 3), (x, y1 - t - 3)], False), m.dark, 3, .8); pen.line(poly([(x + 3, y0 + t + 3), (x + 3, y1 - t - 3)], False), m.light, 2, .6)


def cabinet(pen, w, h, top, fronts, m=CAB, ov=12):
    """A run of cupboards under a tile top. fronts: (kind, x0, x1)."""
    b = box(0, -h + 40, w, 0, 6); soft(pen, b, m, 14, 4, band=0)
    if not line_on(pen): pen.fill(box(0, -h + 40, w, -h + 78, 2), LN, .5, 8); pen.fill(box(6, -16, w - 6, 0, 2), LN, .45, 4)
    t, f = -h + 68, -20
    for k, a, c in fronts:
        if k == 'drawer': panel(pen, a, t, c, f, m); cup(pen, (a + c) / 2, (t + f) / 2 + 3, clamp((c - a) * .3, 40, 90))
        elif k == 'drawers': y = (t + f) / 2; panel(pen, a, t, c, y - 6, m); panel(pen, a, y + 6, c, f, m); cup(pen, (a + c) / 2, (t + y) / 2, 66); cup(pen, (a + c) / 2, (y + f) / 2 + 6, 66)
        elif k == 'door': panel(pen, a, t, c, f, m, 2); ball(pen, c - 26, (t + f) / 2, 11, GOLD, IN)
        elif k == 'doors': x = (a + c) / 2; panel(pen, a, t, x - 4, f, m, 2 if c - a > 400 else 1); panel(pen, x + 4, t, c, f, m, 2 if c - a > 400 else 1); ball(pen, x - 22, (t + f) / 2, 11, GOLD, IN); ball(pen, x + 22, (t + f) / 2, 11, GOLD, IN)
    tiles(pen, -ov, w + ov, -h, -h + 46, top)


@piece('counter_low', [rect(-12, -160, 1212, -112), rect(0, -112, 1200, 0)], note='set side by side for a long run')
def _(pen): cabinet(pen, 1200, 160, TILE, [('drawer', 30, 340), ('drawer', 370, 580), ('doors', 612, 910), ('drawer', 940, 1172)])

@piece('counter', [rect(-12, -276, 742, -228), rect(0, -228, 730, 0)], note='set side by side for a long run')
def _(pen): cabinet(pen, 730, 276, PALE, [('door', 28, 236), ('drawers', 262, 450), ('doors', 476, 704)])

@piece('cupboard', [rect(-12, -900, 832, -852), rect(0, -852, 820, 0)], note='a tall one, to climb')
def _(pen):
    cabinet(pen, 820, 900, TILE, []); 
    for a, c in ((34, 398), (422, 786)): panel(pen, a, -816, c, -640); cup(pen, (a + c) / 2, -724, 90); panel(pen, a, -612, c, -34, planks=3)
    for x in (366, 454): ball(pen, x, -330, 17, GOLD, IN * 1.3)


@piece('wall_cabinet', [rect(-12, -640, 832, -592), rect(0, -592, 820, 0)], note='hangs on the wall; its top is a floor. y = 0 is its underside')
def _(pen):
    b = box(0, -600, 820, 0, 8); soft(pen, b, CAB, 16, 4, band=0)
    if not line_on(pen): pen.fill(box(0, -600, 820, -560, 2), LN, .5, 9)
    for a, c, k in ((34, 398, 366), (422, 786, 454)): panel(pen, a, -562, c, -34, planks=3); ball(pen, k, -120, 15, GOLD, IN * 1.3)
    tiles(pen, -12, 832, -640, -592)


def screwknob(pen, x, y, r):
    ball(pen, x, y, r, STEEL, IN * 1.3)
    if not line_on(pen): pen.line(poly([(x - r * .1, y - r * .75), (x + r * .1, y + r * .5)], False), IRON.mid, r * .22, .9)


@piece('stove', [rect(0, -300, 232, 0)])
def _(pen):
    for x in (16, 130):
        p = rpoly([(x, -300), (x + 6, -324), (x + 80, -324), (x + 86, -300)], 6); soft(pen, p, IRON, 5, 3); board(pen, x + 6, -326, x + 80, -314, IRON, 5, 'x', top=False)
    p = box(0, -304, 232, -212, 12); soft(pen, p, STEEL, 12, 4)
    for x in (48, 116, 184): screwknob(pen, x, -258, 20)
    b = box(2, -212, 230, -50, 8); soft(pen, b, ENAMEL, 12, 4, band=.12); w = box(40, -160, 192, -70, 12); pen.line(w, STEEL.dark, 12); pen.line(w, LN, IN * 1.7)
    if not line_on(pen):
        pen.fill(w, '#57505a'); pen.edge(w, '#2b2630', 7, 8, 6, .8)
        with pen.clip(w):
            for x in (70, 104): pen.fill(poly([(x + 36, -166), (x + 58, -166), (x + 6, -64), (x - 16, -64)]), '#a89fab', .3, 1.5)
    board(pen, 22, -198, 210, -182, STEEL, 8, 'x', top=False); f = box(2, -50, 230, 0, 7); soft(pen, f, ENAMEL, 8, 3)


@piece('fridge', [[(0, -1000), (26, -1050), (90, -1076), (510, -1076), (574, -1050), (600, -1000), (600, 0), (0, 0)]], note='the tall white tower; its top is a floor')
def _(pen):
    top = curve([(0, -680, 0), (0, -960), (24, -1048), (110, -1076), (300, -1080), (490, -1076), (576, -1048), (600, -960), (600, -680, 0)]); bot = rpoly([(0, -668), (600, -668), (600, 0), (0, 0)], 22)
    for p, y in ((bot, -668), (top, -1080)):
        soft(pen, p, ENAMEL, 34, 7, band=.1)
        if not line_on(pen):
            with pen.clip(p): pen.fill(box(40, y + 40, 66, y + (560 if p is bot else 300), 13), '#ffffff', .8, 4); pen.fill(box(520, -1100, 620, 10, 2), ENAMEL.dark, .4, 26)
    h = box(66, -760, 240, -724, 18); soft(pen, h, STEEL, 9, 4); ball(pen, 84, -742, 26, STEEL)
    h = curve([(66, -590), (110, -612), (138, -580), (138, -330), (110, -298), (66, -320), (70, -350, 0), (100, -356), (100, -556), (70, -560, 0)]); soft(pen, h, STEEL, 9, 4, band=.1)


# things on the counters ------------------------------------------------------------------------------------------
@piece('crate', [rect(0, -170, 176, 0)], note='stack them; 176 wide, 170 high')
def _(pen):
    b = box(6, -160, 170, 0, 6); soft(pen, b, OAK.far(.3, '#7a3a10'), 9, 3); i_ = box(32, -106, 144, -24, 3)
    if not line_on(pen): pen.fill(i_, '#8a4a16'); pen.edge(i_, LN, 8, 9, 5, .7)
    with pen.clip(i_):
        for a, c in (((26, -112), (150, -18)), ((150, -112), (26, -18))):
            d = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
            with pen.frame(a, d): board(pen, 0, -11, 158, 11, HONEY, 2, 'x', lw=IN, top=False)
    for x in (6, 142): board(pen, x, -124, x + 30, 0, HONEY, 4, 'y', lw=IN, seed=x)
    board(pen, 6, -28, 170, 0, HONEY, 4, lw=IN, seed=2); board(pen, 0, -170, 176, -122, HONEY, 9, seed=8)
    if not line_on(pen):
        for x, y in ((18, -146), (158, -146), (20, -14), (156, -14)): pen.fill(oval(x, y, 4, 4), WALNUT.dark); pen.fill(oval(x - 1, y - 1.4, 1.6, 1.4), GOLD.rim)


def bowlshape(x, y, w, h): return curve([(x, y - h, 0), (x + w, y - h, 0), (x + w * .95, y - h * .5), (x + w * .76, y - h * .08), (x + w * .7, y, 0), (x + w * .3, y, 0), (x + w * .24, y - h * .08), (x + w * .05, y - h * .5)])
def bowl(pen, x, y, w, h, m=CREAM, band=RED):
    p = bowlshape(x, y, w, h); can(pen, p, m)
    if not line_on(pen):
        with pen.clip(p): q = box(x - 4, y - h * .74, x + w + 4, y - h * .5, 1); pen.fill(q, band.mid); tubeshade(pen, q, band, x, x + w, .8)
        pen.line(poly([(x + 6, y - h + 4), (x + w - 8, y - h + 4)], False), m.rim, 4, .95, .5)

@piece('bowls', [[(0, -98), (132, -98), (120, -54), (100, 0), (32, 0), (12, -54)]])
def _(pen): bowl(pen, 6, -46, 122, 52); bowl(pen, 0, 0, 134, 68)

@piece('bowl', [[(0, -46), (88, -46), (66, 0), (22, 0)]])
def _(pen): bowl(pen, 0, 0, 88, 46)

@piece('jug', [[(16, -100), (92, -100), (92, 0), (22, 0), (6, -44)]])
def _(pen):
    for x, k in ((14, -1), (92, 1)): q = curve([(x, -82), (x + k * 26, -76), (x + k * 22, -44), (x, -34)], False); pen.line(q, LN, 21); pen.line(q, CREAM.mid, 9.5); pen.line(moved(q, -1.5, -1.5), CREAM.rim, 3, .8)
    p = curve([(14, -100, 0), (54, -94), (94, -100, 0), (88, -72), (104, -38), (88, -4), (54, 0), (20, -4), (4, -38), (20, -72)]); can(pen, p, CREAM)
    if not line_on(pen):
        for x, y, r in ((50, -52, 7), (70, -40, 8), (46, -28, 6), (66, -64, 5)): pen.fill(oval(x, y, r, r * .8), RED.light, .85, .8)

def apple(pen, x, y, r, lf=True):
    pen.line(curve([(x, y - r * .8), (x + 2, y - r * 1.3)], False), LN, 8); p = curve([(x, y - r * .78), (x + r * .55, y - r * .95), (x + r * 1.02, y - r * .3), (x + r * .72, y + r * .7), (x + r * .2, y + r * .9), (x, y + r * .8), (x - r * .2, y + r * .9), (x - r * .72, y + r * .7), (x - r * 1.02, y - r * .3), (x - r * .55, y - r * .95)]); soft(pen, p, RED, r * .34, 3, band=0)
    if not line_on(pen): pen.fill(oval(x - r * .42, y - r * .4, r * .24, r * .17, -35), '#ffffff', .85, 1)
    if lf: leaf(pen, (x + 2, y - r * 1.1), (x + r * .95, y - r * 1.5), r * .28, lw=IN)

@piece('fruit_bowl', [[(0, -66), (30, -92), (110, -92), (146, -66), (110, 0), (38, 0)]])
def _(pen):
    leaf(pen, (30, -70), (-6, -84), 12); leaf(pen, (112, -84), (146, -96), 12); apple(pen, 90, -74, 24, False); apple(pen, 46, -78, 27); apple(pen, 116, -64, 18, False); bowl(pen, 0, 0, 146, 58)

@piece('apple', [round_solid(26, -25, 25, 10)])
def _(pen): apple(pen, 26, -23, 25)


def lid(pen, x0, x1, y, h, m, knob=12):
    ball(pen, (x0 + x1) / 2, y - h - knob * .9, knob, m, LW * .9); board(pen, x0, y - h, x1, y, m, h * .4, 'x', top=False)
    if not line_on(pen): pen.fill(box(x0 + (x1 - x0) * .14, y - h + 4, x0 + (x1 - x0) * .3, y - 5, 4), m.rim, .7, 2)

def cookie(pen, x, y, r, s=1):
    p = oval(x, y, r, r * .92); pen.line(p, LN, IN * 1.7); pen.fill(p, TOAST.mid); pen.edge(p, TOAST.dark, -r * .2, -r * .25, r * .14, .9); pen.edge(p, TOAST.light, r * .24, r * .22, r * .16, .8); q = random.Random(int(x * 3 + y + s))
    for i in range(6): t = i * 1.05 + s; d = r * (.62 if i else 0) * q.uniform(.7, 1); pen.fill(oval(x + math.cos(t) * d, y + math.sin(t) * d, r * .14, r * .12, 20), '#5a2a12')

@piece('cookie_jar', [[(8, -112), (30, -146), (110, -146), (132, -112), (138, -50), (120, 0), (20, 0), (2, -50)]])
def _(pen):
    p = curve([(28, -120, 0), (112, -120, 0), (134, -92), (138, -46), (120, -6), (104, 0, 0), (36, 0, 0), (20, -6), (2, -46), (6, -92)])
    glass(pen, p, lambda: [cookie(pen, *c) for c in ((34, -28, 24, 1), (104, -28, 24, 2), (60, -62, 24, 5), (92, -60, 25, 3), (68, -26, 27, 4))], None); lid(pen, 20, 120, -112, 24, GOLD)

def jar(pen, x, fill, cols, seed):
    r = random.Random(seed); p = curve([(x + 10, -78, 0), (x + 62, -78, 0), (x + 72, -66), (x + 72, -10), (x + 60, 0, 0), (x + 12, 0, 0), (x, -10), (x, -66)])
    def inner():
        for j in range(5):
            for i in range(5): 
                a, b = x + 8 + i * 14 + r.uniform(-3, 3), -8 - j * 12 + r.uniform(-3, 3); q = rpoly([turn((a + u, b + v), r.uniform(0, 90), (a, b)) for u, v in ((-9, -7), (9, -7), (9, 7), (-9, 7))], 4); pen.line(q, blend(cols.dark, LN, .4), 3); pen.fill(q, cols.mid); pen.edge(q, cols.light, 3, 3, 1.5, .9)
    glass(pen, p, inner, None); board(pen, x + 6, -94, x + 66, -76, GOLD, 6, 'x', top=False)

@piece('jars', [rect(0, -92, 72, 0), rect(86, -92, 158, 0), rect(172, -92, 244, 0)])
def _(pen): jar(pen, 0, 1, YELLOW, 1); jar(pen, 86, 1, Mat(LN, '#3f1c0c', '#74381c', '#985230', '#c48860'), 2); jar(pen, 172, 1, WHITE, 3)

@piece('canister', [[(0, -120), (56, -138), (112, -120), (108, 0), (4, 0)]])
def _(pen):
    p = box(5, -106, 107, 0, 8); can(pen, p, CREAM)
    if not line_on(pen): pen.fill(box(7, -90, 105, -84, 1), RED.light, .8)
    lid(pen, 0, 112, -98, 26, RED)

@piece('tin', [rect(0, -76, 116, 0)])
def _(pen):
    p = box(4, -62, 112, 0, 8); can(pen, p, BLUE)
    if not line_on(pen):
        with pen.clip(p):
            for i in range(8): pen.fill(oval(14 + i * 15, -44 + (i % 2) * 24 + (i % 3) * 3, 8, 9), WHITE.mid, .95)
            tubeshade(pen, p, BLUE, 4, 112, .35)
    board(pen, 0, -78, 116, -56, BLUE, 8, 'x', top=False)

@piece('books_lean', [[(0, 0), (52, -118), (92, -100), (54, 0)], rect(62, -98, 164, 0)])
def _(pen): tome(pen, 126, 0, 32, 96, GREEN); tome(pen, 92, 0, 34, 98, YELLOW); tome(pen, 60, 0, 32, 96, GREEN); tome(pen, 6, -4, 42, 112, RED, 24)

@piece('potted_plant', [rect(18, -58, 122, 0)], note='only the pot is solid')
def _(pen):
    bush(pen, 70, -48, 150, 118, seed=2); p = curve([(18, -60, 0), (122, -60, 0), (120, -24), (94, 0, 0), (46, 0, 0), (20, -24)]); can(pen, p, CREAM)
    if not line_on(pen):
        with pen.clip(p):
            for i, (x, y) in enumerate(((36, -38), (56, -22), (78, -40), (98, -22), (110, -42), (68, -8))): pen.fill(oval(x, y, 9, 8, i * 30), RED.light, .85, .6)
    board(pen, 14, -64, 126, -50, CREAM, 6, 'x', top=False)


def pot_(pen, w, h, m, lm=None, handle=GOLD, knob=None):
    lm = lm or m
    for x, k in ((0, -1), (w, 1)): q = curve([(x - k * 6, -h * .80), (x + k * w * .13, -h * .84), (x + k * w * .15, -h * .66), (x - k * 6, -h * .60)], False); pen.line(q, LN, 24); pen.line(q, handle.mid, 11); pen.line(moved(q, -1.5, -2), handle.rim, 3.5, .9)
    b = curve([(0, -h, 0), (w, -h, 0), (w - 2, -h * .3), (w * .94, -6), (w * .88, 0, 0), (w * .12, 0, 0), (w * .06, -6), (2, -h * .3)]); can(pen, b, m)
    if not line_on(pen): pen.fill(box(w * .12, -h * .82, w * .22, -h * .26, w * .05), '#ffffff', .6, 2)
    ball(pen, w / 2, -h - w * .2, w * .07, knob or lm); l = curve([(4, -h - 6, 0), (w * .1, -h - w * .10), (w * .5, -h - w * .15), (w * .9, -h - w * .10), (w - 4, -h - 6, 0)]); soft(pen, l, lm, w * .06, 4); board(pen, -8, -h - 12, w + 8, -h + 6, lm, 8, 'x', top=False)

@piece('pot', [[(-4, -84), (40, -102), (100, -102), (144, -84), (134, 0), (6, 0)]])
def _(pen): pot_(pen, 140, 72, YELLOW)

@piece('pot_blue', [[(-6, -240), (90, -282), (210, -282), (306, -240), (300, -214), (286, 0), (14, 0), (0, -214)]], note='a big one, to hide behind')
def _(pen): pot_(pen, 300, 220, Mat(LN, '#12306e', '#2350a4', '#3f74cc', '#8ab4f0'), STEEL, GOLD, WOOD)

@piece('kettle', [[(20, -76), (110, -76), (128, -34), (112, 0), (18, 0), (4, -34)]])
def _(pen):
    h = curve([(24, -66), (22, -120), (64, -136), (108, -120), (106, -66)], False); pen.line(h, LN, 25); pen.line(h, IRON.mid, 12); pen.line(moved(h, -2, -2), IRON.rim, 3.5, .8)
    s = curve([(20, -30, 0), (-14, -58), (-24, -72, 0), (-8, -80, 0), (10, -64), (34, -58, 0)]); soft(pen, s, RED, 6, 3); pen.two(lambda: None)
    p = curve([(20, -76), (64, -82), (110, -76), (130, -36), (118, -4, 0), (64, 0), (12, -4, 0), (0, -36)]); soft(pen, p, RED, 18, 4, band=0)
    if not line_on(pen): pen.fill(oval(34, -52, 15, 9, -40), '#ffffff', .8, 2); pen.fill(box(14, -12, 116, -2, 4), RED.dark, .8, 2)
    board(pen, 34, -88, 96, -74, GOLD, 6, 'x', top=False); ball(pen, 65, -96, 10, IRON)

@piece('mixer', [[(0, -166), (20, -178), (150, -178), (170, -150), (160, -104), (164, 0), (6, 0), (6, -20), (20, -30), (4, -100), (0, -110)]])
def _(pen):
    p = curve([(110, -120, 0), (164, -120, 0), (156, -70), (170, -14), (166, 0, 0), (8, 0, 0), (14, -16), (100, -20), (116, -50)]); soft(pen, p, RED, 14, 4, band=0)
    ball(pen, 48, -104, 9, STEEL); b = curve([(0, -92, 0), (112, -92, 0), (104, -46), (76, -22), (76, -14, 0), (36, -14, 0), (36, -22), (8, -46)]); can(pen, b, STEEL); board(pen, -4, -98, 116, -86, STEEL, 6, 'x', top=False)
    h = curve([(10, -150), (26, -176), (90, -182), (146, -176), (172, -150), (164, -114), (140, -106, 0), (24, -110, 0)]); soft(pen, h, RED, 16, 4, band=.2)
    if not line_on(pen): pen.fill(box(26, -142, 160, -130, 4), STEEL.light); pen.line(box(26, -142, 160, -130, 4), LN, 2.4, .8); pen.fill(oval(44, -164, 18, 6, -12), '#ffffff', .8, 2); pen.fill(oval(74, -154, 5, 5), RED.dark)
    ball(pen, 14, -136, 11, STEEL)

@piece('toaster', [[(14, -150), (40, -172), (200, -172), (226, -140), (240, 0), (0, 0)]])
def _(pen):
    for x in (100, 58): p = curve([(x, -150, 0), (x - 10, -196), (x + 6, -218), (x + 60, -222), (x + 92, -212), (x + 98, -190), (x + 90, -150, 0)]); soft(pen, p, TOAST, 9, 5)
    p = curve([(6, -26, 0), (10, -110), (30, -156), (70, -170), (190, -170), (222, -156), (234, -110), (236, -26, 0)]); soft(pen, p, YELLOW, 24, 5, band=.14)
    if not line_on(pen): pen.fill(oval(54, -132, 22, 10, -40), '#ffffff', .8, 3)
    ball(pen, 160, -92, 26, STEEL); board(pen, 226, -128, 256, -110, GOLD, 8, 'x', top=False); board(pen, 0, -34, 242, -8, STEEL, 9, 'x')
    for x in (24, 184): board(pen, x, -10, x + 34, 0, IRON, 3, 'x', top=False)

@piece('basket', [[(0, -150), (30, -190), (160, -196), (200, -150), (184, 0), (18, 0)]])
def _(pen):
    apple(pen, 148, -158, 34, False); apple(pen, 64, -168, 40); apple(pen, 110, -150, 32, False); W_ = Mat(LN, '#a86a22', '#dda24a', '#f2c472', '#ffe6ac')
    p = curve([(6, -130, 0), (194, -130, 0), (190, -60), (174, -8), (160, 0, 0), (40, 0, 0), (26, -8), (10, -60)]); soft(pen, p, W_, 16, 4)
    if not line_on(pen):
        with pen.clip(p):
            for j in range(5):
                for i in range(7): x, y = 2 + i * 30 + (j % 2) * 15 - 8, -122 + j * 26; q = box(x, y, x + 28, y + 22, 6); pen.line(q, W_.dark, 3, .9); pen.fill(q, blend(W_.mid, W_.light, .5 * ((i + j) % 2))); pen.edge(q, W_.dark, -4, -5, 3, .5); pen.edge(q, W_.rim, 2, 3, 1, .7)
            pen.edge(p, W_.dark, -26, -8, 16, .5)
    for i in range(7): soft(pen, box(-4 + i * 28, -150, 28 + i * 28, -124, 9), W_, 5, 3, IN * 1.3)

@piece('veg_box', [[(0, -120), (40, -176), (230, -176), (270, -120), (270, 0), (0, 0)]])
def _(pen):
    for x, d in ((44, -14), (84, 8)):
        for a in (-26, 0, 26): t = turn((x + 10, -222), a + d, (x + 6, -160)); leaf(pen, (x + 6, -160), t, 14)
        soft(pen, curve([(x - 18, -168), (x + 6, -180), (x + 32, -168), (x + 26, -100, 0), (x - 8, -100, 0)]), Mat(LN, '#c4500e', '#f28024', '#ffa650', '#ffd49c'), 8, 3)
    for x, y, r in ((190, -150, 62),): soft(pen, oval(x, y, r, r * .86), GREEN, 20, 5); [leaf(pen, (x, y + 50), turn((x, y - 60), a, (x, y + 40)), 26, Mat(LEAF.line, GREEN.dark, GREEN.light, '#b6dc68', '#e0f5a8')) for a in (-44, 44, -16, 18)]
    for x in (142, 216): soft(pen, curve([(x, -150, 0), (x + 10, -132), (x + 32, -116), (x + 20, -90), (x - 20, -90), (x - 32, -116), (x - 10, -132)]), TOAST, 9, 3)
    for y in (-114, -76, -38): board(pen, 12, y, 258, y + 38, HONEY, 4, lw=IN, seed=y)
    for x in (0, 232):
        board(pen, x, -118, x + 38, 0, OAK, 7, 'y', seed=x)
        for y in (-94, -22): ball(pen, x + 19, y, 8, STEEL, IN)

@piece('stool', [[(-6, -470), (20, -500), (300, -500), (326, -470), (310, -436), (10, -436)]], note='toys pass through the legs, which stand behind')
def _(pen):
    far = OAK.far(.34, '#4a1c08')
    for a, c in (((70, -440), (20, 0)), ((250, -440), (300, 0))): shape(pen, rpoly([(a[0] - 22, a[1]), (a[0] + 22, a[1]), (c[0] + 26, c[1]), (c[0] - 26, c[1])], 6), far, 'y', 12)
    board(pen, 60, -190, 260, -156, far, 8); board(pen, 20, -456, 300, -424, WOOD, 10); s = curve([(-6, -470), (10, -498), (160, -506), (310, -498), (326, -470), (316, -446, 0), (4, -446, 0)]); soft(pen, s, RED, 14, 5)
    if not line_on(pen): pen.fill(oval(90, -486, 62, 8, -3), '#ffffff', .7, 3)

@piece('cutting_board', [rect(0, -40, 520, 0)], note='lies flat: a bridge between two counters')
def _(pen):
    p = union(box(0, -40, 430, 0, 12), box(410, -32, 520, -6, 13)); shape(pen, p, HONEY, shade=9); 
    if not line_on(pen): pen.fill(oval(492, -19, 9, 5), LN); pen.line(poly([(14, -33), (418, -33)], False), HONEY.rim, 5, .9, .7)

@piece('rolling_pin', [[(70, -76), (330, -76), (330, 0), (70, 0)], rect(4, -54, 396, -22)])
def _(pen):
    for x in (0, 330): soft(pen, curve([(x, -38), (x + 12, -54), (x + 50, -50), (x + 70, -46), (x + 70, -30), (x + 50, -26), (x + 12, -22)]), WOOD, 7, 3)
    p = box(66, -76, 334, 0, 16); soft(pen, p, HONEY, 14, 4); woodgrain(pen, p, HONEY)

@piece('cloche', [[(0, -24), (40, -110), (100, -150), (180, -150), (240, -110), (280, -24), (260, 0), (20, 0)]])
def _(pen):
    ball(pen, 140, -164, 17, GOLD); p = curve([(18, -24, 0), (26, -90), (80, -142), (140, -152), (200, -142), (254, -90), (262, -24, 0)]); can(pen, p, STEEL)
    if not line_on(pen): pen.fill(oval(70, -100, 13, 30, 38), '#ffffff', .85, 3)
    board(pen, 0, -28, 280, -8, GOLD, 9, 'x'); board(pen, 40, -10, 240, 0, WOOD, 4, 'x', top=False)

@piece('pendant', [[(-150, 330), (-60, 210), (60, 210), (150, 330), (150, 356), (-150, 356)]], note='hangs from its origin; its light is lamp_glow (add), centred at 0, 380')
def _(pen):
    can(pen, box(-40, 0, 40, 20, 8), IRON); board(pen, -5, 16, 5, 200, IRON, 3, 'y', top=False); can(pen, box(-22, 180, 22, 220, 8), GOLD)
    p = curve([(-46, 212, 0), (46, 212, 0), (96, 252), (146, 336, 0), (-146, 336, 0), (-96, 252)]); can(pen, p, CAB); g = both(oval(0, 350, 62, 44), box(-80, 350, 80, 420, 0)); pen.ink(g, LN, LW); pen.fill(g, '#fff3c4'); board(pen, -154, 330, 154, 356, CAB, 10, 'x')


# walls ---------------------------------------------------------------------------------------------------------
FW = 1408
@piece('floor', [rect(0, 0, FW, 180)], kind='tile', repeat='x', box=(0, -10, FW, 220), note='repeats along x; y = 0 is the walking line')
def _(pen):
    pen.fill(box(-20, -LW, FW + 20, 220, 0), LN); pen.fill(box(-20, 0, FW + 20, 74, 0), WOOD.mid); pen.fill(box(-20, 0, FW + 20, 20, 0), WOOD.light, .9, 3); pen.fill(box(-20, 1, FW + 20, 7, 0), WOOD.rim, .95, .8); pen.fill(box(-20, 54, FW + 20, 74, 0), WOOD.dark, .7, 6); pen.fill(box(-20, 82, FW + 20, 220, 0), '#6b2f14'); pen.fill(box(-20, 80, FW + 20, 100, 0), LN, .6, 8)
    r = random.Random(9); st = [(r.uniform(0, FW), r.uniform(12, 66), r.uniform(80, 300), r.uniform(3, 6), r.choice((WOOD.dark, WOOD.light))) for _ in range(46)] + [(r.uniform(0, FW), r.uniform(110, 200), r.uniform(80, 300), r.uniform(3, 6), r.choice(('#4a1e0c', '#8a4520'))) for _ in range(40)]
    wrap(pen, FW, lambda: [pen.brush([(x, y), (x + L / 2, y + 2), (x + L, y - 1)], w, c, .5, 1) for x, y, L, w, c in st])

PIECES['side_wall'] = bed.PIECES['side_wall']
WALL = '#8b8a86'
@piece('wall_tile', kind='backdrop', layer='far', repeat='both', box=(0, 0, 960, 960), haze=(WALL, .2), blur=2, note='tiled wall; repeats both ways')
def _(pen):
    pen.fill(box(-9, -9, 980, 980, 0), '#8d8c87'); r = random.Random(6)
    for j in range(8):
        for i in range(8):
            x, y = i * 120, j * 120; q = box(x + 3, y + 3, x + 117, y + 117, 6); pen.fill(q, r.choice(('#95948e', '#908f8b', '#8a8a88', '#9a978e'))); pen.edge(q, '#76767a', -4, -5, 3, .7); pen.edge(q, '#aba89e', 4, 4, 2, .7)

@piece('window', kind='backdrop', layer='far', haze=('#c9a184', .14), blur=2.2, note='origin is the frame\'s top-left. Put window_light over it')
def _(pen):
    W_, H_ = 300, 390; arch = union(oval(150, 150, 150, 150), box(0, 150, 300, H_, 2)); fr = union(oval(150, 150, 186, 186), box(-36, 150, 336, H_ + 4, 4)); shape(pen, fr, OAK, 'y', 14); pen.line(arch, LN, 9)
    if not line_on(pen):
        pen.grad(arch, '#dcecec', '#d9dfae', (0, 0), (0, H_))
        with pen.clip(arch):
            for x, y, r in ((60, 330, 100), (190, 350, 120), (270, 270, 90)): pen.fill(oval(x, y, r, r * .8), '#bccd72', .75, 9); pen.fill(oval(x - 20, y - 24, r * .5, r * .4), '#e6e79c', .7, 9)
            pen.glow(80, 70, 200, 200, '#ffffff', .8)
            for x in (94, 206): board(pen, x - 8, -9, x + 8, H_, OAK, 3, 'y', seed=x)
            for y in (150, 280): board(pen, -9, y - 8, 320, y + 8, OAK, 3, 'x', seed=y)
    board(pen, -80, H_, 380, H_ + 44, OAK, 12, seed=2)

@piece('window_light', kind='light', layer='far', blend='add', note='daylight falling in; origin on the window\'s top-left')
def _(pen):
    pen.glow(180, 200, 560, 520, '#a5702c', .55)
    for a, b, w, al in ((60, 460, 190, .4), (270, 860, 150, .28)):
        p = poly([(a, 60), (a + w, 20), (b + w * 2.2, 1100), (b, 1150)]); sh = skia.GradientShader.MakeLinear([skia.Point(a, 60), skia.Point(b, 1100)], [hexc('#c08a42', al).toColor(), hexc('#c08a42', 0).toColor()]); pt = skia.Paint(Shader=sh, AntiAlias=True); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)); pen.c.drawPath(p, pt)

PIECES['lamp_glow'] = {**bed.PIECES['lamp_glow'], 'note': 'centre it on a lamp: pendant 0, 380'}

@piece('hood', kind='backdrop', layer='mid', haze=(WALL, .34), blur=4, note='the cooker hood; its foot is at y = 0, let it run up out of sight')
def _(pen):
    m = Mat('#3a3038', '#5d535e', '#857a84', '#a79ca4', '#cfc6ca'); can(pen, box(126, -900, 232, -150, 4), m); p = curve([(120, -170, 0), (238, -170, 0), (262, -130), (340, -70), (356, -56, 0), (2, -56, 0), (18, -70), (96, -130)]); can(pen, p, m); board(pen, 0, -60, 358, 0, m, 9, 'x', top=False)

@piece('pan_rail', kind='backdrop', layer='mid', haze=(WALL, .42), blur=4, note='origin is the rail\'s left end')
def _(pen):
    m = Mat('#332c34', '#453d47', '#5f5660', '#7d737c', '#a0969c'); board(pen, 0, -7, 410, 7, m, 6, 'x', top=False); board(pen, -8, -44, 12, 24, m, 8, 'y', top=False)
    for x, r in ((70, 46), (166, 40), (254, 40)): board(pen, x - 6, -8, x + 6, 70 + (46 - r), m, 5, 'y', top=False); ball(pen, x, 100 + (46 - r), r, m); 

@piece('counter_back', kind='backdrop', layer='mid', repeat='x', box=(0, -330, 960, 330), haze=('#8d8f80', .46), blur=5, note='a far run of cupboards; repeats along x, y = 0 is the floor')
def _(pen):
    pen.fill(box(-9, -250, 980, 9, 0), CAB.mid); pen.fill(box(-9, -250, 980, -214, 0), LN, .4, 8)
    for i in range(4): panel(pen, 20 + i * 240, -206, 220 + i * 240, -14, CAB, 1); ball(pen, 200 + i * 240 - (i % 2) * 160, -110, 11, GOLD, IN)
    pen.fill(box(-9, -292, 980, -246, 0), LN); pen.fill(box(-9, -286, 980, -252, 0), WOOD.mid); pen.fill(box(-9, -286, 980, -276, 0), WOOD.light, .9, 2)

@piece('shelf_back', kind='backdrop', layer='mid', haze=(WALL, .44), blur=4.5, note='far shelves with jars and a plant; origin is the lower board\'s top-left')
def _(pen):
    for y in (0, -230): board(pen, 0, y, 420, y + 34, WOOD, 6, seed=y)
    with pen.frame((40, 0)): PIECES['canister']['fn'](pen)
    with pen.frame((210, 0)): PIECES['pot']['fn'](pen)
    bush(pen, 200, -290, 250, 170, seed=7); pot(pen, 200, -230, 130, 86, CLAY)
    with pen.frame((300, -230)): PIECES['bowl']['fn'](pen)

@piece('post', kind='backdrop', layer='near', repeat='y', box=(-8, 0, 156, 512), haze=('#6a5248', .3), blur=1.4, note='a post behind the shelves; repeats down')
def _(pen):
    D = WALNUT.far(.2); pen.fill(box(-LW, -9, 140 + LW, 530, 0), LN); pen.fill(box(0, -9, 140, 530, 0), D.mid); pen.fill(box(8, -9, 34, 530, 0), D.light, .8, 6); pen.fill(box(104, -9, 140, 530, 0), D.dark, .8, 9)
    for x in (48, 96): pen.line(poly([(x, -9), (x, 530)], False), D.dark, 4, .8)

@piece('ladder', kind='backdrop', layer='near', tex=.5, haze=('#8a6a58', .32), note='stands on the wall behind the toys, so it does not block; stack two for a tall one')
def _(pen):
    for i in range(6):
        y = -400 + i * 70; soft(pen, box(20, y - 12, 118, y + 12, 9), HONEY, 6, 3)
    for x in (0, 102):
        board(pen, x, -440, x + 36, 0, HONEY, 6, 'y', seed=x); shape(pen, box(x - 5, -470, x + 41, -424, 18), OAK, shade=8)
        for i in range(6): ball(pen, x + (26 if x == 0 else 10), -400 + i * 70, 7, STEEL, IN * .8)

@piece('plant_back', kind='backdrop', layer='near', haze=('#a08468', .22), blur=1.2, note='origin is the pot\'s foot; the vines hang below it')
def _(pen):
    vine(pen, [(-40, -50), (-78, 10), (-70, 90)], n=3, size=48, seed=5); vine(pen, [(100, -60), (150, 0), (150, 90), (140, 170)], n=5, size=52); bush(pen, 40, -60, 260, 160, seed=9); pot(pen, 40, 0, 116, 84, CLAY)

@piece('towel', kind='backdrop', layer='near', tex=.5, haze=('#c08a70', .12), note='hangs over a counter\'s edge, in front; origin is its top-left')
def _(pen):
    p = box(0, -4, 116, 118, 9); soft(pen, p, CREAM, 8, 3)
    if not line_on(pen):
        with pen.clip(p):
            for i in range(5): pen.fill(box(8 + i * 24, -9, 20 + i * 24, 130, 0), RED.light, .55); pen.fill(box(-9, 6 + i * 24, 130, 18 + i * 24, 0), RED.light, .55)

@piece('mitts', kind='backdrop', layer='near', tex=.5, haze=('#a06a50', .14), note='hang on a counter\'s front; origin is the rail\'s left end')
def _(pen):
    for x, k, a in ((22, 1, 8), (80, -1, -8)):
        with pen.frame((x, 14), a, sx=k):
            pen.line(poly([(0, -14), (0, 10)], False), LN, 9); pen.line(poly([(0, -14), (0, 10)], False), RED.mid, 4)
            p = union(rpoly([(-18, 4), (22, 4), (34, 60), (22, 96), (-14, 96), (-26, 60)], 16), oval(-26, 56, 13, 24, 24)); soft(pen, p, RED, 9, 3)
            if not line_on(pen):
                with pen.clip(p):
                    for i in range(-3, 8): pen.line(poly([(-50 + i * 20, 0), (i * 20 + 10, 110)], False), RED.dark, 2.4, .7); pen.line(poly([(50 - i * 20 + 40, 0), (-i * 20 + 40, 110)], False), RED.dark, 2.4, .7)
    board(pen, 0, -7, 100, 5, STEEL, 5, 'x', top=False); ball(pen, 0, -1, 9, STEEL); ball(pen, 100, -1, 9, STEEL)


K = 1.32
SCENE = dict(w=1672, h=941, k=K, bg='#8b8a86', back=[('wall_tile', x, y) for x in range(0, 1700, 727) for y in (-90, 637)] + [
    ('window', 48, 8, dict(k=.86)), ('shelf_back', 1500, 280, dict(k=.9)), ('hood', 762, 222), ('pan_rail', 738, 266), *[('counter_back', -20 + i * 726.4, 893) for i in range(3)], ('window_light', 48, 8), ('post', 706, 500), ('post', 1462, 190), ('post', 1462, 577), ('ladder', 724, 772, dict(k=.96)), ('ladder', 1500, 498, dict(k=.98)), ('plant_back', 58, 262)],
    props=[('fridge', -195, 773, dict(k=.54)), ('shelf_wood_long', 318, 97, dict(k=.9)), ('shelf_tile_small', 374, 252), ('shelf_tile_long', 376, 446, dict(k=.98)), ('shelf_tile_long', 1074, 151, dict(k=.8)), ('shelf_wood_small', 1103, 326), ('shelf_tile_small', 1402, 498, dict(k=.8)), ('stand', 1120, 683, dict(k=.58)),
           ('counter', 1112, 893), ('stove', 944, 893, dict(k=.96)), ('counter_low', 20, 893, dict(k=.98)), ('crate', 472, 772, dict(k=.72)), ('crate', 566, 772, dict(k=.72)), ('crate', 562, 698, dict(k=.72)),
           ('potted_plant', 350, 97), ('bowls', 486, 97), ('jug', 602, 97), ('pot', 454, 252), ('bowl', 586, 252), ('fruit_bowl', 484, 446), ('apple', 584, 446), ('cookie_jar', 640, 446), ('canister', 1122, 151), ('tin', 1202, 151), ('books_lean', 1148, 326), ('potted_plant', 1274, 326), ('jars', 1168, 547), ('kettle', 978, 660, dict(k=.98)), ('mixer', 1466, 683), ('floor', 0, 893), ('floor', 1408 / K - .6, 893)],
    toys=[('soldier', 'idle', 'happy', 246, 772), ('monster', 'idle', 'happy', 1010, 446), ('bunny', 'idle', 'happy', 1540, 498)], front=[('towel', 171, 773), ('mitts', 1140, 704)])
