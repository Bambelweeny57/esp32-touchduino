"""Draw images/c64-stripboard.png: stripboard layout for the C64 datasette adapter
(images/c64-interface.png), on a 9-strip x 24-hole board. The adapter sits at the C64 end:
a PCB-mount 3.5 mm stereo jack (tip IO17, ring IO18, sleeve GND) for the lead from TouchDuino,
wires out to the C64 edge connector.

The script also checks the layout: it works out which holes are joined (strips,
cuts, links, component pins) and compares the result with the schematic's nets, and
checks that no hole is used twice and nothing sits under a chip or the jack body.

Usage: python tools/draw_c64_stripboard.py images/c64-stripboard.png   (needs Pillow, Windows Arial)
"""
import sys
from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 24, 9

# ---- layout (column, row), 1-based; view from the component side ----------------
# Cuts: the copper is broken at this hole (the hole itself is drilled out).
CUTS = [(11, 2), (17, 2),
        (6, 3), (11, 3),
        (11, 4), (14, 4),
        (11, 5), (13, 5),
        (8, 6),
        (7, 7), (11, 7), (15, 7), (22, 7)]

# Wire links on the component side
LINKS = [((5, 1), (5, 3)),      # IO18: jack ring strip -> strip 1
         ((24, 1), (24, 7)),    # IO18: strip 1 -> PC817 collector
         ((6, 6), (6, 7)),      # IO17: jack tip strip -> strip 6 (R1)
         ((5, 4), (5, 9)),      # READ: pin 3 -> strip 9 (out at the right)
         ((6, 2), (6, 5)),      # GND
         ((8, 5), (8, 8)),      # GND
         ((13, 3), (13, 4)),    # GND
         ((13, 6), (13, 7)),    # GND
         ((16, 3), (16, 6)),    # GND
         ((19, 6), (19, 8))]    # GND

# PCB-mount 3.5 mm stereo jack (pins as the user's part); its body covers columns 1-4, strips 3-7
JACK = [("S", (1, 5)), ("R", (3, 3)), ("T", (3, 7))]
JACK_BODY = {(c, r) for c in range(1, 5) for r in range(3, 8)}

# Components: name -> list of (pin label, (col, row))
U1 = [("1", (9, 2)), ("2", (9, 3)), ("3", (9, 4)), ("4", (9, 5)), ("5", (9, 6)), ("6", (9, 7)), ("7", (9, 8)),
      ("14", (12, 2)), ("13", (12, 3)), ("12", (12, 4)), ("11", (12, 5)), ("10", (12, 6)), ("9", (12, 7)), ("8", (12, 8))]
U2 = [("1", (20, 7)), ("2", (20, 8)), ("4", (23, 7)), ("3", (23, 8))]   # PC817: 1 anode, 2 cathode, 3 emitter, 4 collector
PARTS = {   # all lie flat; resistors and the diode have their leads 3 holes apart, the LED 1
    "R1": [(7, 6), (7, 3)],              # 1k: IO17 (strip 6) -> 1A (strip 3)
    "C1": [(14, 2), (14, 3)],
    "R2": [(18, 4), (18, 7)],            # 1.5k: MOTOR (strip 4) -> opto anode (strip 7)
    "D1": [(17, 7), (14, 7)],            # along strip 7 over the cut at 15: band (cathode) at 17 = opto anode
    "R3": [(16, 2), (19, 2)],            # 1k along strip 2, over the cut at column 17
    "LED": [(20, 2), (20, 3)],           # power LED: anode strip 2, cathode (flat side) strip 3 = GND
}
WIRES = [  # off-board wires to the edge connector: (col, row), label, label offset (holes)
    ((15, 2), "B-2 +5 V", (0.0, -0.55)),
    ((22, 4), "C-3 MOTOR", (0.0, -0.5)),
    ((24, 8), "A-1 GND (link F-6 to A-1 at the plug)", (-2.2, 0.5)),
    ((24, 9), "D-4 READ", (-1.3, 0.62)),
]

