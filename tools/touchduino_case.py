"""TouchDuino case: add jack sockets, a hole for the line-out amp's preset and a speaker grille to the back panel.

Run with FreeCAD 1.0's command-line interpreter:
    "C:/Program Files/FreeCAD 1.0/bin/freecadcmd.exe" tools/touchduino_case.py

Reads case/Case_JC3248W535C.stl (the original case, left unchanged) and writes
case/Case_JC3248W535C-io.stl (and -io-fit-test.stl, just the back panel) lying on the back panel,
the way the case prints. The LM386 module is taped to the back of the display; the panel gets
a hole to reach its preset pot.

Everything here works in the BACK PANEL's frame (mm):
  x  across the case (+x = the end away from the USB channel; seen from behind it is on the LEFT)
  v  up the panel from the desk (the case stands on its tall face with the round and long recesses)
  w  through the panel: 0 = outside face, PANEL_IN = inside face, up into the case
The original STL has the panel tilted by about 5 degrees about x; it is turned flat first.
"""
import math
import os
import sys

import FreeCAD as App
import Mesh
import MeshPart
import Part

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "case", "Case_JC3248W535C.stl")
OUT = os.path.join(ROOT, "case", "Case_JC3248W535C-io.stl")
OUT_TEST = os.path.join(ROOT, "case", "Case_JC3248W535C-io-fit-test.stl")

V = App.Vector

# ---- the existing case (measured from the STL) --------------------------------------------------
TILT = math.atan2(4.6, 51.0)     # the back panel's tilt in the STL
PANEL_IN = 2.0                   # inside face of the back panel
BOTTOM_IN = 1.9                  # inside face of the bottom wall (the face on the desk), in v, near the panel
SPK_C = (0.09, 27.0)             # centre of the round recess on the inside of the back panel
SPK_RECESS_R = 10.4              # its radius (20.8 mm across)

# ---- clearances ---------------------------------------------------------------------------------
C = 0.3                          # each side, around the jack bodies
LIP = 0.5                        # snap lips: how far they reach over the back of a part
LIP_T = 0.8                      # their thickness
SIDE_T = 1.2                     # pocket side walls (thin enough to flex)

# ---- jack sockets (barrel through the panel, body inside, solder tags as noted) ------------------
# 3.5 mm stereo with a nut: body 9 wide x 10.5 high x 9.5 deep, barrel 5.68 x 3.2 mm long.
# Its bottom tag comes out 1 mm behind the front face; the barrel sits 0.5 mm nearer that face.
J35 = dict(W=9.0, H=10.5, D=9.5, hole=6.4, cb=9.0, cb_depth=0.8, off=0.5)
# 2.5 mm REM: body 6.82 x 8.95 x 8.16 (incl. the ring at the barrel), barrel 3.88, no thread.
J25 = dict(W=6.82, H=8.95, D=8.16, hole=4.6, cb=0.0, cb_depth=0.0, off=0.0)
POST_TOP_V = 12.9                # sideways jack: top of the post above the tag slot (speaker edge ~13.2)
POST_FOOT = 4.0                  # and how far its foot runs out sideways
BARREL_V = 8.05                 # barrel centre height of all three, so they line up
JACKS = [  # name, spec, x of the barrel, where the bottom tag points
    ("Audio", J35, 16.0, "up"),
    ("REM", J25, -3.0, "+x"),    # under the speaker: upright its body would hit it, so on its side
    ("C64", J35, -19.0, "up"),
]

# ---- LM386 module (connectors removed) ---------------------------------------------------------
# Stuck to the back of the display with its parts facing the back panel: preset pot at the top
# end, electrolytic at the bottom end where there is plenty of depth. Display back: 27 mm from the
# panel's inside face at the bottom, 6 mm at the top (measured). Board top end 47 mm up, pot 12 mm
# from that end: on thin tape the pot's top is 1.4-4.9 mm behind the panel (it is tilted about
# 24 degrees with the display); on ~3 mm of foam pads its upper side pokes into the hole.
POT_X = 33.0                     # across, on the end away from the USB
POT_V = 32.25                    # where the pot's axis crosses the panel
POT_HOLE = 8.0                   # room for a plastic adjuster

