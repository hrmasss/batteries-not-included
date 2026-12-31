"""python scene.py <map> out.png [reference.png] [px height]: one composed picture from the shipped files and kit.json,
laid out by the map's SCENE, with toys for scale. Beside the reference when one is given. 'solid' as the last word shows the shapes."""
import importlib, json, os, sys
from look import put
from parts import *

HERE = os.path.dirname(os.path.abspath(__file__)); GROUND = 1306


def toy(name, pose, face, k):
    T = getattr(importlib.import_module(name), name.capitalize()); p = Pen(1300, 1600, k, (-60, -160)); T(pose, face).draw(p); return p.image()


def compose(m, H, solid=False):
    S = importlib.import_module(m).SCENE; kit = json.load(open(f'{HERE}/../../assets/maps/{m}/kit.json'))['pieces']; W_, H_, K = S['w'], S['h'], S['k']
    z = H / H_; s = skia.Surface(round(W_ * z), H); c = s.getCanvas(); c.clear(hexc(S.get('bg', '#807d8a')).toColor()); pics = {}
    q = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear); marks = []
    def item(n, x, y, flip=False, k=1.0, shadow=False, a=1.0, mark=False):
        e = kit[n]
        if n not in pics: pics[n] = skia.Image.open(f'{HERE}/../../assets/maps/{m}/{e["file"]}').withDefaultMipmaps()
        c.save(); c.scale(z, z); c.translate(x, y); c.scale(k / K, k / K)
        if shadow: c.translate(16, 22)
        if flip: c.scale(-1, 1)
        c.translate(-e['origin'][0], -e['origin'][1]); p = skia.Paint(AntiAlias=True, Alphaf=a)
        if e.get('blend') == 'add': p.setBlendMode(skia.BlendMode.kPlus)
        if shadow: p.setColorFilter(skia.ColorFilters.Blend(skia.Color(24, 14, 22), skia.BlendMode.kSrcIn)); p.setAlphaf(.24)
        c.drawImageRect(pics[n], skia.Rect.MakeWH(pics[n].width(), pics[n].height()), skia.Rect.MakeWH(*e['size']), q, p)
        if mark: marks.extend((c.getTotalMatrix(), g['poly']) for g in e['collision'])
        c.restore()
    for i in S['back']: item(i[0], *i[1:3], **(i[3] if len(i) > 3 else {}))
    if 'air' in S: c.drawRect(skia.Rect.MakeWH(W_ * z, H), skia.Paint(Color4f=hexc(*S['air'])))
    for i in S['props']:
        if kit[i[0]]['kind'] == 'prop': item(i[0], *i[1:3], **{**(i[3] if len(i) > 3 else {}), 'shadow': True})
    for i in S['props']: item(i[0], *i[1:3], mark=True, **(i[3] if len(i) > 3 else {}))
    for n, pose, face, x, y in S['toys']:
        k = 331 / K * z / 1255; im = toy(n, pose, face, k * 2); c.drawOval(skia.Rect.MakeXYWH((x - 48) * z, (y - 7) * z, 96 * z, 14 * z), skia.Paint(Color4f=hexc('#1a0a10', .3), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3 * z)))
        put(s, im, x * z - (60 + 548) * k, y * z - (GROUND + 160) * k, .5)
    for i in S.get('front', []): item(i[0], *i[1:3], **(i[3] if len(i) > 3 else {}))
    if solid:
        for mt, g in marks:
            c.save(); c.setMatrix(mt); c.drawPath(poly(g), skia.Paint(Color4f=hexc('#ff00ff', .35), AntiAlias=True)); c.drawPath(poly(g), skia.Paint(Color4f=hexc('#ffffff'), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5)); c.restore()
    return s.makeImageSnapshot()


if __name__ == '__main__':
    a = sys.argv[1:]; solid = a[-1] == 'solid'; a = a[:-1] if solid else a; ref = a[2] if len(a) > 2 else None; H = int(a[3]) if len(a) > 3 else 941; im = compose(a[0], H, solid)
    if ref and ref != '-':
        r = skia.Image.open(ref); s = skia.Surface(im.width() * 2 + 12, H); s.getCanvas().clear(skia.ColorWHITE); put(s, r, 0, 0, H / r.height()); put(s, im, im.width() + 12, 0); im = s.makeImageSnapshot()
    im.save(a[1], skia.kPNG) if not a[1].endswith('.jpg') else im.save(a[1], skia.kJPEG, 90)
