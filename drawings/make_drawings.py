"""Draw the shaft and assembly sheets as DXF, PDF and PNG.

Sizes come from design.py. The sheets are drawn in paper millimetres at 1:5 and
the dimension values are measured from the geometry, so they cannot drift apart.

Run from the repository folder:
    python -m pip install ezdxf matplotlib pymupdf
    python drawings/make_drawings.py
"""
import sys
from math import asin, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext, config, layout, pymupdf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from design import Drum  # noqa: E402

D = Drum()
K = 1 / 5                                   # drawing scale 1:5
RHO = 7.85e-6                               # steel, kg/mm3
PULLEY_TO_BEARING, SPAN, BEARING = 327.0, 1280.0, 31.0
PULLEY_SEAT = 80.0
# Shaft sections, left to right: (diameter, length) in mm
_left = PULLEY_SEAT / 2 + PULLEY_TO_BEARING + BEARING / 2 - PULLEY_SEAT
SHAFT = [(50.0, PULLEY_SEAT), (60.0, _left), (D.shaft_mm, SPAN - BEARING), (60.0, BEARING)]
SHAFT_LENGTH = sum(length for _, length in SHAFT)
SHAFT_MASS = sum(pi / 4 * d * d * length for d, length in SHAFT) * RHO
KEY_LENGTH, KEY_WIDTH, KEY_DEPTH = 70.0, 14.0, 5.5


class Sheet:
    def __init__(self, width, height, title, material, mass, scale="1:5"):
        self.doc = ezdxf.new("R2010", setup=True, units=4)
        self.msp = self.doc.modelspace()
        self.w, self.h = width, height
        for name, color, weight, ltype in (
                ("OUTLINE", 7, 50, "CONTINUOUS"), ("THIN", 7, 18, "CONTINUOUS"),
                ("CENTRE", 1, 18, "CENTER"), ("HIDDEN", 8, 25, "DASHED"),
                ("GRIPPER", 1, 50, "CONTINUOUS"), ("DIM", 5, 18, "CONTINUOUS")):
            self.doc.layers.add(name, color=color, lineweight=weight, linetype=ltype)
        self.doc.header["$LTSCALE"] = 6
        style = self.doc.dimstyles.duplicate_entry("EZDXF", "SHEET")
        for key, value in dict(dimtxt=3.5, dimasz=3, dimexe=1.5, dimexo=1, dimgap=1, dimtad=1,
                               dimlfac=1 / K, dimdec=1, dimzin=8, dimclrd=5, dimclre=5, dimclrt=5,
                               dimscale=1, dimblk="", dimtih=0, dimtoh=0).items():
            style.dxf.set(key, value)
        self.rect(5, 5, width - 5, height - 5, "OUTLINE")
        self._title_block(title, material, mass, scale)

    def line(self, x1, y1, x2, y2, layer="OUTLINE"):
        self.msp.add_line((x1, y1), (x2, y2), dxfattribs={"layer": layer})

    def rect(self, x1, y1, x2, y2, layer="OUTLINE"):
        self.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], layer)

    def poly(self, points, layer="OUTLINE", close=True):
        self.msp.add_lwpolyline(points, close=close, dxfattribs={"layer": layer})

    def circle(self, x, y, r, layer="OUTLINE"):
        self.msp.add_circle((x, y), r, dxfattribs={"layer": layer})

    def text(self, x, y, s, size=3.5, layer="THIN", align="LEFT"):
        t = self.msp.add_text(s, height=size, dxfattribs={"layer": layer, "style": "OpenSans"})
        t.set_placement((x, y), align=ezdxf.enums.TextEntityAlignment[align])

    def dim(self, p1, p2, base, angle=0, text="<>"):
        self.msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=text,
                                dimstyle="SHEET", dxfattribs={"layer": "DIM"}).render()

    def label(self, x, y, tx, ty, s):
        """Number in a circle at (tx, ty + 4), with a leader that stops at its edge."""
        dx, dy = x - tx, y - ty - 4
        k = 4 / hypot(dx, dy)
        self.line(x, y, tx + dx * k, ty + 4 + dy * k, "THIN")
        self.circle(tx, ty + 4, 4, "THIN")
        self.text(tx, ty + 4, s, 3.5, align="MIDDLE_CENTER")

    def _title_block(self, title, material, mass, scale):
        x, y, w = self.w - 185, 5, 180
        self.rect(x, y, x + w, y + 40)
        for dy in (8, 16, 24):
            self.line(x, y + dy, x + w, y + dy, "THIN")
        self.text(x + 3, y + 30, title, 5)
        self.text(x + 3, y + 18.5, "Threshing drum for Vector 410, revision 2026/27")
        self.text(x + 3, y + 10.5, f"Material: {material}")
        self.text(x + 95, y + 10.5, f"Mass: {mass}")
        self.text(x + 3, y + 2.5, "Design: M. F. Massengo")
        self.text(x + 70, y + 2.5, f"Scale {scale}")
        self.text(x + 95, y + 2.5, "Drawing generated in Python")

    def save(self, name):
        self.doc.header["$EXTMIN"], self.doc.header["$EXTMAX"] = (0, 0, 0), (self.w, self.h, 0)
        self.doc.saveas(HERE / f"{name}.dxf")
        backend = pymupdf.PyMuPdfBackend()
        cfg = config.Configuration(color_policy=config.ColorPolicy.COLOR,
                                   background_policy=config.BackgroundPolicy.WHITE)
        Frontend(RenderContext(self.doc), backend, config=cfg).draw_layout(self.msp)
        page = layout.Page(self.w, self.h, layout.Units.mm, margins=layout.Margins.all(5))
        # The frame is 5 mm inside the sheet, so fitting it to the page gives true scale
        settings = layout.Settings(fit_page=True)
        (HERE / f"{name}.pdf").write_bytes(backend.get_pdf_bytes(page, settings=settings))
        (HERE / f"{name}.png").write_bytes(
            backend.get_pixmap_bytes(page, fmt="png", settings=settings, dpi=200))


