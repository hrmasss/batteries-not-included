"""The backyard: large and open. Turf on brown soil, garden furniture the size of houses, sky behind."""
from parts import *
import bedroom as bed, kitchen as kit

PIECES = {}
rect, round_solid = bed.rect, bed.round_solid
def piece(name, solid=(), kind='prop', **k):
    def deco(fn): PIECES[name] = dict(fn=fn, kind=kind, solid=[list(p) for p in solid], **k); return fn
    return deco

TURF = Mat('#1d3108', '#5f9c10', '#a3d420', '#d2f04e', '#f3ffae')
SOIL = Mat(LN, '#6f3216', '#a0522a', '#ba6a3c', '#d99565')
GRASS = Mat('#16300a', '#3c7a14', '#74b322', '#a9d63e', '#e0f590')
ROPE = Mat(LN, '#a86a1e', '#e0a545', '#f7cd77', '#fff0b8')
LILAC = Mat(LN, '#8f8fc0', '#dadcf4', '#f3f3ff', '#ffffff')
GREY = Mat(LN, '#6c696c', '#aaa6a6', '#cfcbc9', '#f6f3ee')


# turf and soil ------------------------------------------------------------------------------------------------
def turf(pen, x0, x1, h=56, y=0, tile=False, seed=1):
    """The grass on top: a rounded cap whose hem hangs in uneven, rounded locks. tile: ends meet when repeated."""
    n = max(3, round((x1 - x0) / 40)); r = random.Random(seed + int(x1 - x0)); cut_ = [r.uniform(-.24, .24) for _ in range(n)]; dip = [r.uniform(.50, .66) for _ in range(n)]; deep = [r.choice((.78, .86, .95, 1.06)) for _ in range(n)]
    X = lambda i: lerp(x0, x1, (i + (cut_[i % n] if tile or 0 < i < n else 0)) / n); locks = range(n, -2, -1) if tile else range(n - 1, -1, -1); hem = []
    for i in locks:                 # right to left: each lock is a round tongue between two notches
        a, b, q = X(i), X(i + 1), y + h * deep[i % n]
        hem += [(lerp(a, b, .84), q - h * .12), (lerp(a, b, .54), q), (lerp(a, b, .22), q - h * .10)]
        if tile or i: hem.append((a, y + h * dip[i % n], 0))
    pts = ([(x0 - 60, y, 0), (x1 + 60, y, 0)] if tile else [(x0 + 16, y, 0), (x1 - 16, y, 0), (x1 + 1, y + h * .16), (x1 + 5, y + h * .42)]) + hem + ([] if tile else [(x0 - 5, y + h * .42), (x0 - 1, y + h * .16)])
    p = curve(pts); pen.fill(moved(p, 0, 11), LN, .4, 5); pen.ink(p, TURF.line, LW)
    if line_on(pen): return
    pen.fill(p, TURF.mid); pen.edge(p, blend(TURF.dark, TURF.mid, .35), 0, -22, 4, .7); pen.edge(p, TURF.dark, -3, -9, 1.6, .95)
    with pen.clip(p):
        for i in range(-1, n + 2):
            a, b, q = X(i), X(i + 1), h * deep[i % n]; c = lerp(a, b, .44)
            pen.brush([(a, y + h * .30), (a + 1, y + h * dip[i % n] + 4)], 6, TURF.dark, .8, 1, peak=.8); pen.brush([(c - 5, y + h * .1), (c - 6, y + q * .46), (c - 2, y + q * .78)], (b - a) * .42, TURF.light, .8, 2.4, peak=.4)
        pen.fill(box(x0 - 60, y - 9, x1 + 60, y + h * .22, 2), TURF.light, .95, 3); pen.fill(box(x0 - 60 if tile else x0 + 10, y + 1, x1 + 60 if tile else x1 - 12, y + 7, 2), TURF.rim, .95, 1)


def dirt(pen, p, w=None, h=None, seed=1, n=None):
    """Soil: clods, hollows and a few buried stones, inside p. w, h: the tile it repeats in."""
    b = p.getBounds(); r = random.Random(seed); L, H = w or b.width(), h or b.height(); n = n or int(clamp(L * H / 9000, 5, 60)); todo = []
    for i in range(n):
        x, y, s = b.left() + r.uniform(.04, .96) * L, b.top() + r.uniform(.1, .96) * H, r.uniform(14, 40); q = [(x + s * 1.3 * math.cos(a) * r.uniform(.7, 1.1), y + s * .7 * math.sin(a) * r.uniform(.7, 1.1)) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)]
        todo.append((q, i % 9 == 4, r.uniform(.35, .75)))
    def go():
        for q, st, a in todo:
            if st: stone(pen, q, Mat('#4a2010', '#95664c', '#c29a80', '#dcbba4', '#f3dccb'), 4)
            else: c = rpoly(q, 5); pen.fill(moved(c, 2, 3), SOIL.light, a, 1); pen.fill(c, SOIL.dark, a * .75, .8)
    big = [(b.left() + r.uniform(0, 1) * L, b.top() + r.uniform(0, 1) * H, r.uniform(50, 110), r.choice((SOIL.light, SOIL.dark, SOIL.dark))) for _ in range(int(clamp(L * H / 26000, 2, 24)))]
    def all_(): [pen.fill(oval(x, y, s, s * .5), c, .28, 16) for x, y, s, c in big]; go()
    with pen.clip(p): wrap(pen, w, all_, h) if w else all_()


def block(pen, w, h, seed=1):
    p = curve([(12, -h + 20, 0), (w - 12, -h + 20, 0), (w - 9, -h * .5), (w - 12, 0, 0), (12, 0, 0), (9, -h * .5)]); pen.ink(p, SOIL.line, LW)
    if not line_on(pen): pen.fill(p, SOIL.mid); dirt(pen, p, seed=seed); pen.edge(p, SOIL.dark, -16, 0, 10, .75); pen.edge(p, SOIL.light, 12, 0, 6, .85); pen.edge(p, SOIL.rim, 4, 0, 1.2, .5); pen.edge(p, SOIL.dark, 0, -18, 12, .5)
    turf(pen, 0, w, y=-h, seed=seed)

