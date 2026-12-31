"""python look.py out.png name[,name] [scale]: draw props while working on them."""
import sys, importlib
from kit import *
def table():
    t = {}
    for m, k in (('guns', 'GUNS'), ('throwables', 'THROWABLES'), ('pickups', 'PICKUPS'), ('fx', 'FX')):
        try: t.update(getattr(importlib.import_module(m), k))
        except ModuleNotFoundError: pass
    return t
def shot(fn, scale=1.0, box_=(-480, -330, 1500, 640)):
    x, y, w, h = box_; p = Pen(w, h, scale, (x, y)); p.lw = LW; fn(p); return p.image()
def trim(im):
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3] > 2; ys, xs = a.any(1).nonzero()[0], a.any(0).nonzero()[0]
    return im.makeSubset(skia.IRect.MakeLTRB(int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1))
if __name__ == '__main__':
    t = table(); ks = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    names = list(t) if sys.argv[2] == 'all' else sys.argv[2].split(',')
    ims = [trim(shot(t[n], ks)) for n in names]
    cols = int(sys.argv[4]) if len(sys.argv) > 4 else 1; w = max(i.width() for i in ims) + 40; h = max(i.height() for i in ims) + 40; r = (len(ims) + cols - 1) // cols
    s = scene(w * cols, h * r)
    for n, i in enumerate(ims): put(s, i, w * (n % cols) + 20, h * (n // cols) + 20)
    s.makeImageSnapshot().save(sys.argv[1], skia.kPNG)