# ---- speaker -----------------------------------------------------------------------------------
SPK_D, SPK_DEPTH = 27.63, 4.6
SPK_RING_T = 1.6
SPK_CATCH = 1.25                 # snap lips on the arcs catch the speaker's outer frame here (above the panel)
GRILLE_HOLE, GRILLE_PITCH = 1.8, 3.0


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, x, y, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def lip_x(x_face, inward, v0, v1, w_catch):
    """Snap lip on a side wall whose inner face is at x_face; inward = +1 or -1 (towards the part).
    Flat catch at w_catch, 45-degree lead-in above it."""
    x_out = x_face + inward * LIP
    prof = [V(x_face, 0, w_catch), V(x_out, 0, w_catch), V(x_out, 0, w_catch + LIP_T * 0.4),
            V(x_face, 0, w_catch + LIP_T * 0.4 + LIP), V(x_face, 0, w_catch)]
    f = Part.Face(Part.makePolygon(prof))
    s = f.extrude(V(0, v1 - v0, 0))
    s.translate(V(0, v0, 0))
    return s


def jack(name, j, xc, tag):
    """Pocket parts (adds) and holes (cuts) for one jack."""
    adds, cuts = [], []
    if tag == "up":          # body W across (x), H up the panel (v)
        bx, bv = j["W"], j["H"]
        vc_body = BARREL_V - j["off"]         # barrel is off mm nearer the top (tag) face
    else:                    # turned on its side: H across, W up
        bx, bv = j["H"], j["W"]
        vc_body = BARREL_V
    x0, x1 = xc - bx / 2 - C, xc + bx / 2 + C
    v0, v1 = vc_body - bv / 2 - C, vc_body + bv / 2 + C
    back = PANEL_IN + j["D"]
    top = back + 0.15 + LIP_T * 0.4 + LIP
    # floor under the body, down to the bottom wall
    adds.append(box(x0 - SIDE_T, x1 + SIDE_T, BOTTOM_IN - 1.5, v0, PANEL_IN - 0.4, top))
    for s in (-1, 1):
        xf = x0 if s < 0 else x1
        wall = box(xf - SIDE_T, xf, v0 - 0.01, v1, PANEL_IN - 0.4, top) if s < 0 else \
            box(xf, xf + SIDE_T, v0 - 0.01, v1, PANEL_IN - 0.4, top)
        lip = lip_x(xf, -s, v0, v1, back + 0.15)
        if tag == "+x" and s > 0:   # slot for the sideways tag (1 mm behind the front face) and its
            # wire, open the full height of the wall so the soldered jack drops in
            slot = box(xf - LIP - 0.1, xf + SIDE_T + 0.1, vc_body - 2.5, vc_body + 2.5, PANEL_IN - 0.1, top + 1)
            wall, lip = wall.cut(slot), lip.cut(slot)
            # the short post above the slot snapped on the test print: make it longer (up to just
            # below the speaker) and give it a sloping foot on its outer side, above the wire's way out
            pv0, pv1 = vc_body + 2.5, POST_TOP_V
            xo = xf + SIDE_T
            adds.append(box(xf, xo, v1 - 0.01, pv1, PANEL_IN - 0.4, top))
            foot = Part.Face(Part.makePolygon([V(xo - 0.01, 0, PANEL_IN - 0.4), V(xo + POST_FOOT, 0, PANEL_IN - 0.4),
                                               V(xo + POST_FOOT, 0, PANEL_IN + 0.6), V(xo - 0.01, 0, top - 1.0),
                                               V(xo - 0.01, 0, PANEL_IN - 0.4)])).extrude(V(0, pv1 - pv0, 0))
            foot.translate(V(0, pv0, 0))
            adds.append(foot)
        adds.append(wall)
        adds.append(lip)
    cuts.append(cyl(j["hole"] / 2, xc, BARREL_V, -1, PANEL_IN + 0.5))
    if j["cb"]:
        cuts.append(cyl(j["cb"] / 2, xc, BARREL_V, -1, j["cb_depth"]))
    return adds, cuts, (x0, x1, v0, v1, back)


def amp():
    return [], [cyl(POT_HOLE / 2, POT_X, POT_V, -1, PANEL_IN + 1)]


