"""The seven guns and the rocket. Each draws in its own frame, fist at (0, 0).

One leading colour and one outline each, taken from the family of blasters on the loadout sheets:
red pistol, plum Uzi, goo-tank SMG, olive rifle, wooden cork shotgun, blue coil sniper, carrot launcher."""
from kit import *


def pistol(pen):
    Y = -122                                        # barrel axis
    trigger(pen, CREAM); grip(pen, CREAM, RED, RED, style='ribs')
    hoop(pen, -122, -76, Y - 44, Y + 40, GOLD, 12)
    body = soften(rpoly([(-88, Y - 48), (-62, Y - 66), (84, Y - 66), (110, Y - 46), (214, Y - 46), (214, Y + 32), (190, Y + 54), (-78, Y + 54), (-92, Y + 36)], 14), 7)
    solid(pen, body, RED, 20, 6)
    if pen.phase != 'line':
        with pen.clip(body):
            pen.fill(rpoly([(-100, Y + 26), (230, Y + 26), (230, Y + 70), (-100, Y + 70)], 2), CREAM.mid); pen.edge(rpoly([(-100, Y + 26), (230, Y + 26), (230, Y + 70), (-100, Y + 70)], 2), CREAM.rim, 0, 5, 1, .9)
            pen.line(poly([(-100, Y + 26), (230, Y + 26)], False), LN, IN); pen.edge(body, CREAM.dark, -4, -13, 6, .7, mul=True)
            pen.fill(rbox(-70, Y - 60, 150, 9, 4), RED.rim, .75, 1.5); pen.fill(rbox(118, Y - 40, 80, 8, 4), RED.rim, .7, 1.5)
    solid(pen, soften(rpoly([(-34, Y - 88), (46, Y - 88), (64, Y - 62), (-50, Y - 62)], 9), 5), GOLD, 8, 4)
    badge(pen, -28, Y - 8, 41, GOLD); bolt(pen, -28, Y - 8, .52)
    window(pen, rpoly([(56, Y - 28), (184, Y - 28), (172, Y + 12), (44, Y + 12)], 10), CYAN, [(76, 12), (114, 12), (152, 12)], slant=13)
    hoop(pen, 196, 250, Y - 62, Y + 62, GOLD, 16); tube(pen, 240, 300, Y - 48, Y + 48, GOLD, 13); mouth(pen, 313, Y, 25, 48, GOLD, CYAN)
    screw(pen, 220, Y + 4, 8, GOLD)
pistol.meta = dict(support=(26, 34), muzzle=(332, -122), shell=(20, -186), hands=1, label='pistol')


def uzi(pen):
    Y = -118
    mag = rpoly([(-34, 58), (22, 58), (4, 196), (-60, 196)], 9)       # long magazine out of the grip
    solid(pen, mag, PINK, 14, 5)
    if pen.phase != 'line':
        for i in range(3): dent(pen, moved(rpoly([(-14, 0), (20, 0), (18, 9), (-16, 9)], 4), -16 - i * 5, 104 + i * 26), PINK)
    inset(pen, soften(rpoly([(-70, 186), (10, 186), (8, 212), (-72, 212)], 8), 4), GOLD, lw=LW)
    trigger(pen, PLUM); grip(pen, PLUM, VIO, GOLD, style='ribs')
    hoop(pen, -108, -70, Y - 38, Y + 34, GOLD, 11)
    body = soften(rpoly([(-80, Y - 58), (150, Y - 58), (170, Y - 40), (170, Y + 34), (150, Y + 52), (-74, Y + 52), (-88, Y + 34), (-88, Y - 40)], 10), 6)
    solid(pen, body, PLUM, 18, 6)
    if pen.phase != 'line':
        with pen.clip(body): pen.fill(rbox(-68, Y - 50, 214, 9, 4), PLUM.rim, .8, 1.4); pen.fill(rbox(-68, Y - 36, 214, 7, 3), PLUM.light, .6, 1.5)
    # glowing cell on the roof, the charging knob's place
    c = box(-22, Y - 104, 88, Y - 60, 18); pen.ink(c, LN, LW)
    window(pen, c, ROSE, [(33, 60)], lw=2); shine(pen, c, Y - 97, 8, .75)
    hoop(pen, -34, 2, Y - 110, Y - 54, GOLD, 7, open_=False); hoop(pen, 66, 102, Y - 110, Y - 54, GOLD, 7, open_=False)
    inset(pen, rpoly([(4, Y - 24), (30, Y - 24), (50, Y - 34), (158, Y - 34), (142, Y + 28), (-14, Y + 28)], 7), PINK)
    slots(pen, (70, 97, 124), Y - 2, 14, 40, PINK, 8)
    badge(pen, -44, Y - 4, 32, GOLD, GOLD.mid, .3)
    if pen.phase != 'line': pen.edge(oval(-44, Y - 4, 22, 22), GOLD.rim, 3, 4, 2, .8)
    hoop(pen, 150, 198, Y - 56, Y + 56, GOLD, 15); tube(pen, 190, 224, Y - 40, Y + 40, GOLD, 11); mouth(pen, 235, Y, 21, 40, GOLD, ROSE)
