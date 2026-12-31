"""Firefighter: red helmet with a gold shield, turnout suit with reflective tape, black boots."""
from outfits.kit import *
import soldier as S

RED = Mat('#1d0504', '#7d0608', '#cf1410', '#ee3022', '#ffa79a')
BLK = Mat('#0c0807', '#191413', '#383130', '#5a514d', '#bcaea9')
SOL = Mat('#0c0807', '#38302e', '#5f5553', '#80746f', '#c2b2ad')
LTH = Mat('#160a05', '#3a1f10', '#653c22', '#8f5c38', '#cc9468')
BLT = Mat('#160a05', '#2a1509', '#4e2c18', '#6e432a', '#a87850')
SHIELD = Mat('#2a0f06', '#c07408', '#f6b41c', '#ffd84e', '#fff6b4')


class Look(dress(S.Soldier, GRN=RED, BT=BLK, SO=SOL, STRAP=LTH, BELT=BLT, LOOP=Mat('#1d0504', '#5a1c12', '#8f3a28', '#b05a44', '#d89a84'), COLLAR='#ff6a58')):
    CUFF = (.40, .535); HEM = .735; LACE = ('#f0b010', '#ffdf60', '#c9c2be')

    # helmet ---------------------------------------------------------------
    def under(s, pen):
        h = S.BROWN; m = RED
        und = curve([(297, 400), (306, 360), (346, 312), (440, 250), (560, 210), (680, 195), (750, 205), (795, 240), (808, 284), (796, 330), (768, 366), (742, 386), (600, 470), (480, 456), (410, 455), (356, 450), (320, 438), (302, 420)])
        nape = curve([(400, 440), (416, 474), (426, 482), (438, 484), (452, 495), (468, 494), (482, 502), (520, 502), (540, 440), (470, 400)])
        pen.ink(und, m.line); pen.ink(nape, h.line)
        if pen.phase == 'line': return
        pen.fill(und, '#5e0205')
        with pen.clip(und):
            pen.edge(und, '#a80a0c', 15, -14, 3, 1); pen.edge(und, '#a80a0c', -19, -8, 3, 1); pen.edge(und, m.mid, 7, -6, 1.2, 1); pen.edge(und, m.mid, -8, -4, 1.2, 1); pen.edge(und, m.light, -3, -1, 1, .8)
            pen.fill(oval(600, 310, 190, 150, -20), '#1d0203', .75, 24)
            back = Sheet([[(500, 250), (400, 290), (348, 350), (344, 400), (366, 440), (396, 470)], [(505, 270), (440, 320), (400, 370), (392, 410), (404, 440), (420, 470)]]); back.draw(pen, h, -.35, (.5, .5), seed=8, lw=5, locks=6)
        pen.fill(nape, h.dark); pen.edge(nape, h.light, 0, -7, 3, .6)
        for x in (430, 452, 476): pen.brush([(x + 10, 452), (x, 474), (x + 4, 492)], 5, h.line, .7)

    def helmet(s, pen):
        m = RED
        dome = curve([(333, 320, 0), (333, 262), (345, 213), (372, 163), (412, 124), (462, 96), (520, 80), (620, 90), (690, 126), (716, 156), (734, 200, 0), (640, 210), (540, 230), (440, 266), (380, 300)])
        comb = curve([(480, 84, 0), (508, 56), (548, 38), (582, 37), (602, 54), (620, 78), (652, 98), (678, 106), (690, 204, 0), (566, 212, 0), (552, 160), (536, 120), (520, 92, 0)])
        lip = curve([(297, 406), (304, 364), (342, 314), (436, 250), (560, 207), (680, 191), (752, 202), (798, 239), (809, 284, 0), (799, 300), (788, 268), (752, 230), (690, 213), (600, 217), (520, 237), (440, 268), (370, 311), (334, 350), (313, 384), (308, 412)])
        with pen.bare(union(oval(805, 296, 14, 14), oval(302, 410, 14, 14))): pen.ink(union(dome, comb), m.line); pen.ink(lip, m.line)
        if pen.phase == 'line': return
        fr = curve([(478, 268), (560, 226), (650, 212), (650, 232), (600, 248), (556, 262), (520, 272), (498, 292), (489, 336), (468, 316)]); pen.fill(fr, S.BROWN.dark); pen.edge(fr, S.BROWN.light, 0, -9, 5, .5); pen.line(curve([(489, 334), (498, 292), (520, 273), (556, 263)], False), S.BROWN.line, 5)
        pen.fill(dome, m.mid)
        with pen.clip(dome):
            pen.edge(dome, m.dark, 0, -26, 18, .7); pen.fill(curve([(376, 170), (450, 110), (470, 110), (450, 180), (448, 270), (370, 300), (366, 240)]), m.dark, .4, 6); pen.glow(505, 160, 36, 70, m.light, .9, 8)
            for q in ([(376, 300), (368, 240), (380, 180), (418, 132), (470, 97)], [(452, 262), (449, 205), (456, 155), (478, 115), (512, 86)]):
                pen.line(curve(q, False), m.line, 5, .9); pen.brush([add(p, (6, 2)) for p in q], 7, m.rim, .8, .8)
            pen.fill(curve([(516, 84), (540, 130), (560, 215), (536, 230), (520, 150)]), m.dark, .8, 6)
            pen.edge(dome, m.rim, 10, 6, 1.6, .95); pen.line(curve([(684, 130), (704, 160), (722, 200)], False), m.rim, 5, .8, 1)
        pen.line(comb, m.line, 12); pen.fill(comb, m.mid)
        with pen.clip(comb):
            pen.fill(curve([(480, 84), (520, 50), (540, 62), (548, 100), (570, 216), (540, 190)]), m.dark, .75, 5); pen.line(curve([(538, 50), (552, 76), (550, 110), (566, 160), (580, 212)], False), m.rim, 5, .75, 1); pen.glow(580, 70, 22, 34, m.light, .9, -30)
            pen.edge(comb, m.rim, 5, 7, 1.4, .85); pen.line(curve([(664, 104), (674, 150), (680, 204)], False), m.dark, 9, .8, 2)
        out = [(603, 74, 0), (630, 95), (665, 108, 0), (668, 140), (656, 172), (630, 193, 0), (592, 180), (564, 148), (551, 110, 0), (580, 98)]; inn = [(606, 94, 0), (628, 109), (652, 119, 0), (653, 143), (644, 166), (627, 180, 0), (600, 168), (580, 145), (570, 118, 0), (590, 109)]
        o, i = curve(out), curve(inn); pen.line(o, SHIELD.line, 12); pen.fill(o, SHIELD.mid); pen.edge(o, SHIELD.dark, -4, -5, 2, .9); pen.edge(o, SHIELD.rim, 4, 4, 1.2, .95)
        pen.line(i, '#a85a06', 5); pen.fill(i, '#f3ab18'); pen.edge(i, '#c97a08', 6, 6, 3, .7); pen.edge(i, '#ffe27a', -3, -3, 1, .8); pen.glow(598, 122, 20, 16, '#fff3a0', .9)
        k = oval(381, 262, 18, 19, 20); pen.line(k, m.line, 9); pen.fill(k, SHIELD.mid); pen.edge(k, SHIELD.dark, -3, -5, 2, .9); pen.edge(k, SHIELD.rim, 3, 3, 1, .8); pen.line(oval(382, 260, 9, 10, 20), '#c27a0c', 3, .8)
        pen.line(lip, m.line, 11); pen.fill(lip, m.mid)
        with pen.clip(lip):
            pen.edge(lip, m.dark, -4, -10, 4, .9); pen.line(curve([(304, 392), (316, 360), (350, 320), (440, 261), (560, 217), (680, 201), (748, 212), (788, 246), (799, 280)], False), m.rim, 6, .85, 1); pen.edge(lip, m.rim, 5, 2, 1.2, .8)

    # suit -----------------------------------------------------------------
    def shirt(s, pen):
        m = RED
        pen.fill(curve([(520, 730), (720, 725), (720, 760), (520, 760)]), m.dark, .7, 7); pen.fill(curve([(500, 540), (560, 600), (585, 680), (560, 760), (500, 760)]), m.dark, .55, 9)
        rows = lambda u: [(x, lerp(676, 729, u) + 3 * math.sin((x - 500) / 220 * math.pi)) for x in (500, 560, 620, 670, 724)]
        tape(pen, rows)
        for q in ([(642, 606), (649, 660), (648, 750)],): pen.line(curve(q, False), m.line, 6)
        pen.line(curve([(654, 630), (658, 680), (657, 750)], False), m.light, 4, .7); pen.line(curve([(676, 640), (678, 690), (676, 750)], False), m.dark, 4, .9)
        for fl, bt in (([(566, 626), (620, 623), (627, 646), (600, 662), (568, 654)], (592, 648)), ([(664, 625), (704, 622), (714, 642), (700, 659), (676, 652)], (694, 644))):
            q = rpoly(fl, 6); pen.line(q, m.line, 7, .95); pen.fill(q, m.mid); pen.edge(q, m.dark, 0, -7, 4, .7); pen.edge(q, m.light, 3, 4, 1, .9); s.button(pen, *bt, 6.5)

    def badge(s, pen, L, near):
        k = 1 if near else .84; tape(pen, lambda u: L.across(lerp(.215, .355, u), -.03, pad=4))
        if near: pen.brush([L.pt(.05, -.75), L.pt(.18, -.82), L.pt(.3, -.86)], 8, RED.rim, .55, 1)

    def belt(s, pen):
        m = RED
        def hem():
            for q in ([(478, 786, 0), (642, 786, 0), (635, 884, 0), (560, 881), (456, 858, 0), (466, 822)], [(648, 786, 0), (716, 786, 0), (724, 826), (736, 862, 0), (700, 878), (652, 885, 0)]):
                p = curve(q); pen.form(p, m, 13, 6, .3)
                if pen.phase == 'line': continue
                with pen.clip(p): pen.fill(poly([(440, 780), (740, 780), (740, 808), (440, 812)]), m.dark, .9, 6)
        pen.two(hem)
        if pen.phase != 'line':
            for a, b, c, d in (((465, 818), (622, 840), (456, 846), (616, 874)), ((676, 838), (725, 825), (678, 871), (732, 856))): tape(pen, lambda u: [mixp(mixp(a, b, x), mixp(c, d, x), u) for x in (0, .33, .66, 1)])
            pen.line(poly([(626, 846), (622, 878)], False), m.dark, 4, .8); pen.line(poly([(672, 812), (674, 880)], False), m.dark, 4, .8); pen.line(poly([(658, 812), (661, 880)], False), m.light, 4, .7)
        super().belt(pen)

    def ankle(s, pen, L, near): pass

    def pocket(s, pen, L, m, near):
        super().pocket(pen, L, m, near); tape(pen, lambda u: L.across(lerp(.565, .685, u), .012, pad=8), soften(L.path(0, s.HEM, cap1=False), 26))
