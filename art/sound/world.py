"""Feet, the jetpack, throws, blasts and pickups."""
from synth import *
from guns import clack, click, ratchet

BUMP = lambda v: thump(190 + 12 * v, 90, .06, .012)

# --- steps by surface. A landing is the same foot, heavier -----------------------------------------

STEP = dict(
    wood=lambda v: mix(strike(330 + 26 * v, .09, .013, 'wood', .35, v), (0, .8, BUMP(v))),
    soft=lambda v: mix((0, 1, BUMP(v)), (0, .8, low(puff(.09, .022, 120, 1300, v, .006), 1100))),
    plastic=lambda v: mix(strike(620 + 45 * v, .07, .010, 'plastic', .5, v), (0, .5, BUMP(v))),
    paper=lambda v: mix((0, .8, band(noise(.08, v), 1400, 6000) * curve([(0, 0), (.012, 1), (.03, .35), (.045, .6), (.08, 0)], .08)), (0, .8, BUMP(v))),
    metal=lambda v: mix(strike(820 + 60 * v, .20, .028, 'tin', .4, v), (0, .5, BUMP(v))),
    tile=lambda v: mix(strike(1450 + 90 * v, .06, .008, 'glass', .6, v), (0, .8, BUMP(v))),
    grass=lambda v: mix((0, .9, band(noise(.12, v), 2200, 8500) * curve([(0, 0), (.02, .8), (.05, .3), (.07, .6), (.12, 0)], .12)), (0, .7, BUMP(v))),
    dirt=lambda v: mix((0, 1, BUMP(v)), (0, .7, scatter(lambda i, r: puff(.02, .004, 900, 4500, i), 6, .05, v))),
)
LAND = {k: (lambda f: lambda v: mix(f(v), (.012, .8, f(v + 7)), (0, 1.1, thump(170, 62, .17, .038))))(f) for k, f in STEP.items()}


def loop(make, sec, blend=.12):
    """A sound that joins its own start: the end is laid over the beginning."""
    x = make(sec + blend); k, b = n(sec), n(blend); w = np.linspace(0, 1, b); out = x[:k].copy()
    out[:b] = x[:b] * np.sqrt(w) + x[k:k + b] * np.sqrt(1 - w); return out


def jet(sec):           # a hair dryer with ideas: a breath, a motor, a flutter
    r = noise(sec, 5); t = times(sec); fl = 1 + .28 * np.sin(TAU * 23 * t) + .14 * np.sin(TAU * 37 * t)
    return (band(r, 280, 1500) * 1.5 * fl + band(noise(sec, 6), 1800, 6500) * .35 + low(saw(92 * (1 + .01 * np.sin(TAU * 4 * t)), sec, 14), 900) * .34 * fl + .10 * sine(552, sec) * fl)


def rocket(sec):
    t = times(sec); return band(noise(sec, 8), 500, 3800) * (1 + .3 * np.sin(TAU * 31 * t)) + .22 * sine(1240 * (1 + .02 * np.sin(TAU * 13 * t)), sec)


