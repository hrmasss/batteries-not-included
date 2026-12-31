"""Cosmic: a coat of night sky, with star streams wound round it and a galaxy on the belly."""
from outfits.monster_coat import *

NIGHT = Mat('#130720', '#1c0a48', '#3f1c8c', '#6a34c0', '#b89cff')
TEAL, PINKS, BLUE = ('#0c4a8c', '#0c8cb8', '#22d4dc'), ('#5a1a9c', '#9a34cc', '#ee7ce8'), ('#24309c', '#3558cc', '#62a4f0')

# streams: colours, width, points in the picture's pixels. Big stars: x, y, size, warm or cool.
MARKS = dict(
    face=[(TEAL, 58, [(664, 372), (668, 316), (694, 272), (736, 254), (782, 288)]), (TEAL, 54, [(806, 420), (764, 476), (690, 506), (640, 532), (612, 590)]), (BLUE, 40, [(476, 310), (520, 280), (580, 266), (650, 270)]), (PINKS, 44, [(590, 412), (650, 420), (720, 398)])],
    violet1=[(TEAL, 44, [(306, 390), (322, 350), (380, 332), (450, 340)])], violet2=[(PINKS, 34, [(338, 450), (352, 404), (400, 392), (430, 416)])], red=[(PINKS, 36, [(440, 206), (448, 166), (486, 140), (512, 160)])], gold=[(PINKS, 34, [(552, 156), (596, 126), (640, 150)])],
    lime=[(BLUE, 36, [(664, 200), (692, 166), (716, 190)])], green=[(TEAL, 38, [(796, 226), (782, 262), (756, 290)])], small=[(BLUE, 26, [(446, 312), (480, 276), (540, 256)])],
    swoop=[(PINKS, 46, [(388, 226), (408, 254), (452, 248), (496, 206), (552, 168), (606, 160)]), (TEAL, 60, [(540, 176), (598, 164), (646, 186), (650, 228), (616, 256), (584, 240), (590, 214)])],
    torso=[(TEAL, 52, [(620, 540), (634, 600), (694, 636), (726, 690), (706, 740), (650, 756)]), (PINKS, 42, [(600, 720), (640, 676), (700, 676)]), (TEAL, 60, [(776, 830), (736, 886), (650, 916), (580, 946), (548, 1000)])],
    fist=[(PINKS, 56, [(420, 972), (424, 910), (468, 876), (512, 894)])], fist_far=[(PINKS, 44, [(786, 924), (796, 880), (842, 868), (864, 900)])],
    foot_front=[(PINKS, 40, [(420, 1256), (470, 1236), (520, 1250)]), (TEAL, 40, [(470, 1262), (530, 1248), (566, 1290)])], foot=[(TEAL, 52, [(704, 1180), (668, 1220), (700, 1258), (756, 1254), (820, 1224)])])
MARKS['foot_far'] = MARKS['foot']
LIMB = dict(near_arm=[(TEAL, 46, [(.46, -1.1), (.38, -.2), (.42, 1.1)]), (PINKS, 40, [(.8, -.7), (.72, .2), (.8, 1)])], far_arm=[(PINKS, 34, [(.3, -1), (.24, .2), (.3, 1)]), (TEAL, 44, [(.86, -1.1), (.78, 0), (.84, 1.1)])],
            near_leg=[(TEAL, 58, [(.34, 1.1), (.5, .4), (.66, -.4), (.96, -1)])], far_leg=[(TEAL, 46, [(.16, 1), (.3, .4), (.4, -.3)]), (PINKS, 34, [(.62, .1), (.72, -.6), (.84, -1)])])
STARS = dict(face=[(430, 340, 9, 1), (560, 518, 13, 1), (630, 306, 8, 1), (652, 338, 7, 0), (582, 480, 8, 1), (640, 414, 7, 1)], torso=[(536, 850, 11, 1), (566, 892, 13, 1), (660, 722, 10, 0), (720, 770, 7, 1), (560, 700, 7, 1), (640, 640, 7, 0)],
             swoop=[(390, 284, 9, 1), (470, 230, 7, 1)], violet1=[(318, 362, 8, 0)], violet2=[(376, 440, 8, 1)], red=[(456, 168, 9, 1)], lime=[(688, 180, 9, 0)], green=[(742, 226, 8, 1)], fist=[(408, 926, 9, 1)], fist_far=[(810, 890, 8, 1)], foot_front=[(440, 1288, 14, 1)], foot=[(802, 1262, 13, 1), (650, 1266, 7, 1)])