# ---- connectivity check -----------------------------------------------------------
parent = {}


def find(a):
    parent.setdefault(a, a)
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def union(a, b):
    parent[find(a)] = find(b)


cutset = set(CUTS)
for r in range(1, ROWS + 1):
    for c in range(1, COLS):
        if (c, r) in cutset or (c + 1, r) in cutset:
            continue
        union((c, r), (c + 1, r))
for a, b in LINKS:
    union(a, b)

EXPECT = {   # net -> holes that must be on it
    "IO17": [(3, 7), (6, 7), (6, 6), (7, 6)],
    "IO18": [(3, 3), (5, 3), (5, 1), (24, 1), (24, 7), (23, 7)],
    "1A": [(7, 3), (9, 3)],
    "READ": [(9, 4), (5, 4), (5, 9), (24, 9)],
    "+5V": [(12, 2), (14, 2), (15, 2), (16, 2)],
    "LED_A": [(19, 2), (20, 2)],
    "GND": [(1, 5), (9, 2), (9, 5), (9, 6), (9, 8), (12, 3), (12, 4), (12, 6), (12, 7), (12, 8), (14, 3), (20, 3),
            (14, 7), (20, 8), (23, 8), (24, 8)],
    "MOTOR": [(18, 4), (22, 4)],
    "ANODE": [(18, 7), (17, 7), (20, 7)],
    "U1_6": [(9, 7)], "U1_11": [(12, 5)],   # unused outputs: must stay alone (pin 8 is tied to GND on strip 8)
}

# Physical check: every hole used once, none on a cut, none under a chip or the jack body
used = {}
for name, pins in (("U1", U1), ("U2", U2), ("jack", JACK)):
    for lbl, h in pins:
        used.setdefault(h, []).append(name + "." + lbl)
for name, (a, b) in PARTS.items():
    for h in (a, b):
        used.setdefault(h, []).append(name)
for a, b in LINKS:
    for h in (a, b):
        used.setdefault(h, []).append("link")
for h, lbl, _ in WIRES:
    used.setdefault(h, []).append("wire")
under = {(c, r) for c in (10, 11) for r in range(2, 9)} | {(c, r) for c in (21, 22) for r in (7, 8)}
under |= JACK_BODY - {h for _, h in JACK}
physical_ok = True
for h, who in sorted(used.items()):
    if len(who) > 1 or h in set(CUTS) or h in under:
        print("HOLE PROBLEM", h, who, "(cut)" if h in set(CUTS) else "", "(under a body)" if h in under else "")
        physical_ok = False
print("hole check:", "OK" if physical_ok else "FAILED")
if not physical_ok:
    sys.exit(1)

ok = True
roots = {}
for net, holes in EXPECT.items():
    rs = {find(h) for h in holes}
    if len(rs) != 1:
        print("NET SPLIT:", net, holes)
        ok = False
    roots[net] = find(holes[0])
if len(set(roots.values())) != len(roots):
    inv = {}
    for n, r in roots.items():
        inv.setdefault(r, []).append(n)
    for r, ns in inv.items():
        if len(ns) > 1:
            print("NETS SHORTED:", ns)
    ok = False
print("connectivity check:", "OK" if ok else "FAILED")
if not ok:
    sys.exit(1)

# ---- drawing ----------------------------------------------------------------------------
S = 2
PITCH = 40
X0, Y0 = 250, 150
W, H = X0 + COLS * PITCH + 300, Y0 + ROWS * PITCH + 230
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)
INK = (20, 24, 32)
GREY = (110, 118, 130)
RED = (200, 30, 30)
COPPER = (226, 178, 120)
LINK = (20, 120, 60)


def F(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), size * S)


def xy(c, r):
    return X0 + (c - 1) * PITCH, Y0 + (r - 1) * PITCH


def text(x, y, s, size=13, bold=False, fill=INK, anchor="la"):
    d.text((x * S, y * S), s, font=F(size, bold), fill=fill, anchor=anchor)


