"""Measured kerning for Irawo.

For every pair of glyphs the script measures the white space between the right edge of the first and the left
edge of the second, height by height, over the heights where the two shapes sit side by side. That mean gap
is compared with the gap between two straight stems (H H for capitals, n n for lowercase). Pairs that read
looser than the reference, such as To, AV and Ły, close up; pairs that read tight open a little.

A floor keeps every pair, accents included, at least a quarter of a stem apart at its closest point, so a kern
can never make two shapes touch (the acute of ó stays clear of the bar of T).
"""
import numpy as np
from fontTools.pens.basePen import BasePen

STEP = 10
YS = np.arange(-300, 1000, STEP)


class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.edges, self.cur = [], []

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
        pts = self.cur
        for i in range(len(pts)):
            self.edges.append((*pts[i], *pts[(i + 1) % len(pts)]))
        self.cur = []


def profile(gs, name):
    """(left, right) ink x at each height in YS, NaN where the glyph has no ink."""
    pen = Flat(gs)
    gs[name].draw(pen)
    if not pen.edges:
        return None
    E = np.array(pen.edges)
    x0, y0, x1, y1 = E.T
    Y = YS[:, None] + STEP / 2
    hit = ((y0 <= Y) & (Y < y1)) | ((y1 <= Y) & (Y < y0))
    with np.errstate(divide="ignore", invalid="ignore"):
        X = x0 + (Y - y0) * (x1 - x0) / (y1 - y0)
    X = np.where(hit, X, np.nan)
    with np.errstate(all="ignore"):
        return np.nanmin(X, axis=1), np.nanmax(X, axis=1)


def case_of(name, cmap_rev):
    ch = cmap_rev.get(name, "")
    if ch.isupper():
        return "U"
    if ch.islower():
        return "L"
    return "P"


