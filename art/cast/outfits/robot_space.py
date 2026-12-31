"""Space: cream suit shells, purple helmet back, belt and boots, orange gloves and toes."""
from outfits.kit import *
from outfits.robot_copper import rivet
import robot as R

CRM = Mat('#1e0b06', '#bc9468', '#f6ddb0', '#fff0d0', '#fffaf0')
PUR = Mat('#16061c', '#4a1a63', '#7d3296', '#a452bc', '#e2a8f0')
ORG = Mat('#260b03', '#c04408', '#fa7212', '#ff983c', '#ffd2a0')
SIL = Mat('#1e1416', '#7e767c', '#c2bbbd', '#e2dcdc', '#ffffff')
SIL_B = [(0, '#f8f6f8'), (.08, '#a8a2ac'), (.25, '#c8c2c6'), (.4, '#f4f0f0'), (.55, '#d4cecd'), (.78, '#a09898'), (1, '#6a6266')]


class Look(dress(R.Robot, DOME=ORG, EAR=ORG, CLAW=ORG, CAP=ORG, TOE=ORG, HEEL=ORG, PORT=ORG, KNOB=ORG, BAR=ORG, HULL=PUR, HIP=PUR, KNEE=PUR, LOW=PUR, LSH=PUR, SHIN=PUR, DISP=PUR, STR=PUR, BAND=PUR, DISC=SIL, HOSE=SIL, SOLEM=SIL, NECKB=SIL_B,
                 FRAME=CRM, BODY=CRM, ARM=CRM, THIGH=CRM, BSH=CRM)):
    def rim(s, pen, m, y, w, h, far):
        """A purple hem along the lower edge of a cream shell."""
        m = far(m); q = curve([(-w, y), (-w * .5, y + 9), (w * .5, y + 9), (w, y), (w + 6, y + h, 0), (-w - 6, y + h, 0)]); pen.line(q, m.line, 6); pen.fill(q, m.mid); pen.line(curve([(-w, y + 6), (-w * .5, y + 15), (w * .5, y + 15), (w, y + 6)], False), m.light, 5, .9, 1); pen.fill(curve([(w * .3, y), (w + 8, y - 6), (w + 8, y + h), (w * .3, y + h)]), m.dark, .6, 5)

    def fore_ring(s, pen, k, far): s.rim(pen, PUR, 90, 62 * k, 44, far)
    def arm_ring(s, pen, k, far): s.rim(pen, PUR, 46, 46 * k, 30, far)

    def shin_rim(s, pen, k, far):
        m = far(PUR); pen.line(curve([(-62, 46), (-30, 38), (0, 36), (30, 38), (62, 46)], False), m.line, 4.5, .8); q = curve([(-70, 20, 0), (70, 20, 0), (64, 43, 0), (30, 35), (0, 33), (-30, 35), (-64, 43, 0)]); pen.fill(q, m.rim, .85); pen.fill(curve([(-20, 24), (16, 24), (14, 36), (-18, 36)]), '#ffffff', .6, 3)

    def head_all(s, pen, part=None):
        super().head_all(pen, part)
        if part not in (None, 'head') or pen.phase == 'line': return
        for x, y in ((472, 212), (720, 197)): rivet(pen, x, y, 6.6, SIL)

    def screws(s, pen):
        for x, y in ((592, 629), (718, 628)): rivet(pen, x, y, 8.5, SIL)

    def straps(s, pen):
        pen.c.save(); pen.c.clipPath(poly(s.PACK_CUT), skia.ClipOp.kDifference, True); hose(pen, [(420, 650), (434, 604), (464, 574), (506, 580), (536, 622), (538, 676), (516, 724), (476, 754), (428, 770)], 27, PUR); pen.c.restore()
    def strap_far(s, pen): hose(pen, [(650, 566), (690, 556), (726, 580), (749, 626), (757, 680), (752, 730)], 15, PUR, 6)
