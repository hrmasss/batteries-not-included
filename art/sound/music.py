"""The two tunes, both ours: a stroll for the menu and a scramble for the match. Toy piano, xylophone, ukulele,
a toy trumpet, a rubber bass and a box of drums. A tune is a ring: what rings past the end sounds at the start, so it loops
without a seam."""
import functools, re
from synth import *

NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(s):
    m = re.match(r'([A-G])([#b]?)(-?\d)', s); return NAMES[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * (int(m[3]) + 1)


def line(text):
    """'C5:2 r:1 F5:1' to (start, MIDI, length) in eighths."""
    at, out = 0, []
    for w in text.replace('|', ' ').split():
        p, l = w.split(':'); l = float(l)
        if p != 'r': out.append((at, midi(p), l))
        at += l
    return out, at


CHORDS = {'F': (53, 57, 60), 'Dm': (50, 53, 57), 'Gm': (55, 58, 62), 'C': (48, 52, 55), 'C7': (52, 55, 58), 'Bb': (50, 53, 58), 'Am': (52, 57, 60), 'G': (50, 55, 59), 'E': (52, 56, 59)}
ROOT = {'F': 41, 'Dm': 38, 'Gm': 43, 'C': 36, 'C7': 36, 'Bb': 46, 'Am': 45, 'G': 43, 'E': 40}


class Ring:
    def __init__(s, beats, bpm, swing=0.0):
        s.beat = 60 / bpm; s.swing = swing; s.len = int(round(beats * s.beat * SR)); s.dry = np.zeros((2, s.len)); s.wet = np.zeros((2, s.len))

    def at(s, eighth):      # swing holds back every second eighth
        whole = math.floor(eighth); late = s.swing if whole % 2 else 0
        return (eighth + late) * s.beat / 2

    def put(s, eighth, x, lv=1.0, pan=0.0, room=.2):
        i = int(round(s.at(eighth) * SR)); k = (i + np.arange(len(x))) % s.len
        for c, g in enumerate((math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4))):
            np.add.at(s.dry[c], k, x * lv * g * 1.2); np.add.at(s.wet[c], k, x * lv * g * room)

    def master(s, level):
        out = []
        for c in range(2):
            k = .5; ir = noise(k, 20 + c) * 0.5 ** (times(k) / .085); ir = high(low(ir, 4800), 250); ir /= np.sqrt((ir ** 2).sum()); w = np.zeros(s.len); w[:len(ir)] = ir
            y = s.dry[c] + np.fft.irfft(np.fft.rfft(s.wet[c]) * np.fft.rfft(w), s.len) * 1.6; out.append(y - y.mean())
        y = np.array(out); rms = math.sqrt((y ** 2).mean()); y *= db(level) / rms; return np.tanh(y * 1.05) / 1.05


@functools.lru_cache(None)
def piano(m): return mix(strike(note(m), 1.1, .16, 'bell', .10, m), (0, .5, strike(note(m), .5, .06, 'bar', .2, m))) * .8
@functools.lru_cache(None)
def xylo(m): return mix(strike(note(m), .55, .075, 'bar', .22, m), (0, .3, strike(note(m) * .5, .12, .02, 'wood', 0, m)))
@functools.lru_cache(None)
def uke(m): return low(pluck(note(m), .7, .35, m, .9925), 4200)
@functools.lru_cache(None)
def bass(m, l): return low(tri(note(m) * (1 + .03 * np.exp(-times(l) / .02)), l) + .35 * saw(note(m), l, 8), 700) * curve([(0, 0), (.008, 1), (l * .6, .55), (l, 0)], l)
@functools.lru_cache(None)
def horn(m, l):
    f = note(m) * (1 + .007 * np.sin(TAU * 5.6 * times(l)) * np.minimum(1, times(l) / .25)) * (1 - .05 * np.exp(-times(l) / .018)); x = square(f, l, 11, 1.0) + .5 * saw(f, l, 12)
    return low(x, 2900) * curve([(0, 0), (.018, 1), (.09, .72), (max(.1, l - .05), .62), (l, 0)], l) * .42