def kerning(font, names, V, tailed=(), factor=0.6, clip=120, min_kern=20, max_close=-140, max_open=40, open_frac=0.3, floor_frac=0.25, tighten=0, both_open_clip=240,
            no_pair=lambda a, b: False):
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    cmap_rev = {v: chr(k) for k, v in font.getBestCmap().items()}
    prof = {n: profile(gs, n) for n in names}
    prof = {n: p for n, p in prof.items() if p is not None}
    adv = {n: hmtx[n][0] for n in prof}
    floor = floor_frac * V + 10  # a margin over the 10-unit measuring step

    def gaps(a, b):
        return (adv[a] - prof[a][1]) + prof[b][0]  # per height; NaN where either side has no ink

    def zone(a, b):
        ia = ~np.isnan(prof[a][0])
        ib = ~np.isnan(prof[b][0])
        ya, yb = YS[ia], YS[ib]
        lo, hi = max(ya.min(), yb.min(), -20), min(ya.max(), yb.max())
        return (YS >= lo) & (YS <= hi)

    def mean_gap(a, b, ref_g, cl=clip):
        z = zone(a, b)
        if z.sum() < 5:
            return None
        g = gaps(a, b)[z]
        g = np.where(np.isnan(g), ref_g + cl, np.minimum(g, ref_g + cl))
        return float(g.mean())

    ref = {}
    for key, (a, b) in {"UU": ("H", "H"), "LL": ("n", "n"), "UL": ("H", "n"), "LU": ("n", "H")}.items():
        z = zone(a, b)
        ref[key] = float(np.nanmean(gaps(a, b)[z]))
    # How open each side of each glyph is: its mean gap next to a straight stem, minus the stem-to-stem gap.
    # Only pairs with an open side get a kern; the hand-set spacing already handles everything else.
    open_r, open_l = {}, {}
    for n in prof:
        cn = case_of(n, cmap_rev)
        for partner, pc in (("H", "U"), ("n", "L")):
            kr = (cn if cn != "P" else pc) + pc
            kl = pc + (cn if cn != "P" else pc)
            mr = mean_gap(n, partner, ref[kr])
            ml = mean_gap(partner, n, ref[kl])
            open_r[(n, pc)] = (mr - ref[kr]) if mr is not None else 0
            open_l[(n, pc)] = (ml - ref[kl]) if ml is not None else 0
    # A tail counts as a closed side: the space above it is part of the design, not a gap to close.
    import unicodedata
    def base_char(n):
        ch = cmap_rev.get(n, "")
        d = unicodedata.normalize("NFD", ch)
        return d[0] if d else ""
    for n in prof:
        if base_char(n) in tailed:
            for pc in ("U", "L"):
                open_r[(n, pc)] = 0
    pairs = {}
    for a in prof:
        ca = case_of(a, cmap_rev)
        for b in prof:
            cb = case_of(b, cmap_rev)
            if (ca == "P" and cb == "P") or no_pair(a, b):
                continue
            key = (ca if ca != "P" else cb) + (cb if cb != "P" else ca)
            r = ref[key]
            g = gaps(a, b)
            # the closest point also looks 20 units up and down, so a bar just above or below a serif counts
            near = [(adv[a] - np.roll(prof[a][1], s)) + prof[b][0] for s in (-2, -1, 0, 1, 2)]
            near = np.concatenate(near)
            closest = np.nanmin(near) if np.any(~np.isnan(near)) else None
            is_open = open_r[(a, key[1])] > open_frac * r or open_l[(b, key[0])] > open_frac * r
            too_close = closest is not None and closest < floor
            diag_pair = tighten and base_char(a) in ("A", "V", "W", "Y") and base_char(b) in ("A", "V", "W", "Y")
            if not (is_open or too_close or diag_pair):
                continue
            # where both sides are open (L then T, P then J) the space between them is deeper than one open side,
            # so the cap on how much space counts per height is doubled
            # unaccented letters and figures only: an accent makes the side measure open when it isn't
            both = open_r[(a, key[1])] > open_frac * r and open_l[(b, key[0])] > open_frac * r
            mg = mean_gap(a, b, r, both_open_clip if both else clip)
            if mg is None:
                continue
            k = (r - mg) * factor
            k = max(max_close, min(max_open, k))
            if not is_open:
                k = 0
            ba, bb = base_char(a), base_char(b)
            if tighten and ((ba == "A" and bb in ("V", "W", "Y")) or (ba in ("V", "W", "Y") and bb == "A")):
                k = min(k, -tighten)  # slabs make these diagonals measure as closed
            if closest is not None:
                k = max(k, floor - closest)  # never closer than the floor at any height
            k = int(round(k / 5.0) * 5)
            if abs(k) >= min_kern:
                pairs[(a, b)] = k
    # accented letters kern like their base letters (rule 8.7), unless the accent needs more room
    by_char = {cmap_rev.get(n, ""): n for n in prof if cmap_rev.get(n)}
    def closest(a, b):
        near = np.concatenate([(adv[a] - np.roll(prof[a][1], s)) + prof[b][0] for s in (-2, -1, 0, 1, 2)])
        return np.nanmin(near) if np.any(~np.isnan(near)) else None
    for a in prof:
        for b in prof:
            ba, bb = by_char.get(base_char(a)), by_char.get(base_char(b))
            if (ba, bb) == (a, b) or ba is None or bb is None or no_pair(a, b):
                continue
            ca, cb = case_of(a, cmap_rev), case_of(b, cmap_rev)
            if ca == "P" and cb == "P":
                continue
            k = pairs.get((ba, bb), 0)
            c = closest(a, b)
            if c is not None and c - k * -1 < floor:  # c is the gap before kerning; k is negative to close
                k = max(k, int(round((floor - c) / 5.0 + 0.49) * 5))
            if abs(k) >= min_kern:
                pairs[(a, b)] = k
            else:
                pairs.pop((a, b), None)
    return pairs, ref


def fea(pairs, ignore_marks=False):
    lines = ["feature kern {"] + (["  lookupflag IgnoreMarks;"] if ignore_marks else [])  # kern across a combining mark
    for (a, b), v in sorted(pairs.items()):
        lines.append(f"  pos {a} {b} {v};")
    lines.append("} kern;")
    return "\n".join(lines)
