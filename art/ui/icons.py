"""Every sign on a button and every small picture beside a number. Each is drawn in a 150 px square (about 29 units)."""
from kit import *

S = 150; C = S / 2
Y0, Y1, YD = '#ffd84a', '#f79c10', '#a5500a'       # gold signs


def play(p): glyph(p, soften(rpoly([(40, 24), (122, 72), (40, 120)], 14), 6), lw=12)
def skip(p): glyph(p, union(soften(rpoly([(22, 26), (72, 72), (22, 118)], 10), 4), soften(rpoly([(66, 26), (116, 72), (66, 118)], 10), 4), rbox(112, 28, 18, 88, 6)), lw=11)
def gear(p): glyph(p, gear_path(C, 70, 52))
def back(p): glyph(p, soften(union(rpoly([(18, 70), (70, 24), (70, 52), (130, 52), (130, 90), (70, 90), (70, 116)], 9)), 4))
def prev(p): glyph(p, soften(rpoly([(108, 22), (108, 118), (34, 70)], 12), 5), (Y0, Y1, YD))
def next_(p): glyph(p, soften(rpoly([(42, 22), (42, 118), (116, 70)], 12), 5), (Y0, Y1, YD))
def pause(p): glyph(p, union(rbox(36, 22, 30, 98, 9), rbox(84, 22, 30, 98, 9)))
def close(p): glyph(p, union(stroke([(38, 34), (112, 108)], 25, smooth_=False), stroke([(112, 34), (38, 108)], 25, smooth_=False)))
def tick(p): glyph(p, stroke([(30, 72), (60, 102), (120, 36)], 25, smooth_=False))
def home(p):
    h = union(soften(rpoly([(14, 74), (75, 16), (136, 74), (122, 88), (28, 88)], 8), 4), rbox(32, 66, 86, 56, 7)); glyph(p, cut(h, rbox(62, 80, 27, 60, 5)))
def replay(p):
    a = stroke(arc_pts(C, 72, 41, 200, 325), 19); b = stroke(arc_pts(C, 72, 41, 20, 145), 19)
    t1 = soften(rpoly([(88, 58), (132, 66), (128, 20)], 6), 2.5); t2 = soften(rpoly([(62, 86), (18, 78), (22, 124)], 6), 2.5); glyph(p, union(union(a, t1), union(b, t2)), lw=10)
def help_(p): glyph(p, union(stroke([(48, 50), (52, 30), (76, 22), (100, 32), (100, 54), (80, 70), (75, 88)], 23), oval(75, 116, 13.5, 13.5)))
def trophy(p):
    cup = curve([(40, 20, 0), (110, 20, 0), (106, 60), (75, 84), (44, 60)]); ears = cut(union(oval(32, 42, 27, 25), oval(118, 42, 27, 25)), union(oval(26, 41, 11, 11), oval(124, 41, 11, 11)))
    glyph(p, union(union(ears, cup), union(rbox(67, 76, 16, 26, 3), rbox(46, 98, 58, 22, 7))))
def lan(p):         # two phones and the waves between them
    f = union(rbox(12, 46, 36, 66, 8), rbox(102, 46, 36, 66, 8)); f = cut(f, union(rbox(19, 56, 22, 38, 3), rbox(109, 56, 22, 38, 3))); w = union(stroke(arc_pts(75, 88, 17, 215, 325), 11), stroke(arc_pts(75, 88, 36, 222, 318), 11)); glyph(p, union(f, union(w, oval(75, 92, 8, 8))), lw=9)
def lessons(p):     # an open book
    l = curve([(75, 34, 0), (50, 22), (16, 28, 0), (16, 106, 0), (50, 100), (75, 114, 0)]); r = curve([(75, 34, 0), (100, 22), (134, 28, 0), (134, 106, 0), (100, 100), (75, 114, 0)]); glyph(p, union(l, r))
    if p.phase != 'line':
        p.line(poly([(75, 38), (75, 108)], False), CRD, 5)
        for x, y in ((30, 48), (30, 66), (30, 84), (90, 48), (90, 66), (90, 84)): p.line(curve([(x, y), (x + 15, y - 2), (x + 30, y + 3)], False), CRD, 5, .9)
