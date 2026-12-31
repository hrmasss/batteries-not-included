"""Things you throw. Frag is the soldier's grenade, proximity the heroine's, EMP the robot's, gas the monster's.
Numbers are measured on the loadout sheets; (0, 0) is the middle of the ball."""
from kit import *

SLATE = Mat(LN, '#2f4560', '#5d7e9a', '#85a4b8', '#cfe2e8')


def ball(pen, r, m, shade=30):
    p = oval(0, 0, r, r); pen.ink(p, m.line, LW)
    if pen.phase != 'line':
        pen.fill(p, m.mid)
        with pen.clip(p): pen.glow(-r * .35, -r * .45, r * .95, r * .8, m.light, .95)
        pen.edge(p, m.dark, -shade, -shade, shade * .7, .95); pen.edge(p, m.dark, -6, -8, 6, .4); pen.edge(p, m.rim, 5, 4, 1.6, .75)
    return p


def pin(pen, x, y, rx, ry, deg=0, w=11, m=GOLD):
    """A pull ring."""
    o = cut(oval(x, y, rx, ry, deg), oval(x, y, rx - w, ry - w, deg)); pen.ink(o, m.line, LW)
    if pen.phase != 'line': pen.fill(o, m.mid); pen.edge(o, m.dark, -3.5, -4.5, 3, .9); pen.edge(o, m.rim, 2.4, 3, 1, .95)


def neck(pen, x, y, w, h, m, lw=LW, e=7):
    """A short collar standing on the ball."""
    p = soften(poly([(x - w / 2 + w * .06, y)] + [(x + w / 2 * math.cos(math.radians(t)) * .96, y - e * math.sin(math.radians(t))) for t in range(180, -1, -12)] + [(x + w / 2, y + h)] + [(x + w / 2 * math.cos(math.radians(t)), y + h + e * math.sin(math.radians(t))) for t in range(0, 181, 12)]), 3)
    pen.ink(p, m.line, lw)
    if pen.phase == 'line': return
    bars(pen, p, [(0, m.dark), (.08, m.light), (.2, m.mid), (.3, m.rim), (.42, m.light), (.6, m.mid), (.85, m.dark), (1, blend(m.dark, m.line, .4))], x - w / 2, x + w / 2)
    pen.fill(oval(x, y + 1, w / 2 * .9, e * .8), m.light, .9); pen.edge(p, m.rim, 0, 3, 1, .8); pen.edge(p, m.dark, 0, -6, 4, .6)


def frag(pen):
    body = ball(pen, 100, OLIVE)
    if pen.phase != 'line':
        with pen.clip(body):
            g = OLIVE; L = blend(g.dark, g.line, .5)
            for q in ([(-55, 10), (-52, 62), (-20, 110)], [(94, -6), (62, 26), (44, 66), (14, 104)], [(4, -62), (-22, -28), (-34, -16)]): pen.line(curve(q, False), L, 4.5); pen.line(moved(curve(q, False), 3, 1), g.light, 2, .7)
            st = curve([(-32, 6, 0), (28, -4), (88, -36, 0), (92, 6, 0), (30, 32), (-56, 46, 0)]); pen.fill(moved(st, 0, 4), g.dark, .8, 2); pen.fill(st, '#f8ab10'); pen.edge(st, '#c26d05', -5, -8, 7, .7); pen.edge(st, '#ffd65c', 3, 4, 1.5, .8); pen.line(st, L, 2.6, .8)
        for q in (rpoly([(-50, -78), (-4, -58), (-28, -14), (-40, -12), (-72, -28)], 9), curve([(-92, -14, 0), (-58, 8, 0), (-57, 40), (-48, 78, 0), (-78, 62), (-99, 14)])): 
            q = both(q, oval(0, 0, 97, 97)); pen.fill(moved(q, 4, 5), OLIVE.dark, .8, 2.5); pen.line(q, blend(OLIVE.dark, LN, .5), 6); pen.fill(q, OLIVE.light); pen.edge(q, OLIVE.mid, -9, -14, 12, .95); pen.edge(q, OLIVE.rim, 3, 4, 1.3, .9)
        for x, y, r in ((20, -36, 13), (-72, -62, 9), (-3, 76, 14), (75, 45, 12)): d = oval(x, y, r, r); pen.fill(oval(x + 2, y + 3, r + 4, r + 4), OLIVE.dark, .9, 1.5); pen.fill(d, OLIVE.light); pen.edge(d, OLIVE.mid, -5, -6, 4, .9); pen.fill(oval(x - r * .25, y - r * .3, r * .5, r * .42), '#d3dc62', .95, 2)
    neck(pen, 0, -98, 88, 30, OLIVE, e=9)
    pin(pen, 84, -80, 37, 41, -20, 12)
    b = soften(rpoly([(-16, -116), (-16, -138), (30, -138), (38, -116), (36, -94), (-14, -96)], 6), 3); solid(pen, b, STEEL, 9, 3)
    lv = soften(rpoly([(28, -148), (74, -138), (86, -122), (84, -106), (74, -98), (62, -114), (34, -110)], 7), 4); solid(pen, lv, STEEL, 9, 3.5)
    c = soften(union(oval(4, -128, 23, 25), rpoly([(4, -153), (34, -160), (52, -148), (52, -112), (6, -103)], 8)), 3); solid(pen, c, STEEL, 9, 3.5)
    if pen.phase != 'line': pen.line(oval(4, -128, 23, 25), STEEL.dark, 2.5, .6); pen.fill(oval(4, -127, 12.5, 15), LN); pen.fill(oval(4.5, -127, 8.5, 11), '#ec8f16'); pen.fill(oval(3, -130, 4, 5), '#ffc95a', .9, 1)


