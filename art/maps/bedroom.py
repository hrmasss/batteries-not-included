"""The bedroom: small and close. Warm oak, red cloth, toys on the floor."""
from parts import *

PIECES = {}
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def round_solid(x, y, r, n=12): return [(round(x + r * math.sin(2 * math.pi * i / n), 1), round(y - r * math.cos(2 * math.pi * i / n), 1)) for i in range(n)]
def piece(name, solid=(), kind='prop', **k):
    def deco(fn): PIECES[name] = dict(fn=fn, kind=kind, solid=[list(p) for p in solid], **k); return fn
    return deco


# shelves and tables --------------------------------------------------------------------------------------------
def foot(pen, x, y, w=86, h=34, m=WALNUT):
    p = rpoly([(x, y - 6), (x + w, y - 6), (x + w - 5, y + h * .4), (x + w - 24, y + h), (x + 24, y + h), (x + 5, y + h * .4)], 12); shape(pen, p, m, shade=8)


def shelf(pen, w, cloth=None, c=CREAM, inset=.07):
    for x in (w * inset + 34, w * (1 - inset) - 120): foot(pen, x, 80)
    board(pen, w * inset * .8, 44, w * (1 - w * 0 - inset * .8), 82, WALNUT, 12, seed=2)
    if not line_on(pen): pen.fill(box(w * inset * .8 + 6, 48, w * (1 - inset * .8) - 6, 62, 2), LN, .4, 4)
    n = int(w / 200); board(pen, 0, 0, w, 54, OAK, 14, seed=int(w), joints=[w * (i + 1) / (n + 1) + (i % 2) * 24 - 12 for i in range(n)] if n > 1 else ())
    if cloth: doily(pen, cloth[0], cloth[1], 1, 62, c, max(3, round((cloth[1] - cloth[0]) / 62)))


@piece('shelf_small', [rect(0, 0, 465, 54), rect(30, 54, 435, 82)], note='origin is the board\'s top-left; hang it on the wall')
def _(pen): shelf(pen, 465, (92, 306))

@piece('shelf_long', [rect(0, 0, 940, 54), rect(54, 54, 886, 82)], note='origin is the board\'s top-left; hang it on the wall')
def _(pen): shelf(pen, 940, (150, 560), inset=.05)


@piece('wall_shelf', [rect(-20, 0, 1520, 74)], note='origin is the plank\'s top-left; hang it on the wall')
def _(pen):
    for x in (170, 1180):
        p = rpoly([(x, 60), (x + 120, 60), (x + 112, 150), (x + 84, 190), (x + 34, 190), (x + 12, 150)], 14); shape(pen, p, WALNUT, 'y', 12)
        if not line_on(pen): pen.fill(box(x + 4, 74, x + 116, 98, 2), LN, .45, 7)
    board(pen, -20, 0, 1520, 74, OAK, 16, seed=9)


@piece('table', [rect(0, 0, 780, 56)], origin='top', note='origin is the top\'s left end, 365 px over the floor. The legs stand behind: toys walk past them')
def _(pen):
    far = OAK.far(.44, '#4a1c08'); far.rim = WALNUT.rim
    for x, k in ((34, 1), (680, -1)):
        board(pen, x, 44, x + 66, 365, far, 8, 'y', seed=x)
        a = x + 66 if k > 0 else x; p = rpoly([(a, 150), (a, 112), (a + k * 86, 50), (a + k * 134, 50)], 5); shape(pen, p, far, shade=8, lw=5)
    if not line_on(pen): pen.fill(box(38, 56, 742, 84, 2), LN, .0, 6)
    board(pen, 0, 0, 780, 56, OAK, 15, seed=4, joints=())
    doily(pen, 180, 606, 1, 88, RED.far(.12, '#f6c8a0'), 6, stitch='#ffd9b0')


def ladder(pen, h, w=172, m=HONEY, step=84, t=40):
    for i in range(int((h - 60) / step)):
        y = -h + 58 + i * step; board(pen, 20, y - 14, w - 20, y + 14, m, 12, 'x', seed=i, top=False)
    for x in (0, w - t):
        board(pen, x, -h, x + t, -14, m, 18, 'y', seed=x + 3); shape(pen, box(x - 8, -36, x + t + 8, 0, 15), OAK, shade=8)

@piece('ladder', kind='backdrop', layer='near', tex=.5, haze=('#8a6a58', .34), note='leans on the wall behind the toys, so it does not block; stack two for a tall one')
def _(pen): ladder(pen, 560)


# books, blocks, toys ------------------------------------------------------------------------------------------
@piece('book_stack', [rect(20, -330, 740, -226), rect(-4, -226, 762, -104), rect(8, -104, 756, 0)])
def _(pen):
    book(pen, 8, 0, 750, 100, GREEN); book(pen, 0, -104, 762, 118, RED); book(pen, 26, -226, 718, 104, BLUE)

@piece('books_small', [rect(8, -86, 184, -44), rect(0, -44, 184, 0)])
def _(pen): book(pen, 0, 0, 184, 42, RED); book(pen, 10, -44, 174, 40, BLUE)

@piece('books_row', [rect(0, -118, 52, 0), rect(54, -156, 100, 0), rect(102, -174, 178, 0), rect(188, -148, 268, 0)], note='stands on a shelf')
def _(pen):
    tome(pen, 212, 0, 42, 142, GREEN, -7, side=30); tome(pen, 104, 0, 52, 172, BLUE, side=20); tome(pen, 56, 0, 46, 154, RED); tome(pen, 0, 0, 40, 116, CLAY, side=12)


B = 176                 # a toy block's side
def block(pen, m, mark):
    p = box(0, -B, B, 0, 20); pen.ink(p, m.line, LW)
    if line_on(pen): return
    pen.fill(p, m.dark)
    f = box(5, -B + 6, B - 20, -5, 14); pen.fill(rpoly([(4, -B + 14), (14, -B + 3), (B - 8, -B + 3), (B - 20, -B + 16)], 6), m.rim, .9, 1.2)
    pen.fill(f, m.mid); pen.edge(f, m.light, 26, 30, 22, .8); pen.edge(f, m.dark, -8, -10, 9, .55); pen.edge(f, m.rim, 3.5, 3.5, .8, .9)
    q = box(28, -B + 30, B - 42, -29, 7); pen.line(moved(q, 2, 3), m.rim, 3, .75); pen.line(q, blend(m.dark, LN, .25), 3.4, .85)
    sunk(pen, mark((B - 16) / 2, -B / 2 + 2, 37), m); pen.fill(oval(17, -B + 17, 8, 4, -40), '#ffffff', .8, 1)
for n, m, f in (('block_star', YELLOW, star), ('block_moon', BLUE, moon), ('block_heart', RED, heart), ('block_leaf', GREEN, star)):
    piece(n, [rect(0, -B, B, 0)], note=f'stack them; {B} px cube')(lambda pen, m=m, f=f: block(pen, m, f))