uzi.meta = dict(muzzle=(252, -118), shell=(50, -150), hands=1, label='Uzi')


def smg(pen):
    Y = -112; T = Y - 92                             # body axis, tank axis
    trigger(pen, VIO, y=-66); grip(pen, VIO, VIO, None, style='ribs', pads=2, top=6)
    hoop(pen, -170, -132, T - 32, T + 32, GOLD, 9)
    tank = soften(union(rbox(-140, T - 52, 400, 104, 50)), 4); pen.ink(tank, LN, LW)
    if pen.phase != 'line':
        cols = [(0, '#f04a7e'), (.12, '#ff5f8e'), (.34, '#f0409a'), (.52, '#8a5ad0'), (.72, '#3a9ae0'), (1, '#57d6e6')]
        bars(pen, tank, cols, -140, 260)
        with pen.clip(tank):
            goo = curve([(-150, T + 6), (-100, T + 2), (-78, T + 22), (-46, T + 24), (-18, T + 2), (20, T + 6), (52, T + 10), (86, T - 14), (120, T - 34), (158, T - 26), (186, T - 6), (214, T + 4), (270, T - 2), (280, T + 80, 0), (-150, T + 80, 0)])
            bars(pen, goo, [(0, '#ff7a3c'), (.24, '#ff9a22'), (.46, '#ffd224'), (.64, '#c8e02a'), (.8, '#4cc84a'), (1, '#1fb0a0')], -140, 260)
            pen.edge(goo, '#fff6c0', 0, 6, 1.5, .8); pen.edge(goo, '#c0402a', -4, -26, 16, .3)
            for x, y, r in ((108, T + 8, 11), (-60, T + 38, 7), (176, T + 20, 13), (40, T + 28, 8), (-92, T - 24, 9), (2, T - 14, 7)): pen.fill(oval(x, y, r, r), '#ffffff', .22); pen.line(oval(x, y, r, r), '#ffffff', 1.8, .55); pen.fill(oval(x - r * .3, y - r * .35, r * .3, r * .24), '#ffffff', .9)
            pen.edge(tank, '#2a1450', -5, -16, 12, .5); pen.edge(tank, '#ffffff', 2, 4, 1.5, .7)
            pen.fill(oval(-36, T - 33, 34, 9), '#ffffff', .85, 1.5); pen.fill(rbox(24, T - 42, 130, 9, 4), '#ffffff', .5, 2)
    hoop(pen, -96, -56, T - 60, T + 60, VIO, 9, open_=False); hoop(pen, 176, 216, T - 60, T + 60, VIO, 9, open_=False)
    solid(pen, soften(rpoly([(150, Y + 20), (330, Y + 20), (316, Y + 62), (172, Y + 62)], 10), 5), VIO, 10, 4)
    hoop(pen, -128, -84, Y - 26, Y + 34, VIO, 9)
    body = union(oval(-26, Y + 2, 72, 72), soften(rpoly([(-20, Y - 44), (340, Y - 44), (340, Y + 40), (150, Y + 40), (120, Y + 58), (-20, Y + 58)], 10), 6))
    solid(pen, body, CREAM, 16, 6)
    if pen.phase != 'line':     # goo running down the front half
        with pen.clip(body):
            r = curve([(128, Y + 60, 0), (124, Y + 28), (146, Y + 4), (184, Y + 6), (214, Y - 2), (350, Y - 6, 0), (350, Y + 70, 0)]); y = curve([(182, Y - 6), (206, Y - 30), (240, Y - 34), (350, Y - 34, 0), (350, Y + 8, 0), (318, Y + 32), (296, Y + 34), (286, Y + 8), (266, Y + 2), (254, Y + 22), (236, Y + 22), (226, Y + 2), (206, Y + 2)])
            pen.line(r, LN, IN * 1.7); pen.fill(r, '#ee3e6c'); pen.edge(r, '#a81845', -4, -12, 7, .7); pen.edge(r, '#ff9ab4', 5, 7, 2, .9)
            pen.line(y, '#7a3208', IN * 1.2); pen.fill(y, '#ffc01e'); pen.edge(y, '#d87a08', -5, -9, 5, .8); pen.edge(y, '#fff0a0', 4, 6, 1.6, .95); pen.fill(oval(238, Y - 22, 18, 5), '#fffbe0', .9, 1)
    badge(pen, -26, Y + 2, 52, VIO, '#2a1450', .14)
    if pen.phase != 'line':
        disc = oval(-26, Y + 2, 42, 42)
        with pen.clip(disc):
            for i, c in enumerate(('#ee3f6e', '#ff8a24', '#ffcf22', '#5ccc3e', '#24b4d8', '#7a56d0')):
                q = [(-26 + (4 + t * 1.35) * math.cos(math.radians(t * 9 + i * 60)), Y + 2 + (4 + t * 1.35) * math.sin(math.radians(t * 9 + i * 60))) for t in range(0, 34)]
                e = [(-26 + (4 + t * 1.35) * math.cos(math.radians(t * 9 + i * 60 + 62)), Y + 2 + (4 + t * 1.35) * math.sin(math.radians(t * 9 + i * 60 + 62))) for t in range(0, 34)]
                pen.fill(poly(q + e[::-1]), c)
            pen.edge(disc, '#301040', -5, -8, 7, .5); pen.fill(oval(-42, Y - 18, 15, 9, -30), '#ffffff', .75, 2)
    screw(pen, 84, Y + 6, 13); inset(pen, rbox(94, Y - 54, 60, 26, 7), VIO)
    hoop(pen, 318, 360, Y - 58, Y + 62, CORAL, 16); hoop(pen, 350, 396, Y - 72, Y + 76, CORAL, 19); cone(pen, 392, 430, 48, 34, Y + 2, GOLD, 12, 9)
    tube(pen, 424, 470, Y - 38, Y + 42, GOLD, 11); mouth(pen, 481, Y + 2, 20, 40, GOLD)
