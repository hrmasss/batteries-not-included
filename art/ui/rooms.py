"""The two places behind the screens: the attic bedroom of the menu, and the garden camp of the results. Painted soft, so what
stands in front stays clear. Drawn 2100 x 941: the middle 1672 is what a 16:9 screen shows, the sides are for longer phones."""
from kit import *
from icons import gem

W_, H_ = 2100, 941; OX = 214            # reference x + OX = our x
R = random.Random


def R_(*a): return rbox(a[0] + OX, a[1], a[2] - a[0], a[3] - a[1], a[4] if len(a) > 4 else 2)
def P_(pts, r=0): q = [(x + OX, y) for x, y in pts]; return rpoly(q, r) if r else poly(q)
def C_(pts): return curve([(q[0] + OX, *q[1:]) for q in pts])


def lay(pen, blur, fn):
    """Draws a layer and softens all of it."""
    b = skia.Rect.MakeWH(W_, H_); pen.c.saveLayer(b, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur))); fn(); pen.c.restore()


def grain(pen, x0, y0, x1, y1, col, k, seed, a=.18, slope=0.0, w=(2, 6)):
    r = R(seed)
    for _ in range(k):
        x, y, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(60, 240); pen.brush([(x, y), (x + l * .5, y + slope * l * .5 + r.uniform(-3, 3)), (x + l, y + slope * l + r.uniform(-4, 4))], r.uniform(*w), col, r.uniform(a * .4, a), 1.4)


def shade(pen, x, y, rx, ry, col, a, deg=0): pen.glow(x + OX, y, rx, ry, col, a, deg)


def soft(pen, path, top, bot, light, dark, y0, y1, lw=0, sh=10, line='#3a1a16'):
    """A painted thing in the background: no hard ink, lit from the window."""
    if lw: pen.line(path, line, lw * 2, .8, .8)
    grad_box(pen, path, top, bot, y0, y1); pen.edge(path, light, sh * .5, sh * .5, sh * .4, .75); pen.edge(path, dark, -sh, -sh * .7, sh * .7, .7)


# --- the attic bedroom -----------------------------------------------------------------------------

