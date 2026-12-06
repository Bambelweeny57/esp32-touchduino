"""C64 datasette adapter enclosure: a T-shaped clamshell (FreeCAD script).

Run with FreeCAD's command-line interpreter (FreeCAD 1.0):
    "C:/Program Files/FreeCAD 1.0/bin/freecadcmd.exe" tools/c64_case.py

Writes case/c64-adapter/: c64-adapter.FCStd (open in FreeCAD), c64-adapter.step,
and one STL per half, already turned the right way up for printing.

Coordinates (mm), assembled: x runs from the C64 (x = 0 is the front face of the edge
connector) towards the jack; y across (0 = centre line; strip 1 of the stripboard is on
the -y side); z up (0 = underside of the edge connector).

The two halves split at z = SPLIT, the centre line of the edge connector's ear holes and
also the top surface of the stripboard. Both halves print as they sit
in the case, with no supports: the bottom half on its flat underside, the top half on its
flat split face.
"""
import os
import sys

import FreeCAD as App
import Part
import Mesh
import MeshPart
from FreeCAD import Vector as V

# ---------------------------------------------------------------- measurements (user, 2026-12-06)
CON_W = 43.87       # edge connector: full width including the ears
CON_H = 7.83        # full height
CON_D = 10.8        # body depth, front to back (spades not included)
BODY_W = 32.0       # width of the front part (where the leaf springs are)
FRONT_D = 5.62      # the ears start this far back from the front face
SPADE_L = 5.46      # solder spades out of the back
LIP_MAX = 0.69      # body wall above/below the card slot on the front face
EAR_W = (CON_W - BODY_W) / 2

GAP_BELOW = 2.6     # C64 case cut-out: connector underside -> cut-out edge
GAP_SIDE = 2.6      # ear -> cut-out edge, each side
GAP_ABOVE = 4.3     # connector top -> cut-out edge
DESK_BELOW = 6.7    # connector underside -> desk
TONGUE_IN = 8.0     # the C64's board edge (tip of the tongue) is this far inside the case's back face
TONGUE_L = 10.0     # the tongue sticks out 10 mm from the rest of the C64 board
FACE_GAP = 2.0      # connector fully on: its front face stops ~2 mm short of the main C64 board

BOARD_L = 63.48     # stripboard, 9 strips x 24 holes
BOARD_W = 24.38
BOARD_T = 1.07
COMP_H = 10.8 - 1.6 # tallest part above the board's top surface (measured 10.8 from the underside of a ~1.6 board)
UNDER = 3.0         # legs and solder under the board
VOID = 15.0         # back of the connector body -> board edge (spades, wires)

BARREL_D = 5.95     # jack barrel
BARREL_OUT = 3.48   # barrel sticks out past the board's end
BARREL_ZC = 3.1     # barrel centre above the board's top (body 5.2 tall, ~1 mm lugs at the front)
LED_FROM_CON_END = 13.29  # LED from the board's connector end
LED_FROM_STRIP1 = 5.67    # LED from the strip 1 edge
LED_D = 3.0

# ---------------------------------------------------------------- printing / fit
FIT = 0.35          # clearance around fitted parts (0.2 printed far too tight)
CUT_FIT = 0.5       # clearance to the C64 cut-out (0.3 printed too tight)
FRONT_WALL = 5.0    # the connector bolts to the front of this wall; the spades go through a slot in it
HOOK_T = 1.0        # the lips over/under the connector's middle part turn down over its front face:
HOOK_DOWN = 0.6     # this thick, overlapping the face this much (< LIP_MAX, the slot is open below that)
HOOK_EXTRA = 1.2    # extra room between the wall and the hooks (fit test 2026-12-06: +0.6; full case still tight, +0.6 more)
WALL = 1.8          # board-section roof / end wall
M3_HOLE = 3.4
M3_HEAD = 6.4       # countersunk head seat (90 degrees)
NUT_AF = 6.0        # M3 nut across flats, plus clearance
NUT_T = 2.6
EAR_SCREW = 10      # M3 x 10 (or 12) cheese head, or countersunk into a countersunk ear, from the front of each ear
NUT_ROOM = 3.5      # length of the narrow neck behind the front wall, to slide the ear nuts in
POST_SCREW = 14     # M3 x 14 pan head, top to bottom, through the board section's side walls
CB_D = 6.4          # counterbore for the pan head (M3 pan head 5.6 x 2.4)
CB_DEPTH = 2.6      # head sits just below the top surface

# ---------------------------------------------------------------- derived layout
SPLIT = CON_H / 2                         # ear-hole centre line = board top
EAR_Y = BODY_W / 2 + EAR_W / 2            # ear-hole centres at +-EAR_Y