for i, (n, w, h) in enumerate((('soil_low', 320, 136), ('soil_step', 400, 276), ('soil_tall', 200, 486), ('soil_wide', 380, 486), ('soil_hill', 1000, 700))):
    piece(n, [rect(0, -h, w, -h + 40), rect(12, -h + 40, w - 12, 0)], note='a block of garden; set them against each other for steps')(lambda pen, w=w, h=h, i=i: block(pen, w, h, i + 3))

def slab(pen, w):
    board(pen, 20, 36, w - 20, 84, Mat(LN, '#6b3216', '#9a5428', '#b9703c', '#dc9c66'), 10, seed=int(w)); turf(pen, 0, w, seed=5)
for n, w in (('slab', 270), ('slab_long', 640)): piece(n, [rect(0, 0, w, 44), rect(20, 44, w - 20, 84)], note='a floating shelf of turf; origin is its top-left')(lambda pen, w=w: slab(pen, w))


@piece('ramp', [[(0, 0), (208, -142), (226, -142), (226, -108), (66, 0)]], note='a plank path up to the right: 226 long, 142 high. Flip it to go down')
def _(pen):
    p = rpoly([(66, 0), (0, 0), (208, -142), (228, -142), (228, -108)], 5); soft(pen, p, OAK, 8, 3); a = math.degrees(math.atan2(-142, 208))
    with pen.frame((0, 0), a):
        for i in range(5): board(pen, 4 + i * 49, -3, 50 + i * 49, 28, HONEY, 6, 'x', lw=IN * 1.4, seed=i)


def sag(x, W, d): return d * (1 - (2 * x / W - 1) ** 2)
def bridge(pen, BW, D):
    R = D * .8; n = round(BW / 56)
    def rope(pts, w=10):
        c = curve(pts, False); pen.line(c, LN, w + 11); pen.line(c, ROPE.mid, w)
        if line_on(pen): return
        q = resample(pts, int(BW / 13))
        for a, b in zip(q, q[1:]): d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); u, v = turn((-3, -w * .4), d), turn((4, w * .4), d); pen.line(poly([add(a, u), add(a, v)], False), ROPE.dark, 2.6, .85); pen.line(poly([add(add(a, u), (4, 0)), add(add(a, v), (3, -2))], False), ROPE.light, 2.4, .8)
    rail = [(x, sag(x, BW, R) - 92) for x in (BW * i / 10 for i in range(11))]
    for i in range(1, round(BW / 82)): x = BW * i / round(BW / 82); rope([(x, sag(x, BW, R) - 92), (x + 1, sag(x, BW, D) - 40), (x, sag(x, BW, D) + 6)], 7)
    for i in range(n):
        a, b = BW * i / n, BW * (i + 1) / n; d = math.degrees(math.atan2(sag(b, BW, D) - sag(a, BW, D), b - a)); L = math.hypot(b - a, sag(b, BW, D) - sag(a, BW, D))
        with pen.frame((a, sag(a, BW, D)), d): board(pen, 0, 0, L - 1, 32, OAK if i % 2 else HONEY, 8, 'x', seed=i)
    rope(rail)
    for x in (-14, BW - 16): board(pen, x, -118, x + 30, 30, OAK, 8, 'y', seed=x); shape(pen, box(x - 4, -132, x + 34, -106, 10), OAK, shade=7); rope([(x - 2, -90), (x + 15, -86), (x + 32, -90)], 8)

for n, W_, D in (('bridge_short', 345, 52), ('bridge', 640, 86)):
    piece(n, [[(round(W_ * i / 10, 1), round(sag(W_ * i / 10, W_, D), 1)) for i in range(11)] + [(round(W_ * i / 10, 1), round(sag(W_ * i / 10, W_, D) + 34, 1)) for i in range(10, -1, -1)]], note='hangs between two ledges; origin is the left end of the deck. The ropes do not block')(lambda pen, W_=W_, D=D: bridge(pen, W_, D))


PW, PH = 1000, 470
@piece('pipe', [rect(0, -PH, PW, -PH + 60), rect(0, -14, PW, 0)], note='a tunnel: toys run through it, safe from above. Its dark inside is not solid')
def _(pen):
    i_ = box(16, -PH + 40, PW - 16, -4, 6); pen.ink(i_, LN, LW)
    if not line_on(pen):
        pen.grad(i_, '#3a1708', '#7c3a1a', (0, -PH), (0, 0)); pen.fill(box(0, -PH + 50, PW, -PH + 130, 2), LN, .6, 26)
        r = random.Random(4)
        with pen.clip(i_):
            for _ in range(40): x, y = r.uniform(0, PW), r.uniform(-PH + 90, -20); pen.brush([(x, y), (x + 40, y + r.uniform(-3, 3)), (x + r.uniform(70, 130), y)], 5, r.choice(('#2c1006', '#8e4824')), .5, 1.4)
    t = box(0, -PH, PW, -PH + 60, 16); can(pen, box(4, -16, PW - 4, 0, 6), CLAY); soft(pen, t, CLAY, 14, 5, band=.34)
    for x in (-10, PW - 66): soft(pen, box(x, -PH - 14, x + 76, -PH + 74, 18), CLAY, 14, 5, band=.34)

@piece('pipe_end', [[(0, 0), (6, -150), (54, -236), (130, -268), (190, -268), (266, -236), (314, -150), (320, 0)]], note='a drain end; too small to enter, so all of it is solid')
def _(pen):
    o = curve([(0, 0, 0), (2, -120), (44, -218), (160, -268), (276, -218), (318, -120), (320, 0, 0)]); soft(pen, o, CLAY, 20, 6, band=0); i_ = curve([(66, 0, 0), (68, -96), (96, -160), (160, -192), (224, -160), (252, -96), (254, 0, 0)])
    if not line_on(pen): pen.line(curve([(26, -6), (30, -118), (66, -200), (160, -240), (254, -200), (290, -118), (294, -6)], False), CLAY.light, 12, .7, 3)
    pen.line(i_, LN, LW * 1.4)
    if not line_on(pen): pen.fill(i_, '#4a2411'); pen.edge(i_, '#1e0c05', 26, 34, 24, .95); pen.fill(oval(170, -6, 80, 26), '#6b3a1c', .7, 10)
    for x in (112, 190): [blade(pen, x + d * 9, 4, 28 - abs(d) * 6, d * 9, 9, GRASS, IN) for d in (-1, 1, 0)]