smg.meta = dict(support=(214, -34), muzzle=(498, -110), shell=(120, -160), hands=2, label='SMG')


def assault_rifle(pen):
    Y = -118
    # stock
    st = cut(soften(rpoly([(-318, Y - 38), (-120, Y - 38), (-120, Y + 40), (-190, Y + 46), (-262, Y + 112), (-318, Y + 112)], 14), 7), soften(rpoly([(-278, Y + 38), (-216, Y + 38), (-278, Y + 90)], 8), 4))
    solid(pen, st, OLIVE, 16, 5); slots(pen, (-216,), Y + 4, 76, 17, OLIVE)
    solid(pen, soften(rpoly([(-352, Y - 48), (-302, Y - 48), (-298, Y + 122), (-340, Y + 122)], 14), 7), GOLD, 12, 5)
    if pen.phase != 'line':
        for i in range(4): bulge(pen, rbox(-343 + i * 2.5, Y - 16 + i * 30, 34, 17, 6), GOLD, 5)
    hoop(pen, -152, -112, Y - 42, Y + 44, GOLD, 10)
    # magazine
    mag = soften(poly([catmull([(126, Y + 40), (118, Y + 112), (146, Y + 178)], i / 12) for i in range(13)] + [catmull([(226, Y + 152), (200, Y + 98), (194, Y + 40)], i / 12) for i in range(13)]), 6)
    solid(pen, mag, GOLD, 14, 5)
    if pen.phase != 'line':
        for d in (24, 48): q = [catmull([(108 + d, Y + 64), (118 + d - 1, Y + 112), (140 + d - 2, Y + 156 - d * .28)], i / 10) for i in range(11)]; pen.line(poly(q, False), GOLD.dark, 7, .9, 1); pen.line(moved(poly(q, False), 4, 1), GOLD.rim, 2.5, .8)
    inset(pen, soften(rpoly([(136, Y + 162), (228, Y + 130), (238, Y + 156), (146, Y + 190)], 8), 4), GOLD, lw=LW)
    trigger(pen, GUN, y=-64, w=78, h=60); grip(pen, GUN, OLIVE, None, style='panel')
    # carry handle, glowing sight inside it
    hd = cut(soften(rpoly([(-82, Y - 44), (-50, Y - 128), (172, Y - 128), (196, Y - 104), (196, Y - 44)], 14), 7), soften(rpoly([(-20, Y - 66), (-8, Y - 100), (152, Y - 100), (160, Y - 90), (160, Y - 66)], 9), 4))
    solid(pen, hd, OLIVE, 13, 5)
    for i in range(3): inset(pen, rbox(-20 + i * 52, Y - 142, 38, 20, 7), GOLD, lw=LW * .8)
    body = soften(rpoly([(-116, Y - 54), (212, Y - 54), (212, Y + 58), (90, Y + 62), (-96, Y + 56), (-116, Y + 36)], 12), 7)
    solid(pen, body, OLIVE, 19, 6)
    if pen.phase != 'line':
        with pen.clip(body): pen.fill(rbox(-104, Y - 46, 304, 9, 4), OLIVE.rim, .75, 1.4)
    badge(pen, -46, Y + 2, 42, GOLD); bolt(pen, -46, Y + 2, .54)
    window(pen, rpoly([(42, Y - 26), (188, Y - 26), (174, Y + 26), (28, Y + 26)], 11), CYAN, [(62, 13), (108, 13), (154, 13)], slant=16)
    # handguard with ribs, front sight, barrel
    fs = cut(soften(rpoly([(350, Y - 40), (402, Y - 118), (430, Y - 118), (436, Y - 40)], 10), 5), soften(rpoly([(384, Y - 54), (408, Y - 90), (412, Y - 54)], 5), 3))
    solid(pen, fs, OLIVE, 9, 4)
    tube(pen, 420, 500, Y - 27, Y + 27, GUN, 8)
    hg = soften(rpoly([(226, Y - 56), (400, Y - 56), (412, Y - 40), (412, Y + 48), (396, Y + 66), (226, Y + 66)], 12), 6)
    solid(pen, hg, OLIVE, 17, 6)
    slots(pen, (276, 328, 380), Y - 24, 36, 16, OLIVE)
    if pen.phase != 'line':
        for i in range(4): bulge(pen, rbox(246 + i * 40, Y + 10, 32, 48, 8), OLIVE, 7)
    hoop(pen, 204, 246, Y - 66, Y + 70, GOLD, 15); hoop(pen, 402, 438, Y - 48, Y + 52, GOLD, 12)
    hoop(pen, 478, 512, Y - 42, Y + 42, GOLD, 11); tube(pen, 504, 568, Y - 36, Y + 36, GOLD, 10); slots(pen, (532,), Y - 13, 40, 12, GOLD); slots(pen, (532,), Y + 13, 40, 12, GOLD); mouth(pen, 578, Y, 18, 36, GOLD, CYAN)