def door(p):
    b = cut(rbox(24, 18, 74, 104, 9), rbox(40, 34, 58, 72, 4)); glyph(p, union(b, soften(rpoly([(66, 60), (98, 60), (98, 40), (138, 70), (98, 100), (98, 80), (66, 80)], 5), 2)), lw=10)
def speaker(p): glyph(p, union(soften(rpoly([(14, 52), (40, 52), (74, 22), (74, 118), (40, 88), (14, 88)], 7), 3), union(stroke(arc_pts(74, 70, 27, -48, 48), 12), stroke(arc_pts(74, 70, 51, -46, 46), 12))), lw=10)
def hand(p):        # a stick and a thumb
    glyph(p, union(oval(75, 74, 52, 48), oval(75, 74, 1, 1)))
    if p.phase != 'line': p.line(oval(75, 74, 37, 34), CRD, 5); p.fill(oval(75, 74, 23, 21), CRD); p.edge(oval(75, 74, 23, 21), '#ffffff', 4, 5, 2, .8)
def screen(p):
    glyph(p, union(rbox(16, 24, 118, 74, 10), rbox(48, 104, 54, 16, 6)))
    if p.phase != 'line': p.fill(rbox(28, 35, 94, 52, 5), '#2c6fb8'); p.edge(rbox(28, 35, 94, 52, 5), '#8fd0ff', 5, 6, 2, .7); p.fill(poly([(40, 80), (66, 52), (82, 68), (96, 56), (114, 80)]), '#bfe6ff')
def eye(p):
    glyph(p, curve([(10, 72, 0), (42, 36), (75, 28), (108, 36), (140, 72, 0), (108, 106), (75, 114), (42, 106)]))
    if p.phase != 'line': p.fill(oval(75, 71, 27, 27), '#2f8ff0'); p.fill(oval(75, 71, 13, 13), LN); p.fill(oval(67, 62, 7, 7), '#ffffff')
def swap(p):
    a = union(rbox(24, 34, 74, 22, 6), soften(rpoly([(86, 14), (132, 45), (86, 76)], 6), 3)); b = union(rbox(52, 84, 74, 22, 6), soften(rpoly([(64, 64), (18, 95), (64, 126)], 6), 3)); glyph(p, union(a, b), lw=9, drop=5)


def reload(p):      # one arrow going round
    a = stroke(arc_pts(C, 74, 41, -40, 235), 20); t = soften(rpoly([(84, 14), (88, 66), (132, 38)], 6), 2.5); m = skia.Matrix(); m.setRotate(24, 106, 40); t.transform(m); glyph(p, union(a, t), lw=10)
def melee(p):       # a toy bat swung through the air
    m = skia.Matrix(); m.setRotate(45, 75, 72); b = union(curve([(66, 104, 0), (60, 40), (60, 8), (75, -6), (90, 8), (90, 40), (84, 104, 0)]), rbox(64, 98, 22, 34, 6), rbox(58, 128, 34, 13, 6)); b.transform(m); glyph(p, b, lw=10)
    q = union(stroke(arc_pts(78, 74, 58, 176, 238), 11), stroke(arc_pts(82, 78, 38, 178, 226), 9)); glyph(p, q, lw=8, drop=5)
def zoom(p): glyph(p, union(cut(oval(64, 60, 46, 46), oval(64, 60, 27, 27)), stroke([(99, 95), (124, 120)], 26, smooth_=False)))
def fire(p):        # a sight
    glyph(p, union(cut(oval(C, 72, 45, 45), oval(C, 72, 29, 29)), oval(C, 72, 10, 10), rbox(68, 8, 14, 36, 5), rbox(68, 100, 14, 36, 5), rbox(11, 65, 36, 14, 5), rbox(103, 65, 36, 14, 5)))