def speaker():
    adds, cuts = [], []
    cx, cv = SPK_C
    r_in = SPK_D / 2 + C
    w0 = PANEL_IN - 0.4
    catch = PANEL_IN + SPK_CATCH
    top = catch + LIP_T * 0.4 + LIP
    ring = Part.makeCylinder(r_in + SPK_RING_T, top - w0, V(cx, cv, w0)).cut(
        Part.makeCylinder(r_in, top - w0 + 2, V(cx, cv, w0 - 1)))
    # snap lip round the inside: flat catch over the speaker's back, 45-degree lead-in above it
    prof = [V(cx + r_in + 0.01, cv, catch), V(cx + r_in - LIP, cv, catch),
            V(cx + r_in - LIP, cv, catch + LIP_T * 0.4), V(cx + r_in + 0.01, cv, top),
            V(cx + r_in + 0.01, cv, catch)]
    lip = Part.Face(Part.makePolygon(prof)).revolve(V(cx, cv, 0), V(0, 0, 1), 360)
    ring = ring.fuse(Part.makeSolid(lip) if lip.ShapeType != "Solid" else lip)
    # keep three arcs (top and the upper sides); the lower part is left open for the jack tags
    keep = None
    for ang in (20, 90, 160):
        wedge = Part.makeCylinder(r_in + SPK_RING_T + 1, top - w0 + 2, V(cx, cv, w0 - 1),
                                  V(0, 0, 1), 40)
        wedge.rotate(V(cx, cv, 0), V(0, 0, 1), ang - 20)
        keep = wedge if keep is None else keep.fuse(wedge)
    adds.append(ring.common(keep).removeSplitter())
    # grille: holes on a hex grid inside the round recess
    r_max = SPK_RECESS_R - GRILLE_HOLE / 2 - 0.6
    rows = int(r_max / (GRILLE_PITCH * 0.866)) + 1
    for i in range(-rows, rows + 1):
        dv = i * GRILLE_PITCH * 0.866
        off = (GRILLE_PITCH / 2) if i % 2 else 0.0
        for k in range(-rows - 1, rows + 2):
            dx = k * GRILLE_PITCH + off
            if math.hypot(dx, dv) <= r_max:
                cuts.append(cyl(GRILLE_HOLE / 2, cx + dx, cv + dv, -1, PANEL_IN + 1))
    return adds, cuts


def load_case():
    m = Mesh.Mesh(SRC)
    M = App.Matrix()
    ca, sa = math.cos(TILT), math.sin(TILT)
    M.A22, M.A23, M.A32, M.A33 = ca, -sa, sa, ca
    m.transform(M)
    solids = []
    for comp in m.getSeparateComponents():
        sh = Part.Shape()
        sh.makeShapeFromMesh(comp.Topology, 0.05)
        sol = Part.makeSolid(sh).removeSplitter()
        solids.append(sol)
    return solids


def main():
    solids = load_case()
    case = solids[0]
    for s in solids[1:]:
        case = case.fuse(s)
    adds, cuts, pockets = [], [], []
    for name, j, xc, tag in JACKS:
        a, c, p = jack(name, j, xc, tag)
        adds += a; cuts += c; pockets.append((name, p))
    a, c = amp(); adds += a; cuts += c
    a, c = speaker(); adds += a; cuts += c

    # checks
    for name, (x0, x1, v0, v1, back) in pockets:
        assert v0 >= BOTTOM_IN, (name, "pocket goes into the bottom wall", v0)
    names = [p[0] for p in pockets]
    for i in range(len(pockets) - 1):
        for k in range(i + 1, len(pockets)):
            (_, (a0, a1, *_)), (_, (b0, b1, *_)) = pockets[i], pockets[k]
            assert a1 + 2 * SIDE_T < b0 or b1 + 2 * SIDE_T < a0, ("pockets overlap", names[i], names[k])
    assert min(p[1][0] for p in pockets) - SIDE_T > -26.0, "C64 pocket runs into the USB channel"

    print("fusing %d parts, cutting %d holes ..." % (len(adds), len(cuts)))
    add = adds[0].multiFuse(adds[1:])
    case = case.fuse(add)
    cut = cuts[0].multiFuse(cuts[1:])
    case = case.cut(cut)
    print("valid:", case.isValid(), "volume %.1f cm3" % (case.Volume / 1000))

    for name, (x0, x1, v0, v1, back) in pockets:
        print("%-5s pocket x %.1f..%.1f  v %.1f..%.1f  back face at w %.1f" % (name, x0, x1, v0, v1, back))

    # print orientation: outside of the back panel on the bed
    bb = case.BoundBox
    out = case.copy()
    out.translate(V(0, 0, -bb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=out, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    mesh.write(OUT)
    # fit test: just the flat back panel (walls cut off at its inside face) with the new parts on it
    plate = solids[0].common(box(-60, 60, -10, 70, -5, PANEL_IN + 0.2))
    for s in solids[1:]:
        plate = plate.fuse(s.common(box(-60, 60, -10, 70, -5, PANEL_IN + 0.2)))
    test = plate.fuse(add).cut(cut)
    test = max(test.Solids, key=lambda x: x.Volume)   # drops the reset button, which is loose without the walls
    test.translate(V(0, 0, -bb.ZMin))
    MeshPart.meshFromShape(Shape=test, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False).write(OUT_TEST)
    print("written", OUT, "and", OUT_TEST)
    return case


case = main()
if len(sys.argv) > 1 and sys.argv[-1].endswith(".FCStd"):
    doc = App.newDocument("case")
    doc.addObject("Part::Feature", "Case").Shape = case
    doc.saveAs(sys.argv[-1])
