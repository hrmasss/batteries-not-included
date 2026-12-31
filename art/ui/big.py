"""The large pictures of the menu and the results: the name, the ribbon, the winged board, the cup, the rays, the badge."""
from kit import *
from icons import gem, star_path, ICONS
from body import bars, M_GOLD, M_BLUE, M_GREY

CELL_BLUE = [(0, '#7fb0ff'), (.06, '#2f6fe0'), (.28, '#1f5bd0'), (.36, '#5a96f6'), (.44, '#2a66da'), (.66, '#1a4ab4'), (.88, '#123584'), (1, '#0c2360')]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'LilitaOne-Regular.ttf')
_face = None


def letters(text, size, gap=0.0):
    """[(path at the origin, x of its middle, width)] and the total width."""
    global _face
    _face = _face or skia.Typeface.MakeFromFile(FONT); f = skia.Font(_face, size); ids = f.textToGlyphs(text); ws = f.getWidths(ids); x = 0; out = []
    for g, w in zip(ids, ws):
        p = f.getPath(g) or skia.Path(); out.append((moved(p, -w / 2, 0), x + w / 2, w)); x += w + gap
    return out, x - gap


def on_arc(text, size, cx, y, rise, gap=0.0, tilt=1.0, grow=0.0, round_=3):
    """Letters set on a bow: the middle sits `rise` higher than the ends; `grow` makes the ends larger."""
    ls, W_ = letters(text, size, gap); out = []
    for p, x, w in ls:
        u = (x / W_ - .5) * 2; m = skia.Matrix(); k = 1 + grow * u * u; m.setScale(k, k); m.postRotate(math.degrees(math.atan2(2 * rise * u * 2 / W_, 1)) * tilt); m.postTranslate(cx + (x - W_ / 2), y - rise * (1 - u * u)); q = skia.Path(p); q.transform(m)
        if q.countPoints(): out.append(soften(q, round_) if round_ else q)
    return out


def paint_letters(pen, ps, top, bot, low, light, deep=9):
    for p in ps:
        b = p.getBounds(); pen.fill(moved(p, 0, deep), low); grad_box(pen, p, top, bot, b.top(), b.bottom())
        with pen.clip(p): pen.fill(rbox(b.left() - 9, b.top() + b.height() * .58, b.width() + 18, b.height(), 2), bot, .8, 3)
        pen.edge(p, light, 4, 6, 1.4, .95); pen.edge(p, low, -3, -5, 2, .6)


def rays(pen, x, y, spec):
    for d, r, l, w in spec:
        a, b = math.cos(math.radians(d)), math.sin(math.radians(d)); q = lambda t, s: (x + a * t - b * s, y + b * t + a * s)
        gem(pen, soften(rpoly([q(r, -w * .55), q(r + l, -w), q(r + l, w), q(r, w * .55)], 8), 3), '#fff06a', '#ffc21a', '#d98308', '#ffffd0', lw=5, sh=7)


def logo(pen):
    with pen.frame((22, 62)): _logo(pen)


def _logo(pen):
    word = on_arc('Batteries', 262, 662, 408, 42, 5, .55, .06, 6); sub = on_arc('Not Included', 158, 712, 536, 16, 8, .7, 0, 4)
    plaque = soften(curve([(208, 402, 0), (450, 360), (700, 346), (960, 352), (1214, 372, 0), (1222, 470), (1196, 594, 0), (960, 556), (712, 548), (460, 560), (246, 598, 0), (218, 500)]), 18)
    g1, g2 = gear_path(128, 372, 104, 10, .40, .22), gear_path(1252, 366, 98, 10, .40, .22); cells = [(576, 66, -5), (716, 60, 5)]
    cp = []
    for x, y, d in cells: m = skia.Matrix(); m.setRotate(d, x, y); q = union(rbox(x - 62, y + 8, 124, 210, 16), rbox(x - 29, y - 14, 58, 34, 8)); q.transform(m); cp.append(q)
    fat = union(*word, *cp); outline = [union(plaque, *[oval(128, 372, 100, 100)], oval(1252, 366, 94, 94)), g1, g2, fat, *sub]
    for w, c in ((35, '#7fb6d2'), (23, LN)):
        for o in outline: pen.line(o, c, w * 2 if o not in (g1, g2) else w * 1.7)
    for o in outline[:4]: pen.fill(o, LN)
    for g, c in ((g1, ('#ffc93a', '#e58a0c', '#8a4406', '#fff0a8')), (g2, ('#8cc4e6', '#4788b4', '#1c4668', '#dff4ff'))): gem(pen, g, *c, lw=10, sh=12)
    for x, y, d in cells:
        with pen.frame((x, y), d):
            n = rbox(-27, -12, 54, 30, 7); bars(pen, n, M_GREY, -27, 27); pen.fill(oval(0, -10, 22, 6), '#f6f2f0'); b = rbox(-60, 10, 120, 210, 15); bars(pen, both(b, rbox(-70, 0, 140, 102, 0)), M_GOLD, -60, 60); bars(pen, both(b, rbox(-70, 100, 140, 200, 0)), CELL_BLUE, -60, 60)
            pen.edge(b, '#fff0b0', 3, 5, 1.5, .7); pen.line(poly([(-60, 101), (60, 101)], False), LN, 5)
    pen.ink(plaque, LN, 12); grad_box(pen, plaque, '#2a7fe0', '#0f4fae', 350, 600); pen.edge(plaque, '#8fd0ff', 5, 7, 2, .8); pen.edge(plaque, '#082560', -5, -15, 3, .7)
    i = soften(curve([(232, 424, 0), (450, 384), (700, 370), (960, 376), (1190, 396, 0), (1196, 470), (1176, 566, 0), (960, 530), (712, 522), (460, 534), (264, 570, 0), (240, 500)]), 14); pen.line(i, '#0a3a86', 5, .8, .6); pen.line(moved(i, 1, 4), '#6cb8ff', 3.5, .7, .5)
    for x, y in ((262, 552), (1160, 546), (1186, 420)): screw(pen, x, y, ('#a9b8c8', '#ffffff', '#24406e'), 13)
    for p in word: pen.ink(p, LN, 23); pen.ink(moved(p, 0, 12), LN, 23)
    paint_letters(pen, word, '#ffd93c', '#ffa50e', '#c65f08', '#fff6b0', 11)
    for p in word:      # a wet light on every letter's shoulder
        b = p.getBounds()
        with pen.clip(p): pen.brush([(b.left() + b.width() * .16, b.top() + 46), (b.left() + b.width() * .2, b.top() + 22), (b.left() + b.width() * .42, b.top() + 13)], 10, '#ffffff', .85, .8)
    for p in sub: pen.ink(p, LN, 15); pen.ink(moved(p, 0, 8), LN, 15)
    paint_letters(pen, sub, '#fffdf4', '#f3dfc0', '#b69a78', '#ffffff', 7)
    rays(pen, 646, 200, [(-150, 250, 82, 18), (-129, 236, 72, 17), (-51, 236, 72, 17), (-30, 256, 88, 18)])