PIECES['crate'] = kit.PIECES['crate']; PIECES['duck'] = bed.PIECES['duck']
ROCK = Mat(LN, '#6d605c', '#a3958f', '#c6bab2', '#efe6dd')
def rock(pen, pts, facets, seed=1):
    p = rpoly(pts, 16); pen.ink(p, LN, LW)
    if line_on(pen): return
    pen.fill(p, ROCK.mid); b = p.getBounds()
    with pen.clip(p):
        for q, c in facets: pen.fill(rpoly(q, 5), c, .9, 1.4)
    pen.edge(p, ROCK.dark, -10, -14, 9, .8); pen.edge(p, ROCK.rim, 4, 5, 1.4, .8)
@piece('rock', [[(0, 0), (8, -50), (44, -96), (100, -104), (146, -74), (166, -24), (168, 0)]])
def _(pen): rock(pen, [(0, 0), (6, -48), (42, -96), (102, -106), (148, -76), (168, -22), (168, 0)], [([(42, -98), (104, -108), (92, -66), (56, -58)], ROCK.light), ([(6, -48), (42, -98), (56, -58), (34, 0), (0, 0)], blend(ROCK.light, ROCK.mid, .4)), ([(104, -108), (148, -76), (170, 0), (120, 0), (92, -66)], blend(ROCK.mid, ROCK.dark, .5))])
@piece('rock_small', [[(0, 0), (14, -44), (52, -56), (88, -36), (98, 0)]])
def _(pen): rock(pen, [(0, 0), (12, -44), (52, -58), (90, -36), (100, 0)], [([(12, -44), (52, -60), (58, -28), (24, -18)], ROCK.light), ([(52, -60), (90, -36), (104, 0), (66, 0), (58, -28)], blend(ROCK.mid, ROCK.dark, .5))])


# garden things --------------------------------------------------------------------------------------------------
@piece('watering_can', [[(0, -300), (170, -318), (266, -300), (266, 0), (0, 0)], [(266, -120), (330, -276), (370, -250), (300, -60), (266, -60)], [(318, -330), (356, -372), (438, -300), (438, -262), (392, -250)]], note='the handle does not block')
def _(pen):
    h = curve([(60, -290), (70, -370), (140, -420), (220, -400), (266, -330), (276, -250)], False); pen.line(h, LN, 46); pen.line(h, GREY.mid, 32); pen.line(moved(h, -4, -6), GREY.rim, 9, .8, 1.5); pen.line(moved(h, 5, 7), GREY.dark, 6, .8, 1.5)
    s = curve([(240, -150, 0), (320, -290, 0), (376, -262, 0), (310, -80), (270, -40), (240, -60, 0)]); soft(pen, s, GREY, 14, 4, band=0)
    r_ = curve([(312, -338, 0), (352, -378), (420, -330), (442, -262), (398, -240, 0), (350, -272)]); soft(pen, r_, GREY, 9, 4, band=0); f = oval(392, -312, 62, 36, 50); pen.line(f, LN, IN * 1.6)
    if not line_on(pen):
        pen.fill(f, GREY.light); pen.edge(f, GREY.dark, -6, -7, 5, .6); pen.edge(f, GREY.rim, 4, 4, 1.4, .9)
        for x, y in ((372, -340), (392, -330), (412, -306), (386, -308), (404, -284), (372, -316), (394, -296), (418, -284)): pen.fill(oval(x, y, 4.4, 3.6, 40), LN, .9)
    b = curve([(2, -300, 0), (264, -300, 0), (266, -150), (264, -6, 0), (133, 4), (2, -6, 0), (0, -150)]); can(pen, b, GREY)
    if not line_on(pen):
        for y in (-292, -262, -236, -34): pen.line(curve([(2, y), (133, y + 9), (264, y)], False), GREY.dark, 5, .85, .6); pen.line(curve([(2, y + 6), (133, y + 15), (264, y + 6)], False), GREY.rim, 3.5, .75, .5)
    e = oval(133, -300, 133, 17); pen.ink(e, LN, LW * .8)
    if not line_on(pen): pen.fill(e, GREY.dark); pen.edge(e, '#3c383c', 0, 10, 5, .8); pen.fill(both(e, box(150, -330, 280, -270, 1)), GREY.light, .8, 2)


def posy(pen, x, y, w, h, m, spots, r, seed=1):
    """A clump of leaves with flowers over it. spots: (u, v) in the clump."""
    bush(pen, x, y, w, h * .8, seed=seed, fat=.36)
    for i, (u, v) in enumerate(spots): flower(pen, x + u * w / 2, y - v * h, r * (1 - .08 * (i % 3)), m, deg=i * 31)

SP = [(-.62, .52), (.66, .50), (-.24, .86), (.34, .88), (.04, .56)]
@piece('pot_blue', [[(0, -146), (276, -146), (276, -100), (244, 0), (32, 0), (0, -100)]], note='only the pot is solid')
def _(pen): posy(pen, 138, -120, 320, 190, YELLOW, SP, 36, 3); pot(pen, 138, 0, 270, 146, Mat(LN, '#24387e', '#4560b4', '#6d8ad8', '#b4c8f8'))
@piece('pot_clay', [[(0, -120), (260, -120), (256, -84), (222, 0), (38, 0), (4, -84)]], note='only the pot is solid')
def _(pen): posy(pen, 130, -100, 320, 170, PINK, SP + [(.92, .3), (-.94, .28)], 32, 5); pot(pen, 130, 0, 256, 120, CLAY)
@piece('pot_giant', [[(0, -700), (640, -700), (640, -540), (590, -520), (540, 0), (100, 0), (50, -520), (0, -540)]], note='a tower to climb; only the pot is solid, its rim is a floor')
def _(pen):
    bush(pen, 320, -640, 700, 330, seed=8, fat=.34)
    for i, (x, y) in enumerate(((130, -860), (330, -1000), (500, -880), (250, -860), (420, -800))): flower(pen, x, y, 78 - 4 * i, LILAC if i % 2 else WHITE, deg=i * 29)
    pot(pen, 320, 0, 632, 700, CLAY, rim_h=160, taper=.68); vine(pen, [(430, -640), (480, -560), (470, -430), (500, -300), (470, -190)], GRASS, 76, 6)