assault_rifle.meta = dict(support=(300, -48), muzzle=(594, -118), shell=(110, -152), hands=2, label='assault rifle')


def shotgun(pen):
    Y = -112; P = Y + 62                             # barrel axis, pump tube axis
    stock = soften(rpoly([(-372, Y - 6), (-340, Y - 34), (-160, Y - 56), (-80, Y - 52), (-80, Y + 56), (-150, Y + 58), (-214, Y + 84), (-352, Y + 128), (-372, Y + 110)], 18), 9)
    solid(pen, stock, WOOD, 22, 6)
    if pen.phase != 'line':
        with pen.clip(stock): grain(pen, [[(-360, Y + 20 + i * 24), (-250, Y - 4 + i * 20), (-90, Y - 24 + i * 19)] for i in range(5)], WOOD.dark, 6, .6)
    solid(pen, soften(rpoly([(-398, Y - 14), (-352, Y - 38), (-342, Y + 126), (-380, Y + 138)], 12), 7), BROWN, 12, 5)
    trigger(pen, MAHO, y=-36, w=88, h=58); grip(pen, MAHO, WOOD, None, style='plank')
    # pump tube, pump
    tube(pen, 60, 470, P - 25, P + 25, GOLD, 8)
    tube(pen, 100, 500, Y - 46, Y + 40, WOOD, 13)
    if pen.phase != 'line':
        with pen.clip(box(110, Y - 46, 500, Y + 40)): grain(pen, [[(120, Y - 14 + i * 20), (300, Y - 18 + i * 21), (500, Y - 12 + i * 19)] for i in range(3)], WOOD.dark, 5, .6)
    body = soften(rpoly([(-104, Y - 44), (-78, Y - 62), (150, Y - 62), (172, Y - 46), (172, Y + 74), (150, Y + 80), (-70, Y + 70), (-104, Y + 50)], 13), 7)
    solid(pen, body, WOOD, 20, 6)
    if pen.phase != 'line':
        with pen.clip(body):
            top = rpoly([(-120, Y - 80), (190, Y - 80), (190, Y - 40), (-120, Y - 40)], 2); pen.fill(top, STEEL.mid); pen.edge(top, STEEL.dark, 0, -9, 5, .8); pen.fill(rbox(-80, Y - 56, 240, 7, 3), '#ffffff', .7, 1.4); pen.line(poly([(-120, Y - 40), (190, Y - 40)], False), LN, IN)
            grain(pen, [[(-100, Y + 52 + i * 14), (30, Y + 50 + i * 15), (170, Y + 58 + i * 13)] for i in range(2)], WOOD.dark, 5, .6)
    window(pen, box(-44, Y - 26, 122, Y + 36, 22), AZURE, [(-10, 16), (39, 16), (88, 16)])
    # brass wind-up cap
    inset(pen, rbox(0, Y - 82, 84, 22, 5), RUBBER, lw=LW); solid(pen, soften(rpoly([(-12, Y - 104), (96, Y - 104), (92, Y - 76), (-8, Y - 76)], 8), 4), GOLD, 9, 4)
    hoop(pen, -128, -82, Y - 72, Y + 82, BROWN, 14); screw(pen, -112, Y - 26, 9); screw(pen, -112, Y + 34, 9)
    pump = soften(rpoly([(206, P - 40), (392, P - 40), (404, P - 24), (404, P + 34), (388, P + 48), (212, P + 48), (198, P + 32), (198, P - 26)], 12), 7)
    solid(pen, pump, BROWN, 15, 5)
    if pen.phase != 'line':
        for i in range(5): dent(pen, rbox(220 + i * 36, P - 24, 13, 58, 6), BROWN)
    hoop(pen, 430, 474, Y - 60, P + 38, BROWN, 14); screw(pen, 444, Y - 20, 8); screw(pen, 444, Y + 40, 8)
    cone(pen, 474, 546, 46, 82, Y, WOOD, 12, 20); hoop(pen, 538, 582, Y - 100, Y + 100, GOLD, 26, open_=False); mouth(pen, 604, Y, 42, 100, GOLD, wall=.66, dark='#3a1a0a')
    # the cork
    with pen.frame((22, 0)): _cork(pen, Y)
