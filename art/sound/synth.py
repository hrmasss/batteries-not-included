"""Sound engine: oscillators, noise, struck things, springs, squeaks, plucks, rooms. numpy and scipy, no recordings in.

Every sound is a mono array at SR. Times are seconds, pitches Hz, levels 0 to 1."""
import math
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
TAU = 2 * math.pi


def n(sec): return max(1, int(round(sec * SR)))
def silence(sec): return np.zeros(n(sec))
def times(sec): return np.arange(n(sec)) / SR
def db(x): return 10 ** (x / 20)
def rng(seed): return np.random.default_rng(seed)
def note(m): return 440.0 * 2 ** ((m - 69) / 12)            # MIDI number to Hz


def curve(points, sec):
    """A line through (time, value) points, straight between them."""
    t = times(sec)
    return np.interp(t, [p[0] for p in points], [p[1] for p in points])


def glide(points, sec):
    """The same for pitch: even steps to the ear, so it is straight in octaves."""
    return np.exp(curve([(t, math.log(max(v, 1e-3))) for t, v in points], sec))


def decay(sec, half, attack=0.001):
    """Falls to half every `half` seconds, after a short rise."""
    t = times(sec)
    e = 0.5 ** (t / half)
    a = n(attack)
    e[:a] *= np.linspace(0, 1, a)
    return e * tail(len(e))


def tail(k, sec=0.008):
    """A short fade at the end, so nothing clicks."""
    w = np.ones(k); m = min(k, n(sec)); w[k - m:] = np.linspace(1, 0, m); return w


def phase(freq, sec): return np.cumsum(np.broadcast_to(freq, n(sec)) / SR) * TAU


def sine(freq, sec, fm=0.0): return np.sin(phase(freq, sec) + fm)
def tri(freq, sec): return 2 / math.pi * np.arcsin(np.sin(phase(freq, sec)))


def saw(freq, sec, parts=24, slope=1.0):
    """Band-limited: a sum of sines, so it never whistles."""
    f = np.broadcast_to(freq, n(sec)); p = phase(freq, sec); out = np.zeros(n(sec))
    for k in range(1, parts + 1): out += np.where(f * k < SR * .45, np.sin(p * k) / k ** slope, 0)
    return out * .6


def square(freq, sec, parts=15, slope=1.0):
    f = np.broadcast_to(freq, n(sec)); p = phase(freq, sec); out = np.zeros(n(sec))
    for k in range(1, parts + 1, 2): out += np.where(f * k < SR * .45, np.sin(p * k) / k ** slope, 0)
    return out * .8


def noise(sec, seed=1): return rng(seed).uniform(-1, 1, n(sec))