def bedroom(pen):
    wall = rbox(0, 0, W_, 800, 0); pen.grad(wall, '#a8765c', '#4b4757', (0, 0), (1150, 0)); pen.grad(wall, '#2a2233', '#2a2233', (0, 0), (0, 1), .12)
    shade(pen, 960, 430, 620, 420, '#c08a5e', .55); shade(pen, 1500, 60, 700, 330, '#2b2c40', .7); shade(pen, 1000, -40, 700, 240, '#33303f', .6)
    grain(pen, 300, 0, W_, 740, '#ffdcb0', 90, 3, .05, .02, (8, 22)); grain(pen, 300, 0, W_, 740, '#241c30', 90, 4, .07, .02, (8, 22))
    def beams():
        soft(pen, P_([(-214, -10), (980, -10), (930, 34), (640, 14), (-214, 60)]), '#8a5636', '#54301f', '#d89a60', '#2c1610', 0, 60, 0, 12)
        for x in range(-214, 330, 88): soft(pen, P_([(x, 40), (x + 84, 40), (x + 84, 760), (x, 760)]), '#b0744a', '#6e4230', '#e0a068', '#3f2018', 40, 760, 0, 8)
        grain(pen, 0, 60, 540, 760, '#4a2418', 60, 5, .25, 0, (2, 5))
    lay(pen, 1.6, beams); shade(pen, 60, 400, 460, 460, '#ffc070', .3)
    shade(pen, 270, 150, 420, 330, '#ffb040', .62); shade(pen, 560, 200, 520, 460, '#c87c34', .6)      # the sun's warmth on the wall
    def window():
        soft(pen, P_([(14, -40), (226, -40), (212, 226), (0, 196)], 4), '#c07a42', '#8a4f28', '#ffd08a', '#4a2412', -40, 220, 4, 12)
        for q in ([(36, -40), (112, -40), (108, 84), (30, 76)], [(126, -40), (204, -40), (198, 94), (122, 86)], [(28, 92), (107, 101), (103, 190), (22, 178)], [(121, 103), (197, 112), (193, 204), (117, 193)]):
            p = P_(q, 4); pen.line(p, '#5a2c14', 7); grad_box(pen, p, '#fff6c8', '#ffe08a', -40, 200)
            with pen.clip(p):
                for i in range(12): r = R(i + int(q[0][0])); x, y = q[0][0] + r.uniform(0, 90), q[2][1] - r.uniform(-8, 40); pen.fill(oval(x + OX, y, r.uniform(12, 26), r.uniform(9, 20)), r.choice(('#c9cf58', '#a9bd44', '#e2dd7c')), .75, 3)
        soft(pen, P_([(-24, 196), (250, 236), (250, 262), (-24, 226)], 4), '#c98046', '#7d4522', '#ffd796', '#4a2412', 196, 262, 4, 9)
    lay(pen, .8, window)
    for x, w, a in ((90, 150, .5), (250, 90, .4), (400, 120, .3)):      # sun through the room
        p = P_([(x - 40, 0), (x + w * .5, 0), (x + w + 620, 941), (x + 300, 941)]); pen.c.drawPath(p, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22), Shader=skia.GradientShader.MakeLinear([skia.Point(x + OX, 0), skia.Point(x + 420 + OX, 860)], [hexc('#ffd890', a).toColor(), hexc('#ffb860', 0).toColor()])))
    def bunting():
        pen.line(C_([(290, -14, 0), (400, 22), (540, 26), (660, -16, 0)])if False else curve([(q[0] + OX, q[1]) for q in ((280, -20), (390, 14), (520, 24), (668, -14))], False), '#e6cfa8', 5)
        for x, y, c, t in ((314, 0, '#7d8f86', 6), (368, 12, '#d2493c', 5), (444, 22, '#edb43a', 2), (520, 24, '#4a7fc6', -3), (590, 10, '#d2493c', -9)):
            with pen.frame((x + 32 + OX, y), t): p = rpoly([(-36, 0), (36, 0), (0, 88)], 5); soft(pen, p, blend(c, '#ffffff', .12), blend(c, '#200c18', .18), '#ffe6b8', '#3a1a20', 0, 90, 2.5, 7)
    lay(pen, .7, bunting)
    def shelves():
        soft(pen, P_([(1368, 176), (1400, 176), (1400, 760), (1368, 760)]), '#8d5536', '#5e3626', '#c98a58', '#2c1510', 176, 760, 3, 8)
        for y in (258, 356): soft(pen, P_([(1360, y + 14), (1900, y - 16), (1900, y + 8), (1360, y + 38)]), '#a8683e', '#6c3e28', '#dc9c60', '#35190f', y - 16, y + 38, 3, 7)
        r = R(8); x = 1404
        for c in ('#7c6a4a', '#9a4a38', '#566a4a', '#8d7a52', '#6d4538'): w = r.uniform(15, 22); h = r.uniform(70, 92); soft(pen, P_([(x, 268 - h), (x + w, 267 - h), (x + w, 266), (x, 268)], 2), blend(c, '#ffffff', .1), blend(c, '#1a1020', .2), '#e0b890', '#20100c', 170, 270, 2, 4); x += w + 1
        for i in range(3):
            for j in range(3):
                c = ('#c04a3a', '#dda63a', '#6a8f4a', '#4f78b0')[(i * 2 + j + i * j) % 4]; soft(pen, P_([(1552 + j * 32, 146 + i * 31), (1582 + j * 32, 145 + i * 31), (1582 + j * 32, 174 + i * 31), (1552 + j * 32, 175 + i * 31)], 3), blend(c, '#ffffff', .12), blend(c, '#1a1020', .15), '#ffe0b0', '#20100c', 140, 240, 2, 4)
        # the rocket
        for s in (-1, 1): soft(pen, P_([(1484 + s * 24, 196), (1484 + s * 52, 238), (1484 + s * 46, 262), (1484 + s * 20, 236)], 4), '#c8412f', '#8a2418', '#ff9a78', '#4a0e0c', 196, 262, 2.5, 6)
        soft(pen, C_([(1484, 116, 0), (1512, 156), (1518, 200), (1506, 240, 0), (1462, 240, 0), (1450, 200), (1456, 156)]), '#e6e0dc', '#a29a9c', '#ffffff', '#544a54', 116, 240, 2.5, 10); soft(pen, C_([(1484, 112, 0), (1502, 134), (1509, 152, 0), (1459, 152, 0), (1466, 134)]), '#d8493a', '#a02c20', '#ffa088', '#5a1410', 112, 152, 2, 6)
        soft(pen, oval(1484 + OX, 178, 14, 14), '#5aa2d8', '#2f6a9e', '#c8ecff', '#123048', 164, 192, 3, 5)
        for x, y, w, c in ((1424, 330, 56, '#7a5a48'), (1430, 318, 44, '#5a6a70'), (1590, 326, 90, '#6d4a3a')): soft(pen, P_([(x, y - 14), (x + w, y - 16), (x + w, y + 4), (x, y + 6)], 3), blend(c, '#ffffff', .1), c, '#d0a078', '#20100c', y - 14, y + 6, 2, 4)
        # boxes under the shelves
        for q, c in (((1560, 540, 1890, 600), '#8c5a3c'), ((1550, 600, 1890, 790), '#8a5232')): soft(pen, R_(*q, 5), blend(c, '#ffffff', .08), blend(c, '#201018', .28), '#d29a68', '#2a120c', q[1], q[3], 3, 10)
        soft(pen, R_(1550, 594, 1890, 622, 4), '#c88a3e', '#93602a', '#ffd88c', '#4a2810', 594, 622, 3, 5); pen.fill(R_(1600, 556, 1650, 572, 5), '#35180f', .8)
        s = star_path(1626 + OX, 672, 34, 17, soft=5); soft(pen, s, '#ecb048', '#c07c24', '#ffe6a0', '#6a3a10', 640, 704, 3, 5)
    lay(pen, 1.1, shelves); shade(pen, 1562, 316, 150, 140, '#ffce50', .75); s = star_path(1562 + OX, 318, 46, 24, soft=7); pen.fill(s, '#ffd23e', .9, 5); gem(pen, s, '#fff29a', '#ffb52a', '#d98a1c', '#ffffff', lw=1, sh=5); shade(pen, 1562, 318, 46, 46, '#fffbe0', .5)
    def boxes():
        soft(pen, R_(-10, 600, 156, 760, 5), '#a86a3c', '#6f4026', '#e6aa68', '#34170c', 600, 760, 3, 10); soft(pen, R_(-16, 596, 162, 622, 4), '#bd7c46', '#86502c', '#f0bd7c', '#3f1f10', 596, 622, 3, 5)
    lay(pen, 1.2, boxes)
    # the floor
    fl = rbox(0, 736, W_, 220, 0); grad_box(pen, fl, '#a4623c', '#7c3f22', 736, 941)
    for i in range(-14, 26):
        x0, x1 = 836 + (i * 74), 836 + (i * 205); p = P_([(x0, 736), (x0 + 73, 736), (x1 + 203, 941), (x1, 941)]); pen.fill(p, R(i + 90).choice(('#c07a48', '#8a4a2a', '#a8623a', '#b87044')), .5); pen.line(P_([(x0, 736), (x1, 941)]), '#4a1f10', 3.4, .6, .8); pen.line(P_([(x0 + 3, 736), (x1 + 5, 941)]), '#e8a870', 1.6, .3, .6)
    grain(pen, 0, 744, W_, 941, '#5a2814', 130, 12, .28, 0, (2, 5)); shade(pen, 700, 800, 680, 120, '#ffb868', .65); shade(pen, 1020, 880, 380, 80, '#ffc890', .5); shade(pen, 60, 740, 300, 90, '#ffb070', .4); pen.fill(rbox(0, 728, W_, 16, 0), '#3a1a14', .55, 5)
    # the rug
    c = (718 + OX, 868)
    for rx, ry, a, b in ((500, 84, '#c8a264', '#8f6a3a'), (482, 76, '#e6c98e', '#b58c52'), (408, 61, '#6b6a96', '#4c4a72'), (292, 43, '#e0c288', '#b48c52'), (276, 40, '#5e6296', '#454872')):
        o = oval(c[0], c[1], rx, ry); grad_box(pen, o, a, b, c[1] - ry, c[1] + ry); pen.edge(o, '#fff0c0', 3, 3, 3, .35); pen.edge(o, '#3a2030', -3, -4, 3, .35)
    r = R(5)
    for rx, ry in ((492, 80), (474, 74), (458, 70), (440, 67), (424, 64), (390, 58), (350, 52), (320, 47)):
        for i in range(0, 360, 3): a = math.radians(i + r.uniform(-1, 1)); x, y = c[0] + rx * math.cos(a), c[1] + ry * math.sin(a); pen.fill(oval(x, y, 5.5, 2.6, 25), '#3f2a2a', .16)
    m = skia.Matrix(); st = star_path(0, 0, 118, 56, soft=12); m.setScale(1, .27); m.postTranslate(c[0], c[1] + 12); st.transform(m); pen.fill(st, '#d99a3e'); pen.edge(st, '#ffe0a0', 2, 2, 2, .6)
    # in front, inked: the ball and the blocks
    ball = oval(76 + OX, 910, 134, 130); pen.ink(ball, LN, 6); grad_box(pen, ball, '#5a5260', '#38303e', 780, 1040)
    with pen.clip(ball):
        pen.fill(C_([(-70, 860, 0), (0, 800), (90, 778), (170, 800), (220, 850, 0), (120, 826), (20, 850), (-50, 930, 0)]), '#d8402f'); pen.fill(C_([(-60, 1000, 0), (-20, 880), (60, 836), (170, 830), (240, 880, 0), (240, 1050, 0)]), '#7a7280'); s = star_path(118 + OX, 902, 58, 28, deg=-78, soft=6); pen.fill(s, '#f2b138'); pen.edge(s, '#ffe39a', 3, 4, 2, .7)
    pen.edge(ball, '#ffe6cf', 9, 11, 9, .5); pen.edge(ball, '#180c18', -20, -20, 18, .7); pen.brush([(-20 + OX, 852), (14 + OX, 818), (58 + OX, 800)], 13, '#ffffff', .6, 2.5)
    for x, y, w, col, ch in ((1520, 704, 88, '#cc3f2e', 'A'), (1456, 782, 88, '#7d9a3a', 'B'), (1566, 794, 96, '#8a5cb0', 'C')): block(pen, x + OX, y, w, col, ch)


