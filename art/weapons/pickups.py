"""Packs on the floor: the soldier's battery pack and first-aid case from his loadout sheet, and an ammo crate.
(0, 0) is the floor contact, in the middle."""
from kit import *
from throwables import neck

PG = [(0, '#c0700a'), (.05, '#ffe08a'), (.14, '#f2a516'), (.3, '#f7ae1c'), (.42, '#ffd35c'), (.55, '#f0a012'), (.85, '#c8760a'), (1, '#8a4a06')]
PB = [(0, '#0c2a78'), (.05, '#5f8cf0'), (.14, '#1c50c4'), (.34, '#1a4cbc'), (.44, '#3a72e4'), (.58, '#1642a8'), (.85, '#0c2a7c'), (1, '#081a50')]


def arc(x, y, r, e): return [(x + r * math.cos(math.radians(t)), y + e * math.sin(math.radians(t))) for t in range(180, -1, -10)]


def cell(pen, x0, x1):
    """One battery, standing. y runs from the cap (-250) to the floor (0)."""
    x, r, e = (x0 + x1) / 2, (x1 - x0) / 2, 17
    def tube(a, b):
        p = skia.Path(); k = e * 1.3; p.moveTo(x - r, a); p.lineTo(x - r, b); p.cubicTo(x - r, b + k, x + r, b + k, x + r, b); p.lineTo(x + r, a); p.cubicTo(x + r, a - k, x - r, a - k, x - r, a); p.close(); return p
    T, B = -233, -14
    pen.ink(tube(T, B), LN, LW)
    if pen.phase != 'line':
        bars(pen, tube(-34, B), M_GREY, x - r, x + r); bars(pen, tube(-165, -36), PB, x - r, x + r); bars(pen, tube(T, -161), PG, x - r, x + r)
        for y in (-161, -34): pen.line(poly(arc(x, y, r, e), False), LN, 5)
        pen.fill(oval(x, T, r, e), '#ffc22e'); pen.line(poly(arc(x, T, r - 2, e), False), '#fff0a8', 3.4, .95, .5)
        pen.fill(oval(x, T + 1, r * .7, e * .68), '#b06a10', .8, 1); pen.fill(oval(x, T, r * .66, e * .6), '#b9b2ae')
    neck(pen, x, T - 21, 50, 19, STEEL, e=7)


def battery_pack(pen):
    cell(pen, -103, -5); cell(pen, 3, 103)
    st = poly(arc(0, -134, 112, 16) + arc(0, -84, 112, 16)[::-1]); solid(pen, soften(st, 5), GUN, 12, 4)
    pl = soften(rpoly([(-34, -122), (-28, -142), (26, -164), (34, -156), (36, -78), (28, -68), (-22, -48), (-32, -54)], 7), 4); solid(pen, pl, GUN, 13, 4)
    bolt(pen, 1, -106, .98, deg=6)


def health_pack(pen):
    # handle
    with pen.frame((0, -16)): _handle(pen)
    case_(pen)


def _handle(pen):
    a, b = curve([(-84, -214, 0), (-82, -248), (-66, -268), (-48, -276, 0), (-34, -254, 0), (-46, -244), (-50, -228), (-46, -212, 0)]), curve([(84, -214, 0), (82, -248), (66, -268), (48, -276, 0), (34, -254, 0), (46, -244), (50, -228), (46, -212, 0)])
    bar = curve([(-58, -270, 0), (-30, -280), (0, -283), (30, -280), (58, -270, 0), (46, -246, 0), (22, -252), (0, -253), (-22, -252), (-46, -246, 0)]); solid(pen, a, GOLD, 9, 3.5); solid(pen, b, GOLD, 9, 3.5); solid(pen, bar, BROWN, 11, 4)
    for x in (-68, 68): solid(pen, soften(rpoly([(x - 24, -222), (x + 24, -222), (x + 30, -196), (x - 30, -196)], 6), 4), GOLD, 7, 3)