HEAD_HW = CON_W / 2 + FIT + (GAP_SIDE - CUT_FIT - FIT)   # half width of the part that goes in the cut-out
BOT = -(GAP_BELOW - CUT_FIT)                             # flat underside of the whole case
HEAD_TOP = CON_H + GAP_ABOVE - CUT_FIT - 0.8             # a little under the cut-out's top edge
EAR_NUT_X0 = CON_D + FRONT_WALL - NUT_T                  # nut recess in the wall's back face
# Fully plugged in, the connector's front face is this far inside the C64's case; the wide,
# tall board section must start outside it.
FACE_IN = TONGUE_IN + (TONGUE_L - FACE_GAP)
HEAD_REAR = FACE_IN + 1.5                                # the tall board section starts outside the C64's case
EAR_HOLE_END = CON_D + FRONT_WALL                        # holes go right through the front wall

BOARD_X0 = CON_D + VOID
BOARD_X1 = BOARD_X0 + BOARD_L
BOARD_TOP = SPLIT
BOARD_BOT = SPLIT - BOARD_T
FLOOR_IN = BOARD_BOT - UNDER
ROOF_IN = BOARD_TOP + COMP_H + 0.5
TOP = ROOF_IN + WALL
CAV_HW = BOARD_W / 2 + 0.3                               # slot/cavity behind the connector
BCAV_HW = CAV_HW + 0.5                                   # board section cavity (+0.5 a side: the printed board slot was too tight)
END_OUT = BOARD_X1 + BARREL_OUT                          # barrel flush with the outside of the end wall
END_IN = END_OUT - WALL
NECK_HW = EAR_Y - NUT_AF / 2 - 0.3                       # neck: about the width of the connector's middle part,
NECK_END = CON_D + FRONT_WALL + NUT_ROOM                 # so the ear nuts are reached from outside, beside it
POST_Y = BCAV_HW + 3.75                                   # vertical screws in the side walls of the wide part
STEM_HW = POST_Y + 3.75                                  # board section half width
POST_X = (NECK_END + 4.5, BOARD_X1 - 4.0)

assert BOT > -DESK_BELOW + 0.5, "case would touch the desk"
assert HEAD_TOP < CON_H + GAP_ABOVE - CUT_FIT
assert FLOOR_IN - BOT >= 1.6, "floor too thin"
assert STEM_HW < HEAD_HW
assert HOOK_DOWN < LIP_MAX
# the hooks now stand further forward than FACE_GAP, but only above and below the C64 board's plane
assert CON_H - HOOK_DOWN > CON_H / 2 + 1.0 and HOOK_DOWN < CON_H / 2 - 1.0, "front hooks would reach the C64 board's plane"
assert CON_D - FIT + 0.0 < FACE_IN, "front wall would be outside the cut-out"
# screw tip (head on, or sunk into, the ear's front face) must reach through the nut
_tip = FRONT_D + EAR_SCREW
assert EAR_NUT_X0 + NUT_T - 0.3 <= _tip, ("ear screw too short", _tip)
assert NECK_HW - CAV_HW >= 2.8, "neck walls too thin"
assert NECK_END >= HEAD_REAR
assert BOARD_X0 > HEAD_REAR + WALL + 2


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, d, h):
    return Part.makeCylinder(r, h, p, d)


def hex_prism(af, p, d, h, flat_up=True):
    """Hexagonal prism (nut pocket): across flats af, from point p along unit axis d."""
    import math
    r = af / 2 / math.cos(math.pi / 6)
    pts = []
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3 if flat_up else k * math.pi / 3
        pts.append((r * math.cos(a), r * math.sin(a)))
    # build in the local plane perpendicular to d, then extrude
    if abs(d.z) > 0.5:      # vertical axis: hexagon in xy
        vs = [V(p.x + a, p.y + b, p.z) for a, b in pts]
    else:                   # axis along x: hexagon in yz
        vs = [V(p.x, p.y + a, p.z + b) for a, b in pts]
    face = Part.Face(Part.makePolygon(vs + [vs[0]]))
    return face.extrude(d * h)


def countersink(p, d, depth_extra=3.0):
    """Countersunk head seat: 90-degree cone from M3_HEAD at p down to the hole, plus room outside."""
    h = (M3_HEAD - M3_HOLE) / 2
    cone = Part.makeCone(M3_HEAD / 2, M3_HOLE / 2, h, p, d)
    out = cyl(M3_HEAD / 2, p - d * depth_extra, d, depth_extra)
    return cone.fuse(out)