def shaft_outline(sheet, x0, y0, layer="OUTLINE"):
    """Draw the stepped shaft and return the x position of every step."""
    x, steps = x0, [x0]
    for d, length in SHAFT:
        sheet.rect(x, y0 - d / 2 * K, x + length * K, y0 + d / 2 * K, layer)
        x += length * K
        steps.append(x)
    return steps


def shaft_sheet():
    s = Sheet(420, 297, "Thresher shaft", "Steel 40X", f"{SHAFT_MASS:.0f} kg (calculated)")
    x0, y0 = 45, 205
    xs = shaft_outline(s, x0, y0)
    s.line(x0 - 6, y0, xs[-1] + 6, y0, "CENTRE")
    # Keyway, seen from above
    kx, kr = x0 + (PULLEY_SEAT - KEY_LENGTH) / 2 * K, KEY_WIDTH / 2 * K
    kx2 = kx + KEY_LENGTH * K
    s.msp.add_lwpolyline([(kx + kr, y0 - kr, 0), (kx2 - kr, y0 - kr, 1), (kx2 - kr, y0 + kr, 0),
                          (kx + kr, y0 + kr, 1)], format="xyb", close=True, dxfattribs={"layer": "THIN"})
    # Lengths
    for i, (d, _) in enumerate(SHAFT):
        s.dim((xs[i], y0 - d / 2 * K), (xs[i + 1], y0 - d / 2 * K), (0, y0 - 18))
    s.dim((xs[0], y0 - 5), (xs[-1], y0 - 6), (0, y0 - 30))
    # Bearing and pulley centres
    pc = x0 + PULLEY_SEAT / 2 * K
    b1 = pc + PULLEY_TO_BEARING * K
    b2 = b1 + SPAN * K
    for x, name in ((pc, "pulley"), (b1, "bearing 1"), (b2, "bearing 2")):
        s.line(x, y0 - 11, x, y0 + 22, "CENTRE")
        s.text(x, y0 + 34, name, 3, align="MIDDLE_CENTER")
    s.dim((pc, y0 + 20), (b1, y0 + 20), (0, y0 + 25))
    s.dim((b1, y0 + 20), (b2, y0 + 20), (0, y0 + 25))
    # Diameters
    for i, (d, length) in enumerate(SHAFT[:3]):
        at = xs[i] + (0.5 if i == 2 else 0.3) * length * K + (4 if i == 0 else 0)
        s.line(at, y0 + d / 2 * K, at + 4, y0 + 13, "DIM")
        s.text(at + 5, y0 + 12, f"%%c{d:g}", layer="DIM")
    s.line(xs[3] + 4, y0 + 30 * K, xs[4] + 4, y0 + 13, "DIM")
    s.text(xs[4] + 5, y0 + 12, f"%%c{SHAFT[3][0]:g}", layer="DIM")
    # Section through the keyway, 1:1
    cx, cy, r, h = 90, 105, 25.0, KEY_WIDTH / 2
    top = (r * r - h * h) ** 0.5
    a = 90 - degrees(asin(h / r))
    s.msp.add_arc((cx, cy), r, 180 - a, a, dxfattribs={"layer": "OUTLINE"})
    s.poly([(cx - h, cy + top), (cx - h, cy + r - KEY_DEPTH), (cx + h, cy + r - KEY_DEPTH), (cx + h, cy + top)], close=False)
    hatch = s.msp.add_hatch(color=8, dxfattribs={"layer": "THIN"})
    hatch.set_pattern_fill("ANSI31", scale=1)
    edge = hatch.paths.add_edge_path()
    edge.add_arc((cx, cy), r, 180 - a, 360 + a)
    edge.add_line((cx + h, cy + top), (cx + h, cy + r - KEY_DEPTH))
    edge.add_line((cx + h, cy + r - KEY_DEPTH), (cx - h, cy + r - KEY_DEPTH))
    edge.add_line((cx - h, cy + r - KEY_DEPTH), (cx - h, cy + top))
    s.line(cx - 30, cy, cx + 30, cy, "CENTRE")
    s.line(cx, cy - 30, cx, cy + 30, "CENTRE")
    s.dim((cx - h, cy + top), (cx + h, cy + top), (0, cy + 35), text=f"{KEY_WIDTH:g}")
    s.dim((cx, cy - r), (cx + h, cy + r - KEY_DEPTH), (cx + 38, 0), angle=90, text=f"{2*r-KEY_DEPTH:g}")
    s.dim((cx - r, cy), (cx + r, cy), (0, cy - 36), text="%%c50")
    s.text(cx, cy + 46, "Keyway section, 1:1", align="MIDDLE_CENTER")
    notes = ["Notes", "1. Dimensions in mm.", "2. Radius 1.5 mm at every step.",
             f"3. Keyway {KEY_WIDTH:g} x {KEY_DEPTH:g} mm, {KEY_LENGTH:g} mm long, centred on the pulley seat.",
             "4. %%c60 seats sized for 6312 bearings (60 x 130 x 31 mm).",
             "5. Paper design: not built or tested. Tolerances, surface finish",
             "    and disk connections are not specified."]
    for i, t in enumerate(notes):
        s.text(190, 140 - 8 * i, t)
    s.save("shaft-2026-27")