@functools.lru_cache(None)
def whistle(m, l):
    f = note(m) * (1 + .010 * np.sin(TAU * 5.2 * times(l)) * np.minimum(1, times(l) / .2)); return (sine(f, l) + .10 * sine(f * 2, l) + .05 * band(noise(l, m), 2000, 6000)) * curve([(0, 0), (.03, 1), (max(.05, l - .06), .8), (l, 0)], l) * .5


KICK = mix(thump(150, 52, .22, .05), (0, .2, puff(.02, .004, 1500, 6000, 1)))
SNARE = mix(puff(.16, .032, 1100, 7500, 2) * .8, (0, .6, thump(260, 185, .10, .022)))
RIM = strike(1120, .07, .010, 'wood', .4, 3)
HAT = high(puff(.05, .009, 6000, 15000, 4), 6500)
SHAKE = band(noise(.08, 5), 4500, 11000) * curve([(0, 0), (.03, 1), (.08, 0)], .08)
CLAP = mix(puff(.03, .006, 900, 5200, 6), (.011, .9, puff(.03, .006, 900, 5200, 7)), (.022, 1, puff(.12, .024, 900, 5200, 8)))
BLOCK_HI, BLOCK_LO = strike(980, .09, .014, 'wood', .3, 8), strike(690, .10, .017, 'wood', .3, 9)
SQUEAK = squeak([(0, 900), (.04, 1500), (.11, 1000)], .11, seed=3)
BOING = boing(330, .4, .10, 11, .3)


def menu():
    """'Shop window', F, 112 to the minute, swung. 16 bars."""
    r = Ring(64, 112, .22)
    A = 'C5:2 F5:1 E5:1 F5:2 A5:2 | G5:1 F5:1 D5:2 A4:2 D5:2 | Bb4:2 D5:1 F5:1 E5:2 D5:2 | C5:3 D5:1 C5:2 r:2 |' \
        'C5:2 F5:1 E5:1 F5:2 A5:2 | G5:1 A5:1 F5:2 D5:2 F5:2 | G5:2 F5:1 D5:1 E5:2 G5:2 | F5:4 r:1 C5:1 D5:1 E5:1 |'
    B = 'D5:3 F5:1 Bb5:2 A5:2 | A5:2 G5:1 F5:1 C5:4 | D5:3 F5:1 Bb5:2 C6:2 | G5:4 E5:2 C5:2 | C5:2 E5:1 G5:1 A5:2 G5:2 | F5:3 E5:1 D5:4 | G5:1 A5:1 Bb5:2 A5:2 G5:2 | G5:2 E5:1 D5:1 C5:2 r:2'
    notes, total = line(A + B); assert total == 128, total
    chords = 'F Dm Gm C7 F Dm Bb F Bb F Bb C Am Dm Gm C7'.split()
    for at, m, l in notes:
        sec = l * r.beat / 2 * .92
        if at < 64: r.put(at, piano(m), .62, .12, .3)
        else: r.put(at, whistle(m, round(sec, 3)), .42, -.1, .4); r.put(at, xylo(m), .20, .3)
    for b, c in enumerate(chords):
        o = b * 8; R = ROOT[c]; five = R + 7 if R < 43 else R - 5
        for k, m in ((0, R), (4, five)): r.put(o + k, bass(m, .42), .80, 0, .05)
        if b % 4 == 3: r.put(o + 6, bass(R + 2 if c != 'F' else R + 4, .22), .6, 0, .05)
        for k in (2, 6) if b < 8 else (2, 3, 6, 7):
            for j, m in enumerate(CHORDS[c]): r.put(o + k + j * .035, uke(m + 12), .26 if k % 2 == 0 else .16, -.35)
        r.put(o, KICK, .55, 0, .05); r.put(o + 4, KICK, .40, 0, .05); r.put(o + 2, RIM, .30, .25); r.put(o + 6, RIM, .30, .25)
        for k in range(8): r.put(o + k, SHAKE, .10 if k % 2 else .17, .45, .1)
        if b in (3, 11): r.put(o + 6, SQUEAK, .22, -.4); r.put(o + 7, SQUEAK, .16, .4)
        if b == 15: r.put(o + 6, BOING, .30, .2)
    return r.master(-19)


