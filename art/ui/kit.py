"""Parts the screens are built from: enamel buttons, wooden frames, cream cards, dark meters, and their icons.

Drawn at D px per UI unit (the game's canvas is 640 x 360 units), so shapes can be measured straight off a reference picture
blown up to twice its size. (0, 0) is a piece's top-left. Every shape is lit from the top left, like the toys."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
from ink import *

D = 5.2                     # drawing px per UI unit
LN = '#1c0a09'              # the ink round everything
LW = 13


class Skin:
    """face top and bottom, rim (lit edge), groove (dark line inside), lip top and bottom (the thickness you see below)."""
    def __init__(s, top, bot, rim, groove, lip0, lip1, screw=None): s.top, s.bot, s.rim, s.groove, s.lip0, s.lip1, s.screw = top, bot, rim, groove, lip0, lip1, screw


GOLD = Skin('#ffc02a', '#fb9f0e', '#fff0a0', '#d97a08', '#d2620c', '#7c2606', ('#e8b04a', '#fff3c0', '#7a3c08'))
BLUE = Skin('#2f8ff0', '#1763c9', '#9ad4ff', '#0f4aa0', '#0f489e', '#082560', ('#a9b8c8', '#ffffff', '#24406e'))
GREEN = Skin('#5cc52a', '#2f9a17', '#d4f985', '#237510', '#1f7a12', '#0c4309', ('#9fd36c', '#f0ffd8', '#1c5a0c'))
BROWN = Skin('#a35c2c', '#7a3d1b', '#e2a468', '#54260f', '#56270f', '#2b1007', ('#d9a45c', '#fff0c8', '#4a2008'))
RED = Skin('#ee4a34', '#c42318', '#ffb09a', '#8e130f', '#8e1510', '#4c0708', ('#f0b04a', '#fff3c0', '#6a1a08'))
CREAM = Skin('#fff0d2', '#f5d7a8', '#ffffff', '#d3a56c', '#bd8449', '#6f3f1c', ('#e2b04e', '#fff6d0', '#8a5a18'))
GREY = Skin('#9d948f', '#7b726f', '#cfc7c2', '#5c5452', '#544c4b', '#2c2627', ('#b8b0ac', '#ffffff', '#4a4243'))


def grad_box(pen, path, c0, c1, y0, y1): pen.grad(path, c0, c1, (0, y0), (0, y1))


def screw(pen, x, y, c, r=11):
    b, l, d = c
    pen.fill(oval(x + 1, y + 2.5, r + 2.5, r + 2.5), d, .55, 1.2); pen.fill(oval(x, y, r, r), d); pen.fill(oval(x, y, r - 2, r - 2), b)
    pen.edge(oval(x, y, r - 2, r - 2), l, 3, 3.5, 1, .95); pen.edge(oval(x, y, r - 2, r - 2), d, -2.5, -3, 1.4, .5)
    pen.line(poly([(x - r * .42, y + r * .2), (x + r * .42, y - r * .2)], False), d, 2.6, .8)


def enamel(pen, w, h, r, c, lip=26, groove=26, screws=True, down=False, trim=None):
    """A pressed-metal button: ink, thickness, face, lit rim, an inner groove, screws. `down` is the same one pushed in."""
    m = LW; x0, y0, x1, y1 = m, m, w - m, h - m; push = lip * .66 if down else 0
    body = rbox(x0, y0 + push, x1 - x0, y1 - y0 - push, r); pen.ink(body, LN, LW)
    if pen.phase == 'line': return
    if trim:                # a gold band round the outside
        grad_box(pen, body, trim[0], trim[1], y0, y1); pen.edge(body, trim[2], 5, 6, 1.5, .9)
        x0 += 11; y0 += 11; x1 -= 11; y1 -= 11; r = max(8, r - 11); body = rbox(x0, y0 + push, x1 - x0, y1 - y0 - push, r); pen.line(body, LN, 7); lip = max(8, lip - 6)
    grad_box(pen, body, c.lip0, c.lip1, y1 - lip - r * .5, y1); pen.edge(body, c.rim, 0, -4, 2, .28)
    fy1 = y1 - (lip - push); face = rbox(x0, y0 + push, x1 - x0, fy1 - y0 - push, r); y0 += push
    grad_box(pen, face, c.top, c.bot, y0, fy1)
    with pen.clip(face):
        pen.fill(rbox(x0 - 20, y0 + (fy1 - y0) * .52, x1 - x0 + 40, h, 4), c.bot, .38, 7)
        pen.line(face, c.rim, 13, .5, 2.5); pen.edge(face, c.rim, 2, 9, 1.6, .95); pen.edge(face, c.rim, 9, 2, 2, .7); pen.edge(face, c.groove, -3, -8, 3, .55)
        if groove:
            g = rbox(x0 + groove, y0 + groove * .92, x1 - x0 - 2 * groove, fy1 - y0 - 1.84 * groove, max(6, r - groove * .9))
            pen.line(g, c.groove, 4.2, .75, .6); pen.line(moved(g, 1.5, 3), c.rim, 2.6, .55, .5)
        gl = r * .9 + 12        # two short lights on the shoulder
        pen.brush([(x0 + r * .32, y0 + r * .62), (x0 + r * .52, y0 + r * .30), (x0 + r * .95, y0 + 13)], 9, '#ffffff', .8, .8)
    if screws and c.screw:
        q = groove + 15 if groove else 24; q = max(q, r * .42)
        for x, y in ((x0 + q, y0 + q * .86), (x1 - q, y0 + q * .86), (x0 + q, fy1 - q * .86), (x1 - q, fy1 - q * .86)): screw(pen, x, y, c.screw)


def frame(pen, w, h, r, wood=('#6b4030', '#4c2a20'), inside=('#3f2721', '#2f1b18'), trim=('#c98a4a', '#7a4424'), band=26, stitch=None):
    """A wooden frame round a dark well: the panel behind lists."""
    m = LW; b = rbox(m, m, w - 2 * m, h - 2 * m, r); pen.ink(b, LN, LW)
    if pen.phase == 'line': return
    grad_box(pen, b, trim[0], trim[1], m, h - m); pen.edge(b, '#ffe0a0', 5, 6, 1.4, .8)
    f = rbox(m + 7, m + 7, w - 2 * m - 14, h - 2 * m - 14, r - 6); grad_box(pen, f, wood[0], wood[1], m, h - m); pen.edge(f, trim[0], -4, -5, 2, .35)
    k = m + 7 + band; i = rbox(k, k, w - 2 * k, h - 2 * k, max(8, r - band)); pen.line(i, LN, 7, .8, 1); grad_box(pen, i, inside[0], inside[1], k, h - k); pen.edge(i, '#120807', 5, 9, 6, .7); pen.edge(i, trim[0], -2, -3, 1, .35)
    if stitch:
        s = rbox(m + 7 + band * .5, m + 7 + band * .5, w - 2 * m - 14 - band, h - 2 * m - 14 - band, r - band * .5); dash(pen, s, stitch)


def dash(pen, path, col, w=4, on=15, off=11, a=.9):
    if pen.phase == 'line': return
    pen.c.drawPath(path, skia.Paint(Color4f=hexc(col, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, PathEffect=skia.DashPathEffect.Make([on, off], 0)))


def card(pen, w, h, r, trim=('#ffc53a', '#c46d0c', '#fff0a8'), paper=('#ffefd2', '#f6d6a6'), screws=True, band=17, ink=True, lift=9):
    """A cream card in a gold band."""
    m = LW; b = rbox(m, m, w - 2 * m, h - 2 * m, r); 
    if ink: pen.ink(b, LN, LW)
    if pen.phase == 'line': return
    grad_box(pen, b, trim[0], trim[1], m, h - m); pen.edge(b, trim[2], 4, 6, 1.4, .9); pen.edge(b, blend(trim[1], LN, .5), 0, -lift, 2, .7)
    k = m + band; i = rbox(k, k, w - 2 * k, h - 2 * k - lift * .6, max(6, r - band + 2)); pen.line(i, blend(trim[1], LN, .35), 5, .9); grad_box(pen, i, paper[0], paper[1], k, h - k); pen.edge(i, '#ffffff', 5, 6, 3, .8); pen.edge(i, '#d59d5e', -4, -6, 4, .5)
    if screws:
        for x in (k + 21, w - k - 21):
            for y in ((h - k - 26),): screw(pen, x, y, ('#eab54c', '#fff6d0', '#9a5c10'), 9)


def row(pen, w, h, r, c0, c1, light='#ffffff', dark='#b9814e'):
    """One line of a list: a cream or gold tile, no ink of its own but a dark seat."""
    b = rbox(5, 4, w - 10, h - 11, r); 
    if pen.phase == 'line': return
    pen.fill(moved(b, 0, 5), dark); pen.line(moved(b, 0, 3), '#2a1410', 5, .55, 1.5); pen.fill(moved(b, 0, 5), dark); grad_box(pen, b, c0, c1, 4, h - 7); pen.edge(b, light, 3, 5, 1.5, .8); pen.edge(b, dark, -2, -4, 3, .35)


def slot(pen, w, h, r, c=('#3b211b', '#56342a')):
    """A dark hollow for a number."""
    if pen.phase == 'line': return
    b = rbox(4, 4, w - 8, h - 8, r); pen.fill(moved(b, 0, 2.5), '#ffffff', .35, 1); grad_box(pen, b, c[0], c[1], 4, h - 4); pen.edge(b, '#170a08', 3, 7, 4, .8)


def meter(pen, w, h, r, trim=('#cdbfae', '#7d6f66'), fill_=('#2e2a2c', '#1f1b1e'), a=.93, tw=6.5):
    """The match display's dark plate with a thin moulded edge. Slightly clear, so the room shows."""
    m = 11; b = rbox(m, m, w - 2 * m, h - 2 * m, r); pen.ink(b, LN, 8)
    if pen.phase == 'line': return
    pen.c.save(); pen.c.clipPath(b, True); pen.c.drawColor(0, skia.BlendMode.kClear); pen.c.restore()
    grad_box(pen, b, trim[0], trim[1], m, h - m); pen.edge(b, '#ffffff', 3, 3.5, 1.2, .75)
    i = rbox(m + tw, m + tw, w - 2 * (m + tw), h - 2 * (m + tw), max(4, r - tw)); pen.c.save(); pen.c.clipPath(i, True); pen.c.drawColor(0, skia.BlendMode.kClear); pen.c.restore()
    pen.c.save(); pen.c.saveLayerAlpha(None, int(255 * a)); grad_box(pen, i, fill_[0], fill_[1], m, h - m); pen.c.restore(); pen.c.restore()
    pen.line(i, LN, 4.5, .9); pen.edge(i, '#000000', 3, 6, 4, .45)


