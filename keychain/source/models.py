"""The UMDAC keychain as solids, same construction as the reWatt keychain.
Each function returns {part name: (colour, Manifold)}, lying flat as printed (logo side up)."""
import math
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity as af
from shapes import qr_poly, text, logo, rrect, solid, union

W, K, P, PK = "white", "black", "purple", "pink"     # QR face + rim, body, left of logo, right of logo

# 50 mm rounded square, 40 mm QR (33 modules -> 1.2 mm each)
KC = dict(w=50.0, r=5.0, rim=2.0, qr=40.0, logo=38.0,
          inlay=1.0, top=2.8, rim_t=0.6, raise_=1.6, text_raise=0.8)

# Purple -> pink blend: stripes slanted like the logo's slash; the pink share grows left to right.
BLEND = dict(angle=55.0, period=2.2, min_w=0.42)     # degrees from horizontal, mm across, narrowest stripe


def _kc_outline():
    """Rounded square + loop at the top centre."""
    w = KC["w"]; cx, cy = 0.0, w/2 + 3.4
    neck = unary_union([Point(cx, cy).buffer(5.6, quad_segs=32), box(-9.0, w/2 - 3.0, 9.0, w/2)]).convex_hull
    body = rrect(w, w, KC["r"]).union(neck).buffer(1.5, quad_segs=16).buffer(-1.5, quad_segs=16)   # round the joins
    return body.difference(Point(cx, cy).buffer(2.7, quad_segs=32))


def _kc_inner():
    return rrect(KC["w"] - 2*KC["rim"], KC["w"] - 2*KC["rim"], KC["r"] - KC["rim"] + 0.6)


def _kc_front():
    """Logo and lettering, laid out inside the inset."""
    mk = logo(KC["logo"], 0, 3.5)
    words = text("DATATHON 2026", 4.4, 0.03, "c", 0, -13.0)
    assert mk.distance(words) > 1.5, "logo too close to the lettering"
    assert _kc_inner().buffer(-1.5).contains(unary_union([mk, words])), "front art runs into the rim"
    return mk, words


def pink_mask():
    """2D area that prints pink: stripes across the logo, plus all of the lettering. Every stripe and
    every gap is at least min_w wide (measured square to the stripe), so a 0.4 mm nozzle can lay it
    down; the ends of the logo are solid colour."""
    mk, words = _kc_front()
    x0, y0, x1, y1 = mk.bounds
    a = math.radians(BLEND["angle"]); c = 1/math.tan(a)           # stripe edge: x + c*y = const
    per = BLEND["period"]/math.sin(a)                              # horizontal period
    wmin = BLEND["min_w"]/math.sin(a)
    ya, yb = y0 - 2, y1 + 2
    stripes, s = [], x0 - c*yb - per
    while s < x1 - c*ya + per:
        xm = s + c*(ya + yb)/2 + per/2                             # stripe centre at mid height
        t = min(max((xm - x0)/(x1 - x0), 0), 1)
        t = min(max((t - 0.04)/0.92, 0), 1)                         # linear, solid ends
        w = t*per
        if w < wmin: w = 0
        elif per - w < wmin: w = per
        if w:
            stripes.append(Polygon([(s - c*ya, ya), (s + w - c*ya, ya), (s + w - c*yb, yb), (s - c*yb, yb)]))
        s += per
    stripes = unary_union(stripes).intersection(mk.envelope.buffer(0.5))
    return unary_union([stripes, words.buffer(0.2)])                  # lettering: solid pink


def _relief_shapes():
    """[(2D shape, z0 offset, z1 offset)] of the raised logo (top edge eased over two layers) and lettering."""
    mk, words = _kc_front(); r = KC["raise_"]
    return [(mk, 0, r - 0.4), (mk.buffer(-0.15), 0, r - 0.2), (mk.buffer(-0.35), 0, r), (words, 0, KC["text_raise"])]


def _relief(z0, mask=None, keep=True):
    """The relief, or only the part inside (keep) / outside (not keep) the 2D mask."""
    parts = []
    for shp, a, b in _relief_shapes():
        if mask is not None:
            shp = shp.intersection(mask) if keep else shp.difference(mask)
        if not shp.is_empty:
            parts.append(solid(shp, z0 + a, z0 + b))
    return union(parts)


def keychain_one_piece():
    """Logo up, QR flush on the bed side, logo blended purple -> pink. Needs an AMS with 4 slots."""
    k = KC; ol, inner = _kc_outline(), _kc_inner()
    code = af.scale(qr_poly("links", k["qr"]), -1, 1, origin=(0, 0))     # mirrored: read from below
    m = pink_mask()
    return {"qr-face-rim-white": (W, union([solid(ol.difference(code), 0, k["inlay"]),
                                            solid(ol.difference(inner), k["top"], k["top"] + k["rim_t"])])),
            "body-black": (K, solid(ol, k["inlay"], k["top"])),
            "logo-purple": (P, _relief(k["top"], m, keep=False)),
            "logo-pink": (PK, _relief(k["top"], m, keep=True))}


def keychain_no_ams():
    """One piece, two-sided, no AMS. Printed logo up: a white QR face with the dark modules left open,
    a black body over it (seen through the openings), then rim and raised logo in pink (no blend).
    Two colour changes."""
    k = KC; ol = _kc_outline()
    code = af.scale(qr_poly("links", k["qr"]), -1, 1, origin=(0, 0))
    return {"qr-face-white": (W, solid(ol.difference(code), 0, 0.8)),
            "body-black": (K, solid(ol, 0.8, k["top"])),
            "relief-pink": (PK, union([solid(ol.difference(_kc_inner()), k["top"], k["top"] + k["rim_t"]), _relief(k["top"])]))}
