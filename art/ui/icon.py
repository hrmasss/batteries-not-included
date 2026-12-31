"""The launcher icon: the soldier's face over a sunburst, batteries on the back. Writes platform/android/ and
assets/ui/icon.png (the window's icon, and the picture for a store or a releases page).

python icon.py            all of them
python icon.py look.png   how phones cut it: circle, squircle, square, one colour, and small"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../cast')
import numpy as np
from look import *
OUT, UI = (os.path.normpath(HERE + p) for p in ('/../../platform/android/', '/../../assets/ui/'))
SM = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
N = 432                # an adaptive layer: 108 dp at 4 px; a phone shows the middle 72 dp, and surely the middle 66 dp circle
BUST = (112, -34, 800, 800)       # what of the drawn soldier shows, author px
AT = (76, 74, 296)     # left, top and side of that square on the layer


def rays(c, n=N):
    c.drawRect(skia.Rect.MakeWH(n, n), skia.Paint(Shader=skia.GradientShader.MakeRadial((n * .5, n * .52), n * .62, [hexc('#ffd84a').toColor(), hexc('#ffb21c').toColor(), hexc('#f5860f').toColor()])))
    p = skia.Path()
    for i in range(12):
        a = math.radians(i * 30 + 6); b = a + math.radians(13); q = lambda t: (n * .5 + n * math.cos(t), n * .52 + n * math.sin(t))
        p.moveTo(n * .5, n * .52); p.lineTo(*q(a)); p.lineTo(*q(b)); p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, .93, .55, .55)))


def bust():
    """The soldier from the belt up, cut off by a soft round edge, with a cream sticker rim."""
    x, y, w, h = BUST; k = AT[2] * 3 / w; im = shot(load('soldier'), 'idle', 'happy', k, w, h, (x, y)); s = skia.Surface(im.width(), im.height()); c = s.getCanvas(); c.clear(0); r = im.width() / 2
    keep = skia.Path(); keep.addCircle(r, r * .93, r * 1.0); top = skia.Path(); top.addRect(skia.Rect.MakeLTRB(0, 0, r * 2, r * 1.05)); c.clipPath(skia.Op(keep, top, skia.PathOp.kUnion_PathOp), doAntiAlias=True); c.drawImage(im, 0, 0); return s.makeImageSnapshot()


def rim(im, col, width):
    s = skia.Surface(im.width() + 80, im.height() + 80); s.getCanvas().clear(0); f = skia.ImageFilters.Dilate(width, width, skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(hexc(col).toColor(), skia.BlendMode.kSrcIn)))
    s.getCanvas().drawImage(im, 40, 40, skia.SamplingOptions(), skia.Paint(ImageFilter=f)); return s.makeImageSnapshot()


def front(c, n=N):
    im = bust(); k = AT[2] / im.width() * n / N; c.save(); c.translate(AT[0] * n / N, AT[1] * n / N); c.scale(k, k)
    for col, w in (('#3a1c10', 19), ('#fff4d8', 13)): e = rim(im, col, w); c.drawImage(e, -40, -40, SM)
    c.drawImage(im, 0, 0, SM); c.restore()


def layer(fn, n=N): s = skia.Surface(n, n); s.getCanvas().clear(0); fn(s.getCanvas(), n); return s.makeImageSnapshot()


def mono():
    """One colour: two batteries and their flames, which reads where a face cannot."""
    def draw(c, n):
        w = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE); cut = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)
        for x in (150, 222):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 134, 60, 118), 12, 12), w); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 18, 118, 24, 20), 5, 5), w)
            c.drawRect(skia.Rect.MakeXYWH(x, 160, 60, 9), cut); p = skia.Path(); p.moveTo(x + 10, 262); p.lineTo(x + 50, 262); p.quadTo(x + 48, 300, x + 30, 326); p.quadTo(x + 12, 300, x + 10, 262); p.close(); c.drawPath(p, w)
        c.saveLayer(); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(136, 188, 160, 28), 8, 8), w); c.restore()
        for x in (150, 222): c.drawRect(skia.Rect.MakeXYWH(x, 183, 60, 5), cut); c.drawRect(skia.Rect.MakeXYWH(x, 216, 60, 5), cut)
    return layer(draw)


def cut_to(back, face, n, shape):
    """The two layers as a phone shows them: the middle 72 of 108 dp, in a shape."""
    s = skia.Surface(n, n); c = s.getCanvas(); c.clear(0); p = skia.Path()
    if shape == 'circle': p.addCircle(n / 2, n / 2, n / 2)
    else: p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(n, n), n * shape, n * shape))
    c.clipPath(p, doAntiAlias=True); k = n / 288
    for im in (back, face): c.drawImageRect(im, skia.Rect.MakeXYWH(-72 * k * 1.0, -72 * k * 1.0, N * k, N * k), SM, skia.Paint(AntiAlias=True))
    return s.makeImageSnapshot()


def main(a):
    b, f, m = layer(rays), layer(front), mono()
    if a:
        s = sheet(1500, 560, '#5b6472')
        for i, sh in enumerate(('circle', .28, .1)): put(s, cut_to(b, f, 400, sh), 20 + 420 * i, 20)
        d = skia.Surface(N, N); d.getCanvas().clear(hexc('#24324a').toColor()); d.getCanvas().drawImage(m, 0, 0); put(s, cut_to(d.makeImageSnapshot(), layer(lambda c, n: None), 200, 'circle'), 1280, 20)
        for i, n in enumerate((96, 72, 48, 36)): put(s, cut_to(b, f, n, 'circle'), 20 + 130 * i, 440)
        s.makeImageSnapshot().save(a[0], skia.kPNG); return
    b.save(OUT + '/icon_background_432.png', skia.kPNG); f.save(OUT + '/icon_foreground_432.png', skia.kPNG); m.save(OUT + '/icon_monochrome_432.png', skia.kPNG)
    cut_to(b, f, 192, .22).save(OUT + '/icon_192.png', skia.kPNG); big = [layer(x, N * 2) for x in (rays, front)]; cut_to(*big, 512, .22).save(UI + '/icon.png', skia.kPNG)


if __name__ == '__main__': main(sys.argv[1:])