@piece('castle', [[(26, -138), (120, -238), (216, -138), (216, 0), (26, 0)], rect(-26, -66, 26, 0), rect(216, -82, 290, 0)], note='toy bricks; the arch is painted on')
def _(pen):
    def cube(x, w, h, m):
        p = box(x, -h, x + w, 0, 9); soft(pen, p, m, 9, 3.5)
        if not line_on(pen): pen.fill(box(x + w * .74, -h + 7, x + w - 3, -4, 5), m.dark, .75, 1); pen.edge(p, m.rim, 3, 4, .8, .9)
    cube(-26, 74, 66, BLUE); cube(210, 80, 82, GREEN)
    p = box(28, -138, 214, 0, 9); soft(pen, p, YELLOW, 13, 4)
    a = union(oval(121, -58, 37, 37), box(84, -58, 158, 2, 1)); pen.line(a, LN, IN * 2)
    if not line_on(pen):
        pen.fill(box(184, -132, 211, -4, 6), YELLOW.dark, .7, 1.4); pen.fill(a, '#a8611a'); pen.edge(a, '#5d2c0c', 9, 9, 4, .9)
    r = rpoly([(14, -138), (108, -236), (134, -238), (228, -138)], 12); soft(pen, r, RED, 12, 4)
    if not line_on(pen): pen.fill(rpoly([(134, -232), (222, -142), (172, -142), (122, -226)], 5), RED.dark, .6, 1.4); pen.line(poly([(30, -146), (112, -230)], False), RED.rim, 4, .9, .6)


BR = 118
@piece('ball', [round_solid(BR, -BR, BR)], note='a beach ball; round, so toys slide off it')
def _(pen):
    p = oval(BR, -BR, BR, BR); pen.ink(p, LN, LW)
    if line_on(pen): return
    c = (BR + 8, -2 * BR + 34); pen.fill(p, WHITE.mid)
    with pen.clip(p):
        def gore(a0, a1, m):
            e = [turn((BR, -BR - BR * 1.12), a, (BR, -BR)) for a in (a0, (a0 + a1) / 2, a1)]
            side = lambda a, e: (lerp(c[0], e[0], .5) + math.cos(math.radians(a)) * 34 * (1 if math.sin(math.radians(a)) > 0 else -1) * abs(math.sin(math.radians(a))), lerp(c[1], e[1], .5) - 12 * abs(math.sin(math.radians(a))))
            g = curve([(c[0], c[1], 0), side(a0, e[0]), (e[0][0], e[0][1], 0), (e[1][0], e[1][1], 0), (e[2][0], e[2][1], 0), side(a1, e[2])]); pen.fill(g, m.mid); pen.edge(g, m.light, 14, 14, 12, .6); pen.line(g, LN, 2.6, .55)
        for a0, a1, m in ((62, 128, BLUE), (128, 186, WHITE), (186, 244, RED), (244, 300, WHITE), (300, 340, BLUE), (22, 62, WHITE), (-20, 22, YELLOW)): gore(a0, a1, m)
    pen.edge(p, '#6b2a18', -34, -38, 26, .5, mul=True); pen.edge(p, '#ffffff', 5, 6, 2, .7); pen.glow(BR * .62, -BR * 1.4, 60, 46, '#ffffff', .55, -30)
    q = oval(*c, 21, 14); pen.line(q, LN, 4, .8); pen.fill(q, YELLOW.mid); pen.edge(q, YELLOW.rim, 3, 3, 1.5, .9)


@piece('duck', [[(4, -84), (50, -84), (64, -128), (88, -142), (112, -130), (122, -100), (104, -66), (108, 0), (12, 0), (2, -46)]])
def _(pen):
    BILL = Mat(LN, '#c4490c', '#f27a1a', '#ff9d3c', '#ffcf90')
    bk = curve([(104, -112, 0), (122, -112), (142, -102), (140, -92), (122, -90), (102, -92, 0)]); soft(pen, bk, BILL, 6, 3)
    b = union(oval(86, -106, 33, 33), curve([(2, -88, 0), (20, -74), (46, -74), (66, -86), (100, -86), (108, -60), (98, -34), (66, -22), (30, -24), (8, -44)])); soft(pen, b, YELLOW, 13, 4)
    w = curve([(26, -62, 0), (48, -68), (72, -58), (76, -44), (54, -34), (34, -42)]); inlay(pen, w, YELLOW, IN, 9)
    if not line_on(pen): pen.fill(oval(99, -110, 6, 8), LN); pen.fill(oval(97, -113.5, 2.4, 3), '#ffffff'); pen.fill(oval(76, -124, 12, 7, -35), '#ffffff', .7, 2); pen.line(curve([(108, -101), (124, -101), (138, -98)], False), LN, 2.6, .7)
    for x in (30, 88): ball(pen, x, -17, 17, RED); ball(pen, x, -17, 6, GOLD, 2.4)


TED = Mat(LN, '#7d3b12', '#b9641f', '#d98a38', '#f6bd74')
@piece('bear', [[(14, -112), (30, -150), (86, -150), (104, -112), (118, -40), (112, 0), (6, 0), (0, -40)]])
def _(pen):
    def fur(p, m=TED, s=11, lw=LW):
        soft(pen, p, m, s, 3.5, lw, band=.2)
    for x in (24, 94): fur(oval(x, -138, 16, 16)); inlay(pen, oval(x, -137, 8, 8), CREAM.far(.25, '#c07030'), 2)
    fur(oval(59, -48, 38, 42)); inlay(pen, oval(59, -44, 21, 25), CREAM, 2)
    for k in (-1, 1):
        fur(oval(59 + k * 43, -56, 12, 25, -k * 26)); fur(oval(59 + k * 36, -18, 20, 20)); inlay(pen, oval(59 + k * 36, -16, 11, 12), CREAM, 2)
    fur(oval(59, -112, 40, 34)); inlay(pen, oval(59, -100, 17, 13), CREAM, 2)
    if line_on(pen): pass
    else:
        for k in (-1, 1): pen.fill(oval(59 + k * 17, -114, 4.6, 6), LN); pen.fill(oval(57.5 + k * 17, -116.5, 1.8, 2.2), '#ffffff')
        pen.fill(oval(59, -105, 6, 4.4), LN); pen.line(curve([(51, -95), (59, -91), (67, -95)], False), LN, 2.4)
    for k in (-1, 1): soft(pen, rpoly([(59, -76), (59 + k * 21, -87), (59 + k * 21, -64)], 5), RED, 5, 2.4, IN)
    ball(pen, 59, -76, 6, RED, IN)


@piece('globe', [round_solid(74, -112, 66), rect(38, -28, 122, 0)])
def _(pen):
    arc = [turn((74, -112 - 80), a, (74, -112)) for a in range(-2, 190, 8)]; s = poly(arc, False)
    ball(pen, 72, -198, 10, GOLD); pen.line(s, LN, 26); pen.line(s, GOLD.mid, 13); pen.line(poly([mixp(p, (74, -112), .02) for p in arc], False), GOLD.rim, 3, .9)
    b = rpoly([(30, 0), (36, -16), (60, -26), (88, -26), (112, -16), (118, 0)], 7); soft(pen, b, GOLD, 8, 3); board(pen, 66, -40, 82, -22, GOLD, 3, 'y')
    p = ball(pen, 74, -112, 64, BLUE)
    if line_on(pen): return
    land = Mat(LN, '#b98a35', '#e6bd62', '#f7da90', '#fff2c4')
    with pen.clip(p):
        for q in ([(22, -146), (44, -166), (72, -164), (66, -146), (52, -138), (48, -122), (34, -128)], [(52, -116), (74, -112), (82, -96), (70, -78), (64, -60), (56, -82)], [(96, -160), (128, -150), (138, -120), (120, -112), (106, -128), (96, -138)], [(100, -88), (122, -84), (116, -68), (102, -72)]):
            c = curve(q); pen.fill(c, land.mid); pen.edge(c, land.dark, -4, -5, 3, .7); pen.edge(c, land.rim, 2, 2, .7, .8)
    pen.edge(p, '#1a3a70', -18, -20, 14, .5, mul=True); pen.fill(oval(50, -146, 15, 9, -35), '#ffffff', .75, 2)