def low(x, hz, order=2): return sosfilt(butter(order, min(hz, SR * .49), 'low', fs=SR, output='sos'), x)
def high(x, hz, order=2): return sosfilt(butter(order, hz, 'high', fs=SR, output='sos'), x)
def band(x, lo, hi, order=2): return sosfilt(butter(order, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x)


def sweep(x, hz, q=1.0, kind='low'):
    """A filter whose corner moves: `hz` is one value per sample."""
    hz = np.broadcast_to(hz, len(x)); g = np.tan(np.pi * np.minimum(hz, SR * .45) / SR); k = 1 / q
    a, b, out = 0.0, 0.0, np.empty(len(x))
    a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
    for i in range(len(x)):
        v3 = x[i] - b; v1 = a1[i] * a + a2[i] * v3; v2 = b + a2[i] * a + a3[i] * v3
        a = 2 * v1 - a; b = 2 * v2 - b
        out[i] = v2 if kind == 'low' else (v1 if kind == 'band' else x[i] - k * v1 - v2)
    return out


def drive(x, k=2.0): return np.tanh(x * k) / math.tanh(k)


def mix(*parts, sec=None):
    """Lays (start, level, sound) on one track. A bare sound starts at 0 at full level."""
    p = [q if isinstance(q, tuple) else (0.0, 1.0, q) for q in parts]
    end = max(n(at) - 1 + len(s) if at else len(s) for at, _, s in p)
    out = np.zeros(max(end, n(sec) if sec else 0) + 1)
    for at, lv, s in p:
        i = int(round(at * SR)); out[i:i + len(s)] += s[:len(out) - i] * lv
    return out


# --- things that sound -------------------------------------------------------------------------

STUFF = {   # partials (ratio, level, half-life share): what a thing is made of
    'plastic': [(1, 1, 1), (1.83, .55, .6), (2.71, .4, .45), (4.1, .25, .3), (6.3, .12, .2)],
    'wood': [(1, 1, 1), (2.57, .5, .45), (4.95, .28, .25), (8.1, .1, .15)],
    'tin': [(1, .8, 1), (1.52, .7, .9), (2.36, .7, .8), (3.41, .5, .7), (4.63, .4, .6), (6.2, .28, .5), (8.4, .18, .4)],
    'bell': [(1, 1, 1), (2.0, .45, .8), (2.99, .35, .6), (4.07, .25, .4), (5.42, .16, .3)],
    'bar': [(1, 1, 1), (3.93, .42, .35), (9.2, .12, .15)],           # xylophone, tuned bar
    'glass': [(1, 1, 1), (2.32, .6, .7), (4.25, .35, .5), (6.63, .2, .4)],
}


def strike(freq, sec, half, stuff='plastic', click=.35, seed=1, bend=0.0):
    """Something hit once: its partials ring and die. `bend` raises the pitch at the hit."""
    out = np.zeros(n(sec)); r = rng(seed); t = times(sec); up = 1 + bend * np.exp(-t / .012)
    for ratio, lv, h in STUFF[stuff]:
        f = freq * ratio * (1 + r.uniform(-.012, .012))
        if f < SR * .45: out += lv * np.sin(phase(f * up, sec) + r.uniform(0, .6)) * decay(sec, half * h, .0006)
    if click: out[:n(.006)] += high(noise(.006, seed + 9), 1800) * np.linspace(1, 0, n(.006)) * click * 2
    return out * tail(len(out)) * .6


def thump(f0, f1, sec, half, bend=.03):
    """A soft low knock: a sine falling from f0 to f1."""
    t = times(sec); return np.sin(phase(f1 + (f0 - f1) * np.exp(-t / bend), sec)) * decay(sec, half, .0015)


def puff(sec, half, lo, hi, seed=1, attack=.001): return band(noise(sec, seed), lo, hi) * decay(sec, half, attack) * 2


def cork(f0=320, f1=900, sec=.09, seed=1):
    """A cork leaving a bottle: a quick rise and a breath."""
    return mix(sine(glide([(0, f0), (.028, f1), (sec, f1 * 1.15)], sec), sec) * decay(sec, .018), (0, .5, puff(sec, .012, 900, 5000, seed)))


def boing(freq, sec, half, wob=11, depth=.38, seed=1, grit=.25):
    """A spring let go: a twang whose pitch swings and settles."""
    t = times(sec); w = np.exp(-t / (half * 1.6)); rate = wob * (1 + .6 * t / sec)
    f = freq * (1 + depth * w * np.sin(TAU * rate * t)); p = phase(f, sec)
    s = np.sin(p) + .5 * np.sin(p * 2 + .4) + .3 * np.sin(p * 3.02) + grit * np.sin(p * 5.4) * w
    return s * decay(sec, half, .002) * .5


def squeak(points, sec, half=None, breath=.12, seed=1, q=3.0, wob=0.0):
    """A squeezed rubber toy. `points` is its pitch line."""
    t = times(sec); f = glide(points, sec) * (1 + wob * np.sin(TAU * 27 * t))
    s = saw(f, sec, 12, .9) + breath * band(noise(sec, seed), 1500, 7000)
    s = .55 * band(s, 1400, 5200) + .35 * band(s, 700, 1500) + .25 * low(s, 900)
    e = curve([(0, 0), (.012, 1), (sec * .75, .8), (sec, 0)], sec) if half is None else decay(sec, half, .008)
    return s * e


def jelly(f0, f1, sec, half, wob=16, seed=1):
    """Goo: a round low note whose vowel wobbles."""
    t = times(sec); f = glide([(0, f0), (sec, f1)], sec) * (1 + .12 * np.sin(TAU * wob * t) * np.exp(-t / half))
    s = saw(f, sec, 14, 1.1) + .15 * noise(sec, seed)
    return sweep(s, 500 + 900 * np.abs(np.sin(TAU * wob * .5 * t + .5)) * np.exp(-t / (half * 1.5)) + f, 4.5) * decay(sec, half, .004) * .8


def bubble(f0, sec=.07): return sine(glide([(0, f0), (sec, f0 * 2.4)], sec), sec) * curve([(0, 0), (.006, 1), (sec * .5, .6), (sec, 0)], sec)


def pluck(freq, sec, bright=.5, seed=1, damp=.996):
    """A plucked string (Karplus and Strong's loop)."""
    k = SR / freq; m = int(k); frac = k - m; buf = low(noise(m / SR + .001, seed)[:m + 1], 1200 + 9000 * bright); total = n(sec); out = np.zeros(total)
    y = np.concatenate([buf, np.zeros(total)])
    for i in range(m + 1, m + 1 + total):
        a = y[i - m] * (1 - frac) + y[i - m - 1] * frac; b = y[i - m + 1] * (1 - frac) + y[i - m] * frac if m > 1 else a
        y[i] = damp * .5 * (a + b)
    out[:] = y[m + 1:m + 1 + total]; return out * tail(total, .02) * 1.6


def scatter(make, count, span, seed=1, fade=.5, first=0.0):
    """Many small things landing: `make(i, r)` gives one sound, they come thick then thin."""
    r = rng(seed); at = np.sort(r.beta(1.0, 2.0, count)) * span + first
    return mix(*[(float(a), float((1 - fade * (a - first) / span) * r.uniform(.55, 1)), make(i, r)) for i, a in enumerate(at)])


VOWELS = {'a': (800, 1250, 2700), 'e': (480, 2100, 2800), 'i': (320, 2500, 3300), 'o': (460, 850, 2600), 'u': (330, 750, 2500), 'w': (280, 620, 2300)}


def voice(points, vowels, sec, size=1.35, buzz=.9, breath=.05, vib=.02, seed=1, source='saw'):
    """A small toy's voice: a buzz through a mouth that moves from vowel to vowel. No words."""
    t = times(sec); f = glide(points, sec) * (1 + vib * np.sin(TAU * 7.5 * t))
    src = (saw if source == 'saw' else square)(f, sec, 26, buzz) + breath * noise(sec, seed); out = np.zeros(n(sec)); k = len(vowels) - 1 or 1
    for j, (lv, q) in enumerate(((1, 5), (.75, 7), (.3, 8))):
        line = curve([(sec * i / k, VOWELS[v][j] * size) for i, v in enumerate(vowels)], sec)
        out += lv * sweep(src, line, q, 'band') / q * 3
    return out * curve([(0, 0), (.018, 1), (sec * .7, .85), (sec, 0)], sec)


# --- finishing ---------------------------------------------------------------------------------

_rooms = {}


def room(x, wet=.12, size=.22, bright=5200, seed=4):
    """A small bedroom around it: a short cloud of echoes."""
    key = (size, bright, seed)
    if key not in _rooms:
        k = size * 1.6; ir = noise(k, seed) * 0.5 ** (times(k) / (size * .28)); ir = low(ir, bright); ir[:n(.004)] = 0
        for d, a in ((.007, .6), (.0113, .45), (.0171, .4), (.0239, .3)): ir[n(d)] += a * 6
        _rooms[key] = ir / np.sqrt((ir ** 2).sum())
    w = fftconvolve(x, _rooms[key]); out = np.zeros(len(w)); out[:len(x)] = x
    return out + w * wet


def loud(x):
    """How loud it seems: the strongest 50 ms, with bass counted less, as ears do."""
    y = high(x, 150, 1); y = y + .6 * band(y, 1500, 6000); k = n(.05)
    if len(y) < k: y = np.pad(y, (0, k - len(y)))
    p = np.convolve(y ** 2, np.ones(k) / k, 'valid'); return 10 * math.log10(p.max() + 1e-12)


def finish(x, level=-14.0, ceil=.93, fade=.012, trim=True):
    """Levels it by ear (`loud`, dB), rounds off peaks, trims the silent end."""
    x = x - x.mean(); x = high(x, 28, 1)
    for _ in range(3):
        x = x * db(level - loud(x)); p = np.abs(x).max()
        if p > ceil: x = ceil * np.tanh(x / ceil * 1.15) / math.tanh(1.15 * max(1, p / ceil)) if p > ceil * 2.2 else ceil * np.tanh(x / ceil)
    if trim:
        loudest = np.abs(x).max(); keep = np.nonzero(np.abs(x) > loudest * db(-58))[0]; x = x[:min(len(x), keep[-1] + n(.02))]
    m = min(len(x), n(fade)); x[-m:] *= np.linspace(1, 0, m); return x
