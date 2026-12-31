"""python make.py                        everything: sheets, rigs and clips (two processes), all-six.png, the page
python make.py sheets|clips [toy ...]  only those, into out/<toy>/"""
import os, subprocess, sys, json
from look import *; from clips import *; import rig as R
BASE = os.path.abspath(__file__).rsplit('/', 2)[0]
ORDER = ['heroine', 'soldier', 'robot', 'wooden', 'bunny', 'monster']
SIX = ['idle', 'aim', 'walk', 'run', 'fly', 'kneel']
FACE = dict(idle='happy', walk='happy', fly='happy', aim='angry', run='angry', kneel='angry')
VW, VH, VX, VY = 1240, 1500, -20, -90      # the window a pose is framed in


def pose_im(T, p, scale): return shot(T, p, FACE[p], scale, VW, VH, (VX, VY))
def save(s, f): s.makeImageSnapshot().save(f, skia.kPNG)


def match(T, k=1.0):
    s = sheet(int(W * k * 2), int(H * k)); put(s, skia.Image.open(SRC + T.picture), 0, 0, k); put(s, shot(T), int(W * k), 0, k); return s


def poses(T, k=.5):
    w, h = int(VW * k), int(VH * k); s = sheet(w * 3, h * 2)
    for i, p in enumerate(SIX): put(s, pose_im(T, p, k), w * (i % 3), h * (i // 3))
    return s


def small(ims, px=90, bands=('#e9dcc3', '#7d9bb0', '#333333')):
    """Poses at the size the game shows them: the standing toy is px tall."""
    k = px / 1255 / ims[1]; w, h = int(1050 * px / 1255), int(px * 1.28); s = sheet(w * len(ims[0]), h * len(bands)); c = s.getCanvas()
    for j, b in enumerate(bands):
        c.drawRect(skia.Rect.MakeXYWH(0, j * h, w * len(ims[0]), h), skia.Paint(Color4f=hexc(b)))
        for i, im in enumerate(ims[0]): put(s, im, i * w - 40 * px / 1255, j * h + h - (1306 + 130) * px / 1255, k)
    return s


def faces(T, k=.62):
    x, y, w, h = T.FACE_BOX; s = sheet(int(w * k) * 4, int(h * k))
    for i, f in enumerate(('happy', 'angry', 'hurt', 'ko')): put(s, shot(T, 'idle', f, k, w, h, (x, y)), i * int(w * k), 0)
    return s


def both_ways(T, rig, ps, img, k=.36):
    """Top: the full drawing. Bottom: the game pieces in the same poses."""
    w, h = int(VW * k), int(VH * k); s = sheet(w * 6, h * 2)
    for i, p in enumerate(SIX):
        put(s, pose_im(T, p, k), w * i, 0)
        put(s, R.compose(rig, ps[p], img, k / R.K, VW * R.K, VH * R.K, (GROUND - VY) * R.K, (636 - VX) * R.K, face=FACE[p]), w * i, h)
    return s


def clip(T, kind, f, n=22, fps=30, scale=.42, rig=None):
    ff = None
    for im in frames(T, kind, n, scale, 1140, 1530, -10, rig):
        s = sheet(im.width() // 2 * 2, im.height() // 2 * 2); put(s, im, 0, 0); a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        if ff is None:
            ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{a.shape[1]}x{a.shape[0]}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-threads', '2', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f], stdin=subprocess.PIPE)
        ff.stdin.write(a.tobytes())
    ff.stdin.close(); ff.wait()


def one(n, part):
    T = load(n); o = f'{BASE}/out/{n}'; os.makedirs(o, exist_ok=True)
    if part == 'clips':
        clip(T, 'run', o + '/run.mp4'); clip(T, 'fly', o + '/fly.mp4', 36); return print(n, 'clips done', flush=True)
    save(match(T), o + '/match.png'); save(poses(T), o + '/poses.png'); save(faces(T), o + '/faces.png')
    save(small(([pose_im(T, p, .3) for p in SIX], .3)), o + '/small.png')
    rig, ps, img = R.build(T, o + '/rig'); save(both_ways(T, rig, ps, img), o + '/pieces.png')
    print(n, 'sheets done', len(rig['parts']), 'pieces, texture', rig['atlas']['size'], flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a: [one(n, a[0]) for n in a[1:] or ORDER]
    else:
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), q]) for q in ('sheets', 'clips')]
        if any([p.wait() for p in ps]): sys.exit('a step failed, page not built')
        s = sheet(W * 2, 3 * 720)
        for i, n in enumerate(ORDER): put(s, skia.Image.open(f'{BASE}/out/{n}/match.png'), W * (i % 2), 720 * (i // 2), .5)
        save(s, BASE + '/out/all-six.png'); import page; page.build()