shotgun.meta = dict(support=(292, -18), muzzle=(682, -112), shell=(60, -150), hands=2, label='pump shotgun')


def _cork(pen, Y):
    ck = soften(poly([(570, Y - 46), (640, Y - 54), (640, Y + 54), (570, Y + 46)]), 6)
    full = union(ck, oval(640, Y, 20, 54)); pen.ink(both(full, box(612, Y - 90, 700, Y + 90, 0)), LN, LW)
    if pen.phase != 'line':
        pen.line(full, LN, LW * 1.7); pen.fill(full, CORK.mid); cyl(pen, full, CORK, Y - 54, Y + 54, .8)
        f = oval(641, Y, 19, 52); pen.fill(f, CORK.light); pen.edge(f, CORK.dark, -3, -9, 6, .6)
        for x, y, r in ((590, Y - 22, 6), (606, Y + 12, 7), (586, Y + 26, 5), (612, Y - 34, 4.5), (640, Y - 22, 5), (645, Y + 14, 6), (634, Y + 32, 4), (596, Y - 4, 4)): pen.fill(oval(x, y, r * .8, r), CORK.dark, .85); pen.fill(oval(x + 1.4, y + 1.8, r * .5, r * .6), blend(CORK.dark, LN, .3), .6)


def sniper_rifle(pen):
    Y = -112
    # skeleton stock
    st = cut(soften(rpoly([(-392, Y - 46), (-120, Y - 34), (-120, Y + 34), (-200, Y + 44), (-330, Y + 116), (-392, Y + 116)], 16), 8), soften(rpoly([(-346, Y + 8), (-214, Y + 8), (-346, Y + 78)], 12), 5))
    solid(pen, st, BLUE, 16, 5)
    solid(pen, soften(rpoly([(-428, Y - 60), (-378, Y - 60), (-376, Y + 128), (-416, Y + 128)], 15), 8), ORG, 13, 5)
    hoop(pen, -168, -136, Y - 40, Y + 42, STEEL, 10)
    trigger(pen, BLUE, ORG, y=-58, h=62); grip(pen, BLUE, ORG, None, style='ribs')
    # long glass barrel with the coil in it
    x0, x1 = 236, 726
    rail = soften(rpoly([(214, Y + 34), (520, Y + 34), (548, Y + 48), (536, Y + 66), (214, Y + 66)], 8), 4); solid(pen, rail, STEEL, 9, 4)
    gl = box(x0 - 20, Y - 40, x1 + 14, Y + 40, 12); pen.ink(gl, LN, LW)
    if pen.phase != 'line':
        pen.fill(gl, '#7b5a48'); pen.edge(gl, '#4a2c22', 0, -14, 8, .7); pen.fill(rbox(x0 - 20, Y - 12, x1 - x0 + 40, 24, 6), '#d2560c'); pen.fill(rbox(x0 - 20, Y - 8, x1 - x0 + 40, 7, 3), '#ffb060', .8, 1.5)
        with pen.clip(gl):
            for i in range(11):
                x = x0 + 18 + i * 44; pen.glow(x, Y, 34, 46, '#ff8a10', .7)
                c = poly([(x + 10 - 20 * math.cos(math.radians(t)), Y + 31 * math.sin(math.radians(t))) for t in range(-84, 85, 12)], False); pen.line(c, '#d8560a', 21); pen.line(c, '#ffb01e', 15); pen.line(c, '#ffe45c', 9, 1, .8); pen.line(moved(c, -1, -2), '#fffbd4', 4, .95, .8)
            pen.fill(rbox(x0 - 20, Y - 38, x1 - x0 + 30, 13, 5), '#ffffff', .42, 1); pen.fill(rbox(x0 - 20, Y + 27, x1 - x0 + 30, 6, 3), '#ffffff', .22, 1)
    body = soften(rpoly([(-140, Y - 40), (-114, Y - 60), (176, Y - 60), (204, Y - 48), (204, Y + 48), (176, Y + 62), (-122, Y + 58), (-140, Y + 36)], 13), 7)
    solid(pen, body, BLUE, 20, 6)
    if pen.phase != 'line':
        with pen.clip(body): pen.fill(rbox(-108, Y - 52, 288, 9, 4), BLUE.rim, .75, 1.4)
    slots(pen, (-88,), Y - 16, 50, 15, BLUE); slots(pen, (-88,), Y + 14, 50, 15, BLUE)
    badge(pen, 14, Y, 45, ORG, '#0d3b38', .3); lens(pen, 14, Y, 30, ('#0d4640', '#2d9a80', '#8fe6c0', '#ffffff'))
    bar = box(84, Y + 74 - 104, 172, Y + 8, 14); window(pen, bar, AMBER, [(106, 9), (128, 9), (150, 9)])
    hoop(pen, 186, 236, Y - 64, Y + 66, BLUE, 15); screw(pen, 206, Y - 26, 8, STEEL); screw(pen, 206, Y + 28, 8, STEEL)
    hoop(pen, 462, 500, Y - 52, Y + 56, ORG, 13)
    # scope: the second long shape over the gun
    S = Y - 122
    for x in (-32, 112): solid(pen, soften(rpoly([(x - 14, S + 24), (x + 22, S + 24), (x + 30, Y - 54), (x - 22, Y - 54)], 6), 4), STEEL, 7, 3)
    tube(pen, -96, 176, S - 27, S + 27, BLUE, 9); hoop(pen, 24, 62, S - 38, S + 38, ORG, 10)
    cone(pen, 150, 204, 28, 48, S, BLUE, 9, 13); hoop(pen, 196, 232, S - 52, S + 52, ORG, 14, open_=False); mouth(pen, 246, S, 24, 52, ORG, CYAN, wall=.7)
    hoop(pen, -130, -92, S - 40, S + 40, ORG, 11)
    # muzzle
    hoop(pen, 712, 750, Y - 52, Y + 52, STEEL, 13); hoop(pen, 744, 800, Y - 72, Y + 72, ORG, 19, open_=False); mouth(pen, 817, Y, 33, 72, ORG, AMBER)