@piece('cup', [rect(24, -92, 176, 0)])
def _(pen):
    q = curve([(28, -74), (-2, -74), (-6, -40), (14, -22), (34, -24)], False); pen.line(q, LN, 26); pen.line(q, CREAM.mid, 12); pen.line(moved(q, -2, -2), CREAM.rim, 4, .8); p = curve([(24, -90, 0), (176, -90, 0), (172, -40), (160, -4, 0), (100, 0), (40, -4, 0), (28, -40)]); can(pen, p, CREAM)
    if not line_on(pen):
        with pen.clip(p):
            for y, t in ((-66, 12), (-46, 5)): pen.fill(box(0, y, 200, y + t, 1), RED.light, .9)
        e = oval(100, -90, 75, 8); pen.line(e, LN, 4); pen.fill(e, '#7a4524')

@piece('bucket', [[(0, -262), (300, -262), (264, 0), (36, 0)]])
def _(pen):
    s = curve([(20, -250, 0), (70, -300), (160, -330), (240, -296), (284, -250, 0)]); soft(pen, s, Mat(LN, '#b98a4e', '#e6c084', '#f6dcaa', '#fff2d2'), 14, 5); w = Mat(LN, '#9a1f1c', '#e2402f', '#f8705a', '#ffb4a0')
    with pen.frame((196, -300), 16):
        board(pen, -11, -120, 11, 20, w, 8, 'y', top=False); o = cut(box(-38, -184, 38, -108, 24), box(-18, -164, 18, -128, 10)); soft(pen, o, w, 7, 3)
    b = curve([(8, -246, 0), (292, -246, 0), (264, -8, 0), (150, 2), (36, -8, 0)]); can(pen, b, YELLOW)
    if not line_on(pen):
        with pen.clip(b): pen.line(curve([(20, -70), (70, -90), (120, -66), (180, -90), (230, -66), (290, -90)], False), Mat(LN, '#c9560e', '#f08a22', '#ffad4c', '#ffd79a').mid, 26, .9)
    board(pen, 0, -268, 300, -238, YELLOW, 12, 'x', top=False); q = curve([(22, -236), (60, -160), (150, -126), (240, -160), (278, -236)], False); pen.line(q, LN, 24); pen.line(q, w.mid, 11); pen.line(moved(q, -1, -3), w.light, 3.5, .8)
    for x in (22, 278): ball(pen, x, -236, 14, w)

@piece('planter', [[(0, -210), (660, -210), (660, -160), (640, 0), (20, 0), (0, -160)]], note='only the box is solid')
def _(pen):
    for i, (x, m) in enumerate(((120, RED), (330, YELLOW), (540, PINK))): posy(pen, x, -186, 280, 190, m, SP[:3] + SP[4:], 36, i + 2)
    for y in (-166, -86): board(pen, 24, y, 636, y + 80, OAK, 6, seed=y)
    for x in (18, 582):
        board(pen, x, -170, x + 60, 0, OAK, 8, 'y', seed=x)
        for y in (-128, -44): ball(pen, x + 30, y, 10, GOLD, IN)
    board(pen, 0, -212, 660, -160, HONEY, 12, seed=3)


@piece('bench', [rect(40, -420, 1460, -350), rect(-10, -640, 120, -590), rect(1380, -640, 1510, -590), rect(110, -1000, 1390, -880)], note='sit on the seat, the arms or the back\'s top rail; the slats behind and the iron legs do not block')
def _(pen):
    I = Mat(LN, '#2c3a20', '#4d6236', '#6e8650', '#a8bd86'); F = I.far(.35, '#1a1208'); B = OAK.far(.44, '#4a1c08')
    for x in (150, 1290): board(pen, x, -980, x + 60, -380, F, 10, 'y', seed=x, top=False)
    for y in (-850, -710, -570): board(pen, 120, y, 1380, y + 104, B, 12, seed=y)
    for k, x in ((1, 40), (-1, 1460)):
        for a, c in ((20, -6), (230, 262)): p = curve([(x + k * (a - 26), -360, 0), (x + k * (a + 26), -360, 0), (x + k * (c + 34), -120), (x + k * (c + 52), -10), (x + k * (c + 44), 0, 0), (x + k * (c - 30), 0, 0), (x + k * (c - 14), -120)]); soft(pen, p, F, 10, 4)
        board(pen, x + k * 34 - 22, -600, x + k * 34 + 22, -400, F, 8, 'y', top=False); s = box(min(x - k * 50, x + k * 80), -640, max(x - k * 50, x + k * 80), -590, 22); soft(pen, s, I, 9, 4)
    board(pen, 60, -354, 1440, -318, WALNUT, 10, seed=8); board(pen, 40, -420, 1460, -350, OAK, 18, seed=4); board(pen, 110, -1000, 1390, -880, OAK, 26, seed=5)
    for x in (180, 1320):
        for y in (-940,): ball(pen, x, y, 13, GOLD, IN)