# ---------------------------------------------------------------- solid
# the connector sits in front of the front wall, held by a lip over and under its middle part
# (full width of the middle part), each turning down over the front face. The top lip needs a
# little slicer support under it (it sticks out 10 mm from the wall); nothing else does.
LIP_HW = BODY_W / 2
HOOK_X1 = -FIT - HOOK_EXTRA            # inside face of the hooks
LIP_X0 = HOOK_X1 - HOOK_T
head = box(CON_D, CON_D + FRONT_WALL, -HEAD_HW, HEAD_HW, BOT, HEAD_TOP)          # front wall (flange)
head = head.fuse(box(CON_D + FRONT_WALL - 0.01, HEAD_REAR, -NECK_HW, NECK_HW, BOT, HEAD_TOP))  # neck, in the cut-out
head = head.fuse(box(HEAD_REAR - 0.01, NECK_END, -NECK_HW, NECK_HW, BOT, TOP))                 # neck, outside
head = head.fuse(box(LIP_X0, CON_D + 0.01, -LIP_HW, LIP_HW, CON_H + FIT, HEAD_TOP))
head = head.fuse(box(LIP_X0, CON_D + 0.01, -LIP_HW, LIP_HW, BOT, -FIT))
head = head.fuse(box(LIP_X0, HOOK_X1, -LIP_HW, LIP_HW, CON_H - HOOK_DOWN, CON_H + FIT + 0.01))
head = head.fuse(box(LIP_X0, HOOK_X1, -LIP_HW, LIP_HW, -FIT - 0.01, HOOK_DOWN))
stem = box(NECK_END, END_OUT, -STEM_HW, STEM_HW, BOT, TOP)
shell = head.fuse(stem)

# round the board section's vertical outside edges a little
try:
    edges = [e for e in shell.Edges
             if abs(e.Vertexes[0].Point.x - e.Vertexes[1].Point.x) < 1e-6
             and abs(e.Vertexes[0].Point.y - e.Vertexes[1].Point.y) < 1e-6
             and abs(abs(e.Vertexes[0].Point.y) - STEM_HW) < 1e-6
             and abs(e.Vertexes[0].Point.x - END_OUT) < 1e-6]
    if edges:
        shell = shell.makeFillet(3.0, edges)
except Exception as ex:  # fillets are cosmetic
    print("fillet skipped:", ex)

cuts = []
# slot through the front wall for the spades
cuts.append(box(CON_D - 1, CON_D + FRONT_WALL + 0.01, -CAV_HW, CAV_HW, 0.5, CON_H - 0.5))
# space behind the connector (spades, wires) and the board section
# (the board section's front wall, above the head's roof, is WALL thick behind HEAD_REAR)
cuts.append(box(CON_D + FRONT_WALL, HEAD_REAR + WALL + 0.01, -CAV_HW, CAV_HW, FLOOR_IN, HEAD_TOP - 2.0))
cuts.append(box(HEAD_REAR + WALL, END_IN, -BCAV_HW, BCAV_HW, FLOOR_IN, ROOF_IN))
# ear screws: along x on the split line, from the ears' front faces right through the front wall
# into a nut in a hex recess in the wall's back face, beside the main body (slid in from behind).
# Corners up/down so each half's recess roof is a self-supporting peak.
for s in (-1, 1):
    y = s * EAR_Y
    cuts.append(cyl(M3_HOLE / 2, V(CON_D - 1, y, SPLIT), V(1, 0, 0), EAR_HOLE_END - CON_D + 1.01))
    cuts.append(hex_prism(NUT_AF, V(EAR_NUT_X0, y, SPLIT), V(1, 0, 0), NUT_T + 0.01, flat_up=True))
# vertical screws through the side walls of the wide part: head on top, nut underneath
for x in POST_X:
    for s in (-1, 1):
        y = s * POST_Y
        cuts.append(cyl(M3_HOLE / 2, V(x, y, BOT - 1), V(0, 0, 1), TOP - BOT + 2))
        cuts.append(cyl(CB_D / 2, V(x, y, TOP - CB_DEPTH), V(0, 0, 1), CB_DEPTH + 1))
        tip = TOP - CB_DEPTH - POST_SCREW
        nut_top = max(tip + NUT_T, BOT + NUT_T)
        assert tip >= BOT + 0.2, "post screw sticks out underneath"
        cuts.append(hex_prism(NUT_AF, V(x, y, BOT - 1), V(0, 0, 1), nut_top - BOT + 1))
# jack barrel: round at the top, open down to the split so the lid drops over it
r = BARREL_D / 2 + FIT
bz = BOARD_TOP + BARREL_ZC
cuts.append(cyl(r, V(END_IN - 1, 0, bz), V(1, 0, 0), WALL + 2))
cuts.append(box(END_IN - 1, END_OUT + 1, -r, r, SPLIT, bz))
# LED hole in the roof
led_x = BOARD_X0 + LED_FROM_CON_END
led_y = -(BOARD_W / 2 - LED_FROM_STRIP1)
cuts.append(cyl(LED_D / 2 + FIT, V(led_x, led_y, ROOF_IN - 1), V(0, 0, 1), WALL + 2))

