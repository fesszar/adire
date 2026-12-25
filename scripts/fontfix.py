"""Shared fixes for Fessburn Type fonts, used by scripts/irawo/build.py and scripts/release_fix.py.

Each function fixes one class of finding from qa/run_qa.py (docs/FONT_QA_STANDARD.md):
  dedupe_glyph         7.5  zero-length segments (doubled consecutive points)
  ExtremaPen           7.4  points on extrema (curves split where they turn)
  set_licence_names    2.5b licence description and URL (name IDs 13 and 14), and no Mac name records
  add_smart_dropout    1.7  fontbakery smart_dropout (prep program and gasp)
  add_pair_kerns       8.4  extra kerning to open collisions, appended to an existing GPOS
  shift_glyph          8.5, 8.10  move an outline and its mark anchors inside a new advance
  top_anchor_offsets / move_base_anchor   9.3, 9.5, 9.6  mark placement
  collisions           8.4  measure the closest approach of shaped pairs
"""
import math

import numpy as np
import uharfbuzz as hb
from fontTools.misc.bezierTools import splitCubicAtT, splitQuadraticAtT
from fontTools.pens.basePen import BasePen
from fontTools.pens.filterPen import FilterPen
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program


# ---------------------------------------------------------------- outlines
def dedupe_glyph(g):
    """Drop points that repeat the point before them in the same contour (wrapping around)."""
    if g.isComposite() or g.numberOfContours <= 0:
        return False
    coords, flags, ends = list(g.coordinates), list(g.flags), list(g.endPtsOfContours)
    nc, nf, ne, start, changed = [], [], [], 0, False
    for end in ends:
        pts = list(zip(coords[start:end + 1], flags[start:end + 1]))
        keep = []
        for p, fl in pts:
            if keep and keep[-1][0] == p:
                changed = True
                if fl & 1:
                    keep[-1] = (p, fl)  # keep the on-curve version of a doubled point
                continue
            keep.append((p, fl))
        while len(keep) > 1 and keep[0][0] == keep[-1][0]:
            changed = True
            last = keep.pop()
            if last[1] & 1:
                keep[0] = (keep[0][0], keep[0][1] | 1)
        if len(keep) >= 2:
            nc += [p for p, _ in keep]
            nf += [fl for _, fl in keep]
            ne.append(len(nc) - 1)
        else:
            changed = True
        start = end + 1
    if changed:
        g.coordinates = GlyphCoordinates(nc)
        g.flags = bytearray(nf)
        g.endPtsOfContours = ne
        g.numberOfContours = len(ne)
        g.program = Program()
        g.program.fromBytecode(b"")
    return changed


class ExtremaPen(FilterPen):
    """Splits curves at their horizontal and vertical turning points, so every extreme is an on-curve point."""

    def __init__(self, out):
        super().__init__(out)
        self.cur = None

    def moveTo(self, p):
        self.cur = p
        self._outPen.moveTo(p)

    def lineTo(self, p):
        self.cur = p
        self._outPen.lineTo(p)

    @staticmethod
    def _roots_cubic(p0, p1, p2, p3, i):
        a = -p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]
        b = 2 * (p0[i] - 2 * p1[i] + p2[i])
        c = p1[i] - p0[i]
        ts = []
        if abs(a) < 1e-9:
            if abs(b) > 1e-9:
                ts.append(-c / b)
        else:
            d = b * b - 4 * a * c
            if d >= 0:
                s = math.sqrt(d)
                ts += [(-b + s) / (2 * a), (-b - s) / (2 * a)]
        return [t for t in ts if 0.02 < t < 0.98]

    def curveTo(self, *pts):
        if len(pts) != 3:
            self.cur = pts[-1]
            return self._outPen.curveTo(*pts)
        p0, (p1, p2, p3) = self.cur, pts
        ts = sorted(set(round(t, 4) for i in (0, 1) for t in self._roots_cubic(p0, p1, p2, p3, i)))
        if not ts:
            self._outPen.curveTo(p1, p2, p3)
        else:
            for seg in splitCubicAtT(p0, p1, p2, p3, *ts):
                self._outPen.curveTo(*seg[1:])
        self.cur = p3

    def qCurveTo(self, *pts):
        if len(pts) != 2 or pts[-1] is None:
            self.cur = pts[-1]
            return self._outPen.qCurveTo(*pts)
        p0, (p1, p2) = self.cur, pts
        ts = []
        for i in (0, 1):
            den = p0[i] - 2 * p1[i] + p2[i]
            if abs(den) > 1e-9:
                t = (p0[i] - p1[i]) / den
                if 0.02 < t < 0.98:
                    ts.append(round(t, 4))
        if not ts:
            self._outPen.qCurveTo(p1, p2)
        else:
            for seg in splitQuadraticAtT(p0, p1, p2, *sorted(set(ts))):
                self._outPen.qCurveTo(*seg[1:])
        self.cur = p2

    def closePath(self):
        self._outPen.closePath()

    def endPath(self):
        self._outPen.endPath()


