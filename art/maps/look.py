"""python look.py <map> out.png name[,name] [scale] [columns] : draw props while working on them. ':solid' after the names shows the solid shapes."""
import sys, importlib, time
from parts import *

SMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def put(s, im, x, y, k=1.0, paint=None):
    s.getCanvas().drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(x, y, im.width() * k, im.height() * k), SMP, paint or skia.Paint(AntiAlias=True))


def shot(fn, scale, box_):
    x, y, w, h = box_; p = Pen(w, h, scale, (x, y)); p.lw = LW; fn(p); return p.image()


def bounds(fn, guess=(-2000, -3800, 7400, 6300), k=.125):
    """What a prop covers, in author px."""
    x, y, w, h = guess; a = shot(fn, k, guess).toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3] > 1; ys, xs = a.any(1).nonzero()[0], a.any(0).nonzero()[0]
    assert xs[0] > 0 and ys[0] > 0 and xs[-1] < a.shape[1] - 1 and ys[-1] < a.shape[0] - 1, 'runs out of the canvas'
    x0, y0 = int(xs[0] / k + x) - 10, int(ys[0] / k + y) - 10; return x0, y0, int((xs[-1] + 1) / k + x) + 10 - x0, int((ys[-1] + 1) / k + y) + 10 - y0


if __name__ == '__main__':
    t0 = time.time(); M = importlib.import_module(sys.argv[1]).PIECES; what, _, solid = sys.argv[3].partition(':'); k = float(sys.argv[4]) if len(sys.argv) > 4 else .5; cols = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    names = [n for n in M if what == 'all' or n in what.split(',')]; ims = []
    for n in names:
        q = M[n]; b = q.get('box') or bounds(q['fn']); im = shot(q['fn'], k, b)
        if solid:
            s = skia.Surface(im.width(), im.height()); put(s, im, 0, 0); c = s.getCanvas(); c.scale(k, k); c.translate(-b[0], -b[1])
            for p in q.get('solid', []): c.drawPath(poly(p), skia.Paint(Color4f=hexc('#ff00ff', .35), AntiAlias=True)); c.drawPath(poly(p), skia.Paint(Color4f=hexc('#ffffff'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2 / k))
            im = s.makeImageSnapshot()
        ims.append(im)
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; W = max(sum(i.width() + 24 for i in r) for r in rows); H = sum(max(i.height() for i in r) + 24 for r in rows)
    s = skia.Surface(W, H); s.getCanvas().clear(hexc('#6f6a70').toColor()); y = 12
    for r in rows:
        x = 12; h = max(i.height() for i in r)
        for i in r: put(s, i, x, y + h - i.height()); x += i.width() + 24
        y += h + 24
    s.makeImageSnapshot().save(sys.argv[2], skia.kPNG); print(len(ims), 'drawn', s.width(), s.height(), round(time.time() - t0, 1), 's')
