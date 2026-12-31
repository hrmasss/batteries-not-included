"""python look.py out.png <name,name|frames|icons> [scale]: draw pieces while working on them, on a dull ground."""
import sys
from kit import *


def shot(fn, w, h, k=1.0):
    p = Pen(w, h, k); p.lw = LW; fn(p); return p.image()


def page(items, k, width=1900, bg='#8a7f86'):
    ims = [(n, shot(f, w, h, k)) for n, (f, w, h) in items.items()]; x = y = row_ = 0; at = []
    for n, i in ims:
        if x + i.width() > width: x = 0; y += row_ + 14; row_ = 0
        at.append((x, y, i)); x += i.width() + 14; row_ = max(row_, i.height())
    s = skia.Surface(width, y + row_); s.getCanvas().clear(hexc(bg).toColor())
    for x, y, i in at: s.getCanvas().drawImage(i, x, y)
    return s.makeImageSnapshot()


if __name__ == '__main__':
    from pieces import PIECES
    from big import BIG
    from rooms import ROOMS
    PIECES = {**PIECES, **{'big/' + n: v for n, v in BIG.items()}, **{'room/' + n: v for n, v in ROOMS.items()}}
    q = sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    page({n: v for n, v in PIECES.items() if q == 'all' or n.split('/')[0] == q or n in q.split(',')}, k).save(sys.argv[1], skia.kPNG)