# ---------------------------------------------------------------- names and rendering
def set_licence_names(font, description, url):
    name = font["name"]
    name.names = [r for r in name.names if r.platformID == 3]  # no Mac (platform 1) records
    name.setName(description, 13, 3, 1, 0x409)
    name.setName(url, 14, 3, 1, 0x409)


def add_smart_dropout(font):
    """The prep program gftools fix-nonhinting writes, plus a gasp table, so unhinted outlines don't drop out."""
    from fontTools.ttLib import newTable
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))
    font["prep"] = prep
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    font["gasp"] = gasp


# ---------------------------------------------------------------- kerning
def add_pair_kerns(font, pairs):
    """Append one PairPos lookup with these glyph pairs to every 'kern' feature. Values add to existing kerning."""
    from fontTools.otlLib.builder import buildPairPosGlyphs, buildLookup
    if not pairs:
        return 0
    gpos = font["GPOS"].table
    vr = {k: (otTables.ValueRecord(), None) for k in pairs}
    for (a, b), v in pairs.items():
        vr[(a, b)][0].XAdvance = int(v)
    sub = buildPairPosGlyphs(vr, font.getReverseGlyphMap())
    lookup = buildLookup(sub, flags=0)
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
    idx = len(gpos.LookupList.Lookup) - 1
    fl = gpos.FeatureList
    kern = [fr for fr in fl.FeatureRecord if fr.FeatureTag == "kern"]
    if not kern:
        raise ValueError("no kern feature to extend")
    for fr in kern:
        fr.Feature.LookupListIndex.append(idx)
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    return len(pairs)


# ---------------------------------------------------------------- glyph moves and anchors
def _mark_base_subtables(font):
    if "GPOS" not in font:
        return []
    out = []
    for lk in font["GPOS"].table.LookupList.Lookup:
        for st in lk.SubTable:
            if lk.LookupType == 9:
                st = st.ExtSubTable
            if st.LookupType == 4:
                out.append(st)
    return out


def base_anchor(font, glyph, mark):
    """The anchor on `glyph` that `mark` attaches to, as (subtable, record index, class)."""
    for st in _mark_base_subtables(font):
        if glyph in st.BaseCoverage.glyphs and mark in st.MarkCoverage.glyphs:
            bi = st.BaseCoverage.glyphs.index(glyph)
            mi = st.MarkCoverage.glyphs.index(mark)
            cls = st.MarkArray.MarkRecord[mi].Class
            return st.BaseArray.BaseRecord[bi].BaseAnchor[cls]
    return None


def move_base_anchor(font, glyph, mark, dx=0, dy=0):
    a = base_anchor(font, glyph, mark)
    if a is None:
        return False
    a.XCoordinate = int(round(a.XCoordinate + dx))
    a.YCoordinate = int(round(a.YCoordinate + dy))
    return True


def shift_glyph(font, name, dx, new_advance=None):
    """Move a glyph's outline and its base anchors by dx; optionally give it a new advance."""
    glyf, hmtx = font["glyf"], font["hmtx"]
    g = glyf[name]
    dx = int(round(dx))
    if g.isComposite():
        for c in g.components:
            c.x += dx
    elif g.numberOfContours > 0:
        g.coordinates.translate((dx, 0))
    g.recalcBounds(glyf)
    adv, _ = hmtx[name]
    hmtx[name] = (adv if new_advance is None else int(new_advance), getattr(g, "xMin", 0))
    for st in _mark_base_subtables(font):
        if name in st.BaseCoverage.glyphs:
            rec = st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(name)]
            for a in rec.BaseAnchor:
                if a is not None:
                    a.XCoordinate += dx


# ---------------------------------------------------------------- measuring with HarfBuzz
class _Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.polys, self.cur = [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, 9):
            t = i / 8
            m = 1 - t
            self.cur.append((m**3 * p0[0] + 3 * m * m * t * a[0] + 3 * m * t * t * b[0] + t**3 * c[0],
                             m**3 * p0[1] + 3 * m * m * t * a[1] + 3 * m * t * t * b[1] + t**3 * c[1]))

    def _qCurveToOne(self, a, b):
        p0 = self.cur[-1]
        for i in range(1, 7):
            t = i / 6
            m = 1 - t
            self.cur.append((m * m * p0[0] + 2 * m * t * a[0] + t * t * b[0], m * m * p0[1] + 2 * m * t * a[1] + t * t * b[1]))

    def _closePath(self):
        self.polys.append(self.cur)
        self.cur = []