WORLD = dict(
    jump=(lambda v: mix(boing(300 + 25 * v, .22, .05, 15, .30, v, .15), (0, .5, puff(.05, .01, 500, 3000, v))), 2, -23),
    jet_start=(lambda v: mix(puff(.22, .06, 300, 3500, 3, .012), (0, .7, thump(150, 60, .16, .04)), (0, .3, click(1600))), 1, -20),
    jet_empty=(lambda v: mix(*[(i * .085, .9 ** i, mix(puff(.05, .012, 300, 2200, i), (0, .5, thump(170 - 12 * i, 80, .05, .012)))) for i in range(4)], (.36, .5, sine(glide([(0, 420), (.22, 130)], .22), .22) * decay(.22, .06))), 1, -19),
    swing=(lambda v: sweep(noise(.20, v), glide([(0, 500), (.08, 2600 + 300 * v), (.20, 700)], .20), 2.4, 'band') * curve([(0, 0), (.07, 1), (.20, 0)], .20), 2, -20),
    throw=(lambda v: mix(click(2400), (.03, .5, click(1700)), (.05, .9, sweep(noise(.18, 3), glide([(0, 600), (.18, 1900)], .18), 2.2, 'band') * curve([(0, 0), (.05, 1), (.18, 0)], .18))), 1, -20),
    bounce=(lambda v: mix(strike(520 + 70 * v, .12, .020, 'plastic', .5, v), (0, .5, strike(1320 + 90 * v, .10, .02, 'tin', 0, v))), 3, -21),
    blast_frag=(lambda v: room(mix(drive(thump(260, 42, .8, .15), 2.6), (0, 1.1, drive(puff(.6, .085, 120, 4200, 60 + v), 2.2)), (0, .7, cork(170, 520, .14, v)), (.05, .35, scatter(lambda i, r: strike(r.uniform(500, 1900), .12, .02, 'plastic', .5, i), 14, .8, 3 + v)), (.10, .16, boing(210, .5, .14, 9, .3))), .35, .7), 2, -7),
    blast_rocket=(lambda v: room(mix(drive(thump(220, 36, 1.0, .19), 3.0), (0, 1.2, drive(puff(.8, .12, 90, 3600, 70 + v), 2.6)), (0, .7, puff(.12, .02, 1500, 9000, v)), (.08, .32, scatter(lambda i, r: strike(r.uniform(300, 1300), .16, .03, 'wood', .5, i), 16, 1.0, 5 + v))), .4, .8), 2, -5.5),
    hit_big=(lambda v: mix(drive(thump(240, 55, .22, .05), 2.2), (0, .5, puff(.08, .015, 300, 3000, 4))), 1, -12),
    impact=(lambda v: mix(strike(1100 + 210 * v, .06, .008, 'wood', .8, v), (0, .5, puff(.04, .007, 1200, 7000, v))), 3, -24),
    blocked=(lambda v: mix(sine(glide([(0, 620), (.05, 940), (.22, 700)], .22) * (1 + .05 * sine(18, .22)), .22) * decay(.22, .05), (0, .4, strike(1900, .2, .05, 'glass', 0))), 1, -18),
    spawn=(lambda v: room(mix((0, .55, ratchet(7, .042, 1200, 2)), (.31, .9, boing(330, .35, .09, 12, .28)), (.31, .5, cork(300, 900))), .15), 1, -19),
    get_gun=(lambda v: mix(clack(700, 1), (.07, .9, clack(1150, 2)), (.13, .4, strike(note(84), .25, .06, 'bar', 0))), 1, -17),
    get_health=(lambda v: mix(*[(i * .07, .8, strike(note(m), .4, .09, 'bar', .15, i)) for i, m in enumerate((72, 76, 79))], (.0, .4, cork(380, 900))), 1, -17),
    get_battery=(lambda v: mix((0, .5, sine(glide([(0, 240), (.26, 1100)], .26), .26, .6 * sine(60, .26)) * curve([(0, 0), (.05, .8), (.22, .9), (.26, 0)], .26)), (.24, .9, clack(900, 3)), (.26, .5, strike(note(88), .3, .07, 'bar', 0))), 1, -17),
    get_ammo=(lambda v: mix(ratchet(5, .04, 1500), (.20, .8, clack(980, 4))), 1, -18),
    get_grenade=(lambda v: mix(strike(620, .12, .022, 'plastic', .6), (.08, .7, strike(1400, .2, .04, 'tin', .3))), 1, -18),
    item_drop=(lambda v: mix(clack(520, 1, .03), (.09, .5, clack(640, 2)), (.15, .25, clack(700, 3))), 1, -22),
    item_new=(lambda v: room(mix(*[(i * .055, .6, strike(note(m), .4, .09, 'bell', 0, i)) for i, m in enumerate((86, 91, 93))]), .3, .4), 1, -24),
    switch=(lambda v: mix(click(1500), (.05, .9, clack(900, 2, .014))), 1, -21),
)
LOOPS = dict(jet_loop=(lambda: loop(jet, 1.4), -23), rocket_loop=(lambda: loop(rocket, .9), -19))