def bar(pen, w, h, r, top, mid, low, shine):
    """What fills a meter: a glossy tube."""
    if pen.phase == 'line': return
    b = rbox(3, 3, w - 6, h - 6, r); pen.fill(rbox(0, 0, w, h, r + 3), LN); grad_box(pen, b, top, mid, 3, h * .55)
    with pen.clip(b): pen.fill(rbox(-10, h * .52, w + 20, h, 2), low, .75, 3); pen.fill(rbox(r * .5, h * .16, w - r, h * .16, h * .08), shine, .85, 1.6); pen.fill(rbox(-10, h * .84, w + 20, h, 2), shine, .22, 2)


# --- icons ---------------------------------------------------------------------------------------

CR0, CR1, CRD = '#fffdf6', '#f0dcc0', '#b99a7c'


def glyph(pen, path, c=(CR0, CR1, CRD), lw=11, drop=7):
    """A thick cream sign: ink, a drop of ink below, a lit face."""
    pen.ink(moved(path, 0, drop), LN, lw); pen.ink(path, LN, lw)
    if pen.phase == 'line': return
    b = path.getBounds(); pen.fill(moved(path, 0, drop), LN); grad_box(pen, path, c[0], c[1], b.top(), b.bottom())
    with pen.clip(path): pen.fill(rbox(b.left() - 9, b.top() + b.height() * .55, b.width() + 18, b.height(), 3), c[1], .5, 5)
    pen.edge(path, '#ffffff', 3, 4, 1.2, .9); pen.edge(path, c[2], -3, -5, 2, .75)