def _hb(font_bytes):
    return hb.Font(hb.Face(hb.Blob(font_bytes)))


def font_bytes(font):
    import io
    b = io.BytesIO()
    font.save(b, reorderTables=False)
    return b.getvalue()


def shaped_polys(font, hbf, text, features=None):
    """[(glyph name, polygons positioned in the run)] for a shaped string."""
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbf, buf, features or {})
    gs = font.getGlyphSet()
    order = font.getGlyphOrder()
    out, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        pen = _Flat(gs)
        gs[name].draw(pen)
        ox, oy = x + pos.x_offset, pos.y_offset
        out.append((name, [[(px + ox, py + oy) for px, py in poly] for poly in pen.polys], pos.x_advance))
        x += pos.x_advance
    return out


def _profile(polys, ys):
    """Left and right ink edge per horizontal band (bands start at ys, one band step apart), from densely sampled
    outline points. Same method as the QA pair scan (qa/fqa/core.py), so both agree on what touches."""
    band = ys[1] - ys[0]
    lo = ys[0]
    nb = len(ys)
    left = np.full(nb, np.nan)
    right = np.full(nb, np.nan)
    for poly in polys:
        P = np.array(poly, dtype=float)
        if len(P) < 2:
            continue
        Q = np.roll(P, -1, axis=0)
        seg = np.maximum(np.abs(Q - P).max(axis=1) / (band / 2), 1).astype(int)
        pts = [P[i] + (Q[i] - P[i]) * (np.arange(seg[i] + 1)[:, None] / seg[i]) for i in range(len(P))]
        A = np.vstack(pts)
        b = ((A[:, 1] - lo) // band).astype(int)
        ok = (b >= 0) & (b < nb)
        for bi, x in zip(b[ok], A[ok, 0]):
            if np.isnan(left[bi]) or x < left[bi]:
                left[bi] = x
            if np.isnan(right[bi]) or x > right[bi]:
                right[bi] = x
    return left, right


def collisions(font, texts_pairs, min_gap, step=10):
    """For each two-character string, the closest horizontal approach between the ink of the two clusters,
    after shaping. Returns {(left glyph, right glyph): gap} for pairs closer than min_gap."""
    hbf = _hb(font_bytes(font))
    upm = font["head"].unitsPerEm
    ys = np.arange(-1.2 * upm, 1.6 * upm, step * upm / 1000)
    out = {}
    for text in texts_pairs:
        run = shaped_polys(font, hbf, text)
        bases = [i for i, (n, p, adv) in enumerate(run) if adv != 0]
        if len(bases) != 2:
            continue
        cut = bases[1]
        left = [poly for _, ps, _ in run[:cut] for poly in ps]
        right = [poly for _, ps, _ in run[cut:] for poly in ps]
        if not left or not right:
            continue
        _, lr = _profile(left, ys)
        rl, _ = _profile(right, ys)
        gaps = rl - lr
        if np.all(np.isnan(gaps)):
            continue
        g = float(np.nanmin(gaps))
        if g < min_gap:
            out[(run[0][0], run[cut][0], text)] = g
    return out


def top_mark_offset(font, hbf, base_char, mark_char, italic_angle=0.0):
    """Horizontal distance from the centre of the letter's upper half to the centre of the mark, slant corrected."""
    run = shaped_polys(font, hbf, base_char + mark_char)
    if len(run) < 2:
        return None
    base_pts = [p for poly in run[0][1] for p in poly]
    mark_pts = [p for _, ps, _ in run[1:] for poly in ps for p in poly]
    if not base_pts or not mark_pts:
        return None
    by = [p[1] for p in base_pts]
    top, bot = max(by), min(by)
    upper = [p for p in base_pts if p[1] >= (top + max(bot, 0)) / 2]
    s = math.tan(math.radians(-italic_angle))
    bx = (min(p[0] for p in upper) + max(p[0] for p in upper)) / 2
    byc = (min(p[1] for p in upper) + max(p[1] for p in upper)) / 2
    mx = (min(p[0] for p in mark_pts) + max(p[0] for p in mark_pts)) / 2
    myc = (min(p[1] for p in mark_pts) + max(p[1] for p in mark_pts)) / 2
    return (mx - bx) - s * (myc - byc), max(p[0] for p in upper) - min(p[0] for p in upper)


def open_collisions(font, chars, min_gap, rounds=3):
    """Shape every ordered pair of `chars` and add kerning that opens any pair closer than min_gap units.
    Repeats until no pair is left (a fix can't create a new collision, but rounding can leave one a unit short)."""
    cmap = font.getBestCmap()
    chars = [c for c in chars if ord(c) in cmap]
    texts = [a + b for a in chars for b in chars]
    total = {}
    for _ in range(rounds):
        hits = collisions(font, texts, min_gap)
        if not hits:
            break
        add = {}
        for (a, b, _t), g in hits.items():
            add[(a, b)] = max(add.get((a, b), 0), int(math.ceil(min_gap - g)) + 2)
        add_pair_kerns(font, add)
        for k, v in add.items():
            total[k] = total.get(k, 0) + v
        texts = [t for (a, b, t) in hits]
    return total


# ---------------------------------------------------------------- moving the parts of a precomposed letter
def shift_parts(font, gname, pick, dx=0, dy=0):
    """Move the parts of a glyph for which pick(bounds) is true: components of a composite, or contours of a
    simple glyph. Used to move the accent or the ogonek of a precomposed letter. Returns True if anything moved."""
    glyf = font["glyf"]
    g = glyf[gname]
    dx, dy = int(round(dx)), int(round(dy))
    moved = False
    if g.isComposite():
        for c in g.components:
            cg = glyf[c.glyphName]
            cg.recalcBounds(glyf)
            if not hasattr(cg, "xMin"):
                continue
            b = (cg.xMin + c.x, cg.yMin + c.y, cg.xMax + c.x, cg.yMax + c.y)
            if pick(b):
                c.x += dx
                c.y += dy
                moved = True
    elif g.numberOfContours > 0:
        coords = g.coordinates
        start = 0
        for end in g.endPtsOfContours:
            pts = [coords[i] for i in range(start, end + 1)]
            b = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
            if pick(b):
                for i in range(start, end + 1):
                    x, y = coords[i]
                    coords[i] = (x + dx, y + dy)
                moved = True
            start = end + 1
    if moved:
        g.recalcBounds(glyf)
        adv = font["hmtx"][gname][0]
        font["hmtx"][gname] = (adv, getattr(g, "xMin", 0))
    return moved


def split_run(font, run, ref):
    """Positioned contours of a shaped run, classed as above the letter, below the baseline, or the letter."""
    above, below, base = [], [], []
    for gi, (name, polys, adv) in enumerate(run):
        for poly in polys:
            ys = [p[1] for p in poly]
            if min(ys) > 0.75 * ref:
                above.append((gi, name, poly))
            elif max(ys) < 0:
                below.append((gi, name, poly))
            else:
                base.append((gi, name, poly))
    return above, below, base


def mark_anchor(font, mark):
    for st in _mark_base_subtables(font):
        if mark in st.MarkCoverage.glyphs:
            return st.MarkArray.MarkRecord[st.MarkCoverage.glyphs.index(mark)].MarkAnchor
    return None


def rebuild_as_composite(font, gname, base, mark):
    """Replace a merged precomposed outline with base + mark components, the mark placed by the font's anchors."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    ba, ma = base_anchor(font, base, mark), mark_anchor(font, mark)
    if ba is None or ma is None:
        return False
    pen = TTGlyphPen(font.getGlyphSet())
    pen.addComponent(base, (1, 0, 0, 1, 0, 0))
    pen.addComponent(mark, (1, 0, 0, 1, ba.XCoordinate - ma.XCoordinate, ba.YCoordinate - ma.YCoordinate))
    g = pen.glyph()
    font["glyf"][gname] = g
    g.recalcBounds(font["glyf"])
    font["hmtx"][gname] = (font["hmtx"][base][0], getattr(g, "xMin", 0))
    return True


def fix_direction(font):
    """Rewind any simple glyph whose contours run counter-clockwise overall (TrueType outers are clockwise)."""
    from fontTools.pens.areaPen import AreaPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    glyf = font["glyf"]
    gs = font.getGlyphSet()
    n = 0
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        ap = AreaPen(gs)
        gs[name].draw(ap)
        if ap.value > 0:  # positive is counter-clockwise in fontTools' AreaPen
            pen = TTGlyphPen(gs)
            gs[name].draw(ReverseContourPen(pen))
            ng = pen.glyph()
            glyf[name] = ng
            ng.recalcBounds(glyf)
            font["hmtx"][name] = (font["hmtx"][name][0], getattr(ng, "xMin", 0))
            n += 1
    return n