def text_bg(x, y, s, size=11, bold=True, fill=INK, anchor="lm"):
    """Text on a white box, for labels that sit over holes or wires."""
    f = F(size, bold)
    l, t, r, b = d.textbbox((x * S, y * S), s, font=f, anchor=anchor)
    d.rectangle([l - 3 * S, t - 2 * S, r + 3 * S, b + 2 * S], fill=(255, 255, 255))
    d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)


def L(p1, p2, fill=INK, w=3):
    d.line([(p1[0] * S, p1[1] * S), (p2[0] * S, p2[1] * S)], fill=fill, width=w * S)


text(20, 18, "C64 datasette adapter: stripboard layout", 20, True)
text(20, 46, "9 strips x 24 holes, viewed from the component side (copper strips shown underneath). "
     "Schematic: images/c64-interface.png", 12, False, GREY)

# board + strips
bx1, by1 = X0 - PITCH * 0.6, Y0 - PITCH * 0.6
bx2, by2 = X0 + (COLS - 0.4) * PITCH, Y0 + (ROWS - 0.4) * PITCH
d.rectangle([bx1 * S, by1 * S, bx2 * S, by2 * S], fill=(240, 232, 214), outline=GREY, width=2 * S)
for r in range(1, ROWS + 1):
    x1, y = xy(1, r)
    x2, _ = xy(COLS, r)
    d.rounded_rectangle([(x1 - 16) * S, (y - 13) * S, (x2 + 16) * S, (y + 13) * S], radius=6 * S, fill=COPPER)
for r in range(1, ROWS + 1):
    for c in range(1, COLS + 1):
        x, y = xy(c, r)
        d.ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=(90, 70, 50))
# cuts: break the copper here (also drawn again on top later, so they show under the chips)
for c, r in CUTS:
    x, y = xy(c, r)
    d.rectangle([(x - 9) * S, (y - 14) * S, (x + 9) * S, (y + 14) * S], fill=(240, 232, 214))

# links
for a, b in LINKS:
    pa, pb = xy(*a), xy(*b)
    L(pa, pb, LINK, 4)
    for p in (pa, pb):
        d.ellipse([(p[0] - 6) * S, (p[1] - 6) * S, (p[0] + 6) * S, (p[1] + 6) * S], fill=LINK)


def chip(pins, label, sub, at=None):
    xs = [xy(*p)[0] for _, p in pins]
    ys = [xy(*p)[1] for _, p in pins]
    x1, x2, y1, y2 = min(xs) - 14, max(xs) + 14, min(ys) - 18, max(ys) + 18
    d.rectangle([x1 * S, y1 * S, x2 * S, y2 * S], fill=(48, 52, 60), outline=INK, width=2 * S)
    for lbl, p in pins:
        x, y = xy(*p)
        d.ellipse([(x - 6) * S, (y - 6) * S, (x + 6) * S, (y + 6) * S], fill=(200, 200, 200))
        text(x, y, lbl, 9, True, INK, "mm")
    cx, cy = ((x1 + x2) / 2, (y1 + y2) / 2) if at is None else xy(*at)
    text(cx, cy - 8, label, 12, True, (255, 255, 255), "mm")
    text(cx, cy + 9, sub, 10, False, (200, 200, 200), "mm")
    return x1, y1, x2, y2


# the jack: body over columns 1-4 with the metal collar (where the plug goes in) on the left
jx1, jy1 = xy(1, 3)
jx2, jy2 = xy(4, 7)
cy = (jy1 + jy2) / 2
d.rounded_rectangle([(bx1 - 46) * S, (cy - 44) * S, (jx1 - 6) * S, (cy + 44) * S], radius=6 * S,
                    fill=(196, 200, 206), outline=INK, width=2 * S)
for k in range(7):                       # thread lines on the collar
    xx = bx1 - 40 + k * 8
    L((xx, cy - 40), (xx + 4, cy + 40), (140, 144, 152), 2)