def stroke(pts, w, closed=False, smooth_=True):
    """The outline of a fat line through points."""
    s = skia.Path(); src = curve(pts, closed) if smooth_ else poly(pts, closed)
    skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap).getFillPath(src, s); return union(s)


def arc_pts(x, y, r, a0, a1, k=20, ry=None): return [(x + r * math.cos(math.radians(lerp(a0, a1, i / k))), y + (ry or r) * math.sin(math.radians(lerp(a0, a1, i / k)))) for i in range(k + 1)]


def star_path(x, y, R, r=None, n=5, deg=-90, soft=5):
    r = r or R * .50; return soften(rpoly([(x + (R if i % 2 == 0 else r) * math.cos(math.radians(deg + 180 / n * i)), y + (R if i % 2 == 0 else r) * math.sin(math.radians(deg + 180 / n * i))) for i in range(2 * n)], soft), soft * .5)


def gear_path(x, y, R, teeth=8, hole=.36, tooth=.24):
    ps = [oval(x, y, R * (1 - tooth), R * (1 - tooth))]
    for i in range(teeth):
        a = 360 / teeth * i + 11; q = rpoly([(-R * .19, -R), (R * .19, -R), (R * .27, -R * .55), (-R * .27, -R * .55)], R * .06); m = skia.Matrix(); m.setRotate(a, 0, 0); m.postTranslate(x, y); q.transform(m); ps.append(q)
    return cut(union(*ps), oval(x, y, R * hole, R * hole)) if hole else union(*ps)
