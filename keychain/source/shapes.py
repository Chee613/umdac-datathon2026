"""2D shapes (text, UMDAC logo, QR modules) as shapely polygons, and helpers to make solids.
Adapted from reWatt-deck/qr-3d-print/source/shapes.py."""
import pathlib
import cv2
import numpy as np, segno, manifold3d as m3
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity as af

HERE = pathlib.Path(__file__).resolve().parent
LINKS = {   # key: (label, url, error correction)
    "links": ("Links", "https://chee613.github.io/umdac-datathon2026/links/", "m"),
}


def qr(key):
    _, url, ec = LINKS[key]
    return segno.make(url, error=ec, micro=False, boost_error=True)


def matrix(key):
    return np.array([list(r) for r in qr(key).matrix]).astype(bool)      # True = dark


def qr_poly(key, size, cx=0, cy=0):
    """Dark modules as one polygon, size mm square, centred on (cx, cy)."""
    M = matrix(key); n = len(M); s = size / n
    cells = [box(c*s - 0.004, (n-1-r)*s - 0.004, (c+1)*s + 0.004, (n-r)*s + 0.004)
             for r in range(n) for c in range(n) if M[r, c]]       # 4 micron overlap: no point contacts
    return af.translate(unary_union(cells), cx - size/2, cy - size/2)


# ---------- text (Segoe UI Bold) ----------
def _flat(cmds, steps=12):
    rings, cur = [], []
    for op, a in cmds:
        if op == "M":
            if len(cur) > 2: rings.append(cur)
            cur = [a[0]]
        elif op == "L":
            cur.append(a[0])
        elif op == "C":
            p0 = np.array(cur[-1]); p1, p2, p3 = map(np.array, a)
            for t in np.linspace(0, 1, steps + 1)[1:]:
                cur.append(tuple((1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t*t*p2 + t**3*p3))
        elif op == "Q":
            p0 = np.array(cur[-1]); p1, p2 = map(np.array, a)
            for t in np.linspace(0, 1, steps + 1)[1:]:
                cur.append(tuple((1-t)**2*p0 + 2*(1-t)*t*p1 + t*t*p2))
    if len(cur) > 2: rings.append(cur)
    out = Polygon()
    for r in rings:                                                 # even-odd fill
        out = out.symmetric_difference(Polygon(r).buffer(0))
    return out.buffer(0)


_FONT = TTFont(r"C:\Windows\Fonts\segoeuib.ttf")
_GS, _CMAP, _UPM = _FONT.getGlyphSet(), _FONT.getBestCmap(), _FONT["head"].unitsPerEm


def _glyph(name):
    pen = DecomposingRecordingPen(_GS); _GS[name].draw(pen)
    cmds = []
    for op, a in pen.value:
        if op == "moveTo": cmds.append(("M", [a[0]]))
        elif op == "lineTo": cmds.append(("L", [a[0]]))
        elif op == "curveTo": cmds.append(("C", a))
        elif op == "qCurveTo":
            pts = list(a)
            if pts[-1] is None:                                     # all-off-curve contour
                pts = pts[:-1]; st = tuple((np.array(pts[-1]) + np.array(pts[0]))/2)
                cmds.append(("M", [st])); pts = pts + [st]
            for i in range(len(pts) - 1):
                end = pts[i+1] if i == len(pts) - 2 else tuple((np.array(pts[i]) + np.array(pts[i+1]))/2)
                cmds.append(("Q", [pts[i], end]))
    return _flat(cmds, 8)


def text(s, em, tracking=0.0, anchor="c", x=0, y=0, grow=0.0):
    """Segoe UI Bold. y = baseline. anchor l / c / r."""
    k, px, parts = em/_UPM, 0, []
    for ch in s:
        g = _CMAP[ord(ch)]
        parts.append(af.translate(_glyph(g), px, 0))
        px += _FONT["hmtx"][g][0] + tracking*_UPM
    p = af.scale(unary_union([q for q in parts if not q.is_empty]), k, k, origin=(0, 0))
    if grow: p = p.buffer(grow)
    x0, _, x1, _ = p.bounds
    dx = {"l": -x0, "c": -(x0 + x1)/2, "r": -x1}[anchor]
    return af.translate(p, x + dx, y)


# ---------- UMDAC logo, traced from the PNG ----------
def _mask_to_shape(mask, px_per_unit):
    contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier, polys = hier[0], []
    for i, c in enumerate(contours):
        if hier[i][3] != -1 or len(c) < 4: continue
        holes, j = [], hier[i][2]
        while j != -1:
            if len(contours[j]) >= 4: holes.append(contours[j][:, 0, :] / px_per_unit)
            j = hier[j][0]
        p = Polygon(c[:, 0, :] / px_per_unit, holes).buffer(0)
        if p.area > 1: polys.append(p)
    return af.scale(unary_union(polys), 1, -1, origin=(0, 0))      # image y-down -> y-up


def logo(width, x=0, y=0, min_stroke=0.45):
    """The UMDAC wordmark, width mm wide, centred on (x, y). Hairlines (the slash) are thickened
    to min_stroke so a 0.4 mm nozzle can print them."""
    a = np.asarray(Image.open(HERE/"umdac-logo-source.png").convert("RGB"))
    ink = (255 - a.min(axis=2)).astype(np.uint8)                   # white background -> 0
    up = 6
    ink = cv2.GaussianBlur(cv2.resize(ink, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC), (5, 5), 0)
    _, mask = cv2.threshold(ink, 55, 255, cv2.THRESH_BINARY)
    p = _mask_to_shape(mask, up)
    x0, y0, x1, y1 = p.bounds; k = width/(x1 - x0)
    p = af.scale(af.translate(p, -(x0 + x1)/2, -(y0 + y1)/2), k, k, origin=(0, 0))
    p = p.buffer(0.05).buffer(-0.05)
    r = min_stroke/2
    thin = p.difference(p.buffer(-r).buffer(r))
    thin = [g for g in getattr(thin, "geoms", [thin]) if g.area > 0.3]
    p = unary_union([p, *[g.buffer(r*0.6) for g in thin]]).simplify(0.02)
    return af.translate(p, x, y)


def rrect(w, h, r, cx=0, cy=0):
    return af.translate(box(-w/2 + r, -h/2 + r, w/2 - r, h/2 - r).buffer(r, quad_segs=24), cx, cy)


# ---------- solids ----------
def solid(poly, z0, z1):
    poly = poly.buffer(0).simplify(0.004)
    rings = []
    for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        if g.geom_type != "Polygon" or g.area < 1e-4: continue
        rings.append(np.array(g.exterior.coords)[:-1][::1 if g.exterior.is_ccw else -1])
        for i in g.interiors:
            rings.append(np.array(i.coords)[:-1][::-1 if i.is_ccw else 1])
    cs = m3.CrossSection([r.tolist() for r in rings], m3.FillRule.Positive)
    return cs.extrude(z1 - z0).translate([0, 0, z0])


def union(parts):
    return m3.Manifold.batch_boolean(list(parts), m3.OpType.Add)


def mesh(man):
    m = man.to_mesh()
    return np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