d.ellipse([(bx1 - 52) * S, (cy - 16) * S, (bx1 - 30) * S, (cy + 16) * S], fill=(40, 40, 44), outline=INK, width=2 * S)
d.rounded_rectangle([(jx1 - 16) * S, (jy1 - 16) * S, (jx2 + 16) * S, (jy2 + 16) * S], radius=8 * S,
                    fill=(70, 74, 82), outline=INK, width=2 * S)
text((jx1 + jx2) / 2 + 6, cy - 14, "3.5 mm", 10, True, (255, 255, 255), "mm")
text((jx1 + jx2) / 2 + 6, cy + 2, "jack", 10, True, (255, 255, 255), "mm")
for lbl, h in JACK:
    x, y = xy(*h)
    d.ellipse([(x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S], fill=(230, 200, 90))
    text(x, y, lbl, 9, True, INK, "mm")
text_bg(bx1 + 4, by2 + 16, "jack: S = sleeve (GND), R = ring (IO18), T = tip (IO17); the plug goes in from the left", 10, False, GREY, "lm")

x1, y1, x2, y2 = chip(U1, "74HCT125", "U1", at=(10.5, 6))
d.pieslice([((x1 + x2) / 2 - 10) * S, (y1 - 10) * S, ((x1 + x2) / 2 + 10) * S, (y1 + 10) * S], 0, 180, fill=(240, 232, 214))
x1, y1, x2, y2 = chip(U2, "PC817", "U2", at=(21.5, 7.95))
text_bg((x1 + x2) / 2, y1 - 12, "dot = pin 1, top left", 10, False, GREY, "mm")


def part(name, a, b, band_at=None):
    pa, pb = xy(*a), xy(*b)
    L(pa, pb, (90, 90, 90), 3)
    mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
    vertical = pa[0] == pb[0]
    half = max(10, (abs(pb[1] - pa[1]) if vertical else abs(pb[0] - pa[0])) / 2 - 12)
    if vertical:
        box = [(mx - 9) * S, (my - half) * S, (mx + 9) * S, (my + half) * S]
    else:
        box = [(mx - half) * S, (my - 9) * S, (mx + half) * S, (my + 9) * S]
    col = (60, 110, 200) if name.startswith("R") else (230, 200, 60) if name.startswith("C") else (200, 80, 60)
    d.rounded_rectangle(box, radius=4 * S, fill=col, outline=INK, width=2 * S)
    if band_at is not None:                  # the cathode band, at the band_at end
        bp = xy(*band_at)
        if vertical:
            by = my - half + 3 if bp[1] < my else my + half - 7
            d.rectangle([(mx - 9) * S, by * S, (mx + 9) * S, (by + 4) * S], fill=(30, 30, 30))
        else:
            bx = mx - half + 3 if bp[0] < mx else mx + half - 7
            d.rectangle([bx * S, (my - 9) * S, (bx + 4) * S, (my + 9) * S], fill=(30, 30, 30))
    for p in (pa, pb):
        d.ellipse([(p[0] - 5) * S, (p[1] - 5) * S, (p[0] + 5) * S, (p[1] + 5) * S], fill=(120, 120, 120))
    return mx, my


labels = {}
for name, (a, b) in PARTS.items():
    labels[name] = part(name, a, b, band_at=a if name.startswith("D1") else None)
text_bg(labels["R1"][0] + 14, labels["R1"][1], "R1 1k")
text_bg(labels["C1"][0] - 14, labels["C1"][1], "C1", anchor="rm")
text_bg(labels["R2"][0] + 14, labels["R2"][1] - 8, "R2 1.5k", anchor="lm")
text_bg(labels["D1"][0], labels["D1"][1] + 20, "D1", anchor="mm")
text_bg(labels["R3"][0], labels["R3"][1] - 22, "R3 1k", anchor="mm")
text_bg(labels["LED"][0] + 14, labels["LED"][1], "LED", anchor="lm")

# off-board wires: a marked hole with a tag (the wire leaves the board from here, it does
# not run along the strip)
for (c, r), lbl, (dx, dy) in WIRES:
    x, y = xy(c, r)
    d.ellipse([(x - 8) * S, (y - 8) * S, (x + 8) * S, (y + 8) * S], outline=(150, 40, 150), width=3 * S)
    d.ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=(150, 40, 150))
    tx, ty = x + dx * PITCH, y + dy * PITCH
    text_bg(tx, ty, "wire to " + lbl, 10, True, (150, 40, 150), "mm")

