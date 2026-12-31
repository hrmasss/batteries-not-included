"""python ship.py: draws everything the screens are made of and writes what the game loads, into assets/ui:
ui.webp and ui.json (one sheet of frames, icons, dishes), the big pictures, and the two rooms.

    uv run --no-project --python 3.12 --with skia-python --with numpy --with pillow python ship.py
"""
import json, os
import numpy as np
from multiprocessing import Pool
from PIL import Image
from look import shot
from kit import *
from pieces import PIECES, FRAMES
from big import BIG
from rooms import ROOMS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'ui')
TEX = 3                     # sheet px per UI unit: a 1080 px tall phone shows it one to one
PAD, WIDTH = 8, 1536
IMPORT = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://assets/ui/%s"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nprocess/fix_alpha_border=true\n'


def render(j):
    fn, w, h, k = j[0], j[1], j[2], j[3]; im = shot(fn, w, h, k); return im.toarray(colorType=skia.kRGBA_8888_ColorType)


JOBS = [(f, w, h, TEX / D) for f, w, h in PIECES.values()] + [(f, w, h, TEX / D) for f, w, h in BIG.values()] + [(f, w, h, 1.0) for f, w, h in ROOMS.values()]


def job(i): return render(JOBS[i])


def save(arr, name, q=94):
    Image.fromarray(arr, 'RGBA').save(os.path.join(OUT, name), quality=q, method=6, alpha_quality=100); p = os.path.join(OUT, name + '.import')
    if not os.path.exists(p): open(p, 'w').write(IMPORT % name)


def main():
    os.makedirs(OUT, exist_ok=True); names = list(PIECES)
    with Pool(4) as pool: done = pool.map(job, range(len(JOBS)), 1)
    x = y = PAD; shelf = 0; at = {}
    for i in sorted(range(len(names)), key=lambda i: -done[i].shape[0]):
        h, w = done[i].shape[:2]
        if x + w + PAD > WIDTH: x = PAD; y += shelf + PAD; shelf = 0
        at[names[i]] = (x, y, w, h); x += w + PAD; shelf = max(shelf, h)
    H = (y + shelf + PAD + 3) // 4 * 4; sheet = np.zeros((H, WIDTH, 4), 'uint8'); rows = {}
    for i, n in enumerate(names):
        x, y, w, h = at[n]; sheet[y:y + h, x:x + w] = done[i]; rows[n] = dict(at=[x, y, w, h])
        if n in FRAMES: rows[n]['edge'] = round(FRAMES[n][3] * TEX)
    save(sheet, 'ui.webp'); json.dump(dict(texels=TEX, units='sheet px; divide by texels for UI units (the canvas is 360 units tall)', edge='how far in the corners reach: the middle stretches', pieces=dict(sorted(rows.items()))), open(os.path.join(OUT, 'ui.json'), 'w'), indent='\t')
    k = len(names)
    for n in BIG: save(done[k], n + '.webp'); k += 1
    for n in ROOMS: save(done[k], n + '.webp', 90); k += 1
    print('sheet', WIDTH, H, len(names), 'pieces')


if __name__ == '__main__': main()