def case_(pen):
    case = soften(rpoly([(-122, -226), (122, -226), (156, -196), (164, -140), (164, -42), (140, -6), (110, 0), (-110, 0), (-140, -6), (-164, -42), (-164, -140), (-156, -196)], 22), 8)
    solid(pen, case, CREAM, 24, 6)
    if pen.phase != 'line':
        with pen.clip(case): pen.fill(rbox(-130, -222, 260, 26, 8), CREAM.dark, .55, 7); pen.fill(rbox(-116, -196, 232, 14, 6), '#ffffff', .8, 4)
        f = rpoly([(-94, -196), (94, -196), (112, -146), (112, -96), (92, -66), (-92, -66), (-112, -96), (-112, -146)], 12); pen.line(f, CREAM.dark, 5, .8, .6); pen.line(moved(f, 2, 2.5), '#ffffff', 2.5, .8)
    for s_ in (-1, 1):
        q = lambda pts, r=12: soften(rpoly([(x * s_, y) for x, y in pts], r), 6)
        solid(pen, q([(88, -232), (134, -230), (166, -198), (168, -134), (134, -128), (112, -146), (110, -172), (86, -196)]), OLIVE, 17, 5)
    base = soften(rpoly([(-168, -92), (-150, -88), (-124, -62), (124, -62), (150, -88), (168, -92), (168, -42), (142, -4), (112, 2), (-112, 2), (-142, -4), (-168, -42)], 12), 6); solid(pen, base, OLIVE, 17, 5)
    for x in (-92, 92):
        solid(pen, soften(rpoly([(x - 26, -90), (x + 26, -90), (x + 26, -18), (x - 26, -18)], 9), 4), GOLD, 11, 4.5)
        if pen.phase != 'line': pen.fill(rbox(x - 13, -68, 26, 28, 6), LN); pen.fill(rbox(x - 9, -64, 18, 20, 4), BROWN.mid); pen.edge(rbox(x - 9, -64, 18, 20, 4), BROWN.rim, 2, 2, 1, .7)
    if pen.phase != 'line':
        c = soften(union(rbox(-20, -182, 40, 104, 6), rbox(-52, -150, 104, 40, 6)), 3); pen.line(c, '#6a0c0a', 7); pen.fill(c, '#e8231a'); pen.edge(c, '#a80f0c', -4, -6, 4, .8); pen.edge(c, '#ff7a66', 2.5, 3, 1.2, .9)


def ammo(pen):
    # handle, body, lid
    h = cut(soften(rpoly([(-76, -200), (-62, -262), (62, -262), (76, -200)], 22), 9), soften(rpoly([(-50, -190), (-42, -238), (42, -238), (50, -190)], 11), 5)); solid(pen, h, BROWN, 9, 4)
    bd = soften(rpoly([(-146, -140), (146, -140), (152, -10), (130, 0), (-130, 0), (-152, -10)], 14), 7); solid(pen, bd, OLIVE, 22, 5)
    if pen.phase != 'line':
        for x in (-116, -92, 92, 116): dent(pen, rbox(x - 7, -106, 14, 62, 7), OLIVE)
    lid = soften(rpoly([(-130, -210), (130, -210), (164, -172), (164, -136), (150, -128), (-150, -128), (-164, -136), (-164, -172)], 12), 6); solid(pen, lid, ORG, 14, 5)
    if pen.phase != 'line':
        with pen.clip(lid):
            top = poly([(-130, -214), (130, -214), (170, -168), (-170, -168)]); pen.fill(top, '#f6a02a', .85); pen.line(poly([(-168, -167), (168, -167)], False), ORG.dark, 4, .8); pen.line(poly([(-164, -163), (164, -163)], False), ORG.rim, 3, .8)
        for x in (-104, -36, 36, 104): q = rpoly([(x * .92 - 7, -203), (x * .92 + 9, -203), (x + 7, -176), (x - 13, -176)], 5); pen.fill(moved(q, 3, 3), ORG.dark, .8, 1); pen.fill(q, '#ffbe52'); pen.edge(q, '#ffe6a8', 2, 2, .8, .8)
    for s_ in (-1, 1): solid(pen, soften(rpoly([(s_ * 90, -4 - 52), (s_ * 156, -4 - 66), (s_ * 160, -14), (s_ * 138, 4), (s_ * 84, 4), (s_ * 82, -40)], 13), 6), OLIVE, 13, 5)
    w = box(-66, -114, 66, -22, 16)
    if pen.phase != 'line':
        pen.line(w, LN, IN * 1.8); pen.fill(w, '#1f2a0c'); pen.edge(w, '#0a0e04', 5, 7, 5, .8); pen.line(moved(w, 1.5, 3), OLIVE.light, 2.2, .6)
        for x in (-38, 0, 38):          # gold and fat, like the crate in the pickup picture
            b = rbox(x - 14, -68, 28, 38, 3); n = curve([(x - 11, -66, 0), (x - 10, -84), (x - 4, -99), (x, -104, 0), (x + 4, -99), (x + 10, -84), (x + 11, -66, 0)])
            pen.line(union(b, n), LN, 7); bars(pen, n, PG, x - 11, x + 11); pen.fill(oval(x - 4, -82, 2.4, 9, 6), '#fff6c8', .95, .8); bars(pen, b, PG, x - 14, x + 14)
            for y in (-66, -38): pen.line(poly([(x - 14, y), (x + 14, y)], False), '#7a4006', 3.4, .9)
    for x in (-100, 100): solid(pen, soften(rpoly([(x - 21, -178), (x + 21, -178), (x + 21, -120), (x + 12, -110), (x - 12, -110), (x - 21, -120)], 8), 4), GOLD, 9, 4); screw(pen, x, -130, 7)


PICKUPS = dict(battery_pack=battery_pack, health_pack=health_pack, ammo=ammo)