# furniture ----------------------------------------------------------------------------------------------------
def ball_post(pen, x, top, y1, w, r, m=OAK, foot_=True):
    """A bed post: ball, neck, shaft, foot."""
    board(pen, x + w * .08, top + r * 2, x + w * .92, y1, m, 12, 'y', seed=int(x)); c = x + w / 2
    ball(pen, c, top + r, r, m, LW * 1.1); board(pen, x - 8, top + r * 2 - 16, x + w + 8, top + r * 2 + 96, m, 20, 'x', top=True, seed=3)
    if foot_: board(pen, x - 8, y1 - 150, x + w + 8, y1, m, 22, 'x', seed=5)


def quilt(pen, x0, x1, y0, y1, m, nx, ny, seed=1):
    """A stitched cover: soft pads in rows."""
    p = curve([(x0, y0 + 46, 0), (x0 + 90, y0 + 14), (x0 + (x1 - x0) * .3, y0, 0), (x1 - 120, y0 - 6), (x1, y0 + 24, 0), (x1, y1 - 30, 0), (x1 - 30, y1, 0), (x0 + 30, y1, 0), (x0, y1 - 40, 0)]); pen.ink(p, m.line, LW)
    if line_on(pen): return p
    pen.fill(p, m.dark); r = random.Random(seed); w, h = (x1 - x0) / nx, (y1 - y0) / ny
    with pen.clip(p):
        for i in range(nx):
            for j in range(ny):
                t = lerp(1, .0, j / max(1, ny - 1)); q = soften(rpoly([(x0 + w * i + 6, y0 + h * j + (8 if j else -40)), (x0 + w * (i + 1) - 6, y0 + h * j + (8 if j else -40)), (x0 + w * (i + 1) - 5, y0 + h * (j + 1) - 5), (x0 + w * i + 5, y0 + h * (j + 1) - 5)], 42), 20)
                c = Mat(m.line, m.dark, blend(m.mid, m.light, t * .55), blend(m.light, m.rim, t * .4), m.rim); pen.fill(q, c.mid); pen.edge(q, c.dark, -w * .06, -h * .10, 26, .75); pen.edge(q, c.light, w * .07, h * .16, 26, .85); pen.edge(q, c.rim, 4, 5, 2, .5)
                for _ in range(5):
                    x, y = x0 + w * (i + r.uniform(.1, .8)), y0 + h * (j + r.uniform(.2, .85)); pen.brush([(x, y), (x + r.uniform(20, 60), y + r.uniform(-8, 8))], r.uniform(3, 7), r.choice((c.light, c.dark)), .35, 1)
    pen.edge(p, m.rim, 4, 6, 1, .8); return p


def fringe(pen, x0, x1, y, h, n, m):
    for i in range(n):
        x = lerp(x0, x1, (i + .5) / n); w = (x1 - x0) / n * .38; q = curve([(x - w * .6, y - 10, 0), (x + w * .6, y - 10, 0), (x + w, y + h * .55), (x + w * .4, y + h), (x - w * .4, y + h), (x - w, y + h * .55)]); soft(pen, q, m, 5, 2.6, LW * .8, band=0)


@piece('bed', [rect(0, -2360, 200, -424), rect(4000, -1690, 4200, -424), rect(200, -1236, 4000, -640), rect(200, -640, 4000, -424), [(240, -1236), (240, -1560), (640, -1668), (1006, -1684), (1110, -1520), (1200, -1236)]],
       note='open under the rail: toys walk underneath, past the feet. The head board, darker, stands behind')
def _(pen):
    ft = OAK.far(.44, '#4a1c08')
    for x in (0, 4000): board(pen, x + 20, -440, x + 180, 0, ft, 24, 'y', seed=x)
    # head board
    hb = curve([(160, -900, 0), (160, -1900), (420, -2190), (760, -2240), (1090, -2040), (1200, -1640), (1200, -900, 0)]); HB = OAK.far(.44, '#4a1c08'); shape(pen, hb, HB, 'y', 34, seed=2)
    i_ = curve([(330, -900, 0), (330, -1660), (520, -1900), (760, -1930), (980, -1790), (1050, -1560), (1050, -900, 0)]); pen.line(i_, LN, LW * 1.4)
    if not line_on(pen):
        WN = WALNUT.far(.3, '#2a0f06'); pen.fill(i_, WN.mid); woodgrain(pen, i_, WN, 'y')
        with pen.clip(i_):
            for x in (450, 590, 740, 890): pen.line(poly([(x, -2000), (x, -900)], False), LN, 5, .85); pen.line(poly([(x + 8, -2000), (x + 8, -900)], False), WN.light, 5, .7, .8)
        pen.edge(i_, LN, 26, 34, 22, .55); pen.line(curve([(176, -1880), (420, -2170), (760, -2222), (1070, -2030)], False), HB.rim, 9, .7, 2)
    # mattress, pillow, cover
    mt = box(200, -1190, 1240, -620, 60); soft(pen, mt, CREAM, 26, 6, band=.25)
    pl = curve([(250, -1330), (232, -1560, 0), (360, -1600), (760, -1700), (1010, -1690, 0), (1130, -1500), (1190, -1230), (1090, -1180, 0), (820, -1190), (520, -1170), (330, -1220)]); soft(pen, pl, CREAM, 40, 7, band=.2)
    if not line_on(pen):
        for q in ([(1010, -1680), (930, -1610), (900, -1540)], [(240, -1540), (330, -1500), (400, -1440)], [(1090, -1190), (1030, -1270), (960, -1300)], [(400, -1230), (560, -1262), (700, -1250)]): pen.brush(q, 16, CREAM.dark, .75, 3)
        pen.fill(oval(560, -1560, 190, 60, -10), CREAM.rim, .8, 26)
    quilt(pen, 1500, 3990, -1236, -628, GREEN, 7, 2)
    board(pen, 170, -640, 4030, -424, OAK, 26, seed=6)
    if not line_on(pen): pen.fill(box(200, -634, 4000, -596, 2), LN, .5, 14)
    sh = curve([(790, -1000), (900, -1160), (1200, -1250), (1560, -1290), (1700, -1262), (1690, -1190), (1580, -1080), (1510, -860), (1500, -560), (1440, -516, 0), (880, -512, 0), (790, -560), (770, -780)]); soft(pen, sh, CREAM, 26, 7, band=.16)
    if not line_on(pen):
        for q in ([(980, -1130), (930, -900), (940, -560)], [(1240, -1190), (1160, -900), (1180, -540)], [(1450, -1200), (1370, -940), (1390, -560)]): pen.brush(q, 17, CREAM.dark, .6, 5)
        pen.fill(oval(1380, -1240, 210, 26, -6), CREAM.rim, .9, 10)
    th = curve([(2790, -1010), (2900, -1230), (3080, -1330), (3420, -1350), (3720, -1330), (3830, -1276), (3800, -1200), (3680, -1060), (3600, -820), (3570, -520, 0), (2770, -516, 0), (2764, -780)]); fringe(pen, 2790, 3556, -520, 120, 9, YELLOW); soft(pen, th, YELLOW, 30, 7, band=.16)
    if not line_on(pen):
        with pen.clip(th):
            for y in (-840, -745, -640): pen.line(curve([(2720, y + 14), (3100, y), (3640, y + 6)], False), YELLOW.rim, 16 if y != -745 else 40, .8 if y != -745 else .4, 1.5); pen.line(curve([(2720, y + 28), (3100, y + 14), (3640, y + 20)], False), YELLOW.dark, 4, .6, 1)
            for a in (2880, 3460): pen.line(curve([(a + 260, -1350), (a + 90, -1200), (a + 10, -900), (a, -510)], False), YELLOW.rim, 10, .85, 1.4)
            pen.fill(oval(3260, -1300, 330, 36), YELLOW.rim, .7, 14); pen.brush([(3690, -1240), (3520, -1000), (3480, -560)], 30, YELLOW.dark, .45, 10)
    ball_post(pen, 0, -2400, -410, 200, 118); ball_post(pen, 4000, -1730, -410, 200, 106)


