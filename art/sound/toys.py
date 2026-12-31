"""What each toy sounds like: how it pops, how it takes a hit, and its small voice. Squeaks, clacks and boings, never gore."""
from synth import *
from guns import clack, click, ratchet


def confetti(count, span, make, seed=1): return scatter(make, count, span, seed)
def snap(s=1): return mix((0, 1, drive(puff(.09, .013, 700, 9000, s), 2)), (0, .9, thump(420, 110, .14, .03)))


# --- pops: the snap, then what falls out ---------------------------------------------------------

def pop_soldier():      # moulded plastic comes apart and rattles across the floor
    bits = confetti(13, .75, lambda i, r: strike(r.uniform(620, 1500), .14, r.uniform(.012, .028), 'plastic', .6, i), 3)
    return room(mix(snap(1), (0, .8, cork(260, 1100, .10)), (.03, .8, bits), (.42, .5, strike(410, .3, .05, 'plastic', .5, 40)), (.10, .22, boing(360, .4, .10, 13))), .2, .3)


def pop_heroine():      # a gasp of glitter: a run up the bells and falling beads
    run = mix(*[(.03 + i * .032, .5, strike(note(m), .6, .12, 'bell', .1, i)) for i, m in enumerate((76, 79, 83, 86, 88, 91, 95))])
    beads = confetti(12, .7, lambda i, r: strike(r.uniform(2300, 4300), .10, .012, 'glass', .3, i), 5)
    return room(mix(snap(2), (0, .7, cork(420, 1500, .09)), run, (.12, .5, beads)), .26, .4)


def pop_bunny():        # stuffing: a soft whump and one long squeak going down
    fluff = low(noise(.45, 3), 1300) * curve([(0, 0), (.02, 1), (.12, .4), (.45, 0)], .45)
    return room(mix((0, 1.1, thump(230, 80, .26, .06)), (0, 1.3, fluff), (0, .45, puff(.08, .014, 800, 5000, 4)), (.05, .85, squeak([(0, 760), (.07, 1500), (.24, 1180), (.52, 430)], .52, seed=2, wob=.03)), (.62, .3, squeak([(0, 900), (.05, 1250), (.11, 800)], .11, seed=5))), .16, .3)


def pop_robot():        # springs, cogs, and the power running down
    cogs = confetti(11, .8, lambda i, r: strike(r.uniform(900, 2600), .30, r.uniform(.03, .07), 'tin', .5, i), 7)
    down_ = square(glide([(0, 880), (.1, 760), (.75, 70)], .75), .75, 9) * curve([(0, .9), (.5, .6), (.75, 0)], .75)
    return room(mix(snap(3), (0, .8, strike(330, .7, .13, 'tin', .8, 2)), (.04, .75, boing(250, .75, .20, 9, .45)), (.16, .45, boing(410, .5, .13, 13, .4)), (.05, .55, cogs), (.10, .20, low(down_, 2600))), .2, .35)


def pop_monster():      # jelly: one fat blorp and a lot of bubbles
    bubbles = confetti(12, .7, lambda i, r: bubble(r.uniform(260, 900), r.uniform(.05, .10)), 9)
    return room(mix((0, .8, snap(4)), (0, 1.2, jelly(420, 95, .5, .13, 11, 3)), (.10, .8, bubbles), (.34, .6, jelly(190, 330, .22, .07, 14, 5))), .15, .28)


def pop_wooden():       # a stack of blocks knocked over
    blocks = confetti(11, .8, lambda i, r: strike(r.uniform(420, 1050), .16, r.uniform(.018, .034), 'wood', .5, i), 11)
    return room(mix(snap(5), (0, .9, strike(300, .25, .05, 'wood', .7, 1)), (.04, 1, blocks), *[(.62 + .075 * i * (1 - .06 * i), .5 * .72 ** i, strike(640, .10, .02, 'wood', .4, 50 + i)) for i in range(5)]), .24, .32)


