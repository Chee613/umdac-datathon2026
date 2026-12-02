"""A4 PDF of 8 front stickers, the exact size of the keychain's dark inset, to ../umdac-keychain-stickers.pdf.
Vector art: same logo and lettering layout as the 3D front, but with a true purple -> pink gradient."""
import pathlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfgen import canvas
from shapely import affinity as af
import models as M
from shapes import logo, text

OUT = pathlib.Path(__file__).resolve().parents[1]/"umdac-keychain-stickers.pdf"
CLEAR = 0.3                                     # mm gap to the rim on each side
SIZE = M.KC["w"] - 2*M.KC["rim"] - 2*CLEAR      # 45.4 mm
RADIUS = M.KC["r"] - M.KC["rim"] + 0.6 - CLEAR  # corner radius of the inset, less the gap
BLEED = 1.2                                     # black printed past the cut line
GRAD = [HexColor("#7C83F7"), HexColor("#B26BE8"), HexColor("#F06BB4")]   # the UMDAC logo's own fade
PINK = HexColor("#F06BB4")
BLACK = HexColor("#1A1A1C")
COLS, ROWS, GAP = 2, 4, 10.0


def art():
    """Logo and lettering in keychain coordinates (mm, centred on the inset). Hairlines stay finer than on
    the 3D print, since paper has no nozzle limit."""
    mk = logo(M.KC["logo"], 0, 3.5, min_stroke=0.2)
    words = text("DATATHON 2026", 4.4, 0.03, "c", 0, -13.0)
    return mk, words


def path(c, geom, ox, oy):
    p = c.beginPath()
    for g in getattr(geom, "geoms", [geom]):
        for ring in (g.exterior, *g.interiors):
            pts = list(ring.coords)
            p.moveTo((ox + pts[0][0])*mm, (oy + pts[0][1])*mm)
            for x, y in pts[1:]:
                p.lineTo((ox + x)*mm, (oy + y)*mm)
            p.close()
    return p


def sticker(c, cx, cy, mk, words):
    """One sticker centred on (cx, cy) mm."""
    h = SIZE/2
    c.setFillColor(BLACK)
    c.roundRect((cx - h - BLEED)*mm, (cy - h - BLEED)*mm, (SIZE + 2*BLEED)*mm, (SIZE + 2*BLEED)*mm,
                (RADIUS + BLEED)*mm, stroke=0, fill=1)
    # logo: clip to its outline, then fill with the gradient
    x0, _, x1, _ = mk.bounds
    c.saveState()
    c.clipPath(path(c, mk, cx, cy), stroke=0, fill=0, fillMode=1)            # 1 = even-odd
    c.linearGradient((cx + x0)*mm, 0, (cx + x1)*mm, 0, GRAD, [0, 0.5, 1], extend=True)
    c.restoreState()
    c.setFillColor(PINK)
    c.drawPath(path(c, words, cx, cy), stroke=0, fill=1, fillMode=1)
    # cut line, on the sticker edge
    c.setStrokeColor(Color(0.72, 0.72, 0.76)); c.setLineWidth(0.3)
    c.roundRect((cx - h)*mm, (cy - h)*mm, SIZE*mm, SIZE*mm, RADIUS*mm, stroke=1, fill=0)


def main():
    pw, ph = A4[0]/mm, A4[1]/mm
    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("UMDAC keychain front stickers"); c.setAuthor("Team DDoS")
    mk, words = art()
    gw, gh = COLS*SIZE + (COLS - 1)*GAP, ROWS*SIZE + (ROWS - 1)*GAP
    left, top = (pw - gw)/2, ph - (ph - gh)/2 + 4
    for r in range(ROWS):
        for k in range(COLS):
            sticker(c, left + SIZE/2 + k*(SIZE + GAP), top - SIZE/2 - r*(SIZE + GAP), mk, words)
    # header and a ruler to check the print scale
    c.setFillColor(HexColor("#3A3644")); c.setFont("Helvetica-Bold", 10)
    c.drawString(left*mm, (ph - 14)*mm, "UMDAC keychain front stickers  ·  8 pieces")
    c.setFont("Helvetica", 8.5)
    c.drawString(left*mm, (ph - 19)*mm,
                 f"Print at Actual size / 100% (no 'fit to page'). Each sticker is {SIZE:.1f} mm square; cut on the grey line.")
    y = 14
    c.setStrokeColor(HexColor("#3A3644")); c.setLineWidth(0.5)
    c.line(left*mm, y*mm, (left + 40)*mm, y*mm)
    for t in range(0, 41, 10):
        c.line((left + t)*mm, y*mm, (left + t)*mm, (y + (2 if t % 20 else 3))*mm)
    c.drawString((left + 43)*mm, (y - 0.4)*mm, "this line should measure exactly 40 mm")
    c.showPage(); c.save()
    print(OUT, f"{SIZE:.1f} mm, radius {RADIUS:.1f} mm")


if __name__ == "__main__":
    main()