@piece('nightstand', [rect(-20, -760, 1000, -620), rect(20, -620, 960, 0)])
def _(pen):
    for x in (50, 770): shape(pen, rpoly([(x, -130), (x + 165, -130), (x + 140, 0), (x + 32, 0)], 16), WALNUT, 'y', 12)
    shape(pen, box(30, -640, 950, -110, 14), WALNUT, 'y', 24)
    if not line_on(pen): pen.fill(box(38, -622, 942, -580, 4), LN, .5, 12)
    for y in (-560, -340):
        d = box(130, y, 850, y + 196, 20); pen.line(d, LN, LW * 1.5); soft(pen, d, OAK, 16, 5, 0.1); woodgrain(pen, d, OAK); pen.line(box(150, y + 18, 830, y + 178, 12), OAK.dark, 4, .55, .7) if not line_on(pen) else None
        ball(pen, 490, y + 98, 38, GOLD)
    board(pen, 6, -140, 974, -72, OAK, 18, seed=3); board(pen, -20, -760, 1000, -622, OAK, 34, seed=8)


@piece('lamp', [[(100, -640), (330, -640), (420, -330), (420, -290), (10, -290), (10, -330)], rect(176, -290, 254, -110), rect(100, -110, 330, 0)], note='its light is lamp_glow (add), centred at 215, -440')
def _(pen):
    if True:
        c = [(362, -282 + i * 26) for i in range(5)]; pen.line(poly([(362, -300), (362, -170)], False), LN, 14)
        for q in c[1:]: ball(pen, *q, 8, GOLD, 4)
        ball(pen, 362, -140, 19, GOLD, 5)
    can(pen, rpoly([(186, -300), (244, -300), (244, -220), (252, -206), (178, -206), (186, -220)], 6), OAK); ball(pen, 215, -168, 52, OAK, ry=46)
    can(pen, box(170, -134, 260, -96, 16), OAK); can(pen, rpoly([(128, -46), (140, -86), (176, -104), (254, -104), (290, -86), (302, -46)], 14), OAK); board(pen, 96, -56, 334, 0, WALNUT, 20, 'x')
    sh = Mat(LN, '#e8a548', '#ffe4a0', '#fff6cf', '#fffdf0'); p = rpoly([(118, -620), (312, -620), (404, -318), (26, -318)], 10); pen.ink(p, LN, LW)
    if not line_on(pen):
        pen.fill(p, sh.mid); pen.edge(p, sh.dark, -40, -10, 34, .8); pen.edge(p, sh.dark, 26, 0, 24, .5); pen.fill(oval(218, -450, 100, 120), '#fffdf0', .85, 40)
        with pen.clip(p):
            for u in (.18, .36, .55, .75): pen.line(poly([(lerp(118, 312, u), -620), (lerp(26, 404, u), -318)], False), sh.dark, 5, .75, 1)
        pen.fill(oval(134, -540, 16, 46, 16), '#ffffff', .85, 5)
    o = Mat(LN, '#c4520f', '#f08632', '#ffad60', '#ffd9a6'); board(pen, 104, -652, 326, -612, o, 16, 'x', top=False); board(pen, 8, -334, 422, -286, o, 20, 'x', top=False)


def corner(pen, x, y, r, kx, ky):
    q = curve([(x, y, 0), (x + kx * r, y, 0), (x + kx * r * .92, y + ky * r * .45), (x + kx * r * .55, y + ky * r * .85), (x, y + ky * r, 0)]); inlay(pen, q, GOLD, IN, 8); ball(pen, x + kx * r * .4, y + ky * r * .4, r * .16, GOLD, IN)


def stitches(pen, pts, col, w=9, dash=44, gap=30):
    """Dashes along a line of points."""
    if line_on(pen): return
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, round(L / (dash + gap)))
        for i in range(n):
            p, q = mixp(a, b, (i + .2) / n), mixp(a, b, (i + .8) / n); pen.line(poly([add(p, (1.5, 3)), add(q, (1.5, 3))], False), OLIVE.dark, w, .6, 1); pen.line(poly([p, q], False), col, w * .8)


@piece('toy_chest', [rect(-50, -1230, 1850, -960), rect(0, -960, 1800, 0)])
def _(pen):
    p = box(0, -980, 1800, 0, 30); soft(pen, p, OLIVE, 40, 7, band=.2)
    if not line_on(pen):
        r = random.Random(4)
        with pen.clip(p):
            for _ in range(120): x, y = r.uniform(0, 1800), r.uniform(-900, 0); pen.brush([(x, y), (x + r.uniform(20, 70), y + r.uniform(-6, 6))], r.uniform(3, 7), r.choice((OLIVE.light, OLIVE.dark)), .3, 1)
            pen.fill(box(-20, -970, 1820, -890, 2), LN, .4, 18)
    stitches(pen, [(110, -870), (110, -230)], CREAM.mid); stitches(pen, [(1690, -870), (1690, -230)], CREAM.mid); stitches(pen, [(290, -90), (1510, -90)], CREAM.mid)
    o, i = box(570, -860, 1230, -590, 130), box(670, -780, 1130, -670, 54); pen.line(o, LN, LW * 2)
    if not line_on(pen):
        pen.fill(o, GOLD.mid); pen.edge(o, GOLD.dark, -12, -20, 12, .85); pen.edge(o, GOLD.rim, 8, 10, 3, .9); pen.line(i, LN, LW * 1.8); pen.fill(i, '#2a1c0a'); pen.line(curve([(640, -835), (900, -842), (1150, -838)], False), '#ffffff', 10, .6, 3)
    for x, k in ((0, 1), (1800, -1)): corner(pen, x, 0, 250, k, -1)
    lid = box(-50, -1230, 1850, -960, 54); soft(pen, lid, CREAM, 26, 7, band=.34)
    stitches(pen, [(240, -1010), (1560, -1010)], WHITE.rim); stitches(pen, [(240, -1170), (1560, -1170)], WHITE.rim)
    for x, k in ((-47, 1), (1847, -1)):
        q = curve([(x, -964, 0), (x + k * 236, -964, 0), (x + k * 236, -1080), (x + k * 170, -1190), (x + k * 60, -1226, 0), (x + k * 20, -1212), (x, -1176, 0)]); inlay(pen, q, GOLD, IN, 14, 6); ball(pen, x + k * 104, -1080, 40, GOLD, IN * 1.3)