sniper_rifle.meta = dict(support=(262, -28), muzzle=(846, -112), shell=(110, -150), hands=2, label='sniper rifle')


def rocket_launcher(pen, loaded=True):
    Y = -150; R = 92
    # leaves: the back blast end
    for (at, deg, L, w) in (((-206, Y - 30), -148, 170, 50), ((-206, Y + 30), 158, 150, 46), ((-214, Y), -176, 196, 54)):
        with pen.frame(at, deg):
            p = curve([(0, -14), (L * .45, -w), (L * .86, -w * .62), (L, 0), (L * .86, w * .62), (L * .45, w), (0, 14)]); solid(pen, p, LEAF, 16, 5)
            if pen.phase != 'line':
                pen.brush([(4, 0), (L * .5, 3), (L * .86, 0)], 6, LEAF.dark, .95)
                for t, s_ in ((.34, 1), (.34, -1), (.58, 1), (.58, -1)): pen.brush([(L * t, 1), (L * (t + .12), s_ * w * .3), (L * (t + .2), s_ * w * .5)], 4.5, LEAF.dark, .8)
    hoop(pen, -226, -176, Y - 58, Y + 58, GUN, 14)
    trigger(pen, BROWN, y=-66); grip(pen, BROWN, PINK, None, style='ribs')
    tubeb = soften(rpoly([(150, -84), (212, -84), (206, 34), (158, 34)], 12), 6); solid(pen, tubeb, BROWN, 12, 5)      # front handle
    if pen.phase != 'line':
        for i in range(3): bulge(pen, rbox(166, -46 + i * 25, 34, 16, 6), BROWN, 5)
    cr = curve([(-150, Y - 78), (-60, Y - R - 2), (20, Y - R + 6), (110, Y - R - 2), (200, Y - R + 8), (290, Y - R + 6), (380, Y - 76), (404, Y - 66, 0), (404, Y + 66, 0), (380, Y + 76), (290, Y + R - 4), (200, Y + R - 8), (110, Y + R + 2), (20, Y + R - 6), (-60, Y + R + 2), (-150, Y + 78)])
    solid(pen, cr, ORG, 30, 7)
    if pen.phase != 'line':
        with pen.clip(cr):
            cyl(pen, cr, ORG, Y - R, Y + R, .55)
            for x, y, d in ((44, Y - R, 1), (170, Y - R + 4, 1), (330, Y - R + 6, 1), (0, Y + R, -1), (140, Y + R, -1), (290, Y + R, -1)): pen.brush([(x + 14, y), (x - 2, y + d * 16), (x - 8, y + d * 38)], 9, ORG.line, .8, .5, peak=.25); pen.brush([(x + 22, y), (x + 7, y + d * 18), (x, y + d * 36)], 7, ORG.rim, .7, 1)
            for x, y, w in ((86, Y - 66, 22), (236, Y - 64, 26), (330, Y - 58, 14)): pen.fill(oval(x, y, w, 8, -2), ORG.rim, .85, 2)
            seam(pen, [(350, Y - 100), (338, Y - 40), (336, Y + 30), (346, Y + 100)], 6, 26)
    cl = soften(poly(bow(-196, Y - 86, Y + 86, 22) + bow(-104, Y - 98, Y + 98, 26)[::-1]), 6); solid(pen, cl, CREAM, 20, 5)
    if pen.phase != 'line':
        with pen.clip(cl): seam(pen, bow(-172, Y - 92, Y + 92, 24), 8, 22)
    badge(pen, -90, Y + 4, 48, BROWN, BROWN.mid, .2)
    if pen.phase != 'line':
        for a in (1, -1): q = poly([(-90 - 15, Y + 4 - 15 * a), (-90 + 15, Y + 4 + 15 * a)], False); pen.line(q, LN, 15); pen.line(q, '#ffc62a', 8.5)
    w = box(6, Y - 42, 218, Y + 40, 12); pen.ink(w, LN, 0.1); window(pen, w, CYAN, [(56, 19), (112, 19), (168, 19)]); shine(pen, w, Y - 34, 9, .45)
    hoop(pen, -12, 24, Y - 54, Y + 52, GOLD, 12, lw=IN, open_=False); hoop(pen, 200, 236, Y - 54, Y + 52, GOLD, 12, lw=IN, open_=False)
    # sight
    solid(pen, soften(rpoly([(70, Y - R - 4), (82, Y - 134), (120, Y - 134), (136, Y - R - 4)], 8), 5), GOLD, 8, 4)
    hoop(pen, 388, 440, Y - 104, Y + 104, GOLD, 26, open_=False); mouth(pen, 464, Y, 46, 104, GOLD, wall=.74, dark='#3a1408')
    if loaded:
      with pen.frame((20, 0)):
        nose = curve([(440, Y - 60, 0), (486, Y - 54), (536, Y - 26), (560, Y), (536, Y + 26), (486, Y + 54), (440, Y + 60, 0)]); pen.ink(both(nose, box(478, Y - 90, 600, Y + 90, 0)), LN, LW)
        if pen.phase != 'line': pen.line(nose, LN, IN * 1.6); pen.fill(nose, TEAL.mid); cyl(pen, nose, TEAL, Y - 60, Y + 60); pen.edge(nose, TEAL.dark, -14, -10, 9, .6); pen.fill(oval(500, Y - 26, 22, 7, 18), '#ffffff', .8, 1.5)
        hoop(pen, 438, 474, Y - 64, Y + 64, GOLD, 14, lw=IN)
