"""Flat render of both faces to ../preview.png, and a decode check of the QR face as a phone sees it."""
import pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw
from shapely import affinity as af
import models as M
from shapes import LINKS, qr_poly
from build import HEX

OUT = pathlib.Path(__file__).resolve().parents[1]/"preview.png"
PX, PAD = 16, 40          # px per mm, margin
BG = (232, 230, 236)


def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))


def canvas(bounds):
    x0, y0, x1, y1 = bounds
    img = Image.new("RGB", (int((x1 - x0)*PX) + 2*PAD, int((y1 - y0)*PX) + 2*PAD), BG)
    to = lambda ring: [((x - x0)*PX + PAD, (y1 - y)*PX + PAD) for x, y in ring.coords]

    def fill(geom, col, hole):
        parts = list(getattr(geom, "geoms", [geom]))
        for g in sorted(parts, key=lambda g: -g.convex_hull.area):     # outer shapes first
            ImageDraw.Draw(img).polygon(to(g.exterior), fill=col)
            for r in g.interiors:
                ImageDraw.Draw(img).polygon(to(r), fill=hole)
    return img, fill


ol, inner = M._kc_outline(), M._kc_inner()
mk, words = M._kc_front()
white, black, purple, pink = (rgb(HEX[c]) for c in ("white", "black", "purple", "pink"))

front, f = canvas(ol.bounds)
art = mk.union(words); m = M.pink_mask()
f(ol, white, BG); f(inner, black, white)
f(art.difference(m), purple, black); f(art.intersection(m), pink, black)

# QR side seen from below = the mirrored print geometry mirrored back
back_ol = af.scale(ol, -1, 1, origin=(0, 0))
back, b = canvas(back_ol.bounds)
b(back_ol, white, BG); b(qr_poly("links", M.KC["qr"]), black, white)

got = cv2.QRCodeDetector().detectAndDecode(np.asarray(back)[:, :, ::-1])[0]
url = LINKS["links"][1]
print("QR side decodes to:", got, "OK" if got == url else "FAIL")

sheet = Image.new("RGB", (front.width + back.width + 40, max(front.height, back.height)), BG)
sheet.paste(front, (0, 0)); sheet.paste(back, (front.width + 40, 0))
sheet.save(OUT)