@piece('bookshelf', [rect(0, -3000, 90, -424), rect(1710, -3000, 1800, -424), rect(-24, -3040, 1824, -2920), rect(90, -920, 1710, -1000 + 0), rect(90, -1860, 1710, -1780),
                     rect(110, -1500, 520, -1000), rect(1290, -1396, 1690, -1000), rect(980, -2330, 1690, -1860), rect(240, -2090, 640, -1860)],
       note='shelves are floors; the dark back is not solid, nor are the feet: toys walk in under the lowest shelf')
def _(pen):
    bk = box(40, -2960, 1760, -60, 4); pen.ink(bk, LN, LW)
    if not line_on(pen):
        pen.fill(bk, '#5b2c12'); woodgrain(pen, bk, Mat(LN, '#43200c', '#5b2c12', '#6f3a1a', '#8a5226'), 'y', 80)
        with pen.clip(bk):
            for x in range(240, 1700, 210): pen.line(poly([(x, -2960), (x, -60)], False), '#33170a', 6, .9); pen.line(poly([(x + 8, -2960), (x + 8, -60)], False), '#7a4420', 4, .6, 1)
            for y in (-2920, -1780, -920): pen.fill(box(0, y - 10, 1800, y + 150, 2), LN, .6, 40)
            pen.fill(box(40, -2960, 190, -60, 2), LN, .4, 40)
    ft = OAK.far(.44, '#4a1c08')
    for x in (0, 1710): board(pen, x, -440, x + 90, 0, ft, 10, 'y', seed=x)
    def row(x, y, bs):
        for w, h, m, s in bs: tome(pen, x, y, w, h, m, 0); x += w + 6
    row(114, -1000, [(96, 470, BLUE, 0), (84, 420, RED, 0), (110, 500, GREEN, 0), (92, 440, YELLOW, 0)])
    row(1296, -1000, [(100, 390, CLAY, 0), (88, 350, BLUE, 0), (96, 396, YELLOW, 0), (84, 366, RED, 0)])
    row(986, -1860, [(104, 440, RED, 0), (120, 470, BLUE, 0), (88, 400, GREEN, 0), (108, 452, CLAY, 0), (92, 420, YELLOW, 0), (96, 466, BLUE, 0), (60, 380, RED, 0)])
    book(pen, 236, -1860, 404, 74, GREEN); book(pen, 252, -1936, 380, 76, RED); book(pen, 244, -2014, 384, 74, YELLOW)
    for y in (-1000, -1860): board(pen, 60, y, 1740, y + 80, OAK, 8, seed=y)
    for x in (0, 1710): board(pen, x, -2960, x + 90, -424, OAK, 14, 'y', seed=x + 5)
    board(pen, -24, -3040, 1824, -2920, OAK, 30, seed=11)


@piece('desk', [rect(-40, -2100, 3040, -1960), rect(0, -1960, 900, 0)], note='the right leg stands behind: toys walk in under the top')
def _(pen):
    ft = OAK.far(.44, '#4a1c08'); board(pen, 2790, -1980, 2950, 0, ft, 16, 'y', seed=3); q = rpoly([(2800, -1700), (2800, -1590), (2300, -1950), (2430, -1970)], 8); shape(pen, q, ft)
    bk = box(880, -1970, 2810, -1500, 6); pen.ink(bk, LN, LW)
    if not line_on(pen): pen.fill(bk, WALNUT.far(.45, '#3a1406').mid); woodgrain(pen, bk, WALNUT.far(.45, '#3a1406')); pen.fill(box(880, -1970, 2810, -1880, 2), LN, .5, 26)
    shape(pen, box(0, -1980, 900, -60, 20), WALNUT, 'y', 40)
    for y, h in ((-1880, 420), (-1420, 540), (-840, 660)):
        d = box(90, y, 810, y + h, 34); pen.line(d, LN, LW * 1.6); soft(pen, d, OAK, 24, 7, .1, band=.2); woodgrain(pen, d, OAK)
        if not line_on(pen): pen.line(box(128, y + 38, 772, y + h - 38, 20), OAK.dark, 7, .6, 1); pen.line(moved(box(128, y + 38, 772, y + h - 38, 20), 4, 6), OAK.rim, 4, .5, 1)
        ball(pen, 450, y + h / 2, 58, GOLD)
    board(pen, -20, -130, 920, 0, WALNUT, 22, seed=2); board(pen, -40, -2100, 3040, -1960, OAK, 34, seed=5)


@piece('ceiling_fan', [rect(-250, 380, 250, 560), rect(-1600, 440, -160, 500), rect(160, 440, 1600, 500)], note='hangs from its origin at the ceiling; the blades are floors')
def _(pen):
    can(pen, rpoly([(-90, 0), (90, 0), (70, 74), (-70, 74)], 16), GOLD); can(pen, box(-26, 60, 26, 390, 8), GOLD)
    for k in (-1, 1):
        x0, x1 = (160, 1600) if k > 0 else (-1600, -160); board(pen, x0, 440, x1, 500, OAK, 26, seed=x0); a = 150 * k; q = rpoly([(a, 420), (a + 150 * k, 452), (a + 150 * k, 488), (a, 520)], 10); soft(pen, q, GOLD, 10, 4)
    p = curve([(-250, 400), (-210, 372, 0), (210, 372, 0), (250, 400), (250, 500), (190, 556, 0), (-190, 556, 0), (-250, 500)]); can(pen, p, CREAM); board(pen, -258, 440, 258, 478, GOLD, 12, 'x', top=False)
    g = curve([(-170, 556, 0), (170, 556, 0), (150, 640), (70, 690), (-70, 690), (-150, 640)]); pen.ink(g, LN, LW)
    if not line_on(pen): pen.fill(g, '#ffe9a8'); pen.edge(g, '#eaa84a', -26, -20, 26, .8); pen.fill(oval(-20, 606, 90, 44), '#fffdf0', .9, 20); pen.fill(oval(-90, 596, 24, 16, -30), '#ffffff', .9, 3)


# floor ---------------------------------------------------------------------------------------------------------
FW = 1408
@piece('floor', [rect(0, 0, FW, 180)], kind='tile', repeat='x', box=(0, -10, FW, 290), note='repeats along x; y = 0 is the walking line')
def _(pen):
    def base():
        pen.fill(box(-20, 60, FW + 20, 300, 0), '#7a3a18')
        for y, c in ((66, '#3a1608'), (170, '#5a280f')): pen.fill(box(-20, y, FW + 20, y + 16, 0), c, .7, 6)
        for y in (164, 236): pen.line(poly([(-20, y), (FW + 20, y)], False), '#4c200c', 5, .9)
    base(); r = random.Random(3); st = [(r.uniform(0, FW), r.uniform(80, 270), r.uniform(80, 260), r.uniform(3, 7), r.choice(('#5e2a10', '#93502a', '#5e2a10'))) for _ in range(70)]
    wrap(pen, FW, lambda: [pen.brush([(x, y), (x + L / 2, y + 2), (x + L, y - 1)], w, c, .5, 1) for x, y, L, w, c in st])
    xs = [0, 156, 330, 484, 640, 812, 968, 1120, 1290, FW]
    def planks():
        pen.fill(box(-30, -LW, FW + 30, 58, 0), LN)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            p = box(a + 2, 0, b - 3, 50, 7); pen.fill(p, HONEY.mid); pen.edge(p, HONEY.dark, -4, -11, 5, .9); pen.fill(box(a + 4, 2, b - 5, 15, 5), HONEY.light, .95, 1.6); pen.fill(box(a + 6, 2, b - 8, 7, 2), HONEY.rim, .95, .8); woodgrain(pen, p, HONEY, seed=i)
    planks()