def proximity(pen):
    body = ball(pen, 82, PINK, 26)
    if pen.phase != 'line':
        with pen.clip(body):
            for q in ([(-84, -40, 0), (-40, -34, 0), (-26, -56), (-32, -92, 0), (-90, -92, 0)], [(38, -86, 0), (44, -56), (70, -28, 0), (90, -32, 0), (90, -92, 0)], [(-90, 4, 0), (-58, 16), (-32, 44, 0), (-38, 92, 0), (-92, 92, 0)], [(90, 2, 0), (62, 34), (24, 52, 0), (12, 90, 0), (90, 92, 0)]):
                p = curve(q); pen.line(p, LN, IN * 1.5); pen.fill(p, VIO.mid); pen.edge(p, VIO.dark, -7, -8, 8, .9); pen.edge(both(p, body), VIO.rim, 3, 4, 1.4, .9)
            pen.edge(body, '#c65ae0', -4, -3, 2.5, .8)
            pen.brush([(-40, -26), (-26, -50), (-2, -64)], 7, PINK.rim, .8, 1); pen.fill(oval(-26, -58, 13, 8, -30), '#ffffff', .75, 3)
    neck(pen, 0, -108, 62, 27, STEEL)
    for q in ([(-93, -38), (-34, -14), (-36, 13), (-95, -10)], [(48, -10), (92, -28), (92, 8), (46, 18)]): 
        p = soften(rpoly(q, 5), 3); solid(pen, p, GOLD, 9, 4)
    pen.ink(oval(6, 2, 31, 33), LN, 3)
    if pen.phase != 'line': o = oval(6, 2, 32, 34); pen.fill(o, LN); pen.fill(oval(6, 2, 27, 29), '#8a1c86'); pen.edge(oval(6, 2, 27, 29), '#d85ad0', -3, -4, 2, .9); lens(pen, 6, 2, 21, ROSE)
    pin(pen, 74, -110, 41, 33, 38, 9); q = soften(rpoly([(-22, -116), (-6, -126), (26, -122), (40, -112), (34, -101), (14, -106), (-10, -108)], 6), 4); solid(pen, q, GOLD, 6, 3)


def gear(r, n=8, tooth=.27):
    p = []
    for i in range(n):
        a = 360 / n * i
        for da, k in ((-15, 1 - tooth), (-10, 1), (10, 1), (15, 1 - tooth)): t = math.radians(a + da); p.append((r * k * math.sin(t), -r * k * math.cos(t)))
    return rpoly(p, 3)