def pick_up(p):     # an open hand under an arrow
    glyph(p, union(soften(rpoly([(60, 10), (90, 10), (90, 42), (112, 42), (75, 82), (38, 42), (60, 42)], 6), 3), soften(rpoly([(14, 78), (34, 78), (44, 98), (106, 98), (116, 78), (136, 78), (124, 126), (26, 126)], 9), 4)), lw=10)
def wrench(p): glyph(p, cut(union(stroke([(46, 46), (108, 108)], 25, smooth_=False), oval(42, 42, 31, 31), oval(110, 110, 21, 21)), union(rpoly([(24, 6), (52, 34), (34, 52), (6, 24)], 3), oval(110, 110, 8, 8))))
def crown(p):
    c = soften(rpoly([(18, 40), (48, 68), (75, 20), (102, 68), (132, 40), (122, 116), (28, 116)], 7), 3); gem(p, c, '#ffe357', '#f79c10', '#a5500a', '#fff8c0')
    if p.phase != 'line':
        p.line(poly([(30, 98), (120, 98)], False), '#a5500a', 5, .8)
        for x, col in ((50, '#e8382c'), (75, '#2f8ff0'), (100, '#e8382c')): p.fill(oval(x, 107, 7, 6), col)


# --- small coloured pictures ---------------------------------------------------------------------

def gem(p, path, top, bot, dark, light, lw=9, sh=10):
    p.ink(path, LN, lw)
    if p.phase == 'line': return
    b = path.getBounds(); grad_box(p, path, top, bot, b.top(), b.bottom()); p.edge(path, dark, -sh * .7, -sh, sh * .6, .75); p.edge(path, light, sh * .5, sh * .6, 2, .75)


def heart(p):
    h = curve([(75, 126, 0), (24, 78), (22, 40), (48, 24), (75, 46, 0), (102, 24), (128, 40), (126, 78)]); gem(p, h, '#ff5a50', '#e0201c', '#8e0c12', '#ffb0a0')
    if p.phase != 'line': p.brush([(36, 60), (38, 44), (54, 36)], 13, '#ffffff', .85, .8)
def bolt(p):
    b = soften(rpoly([(66, 16), (112, 14), (92, 54), (122, 54), (52, 134), (68, 80), (34, 80)], 5), 2.5); gem(p, b, '#5cd2ff', '#1690ee', '#0a4aa6', '#d8f6ff')
    if p.phase != 'line': p.brush([(62, 62), (72, 28), (84, 24)], 9, '#ffffff', .8, .8)
def star(p):
    s = star_path(75, 76, 62, 33, soft=9); gem(p, s, '#ffe357', '#ffac12', '#c4660a', '#fff8c0', sh=9)
    if p.phase != 'line': p.brush([(52, 64), (62, 58), (72, 36)], 9, '#ffffff', .75, .8)
def infinity(p):
    pts = []
    for i in range(48):
        t = TAU_ * i / 48; q = 1 + math.sin(t) ** 2; pts.append((75 + 58 * math.cos(t) / q, 75 + 74 * math.sin(t) * math.cos(t) / q))
    gem(p, stroke(pts, 21, True), '#c8ff6a', '#5cc52a', '#1f7a12', '#f4ffd8', lw=11, sh=6)
TAU_ = 2 * math.pi
def stopwatch(p):
    k = union(rbox(64, 6, 22, 24, 5), moved(rbox(112, 24, 18, 17, 5), 0, 0)); gem(p, k, '#ffd257', '#c8780c', '#7a3c06', '#fff0b0', sh=5); c = oval(75, 82, 52, 52); gem(p, c, '#ffca3e', '#d98309', '#8e4a06', '#fff3b8', sh=8)
    if p.phase == 'line': return
    f = oval(75, 82, 37, 37); p.line(f, '#5e2c06', 6); grad_box(p, f, '#fffaf0', '#ead8c0', 45, 120)
    for a in range(0, 360, 90): p.line(poly([(75 + 28 * math.cos(math.radians(a)), 82 + 28 * math.sin(math.radians(a))), (75 + 32 * math.cos(math.radians(a)), 82 + 32 * math.sin(math.radians(a)))], False), LN, 5)
    p.line(poly([(75, 60), (75, 84), (93, 90)], False), LN, 7); p.fill(oval(75, 83, 6, 6), '#d92f22')