STARS['foot_far'] = STARS['foot']
LSTARS = dict(near_arm=[(.2, -.1, 14, 1), (.1, .3, 8, 0)], far_arm=[(.5, .1, 12, 1)], near_leg=[(.42, -.35, 18, 1), (.8, .35, 11, 1)], far_leg=[(.47, .2, 13, 0), (.72, .25, 15, 1)])


def stream(pen, c, w, q, seed):
    pen.brush(q, w * 1.7, c[0], .75, w * .28); pen.brush(q, w, c[1], .85, w * .14); pen.brush(q, w * .45, c[2], .85, w * .07); r = random.Random(seed); m = resample(q, 24)
    for i in range(16): x, y = m[r.randint(3, 21)]; x += r.uniform(-.4, .4) * w; y += r.uniform(-.4, .4) * w; pen.fill(oval(x, y, *[r.uniform(1.2, 2.6)] * 2), '#ffffff', r.uniform(.4, .9))


def star(pen, x, y, r, warm):
    c, h = ('#fff3c8', '#e070e8') if warm else ('#e8ffff', '#30c8f0'); pen.glow(x, y, r * 2, r * 2, h, .85)
    if r > 8: pen.fill(poly([p for i in range(8) for p in [(x + math.cos(i * math.pi / 4) * (r * 1.5 if i % 2 == 0 else r * .22), y + math.sin(i * math.pi / 4) * (r * 1.5 if i % 2 == 0 else r * .22))]]), c, .9, .5)
    pen.fill(oval(x, y, r * .36, r * .36), c)


class Look(coat('#130720', '#5a48a8', '#b89cff', .85, RED=NIGHT, VIO=NIGHT, STR=Mat('#1c0804', '#5a2410', '#a4552a', '#cc7a46', '#efb288'), NOSE=('#2a1060', '#0c0420', '#a070f0'), CHEEK=('#ee4c60', '#b82848', '#ff9ca0'), LIPS='#12051e', UNDER='#10062c')):
    HIP = '#261060'

    def skin(s, pen, path, name, L=None):
        b = path.getBounds(); r = random.Random(name.split('_f')[0]); pen.fill(path, '#261060'); W_, H_ = b.width(), b.height(); at = lambda: (b.left() + r.random() * W_, b.top() + r.random() * H_)
        for i in range(5): pen.glow(*at(), W_ * .4, H_ * .3, r.choice(('#5a26b0', '#3a2ab4', '#170838', '#7028b8')), .7)
        for i, (c, w, q) in enumerate((LIMB if L else MARKS)[name]): stream(pen, c, w, [L.pt(*p) for p in q] if L else q, f'{name}{i}')
        if name == 'torso': s.galaxy(pen)
        for i in range(int(clamp(W_ * H_ / 900, 14, 130))): x, y = at(); k = r.uniform(.9, 2.3); pen.fill(oval(x, y, k, k), r.choice(('#ffffff', '#d8c8ff', '#9ce8ff', '#ffc8f0')), r.uniform(.45, .95))
        for q in (LSTARS if L else STARS).get(name, []): star(pen, *((*L.pt(*q[:2]), *q[2:]) if L else q))

    def galaxy(s, pen):
        with pen.frame((658, 814), -24):
            pen.glow(0, 0, 112, 62, '#3a5ce0', .9); pen.glow(0, 0, 86, 44, '#a03cd8', .95); r = random.Random(7)
            for k, c, w in ((1, '#7a9cff', 3), (.8, '#d070f0', 4), (.6, '#ffa0e0', 5), (.4, '#ffd0d8', 5)):
                for a in (0, math.pi): pen.brush([(math.cos(a + t * .32) * 88 * k * (1 - t * .05), math.sin(a + t * .32) * 42 * k * (1 - t * .05)) for t in range(10)], w, c, .8, .8)
            pen.glow(0, 0, 44, 24, '#ffc0c8', 1); pen.fill(oval(0, 0, 17, 10), '#fff4dc', 1, 3)
            for i in range(50): a, k = r.uniform(0, 6.28), r.uniform(.5, 1.15); pen.fill(oval(math.cos(a) * 88 * k, math.sin(a) * 42 * k, 1.5, 1.5), '#ffffff', .8)

    def curls(s, pen): pen.glow(430, 470, 50, 70, '#5a26b0', .7)

    def whorl(s, pen):
        pen.edge(curve(s.HAIR['swoop']), '#58d8f0', -5, -4, 2, .55); pen.brush([(566, 250), (567, 228), (584, 209), (604, 205), (615, 215), (609, 226), (600, 221)], 5, '#0a2a58', .8, 1, peak=.4)
