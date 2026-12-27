"""Draw a dimensioned layout sketch of the drum as SVG. Not a manufacturing drawing.

Run:  python sketch.py   (writes drawings/layout-sketch.svg)
"""
from math import cos, pi, radians, sin

from design import Drum

d = Drum()
S = 0.5                                   # px per mm
CX, CY = 270, 285
R_TIP, R_BAR = d.tip_diameter * 500 * S, d.bar_diameter * 500 * S
R_DISC, R_SHAFT = 360 * S, d.shaft_mm / 2 * S
out = []


def pt(r, deg):
    return CX + r * sin(radians(deg)), CY - r * cos(radians(deg))


def line(x1, y1, x2, y2, **k):
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {attrs(k)}/>')


def text(x, y, s, **k):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" {attrs(k)}>{s}</text>')


def attrs(k):
    return " ".join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items())


def circle(r, **k):
    out.append(f'<circle cx="{CX}" cy="{CY}" r="{r:.1f}" {attrs(k)}/>')


def dim(x1, x2, y, label):
    line(x1, y, x2, y, stroke="#333", marker_start="url(#a)", marker_end="url(#a)")
    text((x1 + x2) / 2, y - 6, label, text_anchor="middle")


INK = dict(fill="none", stroke="#1f4e79", stroke_width=2)
# Cross-section: six-lobed disc, bars every 60 deg, grippers every 120 deg
pts = [pt(R_DISC * (0.86 + 0.14 * cos(radians(6 * (a - 30)))), a) for a in range(0, 360, 3)]
out.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" {attrs(INK)}/>')
circle(R_BAR, fill="none", stroke="#888", stroke_dasharray="4 4")
circle(R_TIP, fill="none", stroke="#c0392b", stroke_dasharray="9 4")
circle(R_SHAFT, **INK)
for a in range(30, 390, 60):
    x, y = pt((R_DISC + R_BAR) / 2, a)
    out.append(f'<rect x="{x-24:.1f}" y="{y-5:.1f}" width="48" height="10" fill="#1f4e79" '
               f'transform="rotate({a} {x:.1f} {y:.1f})"/>')
for a in (0, 120, 240):
    line(*pt(R_DISC * 0.72, a), *pt(R_TIP, a), stroke="#c0392b", stroke_width=7)
line(CX - R_TIP, CY + R_TIP + 8, CX - R_TIP, CY + R_TIP + 42, stroke="#999")
line(CX + R_TIP, CY + R_TIP + 8, CX + R_TIP, CY + R_TIP + 42, stroke="#999")
dim(CX - R_TIP, CX + R_TIP, CY + R_TIP + 36, "Ø800 over gripper tips")
text(CX, CY + 62, "Ø760 over rasp bars", text_anchor="middle")
text(CX, CY + 42, "shaft Ø74", text_anchor="middle")
text(CX, 40, "Cross-section", text_anchor="middle", font_weight="bold")

# Side view
X0, L = 640, d.length * 1000 * S
span, over = 1280 * S, 327 * S
XB = X0 + over
XD = XB + (span - L) / 2
out.append(f'<rect x="{XD:.1f}" y="{CY-R_BAR:.1f}" width="{L:.1f}" height="{2*R_BAR:.1f}" {attrs(INK)}/>')
out.append(f'<rect x="{X0:.1f}" y="{CY-R_SHAFT:.1f}" width="{over+span+15:.1f}" height="{2*R_SHAFT:.1f}" '
           'fill="#dfe8f1" stroke="#1f4e79" stroke-width="2"/>')
for x in (XB, XB + span):
    out.append(f'<polygon points="{x:.1f},{CY+R_SHAFT:.1f} {x-11:.1f},{CY+R_SHAFT+20:.1f} '
               f'{x+11:.1f},{CY+R_SHAFT+20:.1f}" fill="#333"/>')
for x in (X0, XB, XB + span):
    line(x, CY + R_SHAFT + 20, x, CY + R_TIP + 42, stroke="#999")
dim(X0, XB, CY + R_TIP + 36, "327")
dim(XB, XB + span, CY + R_TIP + 36, "1280 between bearings")
dim(XD, XD + L, CY - R_TIP - 8, "1180 drum length")
text(X0, CY - R_SHAFT - 10, "belt pulley", text_anchor="start")
text(XD + L / 2, 40, "Side view", text_anchor="middle", font_weight="bold")

W, H = 1470, 560
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif" font-size="16">'
       '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
       'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#333"/></marker></defs>'
       f'<rect width="{W}" height="{H}" fill="white"/>' + "".join(out) +
       f'<text x="20" y="{H-10}" fill="#555" font-size="14">Layout sketch generated from design.py, dimensions in mm. '
       'Paper design, not built or tested.</text></svg>')
with open("drawings/layout-sketch.svg", "w", encoding="utf-8") as f:
    f.write(svg)