# cuts on top, so they show under the chips too
for c, r in CUTS:
    x, y = xy(c, r)
    L((x - 9, y - 9), (x + 9, y + 9), (255, 255, 255), 6)
    L((x - 9, y + 9), (x + 9, y - 9), (255, 255, 255), 6)
    L((x - 9, y - 9), (x + 9, y + 9), RED, 3)
    L((x - 9, y + 9), (x + 9, y - 9), RED, 3)

# strip and column numbers last, on white, so wires never cover them
for r in range(1, ROWS + 1):             # strip numbers on the right (the jack collar is on the left)
    _, y = xy(1, r)
    text_bg(bx2 + 18, y, str(r), 12, True, GREY, "mm")
for c in range(1, COLS + 1):
    x, _ = xy(c, 1)
    text_bg(x, Y0 - PITCH * 0.95, str(c), 11, True, GREY, "mm")

# key + build notes
ky = by2 + 34
d.rectangle([20 * S, (ky - 6) * S, 34 * S, (ky + 6) * S], fill=COPPER)
text(42, ky, "copper strip (underneath)", 12, anchor="lm")
L((260, ky - 6), (272, ky + 6), RED, 3)
L((260, ky + 6), (272, ky - 6), RED, 3)
text(280, ky, "track cut (drill the hole out)", 12, anchor="lm")
L((520, ky), (556, ky), LINK, 4)
text(562, ky, "wire link", 12, anchor="lm")
d.ellipse([(670) * S, (ky - 8) * S, (686) * S, (ky + 8) * S], outline=(150, 40, 150), width=3 * S)
text(702, ky, "wire to the C64 edge connector", 12, anchor="lm")
notes = [
    "Cuts (column/strip): 11/2-7 except 6 (under U1), 17/2, 6/3, 14/4, 13/5, 8/6, 7/7, 15/7, 22/7 (under the PC817). Strips 1 and 9 have no cuts; strip 8 is all GND.",
    "Links (column/strip): 5/1-5/3 and 24/1-24/7 (IO18 along strip 1 to the PC817), 6/6-6/7 (IO17), 5/4-5/9 (READ to strip 9), GND: 6/2-6/5, 8/5-8/8, 13/3-13/4, 13/6-13/7, 16/3-16/6, 19/6-19/8.",
    "U1 pin 1 at column 9 strip 2 (notch at the top). PC817 pin 1 (anode, dot) at column 20 strip 7; its pins 2 and 3 are on the GND strip 8. U1 pin 8 (unused, held low) is tied to GND by strip 8.",
    "R1 and R2 lie flat across 4 strips; R3 lies flat along strip 2 over the cut at 17, D1 along strip 7 over the cut at 15 (band towards the PC817). LED: long leg (anode) strip 2, flat side strip 3.",
    "The jack body covers columns 1-4, strips 3-7 (nothing else there). At the edge connector, link F-6 (SENSE) to A-1 (GND).",
    "Test with a meter before fitting the chips: +5 V (strip 2, columns 12-16) not shorted to GND, MOTOR (strip 4, right) not joined to GND, READ (strip 9) not joined to anything but U1 pin 3.",
]
for i, n in enumerate(notes):
    text(20, ky + 34 + i * 22, "\u2022  " + n, 12, False, GREY)

img.save(sys.argv[1])
print("saved", sys.argv[1])