def block(pen, x, y, w, col, ch):
    from big import letters
    d = w * .30; f = rpoly([(x, y + d * .4), (x + w, y + d * .4 + 2), (x + w, y + d * .4 + w), (x, y + d * .4 + w - 2)], 7); t = rpoly([(x, y + d * .4), (x + d * .62, y - 2), (x + w + d * .55, y), (x + w, y + d * .4 + 2)], 4); s = rpoly([(x + w, y + d * .4 + 2), (x + w + d * .55, y), (x + w + d * .55, y + w - 2), (x + w, y + d * .4 + w)], 4)
    pen.fill(oval(x + w * .6, y + w + 14, w * .8, 12), '#2a0f0a', .5, 7); pen.ink(union(f, t, s), LN, 6); grad_box(pen, t, blend(col, '#ffffff', .5), blend(col, '#ffffff', .3), y, y + d); grad_box(pen, s, blend(col, '#1a0810', .25), blend(col, '#1a0810', .5), y, y + w); grad_box(pen, f, blend(col, '#ffffff', .12), blend(col, '#1a0810', .14), y, y + w + d); pen.edge(f, '#ffffff', 3, 3, 1.5, .5)
    i = rbox(x + 12, y + d * .4 + 12, w - 24, w - 24, 6); pen.fill(i, '#f0d4a0'); pen.edge(i, '#9a6a3a', 3, 4, 2, .7); g = letters(ch, w * .82)[0][0][0]; g = moved(g, x + w / 2, y + d * .4 + w * .79); pen.fill(moved(g, 0, 3), blend(col, '#1a0810', .4)); pen.fill(g, col); pen.edge(g, '#ffffff', 2, 2, 1, .5)


