"""Menu clicks, marks for the shooter, and the short stings around a match."""
from synth import *
from guns import clack, click, ratchet

bar = lambda m, sec=.5, half=.10, s=1: strike(note(m), sec, half, 'bar', .15, s)
bell = lambda m, sec=.8, half=.16, s=1: strike(note(m), sec, half, 'bell', .05, s)


def toot(m, sec, s=1):   # a toy trumpet
    f = note(m) * (1 + .006 * sine(6, sec)); return low(square(f, sec, 13, .8) + .4 * saw(f, sec, 12), 3600) * curve([(0, 0), (.015, 1), (max(.02, sec - .04), .75), (sec, 0)], sec) * .5


def fanfare(notes, gap): return mix(*[(at * gap, 1, toot(m, L * gap)) for at, m, L in notes])


UI = dict(
    tap=(lambda: mix(strike(880, .07, .012, 'plastic', .7), (0, .5, thump(240, 130, .05, .012))), -20),
    back=(lambda: mix(strike(620, .07, .013, 'plastic', .6), (.035, .6, strike(470, .07, .013, 'plastic', .3, 2))), -20),
    step=(lambda: click(1500), -23),
    go=(lambda: room(mix(clack(700), (.02, .8, cork(320, 980)), (.05, .6, bar(79)), (.12, .7, bar(84))), .15), -16),
    count=(lambda: bar(76, .35, .06), -17),
    whistle=(lambda: room(sine(2350 * (1 + .025 * square(38, .55, 3)), .55, .3 * noise(.55, 4)) * curve([(0, 0), (.02, 1), (.42, .9), (.55, 0)], .55), .25, .4), -15),
    low_clock=(lambda: mix(strike(1250, .08, .014, 'wood', .5), (.10, .6, strike(980, .08, .014, 'wood', .4, 2))), -19),
    hit_mark=(lambda: mix(strike(2100, .05, .010, 'plastic', .4), (0, .5, strike(3150, .05, .010, 'plastic', 0, 2))), -21),
    head_mark=(lambda: mix(strike(2500, .14, .03, 'bell', .4), (.045, .8, strike(3340, .16, .035, 'bell', .2, 2))), -18),
    pop_mark=(lambda: room(mix(cork(500, 1700, .07), (.03, .8, bell(88, .5, .10)), (.10, .9, bell(95, .6, .12, 2))), .2), -15),
    streak=(lambda: mix(*[(i * .06, .8, bell(m, .5, .10, i)) for i, m in enumerate((84, 88, 91, 96))]), -16),
    win=(lambda: room(mix(fanfare([(0, 67, .9), (1, 67, .5), (1.5, 72, .9), (2.5, 76, .9), (3.5, 79, 1.4), (5, 76, .9), (6, 79, 4)], .13), *[(.13 * (6 + .55 * i), .5, bell(m, 1, .2, i)) for i, m in enumerate((84, 88, 91, 96, 100))]), .25, .5), -13),
    lose=(lambda: room(mix(*[(i * .24, 1, toot(m, .22 if i < 3 else .75) * (1 if i < 3 else 1 + .35 * sine(6.5, .75))) for i, m in enumerate((67, 65, 64, 60))]), .2, .4), -14),
    tie=(lambda: room(fanfare([(0, 67, .9), (1, 72, .9), (2, 67, .9), (3, 72, 2.5)], .15), .2, .4), -14),
    lesson_done=(lambda: room(mix(*[(i * .09, .8, bar(m, .6, .12, i)) for i, m in enumerate((72, 76, 79, 84))]), .2), -16),
)