def ribbon(pen):        # 1060 x 330: the red band the word VICTORY! sits on; the game sets the word
    for s in (-1, 1):
        q = lambda pts: [(530 + s * (x - 530), y, *r) for x, y, *r in pts]
        t = curve(q([(150, 116, 0), (60, 120), (14, 136, 0), (74, 196, 0), (44, 292, 0), (150, 274), (246, 246, 0), (246, 190, 0)])); gem(pen, soften(t, 5), '#e23a2a', '#b01a16', '#6a0a0c', '#ffa08c', lw=LW, sh=12)
        f = curve(q([(140, 220, 0), (166, 236), (246, 232, 0), (246, 190, 0), (140, 190, 0)])); pen.fill(f, '#5c080a')
    m = soften(curve([(94, 74, 0), (300, 30), (530, 16), (760, 30), (966, 74, 0), (936, 226, 0), (740, 188), (530, 176), (320, 188), (124, 226, 0)]), 9); gem(pen, m, '#f2452f', '#c82018', '#7c0c0e', '#ffb49c', lw=LW, sh=13)
    if pen.phase != 'line':
        for d, c, a in ((22, '#8e1210', .7), (26, '#ff8a70', .45)): pen.line(curve([(116, 226 - d - 6, 0), (320, 188 - d), (530, 176 - d), (740, 188 - d), (944, 226 - d - 6, 0)], False), c, 4, a)


def winged(pen):        # 1500 x 290: the board over the results
    for s in (-1, 1):
        q = lambda pts: [(750 + s * (x - 750), y) for x, y in pts]
        for i, (x0, y0, y1) in enumerate(((22, 62, 126), (62, 128, 186), (104, 186, 238))): gem(pen, soften(rpoly(q([(x0, y0), (330, y0 - 6), (330, y1), (x0 + 58, y1)]), 24), 8), '#ffcf48', '#e8900e', '#8e4a06', '#fff3b0', lw=LW, sh=11)
    b = soften(rpoly([(214, 48), (1286, 48), (1308, 74), (1282, 242), (1242, 268), (258, 268), (218, 242), (192, 74)], 40), 12); gem(pen, b, '#ffcf48', '#d9820c', '#8e4a06', '#fff6c0', lw=LW, sh=13); i = soften(rpoly([(244, 82), (1256, 82), (1270, 96), (1250, 222), (1230, 236), (270, 236), (250, 222), (230, 96)], 26), 8)
    if pen.phase != 'line':
        pen.line(i, LN, 9, .9); grad_box(pen, i, '#c02a24', '#8e1616', 82, 236); pen.edge(i, '#4a0808', 6, 12, 8, .7)
        for x, y in ((276, 116), (1224, 116), (290, 206), (1210, 206)): screw(pen, x, y, ('#d8603c', '#ffc0a0', '#5a0c0a'), 11)
    c = oval(750, 62, 58, 54); gem(pen, c, '#ffd84a', '#ee960e', '#8e4a06', '#fff8c8', lw=LW, sh=11)
    if pen.phase != 'line': pen.line(oval(750, 62, 42, 39), '#b8650a', 5, .8)
    s = star_path(750, 64, 33, 17, soft=5); gem(pen, s, '#fff08a', '#ffb81c', '#b8650a', '#ffffff', lw=5, sh=4)