@piece('side_wall', [rect(0, 0, 200, 1024)], kind='tile', repeat='y', box=(-8, 0, 216, 1024), note='the room\'s end post; repeats down. Flip it for the right side')
def _(pen):
    pen.fill(box(-LW, -10, 200 + LW, 1040, 0), LN); q = box(0, -40, 200, 1064, 0); pen.fill(q, OAK.mid)
    with pen.clip(q):
        pen.fill(box(8, -40, 40, 1064, 0), OAK.light, .8, 7); pen.fill(box(4, -40, 9, 1064, 0), OAK.rim, .9, 1); pen.fill(box(150, -40, 210, 1064, 0), OAK.dark, .8, 14)
        for x in (70, 136): pen.line(poly([(x, -40), (x, 1064)], False), blend(OAK.dark, LN, .4), 5, .85); pen.line(poly([(x + 6, -40), (x + 6, 1064)], False), OAK.light, 4, .7, .8)
    r = random.Random(8); st = [(r.uniform(8, 190), r.uniform(0, 1024), r.uniform(60, 240), r.uniform(2.5, 6), r.choice((OAK.dark, OAK.dark, OAK.light))) for _ in range(60)]
    with pen.clip(q): wrap(pen, 4000, lambda: [pen.brush([(x, y), (x + 2, y + L / 2), (x - 1, y + L)], w, c, .5, 1) for x, y, L, w, c in st], 1024)


# backdrop: drawn in full, then softened towards the wall by ship.py (haze, blur) -----------------------------------
WALL = '#7f7b86'
@piece('wall_tile', kind='backdrop', layer='far', box=(0, 0, 1024, 1024), haze=(WALL, .15), blur=2, repeat='both', note='striped wallpaper; repeats both ways. Clouds are wall_cloud')
def _(pen):
    pen.fill(box(-9, -9, 1040, 1040, 0), '#807d8a'); r = random.Random(5)
    for i in range(8): x = i * 128; pen.fill(box(x, -9, x + 62, 1040, 0), '#73748a' if i % 2 else '#777588', 1, 1); pen.line(poly([(x, -9), (x, 1040)], False), '#8d8995', 3, .6, 1)
    st = [(r.uniform(0, 1024), r.uniform(0, 1024), r.uniform(80, 260), r.choice(('#8a8794', '#6c6d80'))) for _ in range(50)]
    wrap(pen, 1024, lambda: [pen.brush([(x, y), (x + 1, y + L / 2), (x, y + L)], 5, c, .35, 2) for x, y, L, c in st], 1024)


@piece('wall_cloud', kind='backdrop', layer='far', haze=(WALL, .15), blur=2, note='one cloud of the wallpaper: scatter them unevenly, so the wall never shows a repeat. Origin is its foot, in the middle')
def _(pen):
    def cloud(x, y, k):
        p = union(box(x - 76 * k, y - 34 * k, x + 76 * k, y, 17 * k), oval(x - 4 * k, y - 38 * k, 40 * k, 36 * k), oval(x + 40 * k, y - 24 * k, 26 * k, 24 * k), oval(x - 42 * k, y - 22 * k, 24 * k, 22 * k)); pen.fill(moved(p, 3, 5), '#5f5d6e', .35, 5); pen.fill(p, '#b9a29a'); pen.edge(p, '#cbb5aa', 4, 6, 4, .7)
    cloud(0, 0, 1)


@piece('skirting', kind='backdrop', layer='near', repeat='x', box=(0, -224, 1024, 224), haze=(WALL, .30), blur=1.6, note='panel along the foot of the wall; repeats along x, y = 0 is the floor')
def _(pen):
    m = WALNUT.far(.25); pen.fill(box(-9, -204, 1040, 20, 0), m.mid)
    for x in range(0, 1024, 256):
        pen.line(poly([(x, -190), (x, 0)], False), LN, 5, .6); pen.line(poly([(x + 7, -190), (x + 7, 0)], False), m.light, 4, .6, 1)
    r = random.Random(1); st = [(r.uniform(0, 1024), r.uniform(-170, -10), r.uniform(50, 140), r.choice((m.dark, m.light))) for _ in range(40)]; wrap(pen, 1024, lambda: [pen.brush([(x, y), (x + L / 2, y + 2), (x + L, y)], 4, c, .4, 1) for x, y, L, c in st])
    pen.fill(box(-9, -40, 1040, 20, 0), LN, .35, 14); pen.fill(box(-9, -222, 1040, -176, 0), LN); pen.fill(box(-9, -217, 1040, -181, 0), OAK.far(.25).mid); pen.fill(box(-9, -217, 1040, -206, 0), OAK.light, .8, 1.5)


@piece('window', kind='backdrop', layer='far', haze=('#c9a184', .16), blur=2.4, note='origin is the frame\'s top-left. Put window_light over it')
def _(pen):
    W_, H_ = 760, 1080; sky = box(0, 0, W_, H_, 10)
    pen.grad(sky, '#f6ecd2', '#cdd8ae', (0, 0), (0, H_))
    with pen.clip(sky):
        for x, y, r in ((620, 760, 190), (430, 900, 220), (120, 900, 200), (700, 960, 260), (230, 1040, 240)):
            pen.fill(oval(x, y, r, r * .8), '#c3cf6c', .75, 14); pen.fill(oval(x - r * .25, y - r * .25, r * .6, r * .45), '#e2e08e', .7, 16)
        pen.glow(120, 160, 480, 480, '#fffdf0', .8)
    for x in (244, 500): board(pen, x - 20, 0, x + 20, H_, OAK, 4, 'y', seed=x)
    for y in (350, 710): board(pen, 0, y - 20, W_, y + 20, OAK, 4, 'x', seed=y)
    for a in ((-56, -56, 0, H_ + 40), (W_, -56, W_ + 56, H_ + 40)): board(pen, *a, OAK, 10, 'y', seed=7)
    board(pen, -56, -60, W_ + 56, 0, OAK, 10); board(pen, -130, H_, W_ + 130, H_ + 84, OAK, 18, seed=3); board(pen, -80, H_ + 84, W_ + 80, H_ + 126, WALNUT, 12, seed=4)
    C = Mat(LN, '#9c3427', '#d25a47', '#ee7f66', '#ffb497')
    for k, cx in ((1, -70), (-1, W_ + 70)):
        X = lambda u: cx + k * u
        for q in ([(X(-110), -190, 0), (X(330), -190, 0), (X(290), 200), (X(150), 520), (X(96), 640, 0), (X(-70), 640, 0), (X(-104), 300)], [(X(-70), 640, 0), (X(96), 640, 0), (X(130), 900), (X(140), H_ + 170, 0), (X(-116), H_ + 176, 0), (X(-100), 900)]):
            p = curve(q); soft(pen, p, C, 30, 6, band=0)
            if line_on(pen): continue
            b = p.getBounds()
            with pen.clip(p):
                for i, u in enumerate((-60, 0, 60, 130, 210)):
                    top = b.top() < 0; g = [(X(u * 1.35), -200), (X(u * .9), 300), (X(u * .5), 660)] if top else [(X(u * .5 - 5), 640), (X(u * .7), 900), (X(u * .75), H_ + 190)]
                    pen.brush(g, 34, C.dark, .6, 7, peak=.6); pen.brush([(x + k * 24, y) for x, y in g], 20, C.light, .7, 6)
        t = curve([(X(-88), 600), (X(10), 616), (X(112), 600), (X(118), 660), (X(110), 716), (X(10), 728), (X(-84), 716), (X(-92), 660)]); soft(pen, t, YELLOW, 14, 5)
    board(pen, -240, -236, W_ + 240, -196, WALNUT, 20, seed=9)
    for x in (-262, W_ + 262): ball(pen, x, -216, 46, OAK)