def ammo(p):
    for x, y in ((34, 14), (73, 6), (112, 14)):
        b = union(curve([(x - 17, y + 52, 0), (x - 14, y + 20), (x, y, 0), (x + 14, y + 20), (x + 17, y + 52, 0)]), rbox(x - 18, y + 46, 36, 70, 6)); gem(p, b, '#ffd04a', '#e07f0a', '#8a3c06', '#fff2b0', sh=7)
        if p.phase != 'line': p.line(poly([(x - 17, y + 52), (x + 17, y + 52)], False), '#7a3406', 5); p.line(poly([(x - 17, y + 104), (x + 17, y + 104)], False), '#7a3406', 5); p.brush([(x - 7, y + 60), (x - 8, y + 80), (x - 7, y + 98)], 7, '#fff8d0', .9, .8)
def cell(p):        # the battery, standing
    n = rbox(58, 8, 34, 20, 5); gem(p, n, '#f4f0ec', '#9b918e', '#5c5250', '#ffffff', sh=4); b = rbox(34, 22, 82, 112, 14); gem(p, b, '#ffc23a', '#e88a0c', '#8a4406', '#fff0b0', sh=12)
    if p.phase == 'line': return
    with p.clip(b): p.grad(rbox(20, 66, 110, 80, 0), '#2a74e8', '#0f3a98', (0, 66), (0, 134)); p.fill(rbox(20, 62, 110, 6, 0), LN); p.fill(rbox(45, 20, 11, 120, 5), '#ffffff', .5, 3); p.fill(rbox(100, 20, 20, 120, 0), '#0a0a3a', .3, 5)
    p.line(b, LN, 0.1); l = soften(rpoly([(76, 74), (94, 74), (84, 92), (96, 92), (66, 124), (73, 101), (58, 101)], 3), 1.5); p.ink(l, LN, 5); p.fill(l, '#ffe04a')
def burst(p):       # a toy popped
    s = star_path(75, 75, 66, 36, 9, soft=5); gem(p, s, '#fff3c8', '#ffc93a', '#e07a10', '#ffffff', sh=8)
    if p.phase != 'line': q = star_path(75, 75, 38, 22, 7, 10, 4); p.fill(q, '#ff5a3a'); p.edge(q, '#ffb890', 3, 4, 2, .7)
def bot(p):
    gem(p, union(rbox(69, 8, 12, 24, 3), oval(75, 12, 12, 12)), '#ff5a50', '#c8201c', '#7a0c10', '#ffc0b0', sh=5); gem(p, union(rbox(12, 58, 22, 40, 8), rbox(116, 58, 22, 40, 8)), '#ffc93a', '#d9820a', '#7a3c06', '#fff0b0', sh=5); h = rbox(24, 30, 102, 96, 28); gem(p, h, '#f6f1ec', '#aaa19e', '#6c6260', '#ffffff', sh=10)
    if p.phase == 'line': return
    v = rbox(38, 48, 74, 58, 16); p.fill(v, LN); p.edge(v, '#24385e', -5, -6, 3, .9); w = '#35dcff'
    for x in (58, 92): p.line(poly(arc_pts(x, 76, 9, 200, 340), False), w, 7)
    p.line(poly(arc_pts(75, 80, 15, 35, 145), False), w, 6)


def medal(p, top, bot, dark, light):
    b = union(oval(75, 80, 50, 50), *[star_part(a) for a in (-90, -38, -142)]); gem(p, b, top, bot, dark, light, sh=9)
    if p.phase == 'line': return
    i = oval(75, 80, 37, 37); p.line(i, dark, 5, .8); p.fill(i, blend(bot, dark, .25)); p.edge(i, dark, 4, 6, 3, .8); p.edge(i, light, -3, -4, 2, .6)
