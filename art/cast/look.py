"""python look.py <toy> <what> [out]: quick looks while drawing. what = match | zoom x y w h k | poses | faces"""
import os, sys, time, importlib, skia
from ink import *
SRC = os.path.abspath(__file__).rsplit('/', 2)[0] + '/src/'
def load(n): m = importlib.import_module(n); return getattr(m, n.capitalize())
def shot(T, pose='idle', face='happy', scale=1.0, w=W, h=H, origin=(0, 0), **k):
    p = Pen(w, h, scale, origin); T(pose, face, **k).draw(p); return p.image()
def sheet(w, h, bg='#333333'):
    s = skia.Surface(w, h); s.getCanvas().clear(hexc(bg).toColor()); return s
def put(s, im, x, y, scale=1.0):
    c = s.getCanvas(); q = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(x, y, im.width() * scale, im.height() * scale), q, skia.Paint(AntiAlias=True))
if __name__ == '__main__':
    T = load(sys.argv[1]); what = sys.argv[2]; t = time.time(); out = os.environ.get('LOOK', 'look.png')
    if what == 'match':
        s = sheet(W * 2, H); put(s, skia.Image.open(SRC + T.picture), 0, 0); put(s, shot(T), W, 0)
    elif what == 'zoom':
        x, y, w, h, k = map(float, sys.argv[3:8]); s = sheet(int(w * k * 2 + 6), int(h * k))
        c = s.getCanvas()
        put(s, skia.Image.open(SRC + T.picture).makeSubset(skia.IRect.MakeXYWH(int(x), int(y), int(w), int(h))), 0, 0, k)
        put(s, shot(T, scale=k, w=w, h=h, origin=(x, y)), w * k + 6, 0)
    elif what == 'poses':
        P = sys.argv[3].split(',') if len(sys.argv) > 3 else ['idle', 'aim', 'walk', 'run', 'fly', 'kneel']
        k = .62; w, h = 1100, 1420; n = min(3, len(P)); s = sheet(int(w * k) * n, int(h * k) * ((len(P) + n - 1) // n))
        for i, p in enumerate(P): put(s, shot(T, p, 'happy' if p in ('idle', 'walk') else 'angry', k, w, h, (100, 0)), int(w * k) * (i % n), int(h * k) * (i // n))
    elif what == 'faces':
        s = sheet(2400, 640)
        for i, f in enumerate(['happy', 'angry', 'hurt', 'ko']): put(s, shot(T, 'idle', f, .8, 750, 800, (170, 40)), i * 600, 0)
    s.makeImageSnapshot().save(out, skia.kPNG); print(round(time.time() - t, 2), 's')