@piece('picnic_table', [[(0, -912), (240, -968), (750, -992), (1260, -968), (1500, -912), (1500, -858), (1250, -880), (750, -900), (250, -880), (0, -858)]], note='the legs stand behind; toys fly in under the top')
def _(pen):
    far = OAK.far(.44, '#4a1c08'); 
    for a, c in (((250, -850), (120, 0)), ((1250, -850), (1380, 0))): shape(pen, rpoly([(a[0] - 60, a[1]), (a[0] + 60, a[1]), (c[0] + 66, c[1]), (c[0] - 66, c[1])], 8), far.far(.2), 'y', 20)
    ap = box(150, -880, 1350, -740, 20); shape(pen, ap, far, shade=14)
    if not line_on(pen): pen.fill(box(150, -880, 1350, -800, 2), LN, .5, 22)
    for a, c in (((560, -800), (1010, 0)), ((940, -800), (490, 0))):
        shape(pen, rpoly([(a[0] - 74, a[1]), (a[0] + 74, a[1]), (c[0] + 74, c[1]), (c[0] - 74, c[1])], 8), far, 'y', 20); ball(pen, a[0], a[1] + 60, 17, STEEL, IN)
    un = curve([(20, -872, 0), (250, -912), (750, -930), (1250, -912), (1480, -872, 0), (1340, -826), (1050, -800), (750, -794), (450, -800), (160, -826)]); shape(pen, un, far.far(.25), shade=10)
    p = curve([(-4, -896), (30, -924), (240, -968), (750, -992), (1260, -968), (1470, -924), (1504, -896), (1504, -868), (1480, -848, 0), (1250, -886), (750, -906), (250, -886), (20, -848, 0), (-4, -868)]); shape(pen, p, OAK, shade=16, band=.2)
    if not line_on(pen):
        with pen.clip(p):
            pen.line(curve([(10, -910), (240, -956), (750, -980), (1260, -956), (1490, -910)], False), OAK.light, 16, .9, 3); pen.line(curve([(30, -918), (240, -962), (750, -986), (1260, -962), (1470, -918)], False), OAK.rim, 7, .95, 1)
            pen.line(curve([(0, -862), (250, -897), (750, -917), (1250, -897), (1500, -862)], False), OAK.dark, 14, .55, 5)


UW = 1050
@piece('umbrella', [[(0, -760), (90, -900), (270, -1030), (525, -1090), (780, -1030), (960, -900), (1050, -760), (1000, -740), (50, -740)]], note='the canopy is solid, the pole stands behind; set its foot on the table')
def _(pen):
    far = OAK.far(.3, '#4a1c08'); top = curve([(0, -760, 0), (90, -900), (270, -1030), (525, -1090), (780, -1030), (960, -900), (UW, -760, 0)] + [(UW - (i + t) * UW / 7, -760 + (0 if t == 0 else 34), *((0,) if t == 0 else ())) for i in range(7) for t in ((.5,) if i == 0 else (0, .5))])
    under = curve([(20, -762, 0), (UW - 20, -762, 0), (960, -690), (780, -646), (525, -630), (270, -646), (90, -690)]); pen.ink(under, LN, LW)
    if not line_on(pen):
        pen.fill(under, '#a83a2c')
        with pen.clip(under):
            for i in range(7):
                if i % 2 == 0: pen.fill(poly([(UW * i / 7 - 20, -600), (UW * (i + 1) / 7 + 20, -600), (525 + (i - 3) * 60, -900), (525 + (i - 3.6) * 60, -900)]), '#c9a06c')
            pen.fill(box(0, -780, UW, -730, 1), LN, .5, 18)
    for x in (260, 420, 630, 790): pen.line(poly([(525, -560), (x, -744)], False), LN, 24); pen.line(poly([(525, -560), (x, -744)], False), far.mid, 11)
    board(pen, 502, -760, 548, -10, far, 8, 'y', top=False); board(pen, 488, -590, 562, -540, far, 12, 'x', top=False); soft(pen, box(455, -26, 595, 0, 12), Mat(LN, '#4c6a1c', '#7d9c34', '#a4c054', '#d8ea9a'), 7, 3)
    R = Mat(LN, '#a92a1e', '#e2513c', '#f5806a', '#ffc0ac'); pen.ink(top, LN, LW)
    if not line_on(pen):
        pen.fill(top, CREAM.mid); f = lambda i, t: catmull([(525 + (i - 3.5) * 14, -1088), (525 + (i - 3.5) * 92, -960), (UW * i / 7, -750)], t)
        with pen.clip(top):
            for i in range(7):
                g = poly([f(i, t / 12) for t in range(13)] + [(UW * i / 7, -690), (UW * (i + 1) / 7, -690)] + [f(i + 1, t / 12) for t in range(12, -1, -1)]); m = R if i % 2 else CREAM; pen.fill(g, m.mid); pen.edge(g, m.dark, -14, 0, 14, .5); pen.edge(g, m.light, 16, 10, 14, .7); pen.line(g, LN, 3.4, .75)
                hem = curve([(UW * i / 7, -800, 0), (UW * (i + .5) / 7, -778), (UW * (i + 1) / 7, -800, 0), (UW * (i + 1) / 7, -700, 0), (UW * i / 7, -700, 0)]); pen.fill(hem, m.dark, .38, 1.5); pen.line(curve([(UW * i / 7 + 4, -800), (UW * (i + .5) / 7, -778), (UW * (i + 1) / 7 - 4, -800)], False), m.rim, 4, .7, 1)
            pen.edge(top, '#5a1a10', -60, -60, 60, .35, mul=True); pen.fill(oval(330, -1000, 190, 30, -22), '#ffffff', .35, 16)
    ball(pen, 525, -1102, 26, GOLD)


# ground, hedge ------------------------------------------------------------------------------------------------
GW = 1404
@piece('ground', [rect(0, 0, GW, 180)], kind='tile', repeat='x', box=(0, -12, GW, 412), note='repeats along x; y = 0 is the walking line')
def _(pen):
    s = box(-20, 20, GW + 20, 420, 0); pen.fill(s, SOIL.mid); dirt(pen, box(0, 20, GW, 420, 0), GW, None, 7, 60)
    pen.fill(box(-20, 240, GW + 20, 440, 0), '#5a2810', .45, 60); turf(pen, 0, GW, 66, tile=True, seed=2)

@piece('soil', [rect(0, 0, 512, 512)], kind='tile', repeat='both', box=(0, 0, 512, 512), note='fills the inside of hills; repeats both ways. Cap it with turf')
def _(pen): s = box(-20, -20, 540, 540, 0); pen.fill(s, SOIL.mid); dirt(pen, box(0, 0, 512, 512, 0), 512, 512, 11, 20)

