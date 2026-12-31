"""Every piece on the screens' sheet: name -> (draw, width, height) in drawing px. FRAMES also say how far in their corners reach,
so the game can stretch the middle."""
from kit import *
from icons import ICONS, S

u = lambda x: round(x * D)


def roomy(f):        # an icon with air round it, for its ink
    def draw(p):
        with p.frame((12, 12)): f(p)
    return draw


FRAMES = {}


def add_(name, fn, w, h, edge): FRAMES['frame/' + name] = (fn, u(w), u(h), edge)


for n, c in dict(gold=GOLD, blue=BLUE, green=GREEN, brown=BROWN, red=RED, cream=CREAM, grey=GREY).items():
    for down in (False, True):
        t = '_down' if down else ''
        trim = ('#ffd24a', '#b9700c', '#fff6b8') if n == 'green' else None
        add_(n + t, lambda p, c=c, d=down, t=trim: enamel(p, u(56), u(40), u(15), c, 22, 0, False, d, t), 56, 40, 19)
        add_(n + '_square' + t, lambda p, c=c, d=down, t=trim: enamel(p, u(40), u(40), u(10.5), c, 20, 0, False, d, t), 40, 40, 15)
        if n in ('gold', 'blue', 'green'): add_(n + '_big' + t, lambda p, c=c, d=down, t=trim: enamel(p, u(96), u(64), u(27), c, 34, 34, True, d, t), 96, 64, 31)
add_('panel', lambda p: frame(p, u(80), u(80), u(17), band=20), 80, 80, 26)
add_('panel_stitched', lambda p: frame(p, u(80), u(80), u(17), ('#b8713c', '#8a4c24'), trim=('#e8a95e', '#8e5228'), band=40, stitch='#f0bd80'), 80, 80, 26)
add_('card', lambda p: card(p, u(80), u(80), u(15)), 80, 80, 24)
add_('row', lambda p: row(p, u(48), u(28), u(7), '#ffeed0', '#fbd9a8'), 48, 28, 10)
add_('row_gold', lambda p: row(p, u(48), u(28), u(7), '#ffd23c', '#ffae14', '#fff8b0', '#c4690a'), 48, 28, 10)
add_('row_dark', lambda p: row(p, u(48), u(28), u(7), '#6e4a3c', '#573629', '#a47a62', '#2e1712'), 48, 28, 10)
add_('slot', lambda p: slot(p, u(30), u(20), u(8)), 30, 20, 9)
add_('title', lambda p: enamel(p, u(64), u(26), u(11), GOLD, 11, 0, False), 64, 26, 13)
add_('title_cream', lambda p: enamel(p, u(64), u(26), u(9), CREAM, 11, 0, False), 64, 26, 12)
add_('meter', lambda p: meter(p, u(48), u(28), u(10)), 48, 28, 13)
add_('meter_gold', lambda p: meter(p, u(48), u(38), u(10), ('#ffd67a', '#a8682a')), 48, 38, 14)
for n, c in dict(green=('#a4e63a', '#6cc41c', '#3f9410', '#eaffb0'), blue=('#5cc8ff', '#1f98f2', '#0f62c4', '#d8f6ff'), red=('#ff7a5a', '#ee3322', '#a8120f', '#ffd0c0'), amber=('#ffd24a', '#ff9d12', '#c45e06', '#fff6c0')).items():
    add_('bar_' + n, lambda p, c=c: bar(p, u(24), u(12), u(4.4), *c), 24, 12, 5.6)
add_('bar_back', lambda p: slot(p, u(24), u(12), u(4.6), ('#0f0c0e', '#241e20')), 24, 12, 5.6)


def ring(p):        # the round frame of a portrait
    m = 13; o = oval(u(26), u(26), u(26) - m, u(26) - m); p.ink(o, LN, 10)
    if p.phase == 'line': return
    grad_box(p, o, '#e8c792', '#7c5228', 0, u(52)); p.edge(o, '#fff4cf', 5, 6, 1.5, .9); i = oval(u(26), u(26), u(26) - m - 13, u(26) - m - 13); p.line(i, LN, 6); grad_box(p, i, '#4c7a8c', '#24404e', 0, u(52)); p.edge(i, '#122028', 6, 12, 8, .8)


def disc(p, top='#4a4144', bot='#2c2528', trim=('#efe6da', '#8a7d74')):     # a round touch button
    c = u(28); o = oval(c, c, c - 13, c - 13); p.ink(o, LN, 9)
    if p.phase == 'line': return
    grad_box(p, o, trim[0], trim[1], 0, 2 * c); p.edge(o, '#ffffff', 4, 5, 1.4, .8); i = oval(c, c, c - 25, c - 25); p.line(i, LN, 5); grad_box(p, i, top, bot, 20, 2 * c - 20); p.edge(i, '#ffffff', 5, 9, 5, .25)
    with p.clip(i): p.fill(oval(c, c * .45, c * .62, c * .3), '#ffffff', .13, 6)


def stick(p):       # the dish a thumb rests in
    c = u(58); r = c - 12
    if p.phase == 'line': return
    p.fill(oval(c, c, r + 4, r + 4), LN, .30, 4); p.fill(oval(c, c, r, r), '#5c5562', .42); p.edge(oval(c, c, r, r), '#000000', 0, 20, 26, .30); p.line(oval(c, c, r - 4, r - 4), '#f5eef2', 7, .85); p.line(oval(c, c, r + 1, r + 1), LN, 5, .5)
    for a in range(4):
        q = soften(rpoly([(c - 19, 56), (c, 34), (c + 19, 56)], 4), 2); m = skia.Matrix(); m.setRotate(90 * a, c, c); q.transform(m); p.fill(q, '#ffffff', .85)


def knob(p, top='#e9dfe6', bot='#a396a4', a=.94):
    c = u(30); r = c - 9
    if p.phase == 'line': return
    p.fill(oval(c, c + 5, r + 2, r + 2), LN, .45, 4); p.fill(oval(c, c, r + 1, r + 1), LN, .7); p.c.saveLayerAlpha(None, int(255 * a)); o = oval(c, c, r - 4, r - 4); grad_box(p, o, top, bot, 0, 2 * c); p.edge(o, '#ffffff', 5, 7, 3, .9); p.edge(o, LN, -5, -9, 9, .35)
    p.fill(oval(c, c, r * .62, r * .62), bot, .5, 5); p.edge(oval(c, c, r * .62, r * .62), '#ffffff', -4, -5, 3, .6); p.c.restore()


ROUND = {'round/ring': (ring, u(52), u(52)), 'round/disc': (disc, u(56), u(56)), 'round/disc_down': (lambda p: disc(p, '#2a2325', '#4a3a30', ('#ffd67a', '#a8682a')), u(56), u(56)), 'round/fire': (lambda p: disc(p, '#f2503a', '#b01e16', ('#ffd67a', '#a8682a')), u(56), u(56)), 'round/fire_down': (lambda p: disc(p, '#a81c14', '#7c100c', ('#ffd67a', '#a8682a')), u(56), u(56)),
         'round/stick': (stick, u(116), u(116)), 'round/knob': (knob, u(60), u(60)), 'round/knob_hot': (lambda p: knob(p, '#ff8a6a', '#d8301e', .98), u(60), u(60))}
PIECES = {**{k: v[:3] for k, v in FRAMES.items()}, **{'icon/' + k: (roomy(f), S + 24, S + 24) for k, f in ICONS.items()}, **ROUND}
