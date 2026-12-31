"""Copper: polished copper shell, teal enamel arms, boots and face frame, ribbed hoses for straps."""
from outfits.kit import *
import robot as R

COP = Mat('#1e0903', '#74270a', '#cf6825', '#f59c56', '#ffe0b8')
HUL = Mat('#1e0903', '#6a2206', '#b04f1a', '#df8240', '#ffc48c')
TEAL = Mat('#120d0a', '#004c4e', '#058285', '#22a9a6', '#8cf0e4')
BARS = [(0, '#ffd2a4'), (.07, '#c4622a'), (.24, '#8c3a10'), (.34, '#d67634'), (.44, '#ffcb90'), (.54, '#e08444'), (.72, '#a24a18'), (1, '#5a2006')]


def rivet(pen, x, y, r, m=COP):
    pen.fill(oval(x, y, r * 1.45, r * 1.45), m.line, .9); o = oval(x, y, r, r); pen.fill(o, m.mid); pen.edge(o, m.dark, -r * .3, -r * .35, r * .25, .9); pen.fill(oval(x - r * .25, y - r * .32, r * .36, r * .3), '#fff0dc', .95, .5)


class Look(dress(R.Robot, DOME=COP, EAR=COP, EARIN=HUL, HULL=HUL, FRAME=TEAL, BODY=COP, BSH=HUL, LOW=COP, LSH=HUL, THIGH=COP, HIP=HUL, KNEE=HUL, HOSE=COP, HEEL=COP, SOLEM=COP, NECKB=BARS, BAND=TEAL, KNOB=COP, PORT=COP,
                 BAR=TEAL, DISP=TEAL, ARM=TEAL, CLAW=TEAL, CAP=TEAL, DISC=TEAL, SHIN=TEAL, TOE=TEAL, STR=TEAL, GLINT='#c8fff6',
                 PLATE=[(414, 250), (434, 214), (490, 197), (620, 184), (712, 186), (748, 212), (771, 285), (789, 390), (784, 428), (752, 460), (680, 481), (560, 498), (508, 495), (474, 470), (452, 420), (424, 320)])):
    def head_all(s, pen, part=None):
        super().head_all(pen, part)
        if part not in (None, 'head') or pen.phase == 'line': return
        with pen.clip(cut(curve(R.HEAD), union(curve(R.PLATE), oval(352, 392, 70, 90, -9)))):
            pen.brush([(330, 318), (352, 284), (400, 262), (428, 250)], 20, COP.rim, .8, 3); pen.brush([(384, 486), (420, 476), (470, 466)], 16, COP.light, .8, 4); pen.brush([(352, 268), (384, 236), (430, 212)], 8, COP.light, .8, 2)
            pen.line(curve([(430, 206), (490, 186), (620, 172), (716, 174), (760, 200)], False), COP.rim, 5, .9, 1)
        for x, y in ((472, 214), (721, 199)): rivet(pen, x, y, 5.6)
        for q in ([(326, 330), (342, 326), (350, 350), (338, 380)], [(318, 440), (326, 414), (336, 396)]): pen.brush(q, 9, COP.light, .5, 4)

    def fore_ring(s, pen, k, far):
        m = far(COP); q = curve([(-64 * k, 90), (-30, 100), (30, 100), (64 * k, 90), (68 * k, 130, 0), (-68 * k, 130, 0)]); pen.line(q, m.line, 8); pen.fill(q, m.mid); pen.line(curve([(-60 * k, 97), (-30, 106), (30, 106), (60 * k, 97)], False), m.rim, 4, .9, .8); pen.fill(curve([(20, 98), (70, 88), (70, 130), (20, 130)]), m.dark, .6, 5)

    def arm_ring(s, pen, k, far): m = far(TEAL); pen.line(curve([(-46, 50), (-20, 59), (20, 59), (46, 50)], False), m.dark, 9, .9, 1); pen.line(curve([(-46, 45), (-20, 54), (20, 54), (46, 45)], False), m.rim, 3.5, .8, .6)

    def shin_rim(s, pen, k, far):
        m = far(COP); q = curve([(-70, 20, 0), (70, 20, 0), (66, 44, 0), (30, 36), (0, 34), (-30, 36), (-66, 44, 0)]); pen.line(q, m.line, 8); pen.fill(q, m.mid); pen.fill(curve([(-10, 22), (14, 22), (12, 38), (-8, 38)]), m.rim, .9, 2); pen.fill(curve([(30, 20), (70, 20), (70, 50), (30, 40)]), m.dark, .7, 4)

    def draw_leg(s, pen, near, boot=True, part=None):
        super().draw_leg(pen, near, boot, part)
        if part == 'thigh' or pen.phase == 'line': return
        k = 1 if near else .94; m = COP if near else COP.far(.1)
        with pen.frame(s.kn if near else s.kf, -s.p['near_leg' if near else 'far_leg'][1]): r = cut(oval(-38 * k, -2, 21, 28, 8), oval(-39 * k, -2, 14, 20, 8)); pen.fill(r, m.mid); pen.edge(r, m.rim, 3, 3, 1, .8); pen.line(oval(-39 * k, -2, 14, 20, 8), m.line, 4)

    def screws(s, pen):
        for q, w, c, a in (([(572, 612), (560, 700), (556, 812)], 17, COP.rim, .75), ([(600, 640), (588, 720), (584, 812)], 12, COP.dark, .35), ([(536, 640), (524, 720), (520, 812)], 16, COP.light, .5)): pen.brush(q, w, c, a, 3, peak=.5)
        for x, y in ((592, 629), (718, 628)): rivet(pen, x, y, 8.5)

    def porthole(s, pen):
        super().porthole(pen)
        for i in range(9): a = i * math.tau / 9 + .2; x, y = 663 + 40.5 * math.cos(a), 673 + 44 * math.sin(a); pen.fill(oval(x, y, 3.2, 3.2), COP.line, .8); pen.fill(oval(x - .7, y - .8, 1.8, 1.8), COP.rim)

    def neck_ring(s, pen): super().neck_ring(pen)
    def low(s, pen, lo): super().low(pen, lo); pen.fill(oval(660, 881, 90, 5), COP.rim, .6, 2)
    def strap_far(s, pen): hose(pen, [(650, 566), (690, 556), (726, 580), (749, 626), (757, 680), (752, 730)], 15, TEAL, 6)
    def straps(s, pen):
        pen.c.save(); pen.c.clipPath(poly(s.PACK_CUT), skia.ClipOp.kDifference, True); hose(pen, [(420, 650), (434, 604), (464, 574), (506, 580), (536, 622), (538, 676), (516, 724), (476, 754), (428, 770)], 27, TEAL); pen.c.restore()