for c in cuts:
    shell = shell.cut(c)

# board supports: ribs under both ends of the board (bottom half), fins pressing on the
# board's corners from the lid (top half; they start at the split face so they print)
adds = []
for x0 in (BOARD_X0, BOARD_X1 - 1.5):
    adds.append(box(x0, x0 + 1.5, -BCAV_HW, BCAV_HW, FLOOR_IN - 0.01, BOARD_BOT))
    for s in (-1, 1):
        y0, y1 = sorted((s * BCAV_HW, s * (CAV_HW - 1.1)))   # inner edge kept: still over the board
        adds.append(box(x0, x0 + 1.5, y0, y1, BOARD_TOP, ROOF_IN + 0.01))
for a in adds:
    shell = shell.fuse(a)
shell = shell.removeSplitter()

big = 500
bottom = shell.common(box(-big, big, -big, big, -big, SPLIT)).removeSplitter()
top = shell.common(box(-big, big, -big, big, SPLIT, big)).removeSplitter()

# reference parts (not printed): connector, spades, board, jack
ref_con = box(0, FRONT_D, -BODY_W / 2, BODY_W / 2, 0, CON_H).fuse(
    box(FRONT_D, CON_D, -CON_W / 2, CON_W / 2, 0, CON_H)).fuse(
    box(CON_D, CON_D + SPADE_L, -10, 10, CON_H / 2 - 1.5, CON_H / 2 + 1.5))
ref_board = box(BOARD_X0, BOARD_X1, -BOARD_W / 2, BOARD_W / 2, BOARD_BOT, BOARD_TOP)
ref_jack = box(BOARD_X1 - 13.15 + BARREL_OUT, BOARD_X1 + BARREL_OUT - 2, -5.5, 5.5, BOARD_TOP, BOARD_TOP + 5.2).fuse(
    cyl(BARREL_D / 2, V(BOARD_X1 + BARREL_OUT - 2, 0, bz), V(1, 0, 0), 2))

# ---------------------------------------------------------------- output
here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "tools")
out = os.path.join(os.path.dirname(here), "case", "c64-adapter")
os.makedirs(out, exist_ok=True)

doc = App.newDocument("c64_adapter")
for name, shp, colour in (("Bottom", bottom, None), ("Top", top, None),
                          ("ref_Connector", ref_con, None), ("ref_Board", ref_board, None),
                          ("ref_Jack", ref_jack, None)):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
doc.recompute()
fcstd = os.path.join(out, "c64-adapter.FCStd")
if os.path.exists(fcstd):
    os.remove(fcstd)        # otherwise FreeCAD leaves a .FCBak backup on every run
doc.saveAs(fcstd)

import Import
Import.export([doc.getObject("Bottom"), doc.getObject("Top")], os.path.join(out, "c64-adapter.step"))

# print orientation: both halves as they sit in the case (bottom on its flat underside, top
# on its flat split face, so the lid's posts grow from the bed and the stepped roof is on top)
pb = bottom.copy()
pb.translate(V(0, 0, -BOT))
pt = top.copy()
pt.translate(V(0, 0, -SPLIT))
# fit test: just the part that goes into the C64 (connector pocket, ear screws, cut-out size)
TEST_X = HEAD_REAR - 0.05   # stop just short of the tall neck part
tb = pb.common(box(-big, TEST_X, -big, big, -big, big))
tt = pt.common(box(-big, TEST_X, -big, big, -big, big))
for name, shp in (("c64-adapter-bottom.stl", pb), ("c64-adapter-top.stl", pt),
                  ("fit-test-bottom.stl", tb), ("fit-test-top.stl", tt)):
    m = MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    m.write(os.path.join(out, name))

bb = shell.BoundBox
print("case %.1f x %.1f x %.1f mm (x from %.1f to %.1f)" % (bb.XLength, bb.YLength, bb.ZLength, bb.XMin, bb.XMax))
print("connector face %.1f mm inside the C64 case; section in the cut-out ends %.1f mm behind the face" % (FACE_IN, HEAD_REAR))
print("front wall section (in the C64 cut-out): %.2f wide, z %.2f..%.2f, x %.1f..%.1f; lips %.1f wide" % (2 * HEAD_HW, BOT, HEAD_TOP, CON_D, HEAD_REAR, 2 * LIP_HW))
print("neck %.2f wide, x %.1f..%.1f" % (2 * NECK_HW, CON_D + FRONT_WALL, NECK_END))
print("board section: %.2f wide, z %.2f..%.2f; board top at split z=%.3f" % (2 * STEM_HW, BOT, TOP, SPLIT))
print("bottom valid:", bottom.isValid(), "volume %.1f cm3" % (bottom.Volume / 1000),
      "| top valid:", top.isValid(), "volume %.1f cm3" % (top.Volume / 1000))
print("written to", out)