@piece('window_light', kind='light', layer='far', blend='add', note='daylight falling in; origin on the window\'s top-left')
def _(pen):
    pen.glow(380, 420, 900, 820, '#8a5a24', .4)
    for a, b, w, al in ((40, 900, 250, .34), (330, 1300, 200, .26), (560, 1700, 150, .2)):
        p = poly([(a, 100), (a + w, 60), (b + w * 2.1, 1750), (b, 1790)]); pen.c.save(); sh = skia.GradientShader.MakeLinear([skia.Point(a, 100), skia.Point(b, 1750)], [hexc('#b98240', al).toColor(), hexc('#b98240', 0).toColor()]); pt = skia.Paint(Shader=sh, AntiAlias=True); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); pen.c.drawPath(p, pt); pen.c.restore()


@piece('lamp_glow', kind='light', blend='add', note='centre it on a lamp: lamp 215, -440; ceiling_fan 0, 620')
def _(pen): pen.glow(0, 0, 700, 700, '#c8913c', .62); pen.glow(0, 0, 300, 300, '#ffdf9a', .42)


@piece('poster', kind='backdrop', layer='far', haze=(WALL, .3), blur=2, note='origin is the frame\'s top-left')
def _(pen):
    pen.fill(moved(box(0, 0, 380, 380, 10), 12, 18), LN, .3, 12)
    pen.line(poly([(70, 6), (190, -84), (310, 6)], False), LN, 18); pen.line(poly([(70, 6), (190, -84), (310, 6)], False), WALNUT.light, 8); ball(pen, 190, -88, 24, OAK)
    board(pen, 0, 0, 380, 380, WALNUT, 14, seed=2, top=False); i_ = box(48, 48, 332, 332, 4); pen.line(i_, LN, 8)
    if line_on(pen): return
    pen.fill(i_, '#e8d6c4'); s = box(68, 68, 312, 312, 2); pen.grad(s, '#8fb2cb', '#c3cfd2', (0, 68), (0, 312))
    with pen.clip(s):
        for x, y, r in ((90, 290, 40), (130, 300, 34), (280, 270, 34), (310, 262, 40), (230, 306, 30)): pen.fill(oval(x, y, r, r * .7), '#f0dccb', 1, 1)
        b = curve([(190, 92), (252, 130), (246, 190), (206, 236, 0), (174, 236, 0), (134, 190), (128, 130)]); pen.line(b, LN, 7)
        pen.fill(b, '#d9493a')
        with pen.clip(b):
            for x, w in ((190, 20), (143, 13), (237, 13)): pen.fill(oval(x, 160, w, 88), '#f2b638')
        pen.edge(b, '#7c1f1a', -14, -12, 12, .5); pen.edge(b, '#ffd9a0', 7, 8, 5, .6)
        for x in (176, 204): pen.line(poly([(x, 236), (190 + (x - 190) * .8, 256)], False), LN, 3)
        k = box(172, 254, 208, 282, 6); pen.line(k, LN, 6); pen.fill(k, OAK.mid)


@piece('shelf_back', kind='backdrop', layer='far', haze=(WALL, .34), blur=2, note='a far shelf with books; origin is the board\'s top-left')
def _(pen):
    pen.fill(moved(box(0, 0, 500, 56, 10), 14, 20), LN, .3, 14)
    for x in (56, 400): shape(pen, rpoly([(x, 40), (x + 62, 40), (x + 54, 104), (x + 14, 104)], 8), WALNUT, 'y', 9)
    tome(pen, 218, 0, 52, 138, GREEN, -6, side=34); tome(pen, 138, 0, 56, 168, BLUE, side=22); tome(pen, 86, 0, 44, 150, RED); tome(pen, 26, 0, 40, 112, RED, side=14); board(pen, 0, 0, 500, 48, WALNUT, 12, seed=1)
    with pen.frame((330, 0)): PIECES['globe']['fn'](pen)


