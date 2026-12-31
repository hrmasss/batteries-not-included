"""What flies out when a toy pops: each toy its own stuff. Picture px, each bit about (0, 0)."""
from body import *

STEEL = Mat('#1c0b06', '#4d6a78', '#8aa6af', '#b9d0d4', '#f0f8f8'); ORG = Mat('#1c0b06', '#a8420c', '#ec7420', '#ffa04e', '#ffd9a8')
WOOD = Mat('#1d0b05', '#a9632f', '#e5a868', '#f8cc90', '#fff0dc'); DARKW = Mat('#1d0b05', '#4a2412', '#7d4420', '#a8683a', '#d8a878')
COTTON = Mat('#4a3a44', '#cdbfc6', '#f6eff0', '#ffffff', '#ffffff'); PINK = Mat('#200a08', '#b03c54', '#ea7088', '#f8979f', '#ffd4d2')
BLUE = Mat('#10162a', '#33608f', '#5f9ac8', '#83b8de', '#bcd9ee'); OLIVE = Mat('#141005', '#39460f', '#66791f', '#8b9c36', '#c8d284')
PLUM = Mat('#1a0612', '#47193d', '#7b356c', '#954485', '#e0a0d4')


def star(r, n=5, k=.45, a=-90): return rpoly([(math.cos(math.radians(a + i * 180 / n)) * r * (k if i % 2 else 1), math.sin(math.radians(a + i * 180 / n)) * r * (k if i % 2 else 1)) for i in range(2 * n)], 5)


def gear(pen, m, r=40, n=8):
    t = [poly([turn(q, i * 360 / n) for q in ((-r * .2, -r * .7), (-r * .15, -r * 1.12), (r * .15, -r * 1.12), (r * .2, -r * .7))]) for i in range(n)]
    pen.form(cut(union(oval(0, 0, r * .86, r * .86), *t), oval(0, 0, r * .3, r * .3)), m, 9, 4, .4)


def coil(pen):
    p = curve([(-20 if i % 2 else 20, -48 + i * 12) for i in range(9)], False); pen.line(p, STEEL.line, 21); pen.line(p, STEEL.mid, 11); pen.line(moved(p, -2, -2), STEEL.rim, 4)


def nut(pen):
    pen.form(cut(rpoly([turn((0, -34), i * 60) for i in range(6)], 5), oval(0, 0, 14, 14)), ORG, 8, 4, .4)


def bolt(pen):
    pen.form(rbox(-10, -14, 20, 56, 5), STEEL, 6, 3, .3)
    for y in (0, 12, 24): pen.line(poly([(-10, y + 3), (10, y - 3)], False), STEEL.dark, 3.5)
    pen.form(rbox(-24, -36, 48, 24, 8), STEEL, 7, 4, .4)


def splinter(pen): pen.form(poly([(-50, 6), (-18, -12), (28, -9), (56, 2), (20, 6), (30, 14), (-22, 12)]), WOOD, 6, 4, .4); pen.brush([(-36, 4), (0, -2), (34, 0)], 3, WOOD.dark, .8)


def peg(pen):
    pen.form(rbox(-38, -14, 76, 28, 12), WOOD, 8, 4, .4); pen.form(oval(34, 0, 11, 14), DARKW, 4, 2, .3)


def curl(pen):
    q = [(34, 26), (4, 34), (-26, 18), (-28, -12), (-4, -28), (20, -16), (18, 6), (0, 10)]; p = curve(q, False)
    pen.line(p, WOOD.line, 23); pen.line(p, WOOD.mid, 13); pen.line(moved(p, -2, -2), WOOD.rim, 4)


def puff(pen, m=COTTON):
    p = union(oval(-20, 6, 27, 24), oval(14, 10, 28, 23), oval(-4, -14, 29, 25), oval(24, -8, 20, 18)); pen.form(p, m, 12, 4, .5, soft=9, lw=5)


def button(pen):
    pen.form(oval(0, 0, 30, 30), DARKW, 8, 4, .4); pen.line(oval(0, 0, 21, 21), DARKW.dark, 4)
    for a in ((-10, -10, 10, 10), (10, -10, -10, 10)): pen.line(poly([a[:2], a[2:]], False), '#4a2c08', 10); pen.line(poly([a[:2], a[2:]], False), '#f7cc48', 6)


def scrap(pen, m): pen.ink(curve([(-34, -26), (6, -34), (36, -18), (30, 24), (-8, 34), (-38, 14)]), m.line); patch(pen, [(-34, -26), (6, -34), (36, -18), (30, 24), (-8, 34), (-38, 14)], m, 9, 20)


def heart(pen):
    p = curve([(0, -14, 0), (-16, -34), (-40, -26), (-38, 4), (0, 38, 0), (38, 4), (40, -26), (16, -34)]); pen.form(p, PINK, 10, 5, .4); pen.glow(-18, -14, 11, 8, '#fff2f0', .95, -30)


def lockbit(pen): lock(pen, [(-40, 20), (-34, -20), (0, -38), (34, -20), (36, 10), (14, 26), (-4, 10), (6, -4), (0, -14), (-14, 4), (-18, 34)], [[(-30, 14), (-22, -14), (4, -26), (24, -10), (18, 12)]], Hair('#230903', '#2a0b04', '#55200c', '#9f491d', '#cb6b34', '#f3a066', '#fbdbd3'))


def tag(pen):
    pen.form(cut(rbox(-20, -34, 40, 66, 14), oval(0, -22, 5, 5)), STEEL, 8, 4, .4)
    for y in (-4, 8, 20): pen.line(poly([(-11, y), (11, y)], False), STEEL.dark, 4)


def badge(pen):
    for y in (-14, 10): plate(pen, [(-34, y + 14), (0, y - 12), (34, y + 14), (34, y + 28), (0, y + 3), (-34, y + 28)], lw=6, r=3)


def chip(pen, m): pen.form(rpoly([(-30, -10), (4, -30), (32, -4), (12, 26), (-20, 18)], 5), m, 9, 4, .4)


def blob(pen, c, big=1.0):
    m = Mat(blend(c, '#1a0612', .82), blend(c, '#3a0a40', .4), c, blend(c, '#ffffff', .35), '#ffffff')
    pen.form(curve([(-34 * big, 4), (-22 * big, -28 * big), (12 * big, -32 * big), (36 * big, -6), (24 * big, 28 * big), (-10 * big, 32 * big)]), m, 13, 4, .5, soft=9); pen.glow(-10 * big, -14 * big, 12, 8, '#ffffff', .9, -30)


BITS = {
    'soldier': dict(badge=badge, tag=tag, chip_a=lambda p: chip(p, OLIVE), chip_b=lambda p: chip(p, DARKW)),
    'heroine': dict(heart=heart, star=lambda p: p.form(star(42), GOLD, 9, 5, .4), curl=lockbit, scrap=lambda p: chip(p, PLUM)),
    'bunny': dict(puff=puff, button=button, scrap_a=lambda p: scrap(p, PINK), scrap_b=lambda p: scrap(p, BLUE)),
    'robot': dict(gear=lambda p: gear(p, STEEL), cog=lambda p: gear(p, ORG, 30, 7), spring=coil, nut=nut, bolt=bolt),
    'wooden': dict(splinter=splinter, peg=peg, curl=curl),
    'monster': {f'blob_{i}': (lambda p, c=c, k=k: blob(p, c, k)) for i, (c, k) in enumerate((('#ff4a6e', 1.1), ('#ff9a1e', .9), ('#ffd21e', 1.0), ('#3ecf7a', .8), ('#38a8e8', 1.0), ('#9a5ce0', .85)))},
}