def match():
    """'Under the bed', A minor, 150 to the minute. 32 bars: riff, tune, break, tune again with everything on."""
    r = Ring(128, 150)
    RIFF = 'A4:1 C5:1 E5:1 A5:2 G5:1 E5:2 | D5:1 E5:1 D5:1 C5:2 A4:1 r:2 | A4:1 C5:1 F5:1 A5:2 G5:1 F5:2 | G5:1 F5:1 D5:1 B4:2 D5:1 D5:2 |' \
           'A4:1 C5:1 E5:1 A5:2 G5:1 E5:2 | D5:1 E5:1 G5:1 E5:2 D5:1 C5:2 | C5:1 D5:1 C5:1 A4:2 C5:1 D5:2 | E5:3 G#4:1 B4:1 E5:3'
    TUNE = 'G5:3 E5:1 C5:2 E5:2 | D5:3 B4:1 G4:2 B4:2 | C5:2 F5:2 A5:3 G5:1 | B5:4 G#5:4 | A5:3 G5:1 E5:2 C5:2 | D5:1 C5:1 D5:1 F5:3 A5:2 | G5:2 F5:1 E5:1 D5:2 B4:2 | A4:3 r:1 A4:1 B4:1 C5:1 D5:1'
    ch1, ch2 = 'Am Am F G Am Am F E'.split(), 'C G F E Am F G Am'.split(); chords = ch1 + ch2 + 'Am Am F F Am Am E E'.split() + ch2
    riff, t1 = line(RIFF); tune, t2 = line(TUNE); assert t1 == t2 == 64, (t1, t2)
    L = lambda l: round(l * r.beat / 2 * .9, 3)
    for at, m, l in riff: r.put(at, xylo(m), .50, .2, .25)
    for at, m, l in tune:
        r.put(64 + at, horn(m, L(l)), .52, -.12, .3)
        r.put(192 + at, horn(m, L(l)), .50, -.15, .3); r.put(192 + at, xylo(m + 12), .24, .3, .3)
    for b in range(16, 24):                 # the break: blocks answer a mumbling bass
        o = b * 8
        for k, x in ((0, BLOCK_HI), (3, BLOCK_LO), (4, BLOCK_HI), (6, BLOCK_LO), (7, BLOCK_LO)): r.put(o + k, x, .36, .4 if x is BLOCK_HI else -.4, .3)
        if b % 2: 
            for k, m in ((2, 'E5'), (3, 'D5'), (5, 'C5')): r.put(o + k, piano(midi(m)), .34, .1, .4)
        if b % 4 == 3: r.put(o + 6, SQUEAK, .25, -.3); r.put(o + 7, SQUEAK, .2, .3)
    for b, c in enumerate(chords):
        o = b * 8; R = ROOT[c]; brk = 16 <= b < 24
        pat = ((0, 0), (1.5, 0), (3, 7), (4, 12), (6, 7), (7, 5)) if not brk else ((0, 0), (3, 0), (4, 3 if c in ('Am',) else 4), (6, 7))
        for k, up in pat: r.put(o + k, bass(R - 12 + up if R + up > 52 else R + up, .19), .78, 0, .04)
        if not brk:
            for k in (1, 3, 5, 7):
                for j, m in enumerate(CHORDS[c]): r.put(o + k + j * .03, uke(m + 12), .17, -.4 if k % 4 == 1 else -.2, .15)
        for k in (0, 4) if brk else (0, 2.5, 4) if b % 2 else (0, 4, 5.5): r.put(o + k, KICK, .66, 0, .04)
        if not brk or b >= 22:
            for k in (2, 6): r.put(o + k, SNARE, .36, .05, .2); r.put(o + k, CLAP, .16 if b >= 24 else 0, -.2, .3)
        for k in range(8): r.put(o + k, HAT, .16 if k % 2 else .10, .35, .05)
        if b % 8 == 7:
            for i, k in enumerate((6, 6.5, 7, 7.5)): r.put(o + k, SNARE, .22 + .06 * i, .05, .2)
        if b == 15: r.put(o + 4, BOING, .35, .3)
    return r.master(-19)


MUSIC = dict(menu=menu, match=match)