@piece('turf', [rect(0, 0, 702, 40)], kind='tile', repeat='x', box=(0, -12, 702, 92), note='the grass cap alone, for hills built of soil; repeats along x')
def _(pen): turf(pen, 0, 702, tile=True, seed=6)

@piece('hedge', [rect(0, 0, 200, 1024)], kind='tile', repeat='y', box=(-40, 0, 280, 1024), note='the garden\'s side wall; repeats down')
def _(pen):
    r = random.Random(12); H = 1024; D = Mat('#0f2407', '#1f4a10', '#357018', '#4f9226', '#8cc04c'); todo = []
    for i in range(130):
        x, y = r.uniform(6, 194), r.uniform(0, H); a = r.uniform(20, 160); d = r.random(); L = r.uniform(56, 80); todo.append((d, x, y, a, L))
    core = box(4, -90, 196, H + 90, 0); pen.ink(core, D.line, LW); pen.fill(core, D.dark)
    def go():
        for d, x, y, a, L in sorted(todo): k = Mat(D.line, *(blend(c, e, d) for c, e in ((D.dark, GRASS.dark), (D.mid, blend(GRASS.dark, GRASS.mid, .5)), (D.light, GRASS.mid), (D.rim, GRASS.light)))); q = (x - math.cos(math.radians(a)) * L / 2, y - 20); leaf(pen, q, (q[0] + math.cos(math.radians(a)) * L, q[1] + math.sin(math.radians(a)) * L), L * .30, k, IN)
    wrap(pen, 9000, go, H)


# backdrop -----------------------------------------------------------------------------------------------------
AIR = '#b4c8c0'
@piece('sky', kind='backdrop', layer='far', repeat='x', tex=.125, box=(0, -2400, 512, 2400), note='daylight sky, y = 0 is the horizon; repeats along x')
def _(pen):
    s = box(-9, -2410, 530, 10, 0); sh = skia.GradientShader.MakeLinear([skia.Point(0, -2400), skia.Point(0, 0)], [hexc(c).toColor() for c in ('#8fbbe4', '#a6cbe8', '#cfe0dc', '#e6e6c6')], [0, .45, .8, 1]); pen.c.drawPath(s, skia.Paint(Shader=sh))

def puffs(cs): return union(*[oval(*c) for c in cs])
@piece('cloud', kind='backdrop', layer='far', haze=('#cfdfe6', .35), blur=5, note='origin is its left foot')
def _(pen):
    p = both(puffs(((70, -30, 70, 40), (170, -80, 90, 84), (290, -70, 80, 66), (380, -28, 80, 34), (220, -20, 200, 36))), box(-20, -300, 500, 0, 16)); pen.fill(p, '#fbf6ea'); pen.edge(p, '#c9d4da', -10, -26, 22, .8); pen.edge(p, '#ffffff', 10, 14, 10, .9)

def foliage(pen, cs, m, seed=1):
    p = puffs(cs); pen.fill(p, m.mid); pen.edge(p, m.dark, -30, -46, 40, .75); r = random.Random(seed)
    with pen.clip(p):
        for x, y, rx, ry in cs:
            pen.fill(oval(x - rx * .2, y - ry * .3, rx * .66, ry * .5), m.light, .6, 14)
            for _ in range(7): a, d = r.uniform(0, 6.3), r.uniform(.3, .9); pen.fill(oval(x + math.cos(a) * rx * d, y + math.sin(a) * ry * d, r.uniform(14, 34), r.uniform(10, 24)), r.choice((m.light, m.rim, m.dark)), .35, 4)

TREE = Mat(LN, '#5f8a52', '#8fb460', '#bfd27a', '#e6e89a')
@piece('trees_far', kind='backdrop', layer='far', repeat='x', box=(0, -620, 1440, 640), haze=(AIR, .42), blur=6, note='tree tops over the fence; repeats along x')
def _(pen):
    r = random.Random(3); cs = [(x, r.uniform(-330, -190), r.uniform(120, 190), r.uniform(100, 170)) for x in range(0, 1440, 120)]; cs += [(r.uniform(0, 1440), r.uniform(-470, -300), r.uniform(40, 80), r.uniform(36, 66)) for _ in range(26)]; cs = [(700, -80, 2000, 120)] + [(x + d, *q) for x, *q in cs for d in (-1440, 0, 1440)]; foliage(pen, cs, TREE)

@piece('house', kind='backdrop', layer='far', haze=(AIR, .40), blur=5, note='stands behind the trees; origin is its left foot')
def _(pen):
    w = poly([(40, 0), (40, -220), (270, -400), (500, -220), (500, 0)]); pen.fill(w, '#ecc9a2'); 
    for y in range(-380, 0, 26): pen.line(poly([(40, y), (500, y)], False), '#cfa582', 3, .6) if y > -220 else None
    c = box(330, -470, 390, -330, 3); pen.fill(c, '#b8694c'); pen.fill(box(320, -484, 400, -462, 4), '#d08a68'); q = poly([(270, -430), (560, -430), (640, -190), (530, -190)]); pen.fill(q, '#77727a'); pen.line(poly([(8, -206), (270, -416), (532, -206)], False), '#f6e3cc', 26); pen.line(poly([(12, -190), (270, -396), (528, -190)], False), '#a98a7c', 6, .7)
    b = box(226, -230, 316, -110, 3); pen.line(b, '#f6ead8', 16); pen.fill(b, '#86a7c4'); pen.line(poly([(271, -230), (271, -110)], False), '#f6ead8', 7); pen.line(poly([(226, -170), (316, -170)], False), '#f6ead8', 7)