def emp(pen):
    # wind-up key
    st = rpoly([(10, -128), (32, -124), (24, -88), (2, -92)], 4); solid(pen, st, GOLD, 6, 3)
    k = cut(soften(union(oval(-9, -146, 30, 29), oval(63, -141, 31, 30), rpoly([(4, -160), (46, -156), (46, -126), (4, -122)], 5)), 6), union(oval(-8, -146, 15.5, 14.5), oval(62, -141, 16, 15))); solid(pen, k, GOLD, 8, 4)
    body = ball(pen, 88, SLATE, 26)
    if pen.phase != 'line':
        pen.fill(oval(-34, -56, 20, 12, -32), '#f2fbff', .75, 5)
        for x, y in ((-62, -60), (62, -60), (-62, 54), (62, 54)): screw(pen, x, y, 6.5, STEEL)
    neck(pen, 5, -98, 70, 20, ORG, e=6)
    for s_ in (-1, 1): 
        e = oval(s_ * 88, -8, 17, 32); pen.ink(e, LN, LW)
        if pen.phase != 'line': pen.fill(e, ORG.mid); pen.edge(e, ORG.dark, -5, -8, 5, .9); pen.edge(e, ORG.rim, 3, 4, 1.4, .9); i = oval(s_ * 93, -8, 9, 16); pen.line(i, LN, 5); pen.fill(i, '#12b5e8'); pen.fill(oval(s_ * 93 - 1, -12, 4.5, 8), '#d8ffff', .95, 1.5)
    if pen.phase == 'line': return
    d = oval(0, 0, 54, 54); pen.fill(oval(0, 0, 58.5, 58.5), LN); pen.fill(d, ORG.mid); pen.edge(d, ORG.dark, -7, -9, 8, .9); pen.edge(d, ORG.rim, 3, 4, 1.4, .8)
    g = gear(45); pen.line(g, LN, 9); pen.fill(g, GOLD.mid); pen.edge(g, GOLD.dark, -4, -5, 3, .85); pen.edge(g, GOLD.rim, 3, 3.5, 1, .9)
    pen.fill(oval(0, 0, 24, 24), LN); pen.fill(oval(0, 0, 19.5, 19.5), CYAN[0]); pen.glow(0, 0, 21, 21, CYAN[1], 1); bolt(pen, 0, 0, .36, glow=CYAN)


def gas(pen):
    """The goo grenade, all greens: slime running down a ball of green gas, under a purple cap."""
    G = Mat(LN, '#2f8f1c', '#8fdc1e', '#c6f23e', '#f4ffb4'); r = 93
    bump = [(-88, -6, 22, 32, 8), (87, -30, 20, 30, -10)]
    body = soften(union(oval(0, 0, r, r), *[oval(*b) for b in bump]), 6); pen.ink(body, LN, LW)
    if pen.phase != 'line':
        pen.fill(body, '#17a062')
        with pen.clip(body):
            pen.glow(10, 40, 100, 70, '#3fd46a', .9); pen.fill(oval(60, 70, 70, 50, -30), '#0c6a68', .75, 16)
            for x, y, q in ((-28, 62, 12), (14, 78, 8), (46, 52, 14), (66, 14, 7), (-60, 44, 7), (4, 44, 6)): pen.fill(oval(x, y, q, q), '#a8ffb8', .28); pen.line(oval(x, y, q, q), '#c8ffcc', 2.4, .85); pen.fill(oval(x - q * .3, y - q * .35, q * .3, q * .24), '#ffffff', .95)
            goo = curve([(-130, -110, 0), (130, -110, 0), (130, -30, 0), (100, 0), (84, 12), (72, -4), (60, -20), (46, -8), (40, 22), (24, 38), (8, 24), (2, 0), (-12, -10), (-26, 6), (-30, 40), (-46, 54), (-60, 38), (-62, 14), (-74, 8), (-84, 26), (-98, 34), (-130, 10, 0)])
            pen.fill(moved(goo, 4, 9), '#0a5a40', .6, 5); pen.line(goo, '#2a7a14', 4.5, .9); pen.fill(goo, G.mid); pen.edge(goo, G.dark, -7, -15, 10, .75); pen.edge(goo, G.rim, 4, 6, 2.5, .7); pen.glow(-30, -52, 60, 34, '#f0f24a', .95); pen.glow(50, -50, 34, 24, '#d8f848', .8)
            for x, y, a, b, d in ((-46, -44, 17, 9, -28), (-47, 34, 5, 9, 0), (24, 20, 4.5, 8, 0), (62, -48, 10, 5, 24), (-90, -14, 6, 12, 10), (-18, -58, 6, 4, 0)): pen.fill(oval(x, y, a, b, d), '#ffffff', .92, 1.6)
            pen.edge(body, '#07453a', -9, -12, 10, .6); pen.edge(body, G.rim, 3, 4, 1.4, .6)
    pin(pen, -54, -128, 44, 38, 24, 11); neck(pen, 0, -112, 88, 33, VIO, e=8)
    c = cut(oval(4, -118, 34, 11), oval(4, -120, 21, 4)); solid(pen, c, GOLD, 4, 2)


THROWABLES = dict(frag_grenade=frag, gas_grenade=gas, proximity_grenade=proximity, emp_grenade=emp)
for f, n in ((frag, 'frag grenade'), (gas, 'gas grenade'), (proximity, 'proximity grenade'), (emp, 'EMP grenade')): f.meta = dict(muzzle=(0, 0), hands=1, label=n)
