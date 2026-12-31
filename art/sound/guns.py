"""The seven blasters: fire, reload and empty. Toys, so corks, springs, clacks and zaps, and still a punch in the chest.

A reload lasts as long as the weapon's `reload` in data/rulesets/standard/weapons.cfg: the last clack is the gun ready."""
from synth import *


def clack(f=900, s=1, half=.02): return mix(strike(f, .12, half, 'plastic', .8, s), (.0, .4, strike(f * .47, .12, half * 1.3, 'plastic', 0, s + 3)))
def click(f=2100, s=1): return strike(f, .05, .006, 'plastic', .9, s)
def ratchet(k, gap, f=1500, s=1): return mix(*[(i * gap, .6 + .4 * i / k, click(f * (1 + .035 * i), s + i)) for i in range(k)])


# --- fire: one call per variant -----------------------------------------------------------------

def pistol(v):          # a pop gun: cork, spring, small bark
    return room(mix(cork(300 + 14 * v, 980, .08, v), (0, .9, thump(420, 120, .12, .025)), (.001, .75, puff(.12, .016, 700, 7500, v + 3)),
                    (.012, .5, clack(1250 + 40 * v, v)), (.02, .16, boing(620, .16, .04, 24, .2))), .16)


def uzi(v):             # a rattle: dry, high, quick
    return room(mix((0, .9, thump(520, 170, .07, .014)), (0, .95, puff(.07, .011, 1100, 9000, v + 11)), (.002, .7, strike(1500 + 70 * v, .07, .011, 'plastic', .6, v)),
                    (.0, .5, square(glide([(0, 900 + 30 * v), (.03, 260)], .04), .04) * decay(.04, .010))), .10)


def smg(v):             # goo: a wet blip that drops
    return room(mix(jelly(620 + 40 * v, 210, .10, .026, 30, v), (0, .7, bubble(420 + 30 * v, .045)), (0, .7, thump(380, 130, .07, .016)), (0, .5, puff(.05, .009, 1500, 8000, v + 5))), .09)


def assault_rifle(v):   # the soldier's: a hard bark with a spring behind it
    return room(mix((0, 1.0, drive(thump(360, 92, .16, .032), 2.2)), (0, 1.0, drive(puff(.16, .022, 500, 6500, v + 21), 1.8)), (.001, .6, clack(780 + 25 * v, v)),
                    (.0, .45, saw(glide([(0, 1300 + 40 * v), (.045, 220)], .07), .07) * decay(.07, .016)), (.018, .14, boing(480, .16, .035, 28, .25))), .15)


def pump_shotgun(v):    # one big cork, then the pump
    boom = mix(drive(thump(300, 58, .36, .075), 2.4), (0, 1.1, drive(puff(.34, .045, 260, 5200, v + 31), 2.0)), (0, .8, cork(190, 620, .12, v)), (.004, .35, scatter(lambda i, r: click(r.uniform(1400, 2900), i), 9, .10, v)))
    return room(mix(boom, (.30, .34, clack(560, 5, .03)), (.30, .22, band(noise(.10, 7), 900, 3800) * curve([(0, 0), (.05, 1), (.1, 0)], .1)), (.43, .42, clack(690, 8, .03))), .2, .3)


def sniper_rifle(v):    # the robot's cold beam: a crack and a long falling ring
    zap = sine(glide([(0, 5200), (.05, 1500), (.5, 420)], .5), .5, 1.6 * sine(170, .5)) * decay(.5, .07)
    return room(mix(drive(puff(.10, .012, 1200, 14000, v + 41), 2.6), (0, .95, drive(thump(420, 70, .3, .05), 2)), (0, .62, zap), (.02, .30, strike(1320, .7, .13, 'glass', 0, 3)), (.5, .2, click(1500, 3)), (.58, .26, clack(980, 4))), .3, .5)


def rocket_launcher(v): # a hollow thoomp, then the firework goes
    whoosh = sweep(noise(.75, v + 51), glide([(0, 500), (.12, 2600), (.75, 900)], .75), 1.6, 'band') * curve([(0, 0), (.05, 1), (.25, .7), (.75, 0)], .75)
    whistle = sine(glide([(0, 700), (.2, 1500), (.7, 2100)], .7) * (1 + .02 * sine(31, .7)), .7) * curve([(0, 0), (.1, 1), (.7, 0)], .7)
    return room(mix(drive(thump(210, 62, .4, .085), 2.2), (0, .7, cork(140, 420, .14, v)), (0, .7, puff(.2, .04, 200, 2600, v)), (.03, .95, whoosh), (.06, .10, whistle)), .22, .35)


FIRE = dict(pistol=(pistol, 3, -13), uzi=(uzi, 4, -15.5), smg=(smg, 4, -16), assault_rifle=(assault_rifle, 4, -13), pump_shotgun=(pump_shotgun, 2, -9.5), sniper_rifle=(sniper_rifle, 2, -9.5), rocket_launcher=(rocket_launcher, 2, -10))