@piece('fence', kind='backdrop', layer='mid', repeat='x', box=(0, -480, 1140, 480), haze=(AIR, .36), blur=4.5, note='white garden fence; repeats along x, y = 0 is the ground')
def _(pen):
    m = Mat('#8c8580', '#b9ab9c', '#e6dccb', '#f6efe0', '#ffffff')
    for y in (-300, -110): board(pen, -30, y, 1170, y + 40, Mat(m.line, m.dark, '#cfc3b2', m.mid, m.light), 4, 'x', lw=4, top=False)
    for i in range(-1, 19):
        x = i * 60 + (0 if i < 9 else 0)
        if i in (9, 10): continue
        p = rpoly([(x + 6, 0), (x + 6, -340), (x + 30, -372), (x + 54, -340), (x + 54, 0)], 6); soft(pen, p, m, 9, 4, 4, band=0)
    p = box(544, -390, 656, 0, 6); soft(pen, p, m, 14, 5, 4, band=0); soft(pen, box(530, -414, 670, -384, 8), m, 7, 4, 4); soft(pen, rpoly([(552, -412), (600, -462), (648, -412)], 10), m, 10, 4, 4)

@piece('shrubs', kind='backdrop', layer='mid', repeat='x', box=(0, -420, 1440, 440), haze=('#93b3a2', .46), blur=5.5, note='bushes and blossom before the fence; repeats along x')
def _(pen):
    r = random.Random(8); m = Mat(LN, '#3f6f45', '#639a5a', '#8dbd6c', '#c2de90'); cs = [(x, r.uniform(-150, -90), r.uniform(90, 140), r.uniform(70, 130)) for x in range(0, 1440, 110)]; foliage(pen, [(x + d, *q) for x, *q in cs for d in (-1440, 0, 1440)] + [(700, 0, 2000, 80)], m)
    for x in range(60, 1440, 190): [leaf(pen, (x, -60), turn((x, -210), a, (x, -60)), 26, m, IN) for a in (-50, 40, -10)]
    for i, (x, y) in enumerate(((300, -220), (370, -260), (440, -210), (360, -190), (980, -230), (1050, -190), (1110, -240))): flower(pen, x, y, 46, PINK if i < 4 else CREAM, deg=i * 20, lw=2)

@piece('lawn', kind='backdrop', layer='mid', repeat='x', tex=.125, box=(0, -300, 512, 320), haze=('#93b3a2', .3), note='the far lawn at the foot of the shrubs; repeats along x')
def _(pen):
    s = box(-9, -300, 530, 30, 0); sh = skia.GradientShader.MakeLinear([skia.Point(0, -300), skia.Point(0, 0)], [hexc('#8fb77a', 0).toColor(), hexc('#8fb77a', 1).toColor(), hexc('#9cbf62').toColor()], [0, .3, 1]); pen.c.drawPath(s, skia.Paint(Shader=sh))

@piece('chair_back', kind='backdrop', layer='mid', haze=('#a5a591', .44), blur=4, note='a giant garden chair; origin is under its front leg, on the ground')
def _(pen):
    q = lambda *p: [((x - 60) * 1.72, (y - 826) * 1.72, *r) for x, y, *r in p]; W = Mat(LN, '#90501a', '#c27a34', '#dd9a50', '#f8cd8e'); Dk = W.far(.24, '#5a2a10')
    shape(pen, rpoly(q((640, 540), (720, 540), (740, 700), (690, 700)), 8), Dk, 'y', 16); shape(pen, rpoly(q((160, 600), (400, 470), (430, 520), (190, 660)), 10), Dk, 'x', 16)
    for i, (x0, y0, x1, y1, w) in enumerate(((62, 118, 200, 560, 74), (124, 62, 260, 560, 70), (192, 58, 312, 560, 76), (268, 86, 366, 520, 72), (348, 134, 420, 500, 68))):
        a = q((x0, y0 + 26), (x0 + 12, y0 + 4), (x0 + w * .7, y0), (x0 + w * .96, y0 + 18), (x1 + w * .8, y1), (x1 + 10, y1)); shape(pen, rpoly(a, 26), W, 'y', 22, seed=i)
    c = curve(q((222, 256), (240, 250, 0), (330, 268), (424, 276, 0), (470, 330), (512, 446, 0), (440, 452), (366, 452), (270, 440, 0), (258, 360))); S_ = Mat(LN, '#c2a684', '#f0dcc0', '#fff0da', '#fffaf0'); soft(pen, c, S_, 22, 6, band=0)
    if not line_on(pen):
        with pen.clip(c):
            for x in (240, 326, 408): pen.fill(curve(q((x, 240), (x + 46, 240), (x + 70, 340), (x + 96, 470), (x + 52, 470), (x + 28, 340))), '#d9543c', .95, 1)
        pen.edge(c, '#7a4a30', -20, -20, 26, .4, mul=True)
    s = curve(q((372, 452), (400, 446), (640, 462), (694, 476), (694, 552, 0), (380, 538, 0))); shape(pen, s, W, 'x', 26); shape(pen, rpoly(q((638, 386), (724, 386), (716, 470), (640, 462)), 6), W, 'y', 16)
    shape(pen, rpoly(q((496, 376), (690, 354), (764, 358), (774, 386), (740, 400), (498, 412)), 26), W, 'x', 14); shape(pen, rpoly(q((262, 350), (346, 350), (412, 690), (424, 826), (350, 826)), 8), W, 'y', 26); ball(pen, *q((323, 521))[0], 15, STEEL, 5)
    shape(pen, rpoly(q((150, 338), (300, 314), (376, 318), (390, 344), (366, 362), (170, 378)), 26), W, 'x', 14)

@piece('branch', kind='backdrop', layer='near', haze=('#a7b06a', .24), blur=1.8, note='leaves hanging in at the top; origin is where the branch comes in, at the left')
def _(pen):
    b = [(0, 40), (300, 70), (640, 40), (1000, 90), (1330, 20)]; pen.line(curve(b, False), LN, 30); pen.line(curve(b, False), WALNUT.mid, 18); r = random.Random(5); m = Mat('#25380a', '#4f7a16', '#84a92a', '#b5cf46', '#e9f08e')
    todo = []
    for i in range(44):
        t = r.random(); p = catmull(b, t); d = r.random(); a = r.uniform(-20, 200); L = r.uniform(80, 120); p = (p[0] + r.uniform(-60, 60), p[1] + r.uniform(-30, 70) * (1.3 if t > .3 else .8)); todo.append((d, p, a, L))
    for d, p, a, L in sorted(todo): leaf(pen, p, (p[0] + math.cos(math.radians(a)) * L, p[1] + math.sin(math.radians(a)) * L), L * .30, Mat(m.line, *(blend(c, m.dark, .5 * (1 - d)) for c in (m.dark, m.mid, m.light, m.rim))), IN)