# --- the garden camp ---------------------------------------------------------------------------------

def leaves(pen, x, y, k, seed, cols=('#5f8f2a', '#83b03a', '#a9cd52', '#3f6a1e'), spread=(90, 50), size=(26, 50)):
    r = R(seed)
    for i in range(k):
        px, py, d, s = x + r.gauss(0, spread[0]), y + r.gauss(0, spread[1]), r.uniform(0, 360), r.uniform(*size); m = skia.Matrix(); m.setRotate(d, 0, 0); m.postTranslate(px + OX, py); q = curve([(0, 0, 0), (-s * .3, -s * .5), (0, -s, 0), (s * .3, -s * .5)]); q.transform(m); c = r.choice(cols); pen.fill(moved(q, 2, 4), '#1f3a10', .35, 2); pen.fill(q, c); pen.edge(q, '#dff08a', 2, 3, 2, .45)


def tuft(pen, x, y, k, seed, s=40):
    r = R(seed)
    for i in range(k):
        dx = r.uniform(-s, s); h = r.uniform(s * .6, s * 1.5); l = r.uniform(-14, 14) + dx * .35; pen.fill(curve([(x + dx - 6 + OX, y, 0), (x + dx + l * .4 - 3 + OX, y - h * .55), (x + dx + l + OX, y - h, 0), (x + dx + l * .4 + 6 + OX, y - h * .5), (x + dx + 7 + OX, y, 0)]), r.choice(('#6d9a2e', '#8ab83e', '#4f7a22', '#a5cc50')))