def star_part(a): m = skia.Matrix(); m.setRotate(a + 90, 75, 80); q = soften(rpoly([(52, 38), (75, 10), (98, 38)], 5), 2); q.transform(m); return q
def medal1(p): medal(p, '#ffe056', '#f59a0c', '#9a4c06', '#fff8c0')
def medal2(p): medal(p, '#e6ecf6', '#8f9ab0', '#4c5670', '#ffffff')
def medal3(p): medal(p, '#ff9c52', '#cc5414', '#722406', '#ffd8b0')
def medal0(p):
    if p.phase != 'line': o = oval(75, 80, 46, 46); p.fill(o, '#e3b98a'); p.edge(o, '#b98451', 4, 6, 3, .7); p.edge(o, '#fff3dc', -3, -4, 2, .8)


def leaf(p, x, y, deg, k=1.0):
    m = skia.Matrix(); m.setRotate(deg, 0, 0); m.postScale(k, k); m.postTranslate(x, y); q = curve([(0, 0, 0), (-15, -22), (-9, -48), (0, -58, 0), (13, -44), (13, -18)]); q.transform(m); gem(p, q, '#ffd94a', '#f09a10', '#a8560a', '#fff6b8', lw=7, sh=6)
    if p.phase != 'line': v = poly([(1, -8), (1, -44)], False); v.transform(m); p.line(v, '#b8650c', 3.2, .8)
def sprig(p):       # half a laurel, for the left of a title
    st = [(118, 132), (84, 116), (62, 86), (58, 52)]; ls = [(104, 126, -112), (92, 120, -30), (72, 100, -98), (68, 90, -4), (56, 66, -72), (60, 62, 26), (56, 44, -26)]
    def both_():
        for q in ls: leaf(p, *q, .84)
    p.line(curve(st, False), LN, 16) if p.phase != 'fill' else None; both_()
def spark(p):       # three short rays, for beside a big button
    for x, y, d, l in ((104, 30, 128, 56), (92, 76, 97, 58), (100, 122, 66, 54)):
        a, b = math.cos(math.radians(d + 90)), math.sin(math.radians(d + 90)); q = lambda t, s: (x - 30 + a * t - b * s, y + b * t + a * s); r = soften(rpoly([q(-l / 2, -7), q(l / 2, -13), q(l / 2, 13), q(-l / 2, 7)], 7), 3); gem(p, r, '#ffee5c', '#ffc414', '#d98308', '#ffffd0', lw=0.1, sh=6)
def arrow_up(p): gem(p, soften(rpoly([(75, 14), (128, 74), (98, 74), (98, 130), (52, 130), (52, 74), (22, 74)], 9), 4), '#ffe357', '#ffa40e', '#b8580a', '#fff8c0', lw=11)
def tick_badge(p):
    gem(p, oval(75, 75, 56, 56), '#ffd94a', '#f79c10', '#a5500a', '#fff6b8')
    if p.phase != 'line': p.line(poly([(48, 76), (68, 97), (104, 54)], False), LN, 17)


ICONS = dict(play=play, skip=skip, gear=gear, back=back, prev=prev, next=next_, pause=pause, close=close, tick=tick, home=home, replay=replay, help=help_, trophy=trophy, lan=lan, lessons=lessons, door=door, speaker=speaker,
             hand=hand, screen=screen, eye=eye, swap=swap, heart=heart, bolt=bolt, star=star, infinity=infinity, stopwatch=stopwatch, ammo=ammo, cell=cell, burst=burst, bot=bot, medal1=medal1, medal2=medal2, medal3=medal3, medal0=medal0,
             sprig=sprig, spark=spark, arrow_up=arrow_up, tick_badge=tick_badge, reload=reload, melee=melee, zoom=zoom, fire=fire, pick_up=pick_up, wrench=wrench, crown=crown)