@piece('fern', kind='backdrop', layer='near', haze=('#6f8a4a', .26), blur=1.2, note='tall grass behind the toys; origin is its foot')
def _(pen):
    r = random.Random(3)
    for i in range(15): u = (i * 7 % 15) / 14 * 2 - 1; blade(pen, 130 + u * 46, 0, lerp(250, 120, abs(u)) * r.uniform(.85, 1.1), u * 130, 26, Mat(GRASS.line, *(blend(c, GRASS.dark, .35 * (i < 8)) for c in (GRASS.dark, GRASS.mid, GRASS.light, GRASS.rim))))

@piece('tuft', kind='backdrop', layer='near', tex=.5, note='a tuft in the turf, in front; origin is its foot')
def _(pen):
    for u, h in ((-1, 26), (1, 28), (-.5, 38), (.5, 36), (0, 44)): blade(pen, 30 + u * 14, 6, h, u * 20, 11, TURF, IN)

@piece('flowers', kind='backdrop', layer='near', haze=('#8a9a50', .16), blur=.8, note='yellow flowers behind the toys; origin is their foot')
def _(pen):
    bush(pen, 130, -14, 330, 130, seed=4, fat=.34)
    for x, y, r in ((80, -130, 46), (190, -176, 46)): pen.line(curve([(130, -10), ((x + 130) / 2, y * .5), (x, y)], False), GRASS.line, 12); pen.line(curve([(130, -10), ((x + 130) / 2, y * .5), (x, y)], False), GRASS.mid, 5); flower(pen, x, y, r, YELLOW, deg=x)

@piece('ivy', kind='backdrop', layer='near', tex=.5, haze=('#7d9a4a', .08), note='hangs over an edge, in front; origin is where it starts')
def _(pen):
    vine(pen, [(0, 0), (90, 20), (170, 80), (210, 180), (200, 270)], GRASS, 60, 7, seed=2); vine(pen, [(60, 10), (100, 90), (90, 160)], GRASS, 48, 3, seed=5)
    for a, b in (((10, 6), (-40, 34)), ((20, 0), (20, -56)), ((70, 10), (110, -46)), ((120, 40), (180, 10))): leaf(pen, a, b, 26, GRASS, heart_=True)

@piece('ladder', kind='backdrop', layer='near', tex=.5, haze=('#8a6a48', .3), note='leans on the soil behind the toys, so it does not block; stack two for a tall one')
def _(pen): bed.ladder(pen, 470, w=140, step=66, t=30)

@piece('sun_light', kind='light', layer='far', blend='add', note='sun from the upper left; origin is the picture\'s top-left')
def _(pen):
    pen.glow(60, 60, 900, 760, '#a07c30', .42); pen.glow(40, 40, 320, 280, '#fff0b0', .3)
    for a, b, w, al in ((60, 500, 90, .34), (260, 900, 110, .28), (420, 1300, 80, .22)):
        p = poly([(a, 0), (a + w, 0), (b + w * 2.4, 1300), (b, 1340)]); sh = skia.GradientShader.MakeLinear([skia.Point(a, 0), skia.Point(b, 1300)], [hexc('#c9a850', al).toColor(), hexc('#c9a850', 0).toColor()]); pt = skia.Paint(Shader=sh, AntiAlias=True); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)); pen.c.drawPath(p, pt)


K = 1.72
_rep = lambda n, w, y, x0=-60, k=1.0: [(n, x0 + i * (w * k / K - .6), y, dict(k=k)) for i in range(int(1800 / (w * k / K)) + 1)]
SCENE = dict(w=1672, h=941, k=K, bg='#a9cbe6', back=_rep('sky', 512, 560) + [('cloud', 590, 190), ('cloud', 886, 140, dict(k=.8)), ('house', 672, 400, dict(k=.9))] + _rep('trees_far', 1440, 480, -200) + _rep('fence', 1140, 604, -165) + _rep('shrubs', 1440, 706, -330) + _rep('lawn', 512, 832) + [('chair_back', 60, 826), ('sun_light', -60, -60), ('ladder', 1372, 660), ('fern', 1545, 690), ('fern', -30, 830), ('flowers', 1590, 826, dict(k=.8)), ('branch', -20, -30)],
    props=[('umbrella', 1068, 628), ('picnic_table', 1104, 836), ('pot_giant', -190, 826, dict(k=1.02)), ('soil_hill', 1258, 824), ('soil_wide', 1152, 824), ('soil_step', 1168, 824), ('soil_wide', 752, 824), ('soil_low', 940, 824), ('soil_tall', 498, 824), ('soil_step', 584, 824, dict(k=1.0)), ('slab', 356, 577), ('slab', 598, 467), ('ramp', 1040, 746), ('bridge_short', 968, 552), ('pipe_end', 700, 824), ('pot_blue', 822, 540), ('pot_clay', 1452, 262), ('cup', 1228, 274),
           ('crate', 550, 824, dict(k=1.05)), ('crate', 578, 721, dict(k=.76)), ('rock', 884, 824, dict(k=.8)), ('rock_small', 680, 824), ('rock_small', 494, 824), ('rock', 1148, 824), ('rock', 1342, 824, dict(k=.9)), ('rock_small', 1114, 824, dict(k=.6)), ('watering_can', 1408, 824), ('duck', 366, 824), *[(n, x, y) for n, x, y, _ in _rep('ground', 1404, 828)]],
    toys=[('soldier', 'idle', 'happy', 204, 826), ('wooden', 'idle', 'happy', 304, 826), ('robot', 'idle', 'happy', 1212, 540)], front=[('flowers', 1262, 824), ('ivy', 800, 640), ('tuft', 900, 826), ('tuft', 1020, 826), ('tuft', 640, 826), ('tuft', 1560, 826), ('fern', -40, 941), ('fern', 1570, 941)])