# --- reload: `sec` is the weapon's reload time ---------------------------------------------------

def slide(sec, lo, hi, s=1, up=True): return sweep(noise(sec, s), glide([(0, lo), (sec, hi)] if up else [(0, hi), (sec, lo)], sec), 2.2, 'band') * curve([(0, 0), (sec * .4, 1), (sec, 0)], sec)


def r_pistol(sec): return mix((0, .7, click(1700, 1)), (.05, .5, slide(.14, 900, 2600, 2)), (sec * .45, .9, clack(820, 3)), (sec * .62, .35, boing(700, .2, .05, 20, .25)), (sec - .17, .6, slide(.09, 1400, 3400, 4)), (sec - .07, 1, clack(1300, 5)))
def r_uzi(sec): return mix((0, .8, click(2300, 1)), (.06, .45, slide(.12, 1200, 3600, 2, False)), (sec * .42, 1, clack(1050, 3, .014)), (sec * .55, .6, ratchet(4, .045, 1900, 4)), (sec - .16, .7, clack(1500, 6, .012)), (sec - .07, .95, clack(1900, 7, .012)))
def r_smg(sec): return mix((0, .8, bubble(300, .10)), (.14, .8, jelly(260, 140, .3, .10, 9, 2)), *[(sec * .38 + i * .13, .75, bubble(260 + 60 * i, .09)) for i in range(5)], (sec - .16, .9, cork(240, 700, .09, 3)), (sec - .07, .7, clack(1100, 5)))
def r_rifle(sec): return mix((0, .8, clack(1400, 1, .012)), (.07, .5, slide(.18, 700, 2200, 2, False)), (sec * .40, 1, clack(560, 3, .03)), (sec * .40 + .06, .6, clack(900, 4)), (sec * .68, .7, slide(.12, 900, 3000, 5)), (sec * .68 + .13, .9, clack(1050, 6)), (sec - .08, 1, clack(760, 7, .026)))
def r_shotgun(sec): return mix(*[(.12 + i * (sec - .75) / 3, .85, mix(strike(520 + 45 * i, .12, .022, 'wood', .5, i), (.05, .7, click(1500 + 90 * i, i)))) for i in range(4)], (sec - .30, .8, slide(.11, 600, 2000, 5, False)), (sec - .20, .9, clack(560, 6, .03)), (sec - .08, 1, clack(720, 7, .03)))
def r_sniper(sec): return mix((0, .8, clack(1100, 1)), (.10, .5, slide(.16, 1000, 3200, 2)), (sec * .32, .5, sine(glide([(0, 300), (sec * .45, 1250)], sec * .45), sec * .45) * curve([(0, 0), (sec * .1, .5), (sec * .42, .7), (sec * .45, 0)], sec * .45)), (sec * .78, .6, strike(1320, .4, .09, 'glass', .2, 3)), (sec - .20, .7, slide(.10, 1400, 3600, 4, False)), (sec - .08, 1, clack(980, 5)))
def r_rocket(sec): return mix((0, .9, clack(420, 1, .04)), (.12, .5, slide(.3, 400, 1200, 2)), (sec * .25, .55, ratchet(12, sec * .028, 1100, 3)), (sec * .62, .8, slide(.45, 300, 1500, 4)), (sec * .62 + .45, 1, strike(210, .3, .06, 'plastic', .5, 5)), (sec - .22, .6, boing(330, .2, .06, 16, .3)), (sec - .08, 1, clack(520, 6, .035)))


RELOAD = dict(pistol=r_pistol, uzi=r_uzi, smg=r_smg, assault_rifle=r_rifle, pump_shotgun=r_shotgun, sniper_rifle=r_sniper, rocket_launcher=r_rocket)


# --- empty: the trigger with nothing behind it ---------------------------------------------------

EMPTY = dict(
    pistol=lambda: mix(click(1500, 1), (.035, .45, boing(900, .10, .025, 30, .2))),
    uzi=lambda: mix(click(2300, 1), (.022, .8, click(1900, 2))),
    smg=lambda: mix(bubble(340, .05), (.045, .6, click(1500, 2)), (.06, .4, puff(.10, .03, 500, 2200, 3))),
    assault_rifle=lambda: mix(clack(1250, 1, .010), (.03, .5, click(900, 2))),
    pump_shotgun=lambda: mix(strike(560, .10, .016, 'wood', .7, 1), (.05, .5, clack(760, 2))),
    sniper_rifle=lambda: mix(click(1700, 1), (.02, .5, sine(glide([(0, 900), (.16, 220)], .16), .16) * decay(.16, .04))),
    rocket_launcher=lambda: mix(clack(420, 1, .03), (.04, .5, puff(.18, .05, 180, 900, 2))),
)