rocket_launcher.meta = dict(support=(180, -26), muzzle=(584, -150), shell=(-400, -150), exhaust=(-396, -150), hands=2, label='rocket launcher')


def rocket(pen):
    """The projectile. (0, 0) is its middle."""
    for s_ in (-1, 1):
        fin = soften(rpoly([(-104, s_ * 36), (-22, s_ * 36), (-78, s_ * 110), (-160, s_ * 110)], 14), 7); solid(pen, fin, ORG, 12, 5)
        if pen.phase != 'line': bulge(pen, rpoly([(-104, s_ * 60), (-62, s_ * 60), (-92, s_ * 96), (-134, s_ * 96)], 7), ORG, 6)
    cone(pen, -200, -146, 50, 30, 0, GOLD, 12, 8)
    if pen.phase != 'line':
        for y in (-26, 0, 26): pen.line(poly([(-196, y * 1.25), (-150, y * .8)], False), GOLD.dark, 5, .8, .8)
    hoop(pen, -156, -118, -46, 46, TEAL, 12)
    body = hoop_path(-120, 92, -62, 62, 14, 6); pen.ink(body, LN, LW)
    if pen.phase != 'line': pen.fill(body, TEAL.mid); cyl(pen, body, TEAL, -62, 62)
    slots(pen, (32,), -32, 76, 13, TEAL); slots(pen, (32,), 0, 76, 13, TEAL); slots(pen, (32,), 32, 76, 13, TEAL)
    hoop(pen, -122, -86, -66, 66, GOLD, 15)
    badge(pen, -40, 0, 34, GOLD, ORG.mid, .3)
    if pen.phase != 'line': pen.edge(oval(-40, 0, 22, 22), ORG.rim, 4, 5, 2, .8)
    nose = curve([(104, -62, 0), (150, -54), (196, -24), (214, 0), (196, 24), (150, 54), (104, 62, 0), (92, 0)]); pen.ink(nose, LN, LW)
    if pen.phase != 'line': pen.fill(nose, ORG.mid); cyl(pen, nose, ORG, -62, 62); pen.edge(nose, ORG.dark, -12, -9, 9, .7); pen.fill(oval(150, -28, 24, 8, 16), '#fff2dc', .85, 1.6)
    hoop(pen, 82, 122, -66, 66, GOLD, 15); [screw(pen, 96 - 4 * (abs(y) < 5), y, 6.5) for y in (-36, 0, 36)]
rocket.meta = dict(muzzle=(214, 0), exhaust=(-196, 0), hands=0, label='rocket (projectile)', grip=(-150, 0))


GUNS = dict(pistol=pistol, uzi=uzi, smg=smg, assault_rifle=assault_rifle, shotgun=shotgun, sniper_rifle=sniper_rifle, rocket_launcher=rocket_launcher, rocket=rocket)
