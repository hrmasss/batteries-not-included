"""Run and fly as loops, posed by code. phase goes 0..1."""
from body import *
TAU = 2 * math.pi
#        phase thigh shin foot, one leg through a stride, starting as it lands in front
STRIDE = [(0, 44, 20, -16), (.12, 30, -20, 0), (.28, -4, -26, 10), (.42, -34, -52, 46), (.56, -14, -104, 84), (.72, 40, -72, 40), (.88, 66, -6, -12), (1, 44, 20, -16)]


def loop(k, t, i):
    """Smooth periodic interpolation."""
    t %= 1; n = len(k) - 1; j = max(a for a in range(n) if k[a][0] <= t); a, b = k[j], k[j + 1]; u = (t - a[0]) / (b[0] - a[0])
    p, q = k[(j - 1) % n], k[(j + 2) % n if j + 2 > n else j + 2]
    return catmull([(p[i], 0), (a[i], 0), (b[i], 0), (q[i], 0)], (1 + u) / 3)[0]


def run_pose(t):
    leg = lambda u: tuple(loop(STRIDE, u, i) for i in (1, 2, 3))
    c = math.cos(TAU * (t - .03)); arm = lambda v: (v * 54 - 8, v * 54 + 78 + 14 * v)
    return dict(lean=14 + 2 * math.sin(2 * TAU * t), head=-8 - 2 * math.sin(2 * TAU * t + .6), near_arm=arm(-c), far_arm=arm(c), near_leg=leg(t), far_leg=leg(t + .5),
                hair=15 + 5 * math.sin(2 * TAU * t + 1.2), flutter=TAU * t * 2, hips=.5, hang=True)


def fly_pose(t):
    a, b = math.sin(TAU * t), math.sin(TAU * t + 1.3)
    return dict(lean=16 + 2 * a, head=-10 - 1.5 * a, near_arm=(-34 + 5 * b, 12 + 9 * b), far_arm=(48 + 5 * a, 98 + 7 * b), near_leg=(40 + 5 * a, -30 + 7 * b, 26 + 5 * b), far_leg=(-12 - 5 * a, -58 + 7 * a, 58 + 5 * a),
                hair=22 + 4 * b, flutter=TAU * t * 2, hips=.6, hang=True, flame=1 + .12 * math.sin(TAU * t * 4) + .07 * math.sin(TAU * t * 7), dy=-110 + 10 * math.sin(TAU * t))


def run_heights(T, n):
    """Hip height over the stride: the lowest foot stays on the floor, smoothed, with a short hop."""
    low = []
    for i in range(n):
        f = T('run', 'angry', **run_pose(i / n), dy=0); p = f.p
        low.append(max(f.sole(f.an, p['near_leg'][2]), f.sole(f.af, p['far_leg'][2])))
    w = [math.exp(-(d / (n * .06)) ** 2) for d in range(-n // 2, n // 2)]
    sm = [sum(low[(i + d) % n] * w[j] for j, d in enumerate(range(-n // 2, n // 2))) / sum(w) for i in range(n)]
    return [GROUND - v - 10 * max(0, -math.cos(2 * TAU * (i / n) - .5)) for i, v in enumerate(sm)]


def frames(T, kind, n, scale, w=1150, h=1450, x=-20, rig=None):
    from look import shot
    H_ = run_heights(T, n) if kind == 'run' else None
    for i in range(n):
        o = run_pose(i / n) if kind == 'run' else fly_pose(i / n)
        if H_: o['dy'] = H_[i]
        f = T(kind, 'angry' if kind == 'run' else 'happy', **o)
        if rig:
            from rig import pose_of, compose
            yield compose(rig[0], pose_of(f), rig[1], scale / rig[2], w * rig[2], h * rig[2], (GROUND + 150) * rig[2], (f.on[0] + f.of[0]) / 2 * rig[2] - x * rig[2], face='angry')
        else:
            p = Pen(w, h, scale, (x, -150)); f.draw(p); yield p.image()