POP = dict(soldier=pop_soldier, heroine=pop_heroine, bunny=pop_bunny, robot=pop_robot, monster=pop_monster, wooden=pop_wooden)


# --- taking a hit: two of each, made louder by the game as the damage grows ------------------------

def h_soldier(v): return mix(strike(760 + 90 * v, .12, .018, 'plastic', .9, v), (0, .7, thump(300, 130, .08, .018)))
def h_heroine(v): return mix(strike(1180 + 120 * v, .14, .022, 'plastic', .7, v), (0, .5, strike(2500, .16, .03, 'bell', 0, v)), (0, .5, thump(330, 150, .07, .015)))
def h_bunny(v): return mix((0, 1.2, thump(240, 95, .12, .028)), (0, .8, low(puff(.09, .02, 200, 2600, v), 2600)), (.004, .55, squeak([(0, 1000 + 120 * v), (.04, 1650), (.10, 1050)], .10, seed=v)))
def h_robot(v): return mix(strike(640 + 110 * v, .28, .045, 'tin', .9, v), (0, .6, thump(280, 120, .08, .018)))
def h_monster(v): return mix((0, 1, jelly(380 + 60 * v, 170, .13, .034, 24, v)), (0, .5, puff(.05, .01, 600, 4000, v)))
def h_wooden(v): return mix(strike(560 + 80 * v, .14, .022, 'wood', 1, v), (0, .6, thump(280, 130, .08, .018)))


HIT = dict(soldier=h_soldier, heroine=h_heroine, bunny=h_bunny, robot=h_robot, monster=h_monster, wooden=h_wooden)


# --- voices: a yelp when it hurts, a cheer when it pops someone -----------------------------------

VOICE = dict(
    soldier=dict(hurt=lambda: voice([(0, 300), (.05, 390), (.17, 230)], 'au', .17, 1.35), cheer=lambda: mix(voice([(0, 260), (.10, 330)], 'ua', .12, 1.35), (.13, 1, voice([(0, 390), (.08, 460), (.26, 340)], 'a', .26, 1.35)))),
    heroine=dict(hurt=lambda: voice([(0, 560), (.05, 780), (.17, 520)], 'ie', .17, 1.62), cheer=lambda: mix(voice([(0, 520), (.10, 640)], 'ie', .11, 1.62), (.12, 1, voice([(0, 740), (.12, 990), (.30, 830)], 'ei', .30, 1.62, vib=.035)))),
    bunny=dict(hurt=lambda: voice([(0, 800), (.04, 1120), (.14, 760)], 'iu', .14, 1.85), cheer=lambda: mix(*[(i * .105, 1, voice([(0, 700 + 120 * i), (.05, 1000 + 120 * i), (.09, 800 + 90 * i)], 'ui', .095, 1.85)) for i in range(3)])),
    robot=dict(hurt=lambda: mix(square(glide([(0, 700), (.06, 700), (.061, 420), (.16, 330)], .16), .16, 9) * curve([(0, 0), (.01, 1), (.14, .8), (.16, 0)], .16)),
               cheer=lambda: mix(*[(i * .075, 1, square(note(m), .07, 9) * curve([(0, 0), (.006, 1), (.055, .8), (.07, 0)], .07)) for i, m in enumerate((72, 76, 79, 84))])),
    monster=dict(hurt=lambda: voice([(0, 190), (.07, 260), (.22, 130)], 'wo', .22, 1.05, .7, .1), cheer=lambda: mix(*[(i * .13, 1, voice([(0, 170 + 25 * i), (.05, 240 + 30 * i), (.12, 160)], 'wa', .12, 1.05, .7, .1)) for i in range(3)])),
    wooden=dict(hurt=lambda: voice([(0, 420), (.05, 540), (.16, 360)], 'oe', .16, 1.5, 1.0), cheer=lambda: mix(voice([(0, 380), (.13, 520)], 'wa', .13, 1.5), (.14, 1, voice([(0, 620), (.07, 690), (.24, 470)], 'io', .24, 1.5)))),
)