@piece('bed_back', kind='backdrop', layer='mid', haze=('#8c6f6c', .30), blur=3, note='a giant bed far behind; stands on the floor line')
def _(pen):
    q = lambda *p: [((x - 232) * 1.38, (y - 812) * 1.38, *r) for x, y, *r in p]
    D = WALNUT.far(.2); body = box(80, -330, 1990, 0, 8); shape(pen, body, D, 'x', 20)
    if not line_on(pen):
        for x in range(150, 1980, 150): pen.line(poly([(x, -300), (x, -80)], False), LN, 5, .55); pen.line(poly([(x + 7, -300), (x + 7, -80)], False), D.light, 4, .6, 1)
    for x in (80, 780, 1860): board(pen, x, -330, x + 110, 0, WALNUT, 6, 'y', seed=x)
    board(pen, 80, -84, 1990, 0, WALNUT, 6, seed=2)
    hb = curve(q((1215, 330, 0), (1222, 190), (1290, 90), (1400, 46), (1500, 52), (1590, 100, 0), (1590, 330, 0))); BK = Mat(LN, '#8f4a16', '#bd6c26', '#d98b40', '#f0b878'); shape(pen, hb, BK, 'x', 26); i_ = curve(q((1250, 330, 0), (1262, 210), (1330, 128), (1420, 96), (1520, 104), (1590, 160, 0), (1590, 330, 0))); pen.line(i_, LN, 9)
    if not line_on(pen):
        pen.fill(i_, WALNUT.light); woodgrain(pen, i_, WALNUT, 'y')
        with pen.clip(i_):
            for x in (1500, 1600, 1700, 1800): pen.line(poly([(x, -1060), (x, -600)], False), LN, 5, .6)
        pen.edge(i_, LN, 14, 20, 14, .4)
    board(pen, *q((1147, 222))[0], *q((1212, 420))[0], BK, 12, 'y'); ball(pen, *q((1180, 184))[0], 54, BK); board(pen, *q((1580, 108))[0], *q((1672, 640))[0], BK, 14, 'y', seed=4); ball(pen, *q((1626, 62))[0], 70, BK)
    S_ = Mat(LN, '#a98a8c', '#d3bbb6', '#ead6cc', '#fff0e2')
    sh = curve(q((1080, 330, 0), (1300, 330), (1500, 338), (1610, 380), (1650, 480), (1676, 590, 0), (1590, 584), (1500, 600), (1420, 616), (1320, 590), (1200, 600, 0), (1090, 600, 0))); soft(pen, sh, S_, 24, 6, band=.12)
    pl = curve(q((1185, 292), (1230, 236), (1330, 200), (1440, 182), (1520, 180), (1566, 170, 0), (1576, 200), (1560, 236), (1574, 290), (1560, 340), (1440, 346), (1270, 332))); soft(pen, pl, Mat(LN, '#b99a90', '#ecd7c4', '#fbeada', '#fffaf0'), 30, 7, band=.2)
    if not line_on(pen):
        for a in (q((1560, 180), (1500, 220), (1480, 260)), q((1560, 330), (1500, 296), (1440, 290)), q((1500, 350), (1540, 450), (1530, 590)), q((1400, 350), (1430, 470), (1400, 600)), q((1610, 390), (1600, 480), (1630, 580))): pen.brush(a, 22, '#a4888a', .5, 7)
    ck = curve(q((440, 370), (520, 292), (640, 268), (760, 292), (900, 296), (1080, 292), (1150, 360), (1186, 480), (1180, 590, 0), (1150, 614), (900, 606), (560, 600), (360, 600, 0), (330, 480))); R1, R2 = '#b04a4c', '#c98079'; soft(pen, ck, Mat(LN, '#7e2f38', R1, '#d06a60', '#f2a48a'), 26, 6, band=.1)
    if not line_on(pen):
        with pen.clip(ck):
            for i in range(-1, 5):
                for j in range(4):
                    if (i + j) % 2: continue
                    g = lambda u, v: (300 + u * 262 + v * v * 14, -760 + v * 156 + (u - 2) ** 2 * 7); c = curve([(*g(i, j), 0), g(i + .5, j), (*g(i + 1, j), 0), g(i + 1, j + .5), (*g(i + 1, j + 1), 0), g(i + .5, j + 1), (*g(i, j + 1), 0), g(i, j + .5)]); pen.fill(c, R2, .62, 2)
            pen.edge(ck, '#ffc09a', 16, 34, 34, .55); pen.edge(ck, '#5a1f30', 0, -50, 60, .55)
    cr = curve(q((1068, 296, 0), (1150, 286), (1240, 310), (1300, 380), (1330, 480), (1336, 590), (1290, 594), (1200, 600, 0), (1186, 500), (1150, 380))); soft(pen, cr, Mat(LN, '#bd9270', '#e9c79c', '#f9dfb4', '#fff2d2'), 22, 6, band=.1)
    lf = curve(q((242, 600), (262, 500), (310, 400), (400, 340), (480, 312), (430, 400), (400, 520), (350, 560), (330, 596), (290, 590))); 
    for i in range(7): x, y = lerp(18, 150, i / 6), lerp(-300, -350, i / 6); soft(pen, curve([(x - 8, y, 0), (x + 8, y, 0), (x + 17, y + 66), (x + 4, y + 108), (x - 8, y + 104), (x - 14, y + 60)]), CREAM, 7, 3)
    soft(pen, lf, Mat(LN, '#bd9270', '#ecca9c', '#fbe3b8', '#fff2d2'), 24, 6, band=.1)
    ro = curve(q((410, 560), (412, 450), (450, 360), (540, 290), (640, 264), (730, 280), (780, 306), (700, 306), (600, 330), (540, 390), (510, 470), (506, 560), (460, 580))); soft(pen, ro, Mat(LN, '#96323a', '#d2564f', '#ee8570', '#ffbd9c'), 34, 7, band=.16)
    if not line_on(pen):
        r = random.Random(2)
        for p, n in ((lf, 60), (ro, 70), (ck, 90), (cr, 40)):
            b = p.getBounds()
            with pen.clip(p):
                for _ in range(n): x, y = r.uniform(b.left(), b.right()), r.uniform(b.top(), b.bottom()); pen.brush([(x, y), (x + 14, y - 8), (x + 34, y - 12)], 7, r.choice(('#ffffff', '#5a2a30')), .12, 2)


@piece('plant_back', kind='backdrop', layer='near', haze=('#a08468', .3), blur=1.4, note='origin is the pot\'s foot; the vine hangs below it')
def _(pen):
    vine(pen, [(150, -120), (215, -40), (228, 90), (206, 210), (214, 290)], n=6, size=70); bush(pen, 78, -84, 270, 170, seed=4); pot(pen, 78, 0, 146, 110, CLAY)


@piece('rug', kind='backdrop', layer='near', haze=('#8a5a48', .12), blur=1, note='lies on the front face of the floor: x along the floor, y = 60 under the walking line')
def _(pen):
    for rx, ry, c, d in ((900, 96, '#c6484a', '#8c2a34'), (750, 74, '#efc592', '#b98458'), (520, 46, '#d0544f', '#94303a')):
        p = both(oval(900, 170, rx, ry), box(-10, 0, 1810, 226, 0)); pen.line(p, d, 7) if rx < 900 else pen.ink(p, LN, 5); pen.fill(p, c); pen.edge(p, '#ffe0b0', 0, 9, 5, .4)
        for i in range(int(rx / 6)):
            t = math.pi * (1 + i / (rx / 6)); 
            for f in (.985, .93): x, y = 900 + math.cos(t) * rx * f, 170 + math.sin(t) * ry * f; pen.brush([(x - 8, y + 3), (x + 2, y), (x + 10, y + 4)], 5, '#ffe2b8' if i % 2 else d, .4, .6)


# the reference scene, laid out with this kit: px of the 1672 x 941 picture -------------------------------------------
SCENE = dict(w=1672, h=941, k=1.38, back=[('wall_tile', x, y) for x in range(0, 1700, 742) for y in (-100, 642)] + [('wall_cloud', x, y) for x, y in ((88, 520), (640, 130), (1010, 60), (470, 640), (1490, 420))] + [
    ('window', -112, -196, dict(k=.62)), ('poster', 932, 50, dict(k=.62)), ('shelf_back', 404, 160), ('bed_back', 232, 818), ('window_light', -112, -196, dict(k=.62)), ('plant_back', 12, 288), ('ladder', 1016, 818, dict(k=.98))],
    props=[('shelf_small', 698, 344), ('shelf_long', 1126, 444, dict(k=.72)), ('table', 330, 551), ('book_stack', 368, 549, dict(k=.36)), ('books_small', 882, 342), ('castle', 1386, 442), ('block_heart', 1190, 818, dict(k=.76)), ('block_star', 1290, 818, dict(k=.76)), ('block_moon', 1296, 718, dict(k=.76)), ('block_leaf', 1348, 636, dict(k=.76)), ('ball', 1472, 818, dict(k=.96)),
           ('duck', 214, 818), ('bear', 322, 818), ('floor', 0, 818), ('floor', 1408 / 1.38 - .6, 818)],
    toys=[('soldier', 'idle', 'happy', 140, 818), ('heroine', 'idle', 'happy', 620, 818), ('robot', 'idle', 'happy', 1240, 443)], front=[('rug', 170, 818)])

# The biggest furniture is drawn a little coarser in the game, so the whole kit stays under its texture budget.
for n in ('bed', 'desk', 'bookshelf', 'toy_chest', 'ceiling_fan'): PIECES[n]['detail'] = .82
