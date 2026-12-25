"""Irawo construction kit: shapes as skia-pathops paths, combined with boolean operations.

Every letter in Irawo is built from a handful of primitives, so one set of numbers (stem, bar, corner tension)
draws the whole family, and a new weight is a new set of numbers.
"""
import pathops

U = pathops.PathOp.UNION
D = pathops.PathOp.DIFFERENCE
I = pathops.PathOp.INTERSECTION


def path():
    return pathops.Path()


def poly(pts):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return p


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])


def squircle(x0, y0, x1, y1, k):
    """A rounded square: four cubic quarters with handle factor k (0.552 is a circle, 1 a sharp square)."""
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((cx, y1))
    pen.curveTo((cx + k * rx, y1), (x1, cy + k * ry), (x1, cy))
    pen.curveTo((x1, cy - k * ry), (cx + k * rx, y0), (cx, y0))
    pen.curveTo((cx - k * rx, y0), (x0, cy - k * ry), (x0, cy))
    pen.curveTo((x0, cy + k * ry), (cx - k * rx, y1), (cx, y1))
    pen.closePath()
    return p


def op(a, b, kind):
    return pathops.op(a, b, kind, fix_winding=True, keep_starting_points=False)


def union(*ps):
    out = ps[0]
    for p in ps[1:]:
        out = op(out, p, U)
    return out


def diff(a, *bs):
    for b in bs:
        a = op(a, b, D)
    return a


def inter(a, b):
    return op(a, b, I)


def diag(xb, yb, xt, yt, hw):
    """A straight stroke from bottom to top with horizontal ends, hw wide measured horizontally."""
    return poly([(xb, yb), (xt, yt), (xt + hw, yt), (xb + hw, yb)])


def bbox(p):
    return p.bounds  # (xMin, yMin, xMax, yMax)


def shift(p, dx, dy=0):
    q = pathops.Path()
    pen = q.getPen()
    from fontTools.pens.transformPen import TransformPen
    p.draw(TransformPen(pen, (1, 0, 0, 1, dx, dy)))
    return q


def transform(p, m):
    from fontTools.pens.transformPen import TransformPen
    q = pathops.Path()
    p.draw(TransformPen(q.getPen(), m))
    q.simplify(fix_winding=True, keep_starting_points=False)  # normalise winding after a mirror
    return q