def assembly_sheet():
    s = Sheet(594, 420, "Threshing drum, assembly", "steel", f"{D.mass:g} kg max. (design limit)")
    cx, cy = 125, 260
    r_tip, r_bar = D.tip_diameter * 500 * K, D.bar_diameter * 500 * K
    r_disc, r_shaft = r_bar - 20 * K, D.shaft_mm / 2 * K

    def pt(r, deg):
        return cx + r * sin(radians(deg)), cy + r * cos(radians(deg))

    s.poly([pt(r_disc * (0.86 + 0.14 * cos(radians(6 * (a - 30)))), a) for a in range(0, 360, 2)])
    s.circle(cx, cy, r_shaft)
    s.circle(cx, cy, r_bar, "HIDDEN")
    s.circle(cx, cy, r_tip, "CENTRE")
    for i in range(D.bars):                          # rasp bars, 120 x 20 mm
        a = 30 + 360 / D.bars * i
        half = 60 * K
        pts = []
        for r, side in ((r_disc, -1), (r_disc, 1), (r_bar, 0.72), (r_bar, -0.72)):
            x, y = pt((r * r - (side * half) ** 2) ** 0.5 if r == r_bar else r, a)
            pts.append((x + side * half * cos(radians(a)), y - side * half * sin(radians(a))))
        s.poly(pts)
    for a in (0, 120, 240):                          # gripper rows
        t = 6 * K
        (x1, y1), (x2, y2) = pt(r_disc * 0.72, a), pt(r_tip, a)
        ox, oy = t * cos(radians(a)), -t * sin(radians(a))
        s.poly([(x1 - ox, y1 - oy), (x1 + ox, y1 + oy), (x2 + ox, y2 + oy), (x2 - ox, y2 - oy)], "GRIPPER")
    for r in (r_tip + 5, r_tip + 13):                # existing concave, 130 deg wrap
        s.msp.add_arc((cx, cy), r, 215, 345, dxfattribs={"layer": "HIDDEN"})
    s.line(cx - r_tip - 6, cy, cx + r_tip + 6, cy, "CENTRE")
    s.line(cx, cy - r_tip - 6, cx, cy + r_tip + 6, "CENTRE")
    s.dim((cx - r_tip, cy), (cx + r_tip, cy), (0, cy - r_tip - 34), text=f"%%c{D.tip_diameter*1000:g} over grippers")
    s.dim((cx - r_bar, cy), (cx + r_bar, cy), (0, cy - r_tip - 23), text=f"%%c{D.bar_diameter*1000:g} over rasp bars")
    s.text(cx, 392, "Cross-section", 5, align="MIDDLE_CENTER")
    s.text(cx, cy + 14, f"%%c{D.shaft_mm:g}", layer="DIM", align="MIDDLE_CENTER")
    s.label(*pt(r_shaft, 225), cx - 30, cy - 34, "1")
    s.label(*pt(r_disc * 0.6, 75), cx + 28, cy + 24, "2")
    s.label(*pt(r_bar, 30), cx + 62, cy + 84, "3")
    s.label(*pt(r_tip, 0), cx + 16, cy + 96, "4")
    s.label(*pt(r_tip + 13, 135), cx + 92, cy - 82, "5")

    # Side view
    x0, L = 235, D.length * 1000 * K
    b1 = x0 + (PULLEY_SEAT / 2 + PULLEY_TO_BEARING) * K
    b2 = b1 + SPAN * K
    xd = b1 + (SPAN * K - L) / 2
    s.rect(xd, cy - r_bar, xd + L, cy + r_bar)
    for a in (30, 90, 150):
        y1, y2 = (r_bar * cos(radians(a + k * 9)) for k in (-1, 1))
        s.rect(xd, cy + y2, xd + L, cy + y1)
        n = 34
        for i in range(n):
            xh = xd + L * i / n
            s.line(xh, cy + y2, xh + L / n, cy + y1, "THIN")
    for y in (r_tip, r_tip * cos(radians(120))):     # visible gripper rows
        s.line(xd, cy + y, xd + L, cy + y, "GRIPPER")
    steps = shaft_outline_split(s, x0, cy, xd, xd + L)
    s.line(x0 - 6, cy, steps[-1] + 6, cy, "CENTRE")
    for x in (b1, b2):
        s.rect(x - BEARING / 2 * K, cy - 65 * K, x + BEARING / 2 * K, cy - 30 * K)
        s.rect(x - BEARING / 2 * K, cy + 30 * K, x + BEARING / 2 * K, cy + 65 * K)
    s.dim((xd, cy + r_tip), (xd + L, cy + r_tip), (0, cy + r_tip + 12))
    pc = x0 + PULLEY_SEAT / 2 * K
    s.dim((pc, cy - 6), (b1, cy - 13), (0, cy - r_tip - 23))
    s.dim((b1, cy - 13), (b2, cy - 13), (0, cy - r_tip - 23))
    s.dim((x0, cy - 5), (steps[-1], cy - 6), (0, cy - r_tip - 34))
    s.text(xd + L / 2, 392, "Side view", 5, align="MIDDLE_CENTER")

    rows = [("No.", "Part", "Quantity"), ("1", "Shaft, see shaft-2026-27", "1"),
            ("2", "Support disk", "not fixed"), ("3", f"Rasp bar, {D.length*1000:g} mm", str(D.bars)),
            ("4", "Gripper row", "3"), ("5", "Concave (existing machine part, 130%%d)", "1")]
    for i, (a, b, c) in enumerate(rows):
        y = 125 - 8 * i
        s.text(23, y, a); s.text(35, y, b); s.text(150, y, c)
        s.line(20, y - 2.5, 180, y - 2.5, "THIN")
    notes = [f"Working speed {D.rpm:.0f} rpm. Shaft check: 22 kW.",
             "Gripper concept: Russian patent RU 2371904 C2 (2009). Paper design: not built or tested.",
             "Not fixed yet: grippers per row, disk number and thickness, concave gap.",
             "Dimensions in mm. Grippers in red; concave shown dashed for position only."]
    for i, t in enumerate(notes):
        s.text(235, 95 - 8 * i, f"{i+1}. {t}")
    s.save("assembly-2026-27")


def shaft_outline_split(sheet, x0, y0, xa, xb):
    """Shaft in the side view: solid outside the drum, hidden inside it."""
    x, steps = x0, [x0]
    for d, length in SHAFT:
        x2, h = x + length * K, d / 2 * K
        parts = [(x, min(x2, xa), "OUTLINE"), (max(x, xa), min(x2, xb), "HIDDEN"), (max(x, xb), x2, "OUTLINE")]
        for p, q, layer in parts:
            if q > p:
                sheet.line(p, y0 - h, q, y0 - h, layer)
                sheet.line(p, y0 + h, q, y0 + h, layer)
        for e in (x, x2):
            sheet.line(e, y0 - h, e, y0 + h)
        x = x2
        steps.append(x)
    return steps


if __name__ == "__main__":
    shaft_sheet()
    assembly_sheet()
    print(f"Shaft: {SHAFT_LENGTH:g} mm long, {SHAFT_MASS:.1f} kg")