def cloud(pen, x, y, k, a=.95):
    p = union(*[oval(x + OX + dx * k, y + dy * k, rx * k, ry * k) for dx, dy, rx, ry in ((0, 0, 92, 20), (-40, -16, 34, 28), (0, -34, 42, 42), (44, -20, 38, 32), (-78, -2, 34, 14))]); pen.fill(p, '#ffffff', a, 2.5); pen.edge(p, '#8fb8e6', -6, -12, 9, .75)


def camp(pen):
    sky = rbox(0, 0, W_, H_, 0); grad_box(pen, sky, '#3d80d2', '#b9d4e8', 0, 620); shade(pen, 120, 40, 900, 620, '#fff0b0', .85); shade(pen, 800, 420, 700, 260, '#f0f4e0', .5)
    lay(pen, 2.5, lambda: (cloud(pen, 1462, 88, 1.55), cloud(pen, 1010, 250, .8, .5), cloud(pen, 1840, 210, 1.1, .7), cloud(pen, -120, 130, 1, .5)))
    for i in range(9): a = 12 + i * 9; p = P_([(-60, -60), (-60 + 1500 * math.cos(math.radians(a)), 1500 * math.sin(math.radians(a))), (-60 + 1500 * math.cos(math.radians(a + 4)), 1500 * math.sin(math.radians(a + 4)))]); pen.c.drawPath(p, skia.Paint(AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9), Shader=skia.GradientShader.MakeRadial(skia.Point(-60 + OX, -60), 1200, [hexc('#fff6c0', .55).toColor(), hexc('#fff0b0', 0).toColor()])))
    def hills():
        soft(pen, C_([(-240, 420, 0), (-60, 240), (60, 170), (150, 250), (330, 330), (560, 440), (800, 480), (1000, 560, 0), (-240, 700, 0)]), '#8ba6b0', '#7d9a80', '#fff0c0', '#5a7888', 170, 640, 0, 22)
        soft(pen, C_([(960, 560, 0), (1160, 470), (1330, 400), (1500, 330), (1660, 260), (1900, 300, 0), (1900, 720, 0), (960, 720, 0)]), '#7f9cae', '#7a9a78', '#e8f0e0', '#4c6a7c', 260, 640, 0, 22)
        for i in range(34): r = R(i); x = -230 + i * 66; soft(pen, oval(x + OX, 600 + r.uniform(-34, 20), r.uniform(60, 96), r.uniform(50, 84)), r.choice(('#7da04a', '#6a9042', '#8fae56')), '#4d7434', '#e2ee9c', '#2f5426', 520, 690, 0, 18)
    lay(pen, 5, hills)
    def tower():
        w = '#8a5a3a'
        for q in ([(1546, 138), (1562, 138), (1528, 470), (1508, 470)], [(1622, 138), (1638, 138), (1676, 470), (1656, 470)], [(1586, 138), (1600, 138), (1600, 470), (1584, 470)]): soft(pen, P_(q), blend(w, '#ffffff', .1), '#5c3a2a', '#d8a478', '#2f1810', 138, 470, 2.5, 5)
        for a, b in (((1540, 210), (1650, 320)), ((1644, 210), (1530, 320)), ((1530, 330), (1664, 440)), ((1656, 330), (1520, 440))): pen.line(P_([a, b]), '#5c3a2a', 9)
        soft(pen, R_(1520, 100, 1666, 142, 3), '#a06a44', '#6c442e', '#e4b080', '#33190f', 100, 142, 3, 6)
        for x in range(1524, 1664, 20): pen.line(P_([(x, 104), (x, 138)]), '#4a2a1c', 3, .7)
        for x in (1530, 1650): soft(pen, R_(x, 66, x + 9, 104), '#8a5a3a', '#5c3a2a', '#d8a478', '#2f1810', 66, 104, 2, 3)
        soft(pen, P_([(1500, 74), (1592, 34), (1690, 74), (1690, 86), (1500, 86)], 4), '#a8714a', '#74482e', '#ecbc88', '#33190f', 34, 86, 3, 7); pen.line(P_([(1564, 46), (1564, -4)]), '#5c3a2a', 6); soft(pen, C_([(1566, 24, 0), (1590, 34), (1612, 28), (1634, 36, 0), (1626, 56), (1634, 78, 0), (1606, 70), (1586, 76), (1566, 68, 0)]), '#f4bc3c', '#d08a1c', '#fff0a8', '#8a5210', 24, 78, 2.5, 6)
    lay(pen, 1.2, tower)
    def bushes():
        for x, y, rx, ry in ((1700, 470, 130, 130), (1600, 560, 120, 90), (1780, 580, 160, 130), (1500, 620, 110, 60), (1880, 420, 120, 160)): soft(pen, oval(x + OX, y, rx, ry), '#7da03c', '#466a24', '#d8ea84', '#23441a', y - ry, y + ry, 0, 22)
        leaves(pen, 1690, 480, 60, 3, spread=(70, 70), size=(18, 34)); soft(pen, R_(1600, 540, 1900, 700, 14), '#c08a5a', '#84583a', '#f0c890', '#3f2418', 540, 700, 3, 14)
        for y in (590, 640): pen.line(curve([(1604 + OX, y), (1700 + OX, y + 5), (1890 + OX, y)], False), '#6a4028', 6, .7)
    lay(pen, 1.8, bushes)
    # ground
    g = C_([(-240, 640, 0), (200, 660), (700, 690), (1200, 676), (1900, 660, 0), (1900, 960, 0), (-240, 960, 0)]); grad_box(pen, g, '#8fae4a', '#5a7f2c', 640, 941)
    path = C_([(330, 720, 0), (700, 706), (1150, 716), (1460, 760), (1640, 850), (1700, 960, 0), (60, 960, 0), (140, 850)]); pen.fill(path, '#6d4a2c', .5, 10); grad_box(pen, path, '#c89a6a', '#94623e', 700, 941); pen.edge(path, '#fbe0ac', 0, 14, 12, .5); shade(pen, 760, 850, 620, 90, '#f0c48c', .55)
    grain(pen, 340, 740, 1800, 941, '#6a4226', 90, 31, .22, 0, (3, 8)); grain(pen, 340, 740, 1800, 941, '#ffe4b8', 60, 32, .2, 0, (3, 8))
    # the tent
    t = C_([(-120, 380, 0), (60, 262), (106, 268, 0), (180, 520), (236, 806, 0), (-240, 830, 0), (-240, 480, 0)]); pen.ink(t, LN, 6); grad_box(pen, t, '#97a254', '#5d6c30', 262, 830); pen.edge(t, '#e6eaa0', 8, 12, 12, .7); pen.edge(t, '#2c3816', -14, -12, 14, .6)
    with pen.clip(t):
        d = C_([(66, 330, 0), (30, 480), (-60, 700), (-90, 840, 0), (150, 840, 0), (128, 620)]); pen.fill(d, '#27301a'); pen.edge(d, '#0c1208', 10, 10, 16, .8)
        for q in ([(66, 330), (120, 560), (160, 830)], [(10, 296), (-60, 520), (-110, 830)]): pen.line(curve([(x + OX, y) for x, y in q], False), '#3a4820', 5, .8); pen.line(curve([(x + 5 + OX, y) for x, y in q], False), '#c8d084', 3, .6)
        grain(pen, 0, 280, 440, 820, '#dfe59a', 40, 21, .14, .5, (4, 10))
    pen.line(P_([(18, 376), (118, 372)]), LN, 15); pen.line(P_([(18, 376), (118, 372)]), '#a8683c', 8); b = P_([(32, 378), (106, 375), (104, 462), (68, 440), (30, 466)], 3); gem(pen, b, '#e6b250', '#b87a24', '#6a4010', '#ffe8a8', lw=5, sh=6); s = star_path(68 + OX, 418, 24, 12, soft=3); pen.fill(moved(s, 1, 3), '#8a5410'); pen.fill(s, '#fff0b4')
    # crates and the lantern
    for q, c in (((-40, 730, 78, 850), '#6f7c3a'), ((-30, 668, 192, 830), '#7f8c42')):
        b = R_(*q, 9); pen.ink(b, LN, 6); grad_box(pen, b, blend(c, '#ffffff', .12), blend(c, '#141a08', .3), q[1], q[3]); pen.edge(b, '#dce49a', 5, 6, 3, .6)
        pen.line(P_([(q[0] + 4, q[1] + 40), (q[2] - 4, q[1] + 40)]), LN, 5, .8)
        for x in (q[0] + 26, q[2] - 46): m = R_(x, q[1] - 2, x + 22, q[3], 3); pen.fill(m, '#c08a3e'); pen.edge(m, '#ffe0a0', 3, 2, 1.5, .7); pen.edge(m, '#5a3a10', -3, 0, 2, .6); pen.line(m, LN, 3.5)
        pen.fill(R_((q[0] + q[2]) / 2 - 18, q[1] + 30, (q[0] + q[2]) / 2 + 18, q[1] + 58, 4), LN); pen.fill(R_((q[0] + q[2]) / 2 - 12, q[1] + 34, (q[0] + q[2]) / 2 + 12, q[1] + 52, 3), '#d8a04a')
    lantern(pen, 68 + OX, 668)
    leaves(pen, 30, 10, 70, 11, spread=(130, 46), size=(34, 66)); leaves(pen, -120, 60, 46, 12, spread=(80, 70), size=(34, 66))
    for x, y, k, s in ((-20, 925, 30, 1), (120, 945, 26, 2), (1640, 925, 30, 3), (1760, 900, 28, 4), (1500, 780, 14, 5), (330, 760, 12, 6), (1850, 940, 24, 7), (-180, 920, 24, 8)): tuft(pen, x, y, k, s)
    for x, y, w in ((590, 902, 62), (1476, 860, 40), (1270, 912, 26), (420, 880, 20), (1590, 790, 46)):
        s = curve([(x - w + OX, y + 6), (x - w * .5 + OX, y - w * .32), (x + w * .4 + OX, y - w * .34), (x + w + OX, y + 4), (x + w * .3 + OX, y + w * .22), (x - w * .5 + OX, y + w * .22)]); pen.fill(moved(s, 3, 8), '#4a2c1a', .5, 5); pen.ink(s, '#4a3226', 3.5); grad_box(pen, s, '#c9b8a4', '#7f6e64', y - w * .35, y + w * .25); pen.edge(s, '#fff4dc', 4, 5, 3, .8)


def lantern(pen, x, y):
    pen.glow(x, y - 62, 150, 150, '#ffb030', .8); h = cut(oval(x, y - 104, 30, 34), oval(x, y - 104, 23, 27)); pen.ink(h, LN, 4); pen.fill(h, '#8c7a5a')
    g = curve([(x - 26, y - 92, 0), (x - 36, y - 60), (x - 28, y - 22, 0), (x + 28, y - 22, 0), (x + 36, y - 60), (x + 26, y - 92, 0)]); pen.ink(g, LN, 6); grad_box(pen, g, '#ffce54', '#ff9a1c', y - 92, y - 22); pen.glow(x, y - 50, 30, 40, '#fffbe0', 1)
    for dx in (-1, 1): pen.line(curve([(x + dx * 14, y - 92), (x + dx * 20, y - 60), (x + dx * 14, y - 22)], False), '#6a4a1c', 4)
    for a, b, w in ((-110, -90, 26), (-24, 0, 38)): q = rbox(x - w, y + a, 2 * w, b - a, 6); gem(pen, q, '#a89468', '#5c4a2c', '#2c2010', '#f4e4b0', lw=6, sh=6)


ROOMS = dict(bedroom=(bedroom, W_, H_), camp=(camp, W_, H_))