def leaf_big(pen, x, y, deg, k):
    m = skia.Matrix(); m.setRotate(deg, 0, 0); m.postScale(k, k); m.postTranslate(x, y); q = curve([(0, 0, 0), (-26, -34), (-20, -80), (4, -106, 0), (24, -76), (24, -30)]); q.transform(m); gem(pen, q, '#ffde54', '#f3a012', '#ab590a', '#fff8c0', lw=11, sh=9)
    if pen.phase != 'line': v = curve([(0, -12), (3, -50), (4, -82)], False); v.transform(m); pen.line(v, '#bb680c', 5, .8)


def cup(pen):           # 900 x 640: rays of light, laurels, the cup and its star. The foot goes behind the ribbon
    if pen.phase != 'line':
        x, y = 450, 330; pen.glow(x, y, 440, 330, '#fff0a8', .95); pen.glow(x, y, 250, 220, '#fffbe0', .95)
        for i in range(22):
            a = 360 / 22 * i + 4; b = 3.6 + 1.6 * (i % 3); r = 440 - 60 * (i % 2)
            p = poly([(x, y), (x + r * math.cos(math.radians(a - b)), y + r * .74 * math.sin(math.radians(a - b))), (x + r * math.cos(math.radians(a + b)), y + r * .74 * math.sin(math.radians(a + b)))])
            pen.c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r, [hexc('#fff6c0', .85).toColor(), hexc('#ffe070', .4).toColor(), hexc('#ffe070', 0).toColor()], [0, .5, 1])))
    for s in (-1, 1):
        f = lambda x: 450 + s * (450 - x)
        if pen.phase != 'line': pen.line(curve([(f(x), y) for x, y in ((236, 596), (182, 530), (152, 440), (158, 330))], False), LN, 26); pen.line(curve([(f(x), y) for x, y in ((236, 596), (182, 530), (152, 440), (158, 330))], False), '#d98a10', 9)
        for x, y, d, k in ((214, 586, -104, .98), (206, 566, -8, .92), (166, 508, -88, 1.05), (172, 490, 14, .98), (148, 420, -72, 1.02), (156, 404, 30, .95), (150, 340, -50, .95), (158, 330, 22, 1.0)): leaf_big(pen, f(x), y, -s * d, k)
    with pen.frame((450, 560), 0, (450, 560), .86, .86): _cup(pen)


def _cup(pen):
    for s in (-1, 1): h = cut(oval(450 + s * 164, 250, 84, 92), oval(450 + s * 158, 246, 46, 52)); gem(pen, h, '#ffd34a', '#e08a0c', '#8a4406', '#fff3b0', lw=LW, sh=12)
    st = curve([(418, 440, 0), (482, 440, 0), (476, 500), (540, 560, 0), (360, 560, 0), (424, 500)]); gem(pen, st, '#ffcb3c', '#cf7a0a', '#7a3a06', '#fff0a0', lw=LW, sh=11)
    b = curve([(276, 150, 0), (450, 132), (624, 150, 0), (612, 270), (556, 400), (450, 452), (344, 400), (288, 270)]); gem(pen, b, '#ffd84e', '#ee990f', '#9a4e06', '#fff6bc', lw=LW, sh=22)
    if pen.phase == 'line': return
    with pen.clip(b):
        pen.fill(rbox(300, 140, 56, 330, 24), '#fff4b0', .75, 9); pen.fill(rbox(560, 140, 80, 330, 20), '#a85806', .5, 16); pen.fill(rbox(520, 150, 26, 300, 12), '#ffe98a', .5, 6)
    l = oval(450, 154, 178, 25); pen.ink(l, LN, 9); grad_box(pen, l, '#fff0a0', '#f3aa1c', 130, 180); pen.fill(oval(450, 158, 156, 15), '#8e4a08'); pen.edge(oval(450, 158, 156, 15), '#d98a14', 0, -6, 3, .8)
    s = star_path(450, 292, 78, 40, soft=9); pen.fill(moved(s, 3, 7), '#a85806', .8, 3); gem(pen, s, '#fff39a', '#ffb91c', '#c8740a', '#ffffff', lw=6, sh=8)


def badge(pen):         # 290 x 290: a seal
    s = union(star_path(145, 145, 128, 104, 8, soft=12), oval(145, 145, 108, 108)); gem(pen, s, '#ffd24a', '#e08a0c', '#8a4406', '#fff6c0', lw=LW, sh=11); i = star_path(145, 145, 100, 84, 8, soft=10)
    if pen.phase != 'line': pen.line(i, LN, 6, .7); grad_box(pen, i, '#ee4030', '#b81a16', 45, 245); pen.edge(i, '#ff9a80', 5, 7, 2, .7); pen.edge(i, '#6a0a0a', -4, -6, 4, .6)


BIG = dict(logo=(logo, 1420, 720), ribbon=(ribbon, 1060, 312), winged=(winged, 1500, 290), cup=(cup, 900, 620), badge=(badge, 290, 290))
