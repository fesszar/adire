"""Adire: the Fessburn Type italic accent face, drawn on Irawo's skeleton.

Adire (Àdìrẹ, the Yoruba indigo resist-dyed cloth) sets one accent phrase in a headline. It keeps Irawo's
squared rounds, square dots, single-storey a and g, and the exit tail, and changes three things:
- contrast: thick downstrokes and hairline horizontals, like the fine resist lines in adire cloth;
- italic serifs: a flat hairline entry flag at the top of lowercase stems, and the exit tail on the right
  stems of a, d, h, i, l, m, n, t and u;
- a hairline slab serif on the ends of capital stems, and diagonals with one thick and one thin stroke.
The upright drawing is slanted 11 degrees at build time.
"""
from fontTools.pens.basePen import BasePen

from geom import diag, inter, poly, rect, union
from glyphs import Irawo


class _Spans(BasePen):
    """Ink spans of a path along one horizontal line."""

    def __init__(self, y):
        super().__init__(None)
        self.y, self.xs, self.cur = y, [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, 13):
            t = i / 12
            m = 1 - t
            self.cur.append((m**3 * p0[0] + 3 * m * m * t * a[0] + 3 * m * t * t * b[0] + t**3 * c[0],
                             m**3 * p0[1] + 3 * m * m * t * a[1] + 3 * m * t * t * b[1] + t**3 * c[1]))

    def _closePath(self):
        pts = self.cur
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 - self.y) * (y2 - self.y) < 0:
                self.xs.append(x1 + (self.y - y1) * (x2 - x1) / (y2 - y1))
        self.cur = []


def spans(p, y):
    pen = _Spans(y)
    p.draw(pen)
    xs = sorted(pen.xs)
    return list(zip(xs[0::2], xs[1::2]))


class Adire(Irawo):
    TAILED = ("a", "d", "u", "t", "l", "n", "m", "h", "i")
    A_TAIL = 1.0      # Adire keeps its long italic exit tails
    PROP_FIGS = False  # Adire keeps one figure width, as in 0.030
    BOWL_SQ = "tr br"  # the bowl is flat where it meets the stem and the exit tail
    FLAGGED = set("bhijklmnpruvwxyd") | {"dotlessi"}   # lowercase with an entry flag left of the stem
    STEM_ALIGN = set("bhiklmnpruvwxy") | {"dotlessi"}  # left side measured from the stem, so the flag sits in it
    THIN_SERIF = set("AKMNVWXY")     # letters whose thin strokes carry a slab too
    LEFT_SERIF = set("BDEFLPR")      # stems that run into a bar or bowl: the slab shows on the left only
    NO_FOOT_SERIF = set("VW")
    NO_HEAD_SERIF = set("A")
    SLASH = 0.5

    def __init__(self, V, H):
        super().__init__(V, H, k=0.72, kin=0.80)
        self.thin = round(H * 1.6)        # horizontal width of a thin diagonal
        self.hw = round(V * 1.12)         # horizontal width of a thick diagonal
        # a serif italic needs more air than Irawo: sides measured in stems
        self.side_s = round(V * 0.78)
        self.side_r = round(V * 0.58)
        self.side_d = round(V * 0.30)
        self.tail_side = round(V * 0.62)
        self.wide = 0                     # one weight only, so the diagonal widths stay as drawn

    # ----- italic serifs -----------------------------------------------------------------------------
    def flag(self, x0, top):
        """Entry flag: a flat hairline serif to the left of a stem's top."""
        V, H = self.V, self.H
        return rect(x0 - V * 0.55, top - H * 1.1, x0 + V * 0.4, top)

    def foot(self, x0, y):
        """A hairline slab across the end of a descender."""
        V, H = self.V, self.H
        return rect(x0 - V * 0.45, y, x0 + V * 1.45, y + H * 1.1)

    def slabs(self, p, ch):
        """Hairline slab serifs on capital stem ends, found by scanning just inside the baseline and cap height."""
        V, H, C = self.V, self.H, self.C
        out = [p]
        for y, at_top in ((4, False), (C - 4, True)):
            if (at_top and ch in self.NO_HEAD_SERIF) or (not at_top and ch in self.NO_FOOT_SERIF):
                continue
            y0 = C - H * 1.1 if at_top else 0
            lo = 0.2 * V if ch in self.THIN_SERIF else 0.6 * V
            for i, (a, b) in enumerate(spans(p, y)):
                # the points of M, N and the middle of W are vertices, not stroke ends
                if (ch in "MN" and not at_top and i == 1 ) or (ch == "W" and at_top and i == 1):
                    continue
                if lo < b - a < 1.6 * self.hw:
                    out.append(rect(a - V * 0.42, y0, b + V * 0.42, y0 + H * 1.1))
                elif ch in self.LEFT_SERIF and i == 0:
                    out.append(rect(a - V * 0.42, y0, a + V * 0.5, y0 + H * 1.1))
        return union(*out)

    def cap(self, ch):
        r = super().cap(ch)
        if r is None:
            return None
        p, w, l, rr = r
        q = self.slabs(p, ch)
        # the slabs overhang the stems, so the drawing's width is taken from the outline with its slabs
        return self.g(q, q.bounds[2] - q.bounds[0], l, rr)

    # ----- contrast on diagonals: down-right strokes thick, up-right strokes thin --------------------
    def thick(self, xb, yb, xt, yt):
        return diag(xb, yb, xt, yt, self.hw)

    def thinl(self, xb, yb, xt, yt):
        return diag(xb, yb, xt, yt, self.thin)

    def cap_A(self):
        C, H, hw, t, W = self.C, self.H, self.hw, self.thin, 660
        top = W / 2 - hw / 2
        # the thin leg's outer edge starts at the apex's left corner, so the apex has no nick, and the bar is
        # clipped to the legs' outer edges, so it doesn't stick out past the thin leg
        x0 = hw / 2 - t / 2
        left = self.thinl(x0, 0, top, C)
        right = diag(W - hw, 0, top, C, hw)
        hull = poly([(x0, 0), (top, C), (top + hw, C), (W, 0)])
        bar = inter(rect(0, C * 0.26, W, C * 0.26 + H * 1.3), hull)
        return self.g(union(left, right, bar), W, self.side_d, self.side_d)

    def cap_V(self):
        C, hw, t, W = self.C, self.hw, self.thin, 660
        bot = W / 2 - hw / 2
        # the thin stroke's outer edge runs from the thick stroke's foot corner, so the point has no nick
        return self.g(union(diag(bot, 0, 0, C, hw), self.thinl(bot + hw - t, 0, W - hw / 2 - t / 2, C)), W, self.side_d, self.side_d)

    def cap_W(self):
        C, hw, t, W = self.C, self.hw, self.thin, 960
        a, b = W * 0.28, W * 0.72
        # thin strokes share the outer corners of the thick strokes at both points and at the middle apex
        p = union(diag(a - hw / 2, 0, 0, C, hw), self.thinl(a + hw / 2 - t, 0, W / 2 - hw / 2, C),
                  diag(b - hw / 2, 0, W / 2 - hw / 2, C, hw), self.thinl(b + hw / 2 - t, 0, W - hw / 2 - t / 2, C))
        return self.g(p, W, self.side_d, self.side_d)

    def cap_N(self):
        C, V, H, hw, W = self.C, self.V, self.H, self.hw, 660
        t = max(H * 1.8, V * 0.38)  # thin stems, thick diagonal, as in a classical N
        p = union(rect(0, 0, t, C), rect(W - t, 0, W, C), diag(W - hw, 0, 0, C, hw))
        return self.g(p, W)

    def cap_M(self):
        C, V, H, hw, W = self.C, self.V, self.H, self.hw, 800
        t = max(H * 1.8, V * 0.38)
        mid = W / 2
        p = union(rect(0, 0, t, C), rect(W - V, 0, W, C), diag(mid - hw / 2, 0, 0, C, hw),
                  self.thinl(mid + hw / 2 - self.thin, 0, W - V, C))
        return self.g(p, W)

    def cap_X(self):
        C, hw, t, W = self.C, self.hw, self.thin, 660
        return self.g(union(diag(W - hw, 0, 0, C, hw), self.thinl(0, 0, W - t, C)), W, self.side_d, self.side_d)

    def cap_Y(self):
        C, V, hw, t, W = self.C, self.V, self.hw, self.thin, 660
        y = C * 0.42
        sl, sr = W / 2 - V / 2, W / 2 + V / 2
        # outer edges run straight into the sides of the stem: the thick arm (wider than the stem) narrows to it
        # below y, and the thin arm (narrower) is let out to it above y, so neither side leaves a ledge
        xl, xr = W / 2 - hw / 2, W / 2 + t / 2
        y2 = y - (sl - xl) * (C - y) / xl
        y3 = y + (sr - xr) * (C - y) / (W - xr)
        arms = union(diag(sl, y2, 0, C, hw), self.thinl(W / 2 - t / 2, y, W - t, C), rect(sl, 0, sr, y3 + 1))
        hull = poly([(0, C + 1), (sl, y2), (sl, -1), (sr, -1), (sr, y3), (W, C + 1)])
        return self.g(inter(arms, hull), W, self.side_d, self.side_d)

    def _kk(self, top, W):
        """K arms: a thin arm from the stem to the top right, and a thick leg to the bottom right, trimmed along
        the arm's lower edge so the two meet without a notch."""
        V, hw, t = self.V, self.hw, self.thin
        y0 = top * 0.34
        m = (top - y0) / (W - t - (V - t * 0.3))
        xs = V * 0.5 - t
        up = self.thinl(xs, y0 - m * (V - t * 0.3 - xs), W - t, top)  # carried down into the stem
        dn = diag(W - hw, 0, V * 0.2, top * 0.62, hw)
        below_arm = poly([(V * 0.5, -5), (W + 5, -5), (W + 5, top), (W - t, top), (V - t * 0.3, y0)])
        dn = inter(dn, below_arm)
        return inter(union(up, dn), rect(V * 0.5, -5, W + 5, top))  # arms start inside the stem

    def cap_Q(self):
        C, os, W, H, V = self.C, self.os, 720, self.H, self.V
        tail = rect(W * 0.52, -os - H * 1.5, W + V * 0.3, -os + H * 0.7)  # a bar heavy enough to read beside the hairline
        return self.g(union(self.ring(0, -os, W, C + os), tail), W + round(V * 0.3), self.side_r, self.side_d)

    def cap_K(self):
        C, V, W = self.C, self.V, 640
        return self.g(union(rect(0, 0, V, C), self._kk(C, W)), W, None, self.side_d)

    # ----- lowercase: entry flags and exit tails ----------------------------------------------------
    def fig_1(self):
        """1 with a foot slab, so the figure fills its tabular width."""
        C, V, H = self.C, self.V, self.H
        return self.g(union(rect(0, 0, V, C), rect(-150, C - H * 1.1, 1, C), rect(-150, 0, V + 150, H * 1.1)), 560, 50, 50)

    def lc_n(self, flag=True):
        X, V, W = self.X, self.V, 520
        sh = inter(self.ring(0, X * 0.1, W, X + self.os, sq="tl"), rect(-5, X * 0.55, W + 5, X + 50))
        p = union(rect(0, 0, V, X * 0.6), sh, self.tail_stem(W - V, X * 0.56))
        if flag:
            p = union(p, self.flag(0, X + self.os))
        return self.g(p, W + V * self.A_TAIL, None, self.tail_side)

    def lc_m(self):
        X, V, W = self.X, self.V, 800
        h = W / 2 + V / 2
        sh1 = inter(self.ring(0, X * 0.1, h, X + self.os, sq="tl"), rect(-5, X * 0.55, h + 5, X + 50))
        sh2 = inter(self.ring(W - h, X * 0.1, W, X + self.os), rect(W - h - 5, X * 0.55, W + 5, X + 50))
        p = union(rect(0, 0, V, X * 0.6), self.flag(0, X + self.os), sh1, sh2, rect(h - V, 0, h, X * 0.56),
                  self.tail_stem(W - V, X * 0.56))
        return self.g(p, W + V * self.A_TAIL, None, self.tail_side)

    def lc_h(self):
        p, W, l, r = self.lc_n(flag=False)
        return self.g(union(p, rect(0, 0, self.V, self.A), self.flag(0, self.A)), W, l, r)

    def lc_i(self):
        V, X = self.V, self.X
        p = union(self.tail_stem(0, X), self.flag(0, X), self.dot(V / 2 + V * 0.1, X + 75))
        return self.g(p, V + V * self.A_TAIL, None, self.tail_side)

    def dotless_i(self):
        V, X = self.V, self.X
        return self.g(union(self.tail_stem(0, X), self.flag(0, X)), V + V * self.A_TAIL, None, self.tail_side)

    def lc_l(self):
        V = self.V
        p = union(self.tail_stem(0, self.A), self.flag(0, self.A))
        return self.g(p, V + V * self.A_TAIL, None, self.tail_side)

    def lc_u(self):
        p, W, l, r = super().lc_u()
        return self.g(union(p, self.flag(0, self.X)), W, l, r)

    def lc_d(self):
        p, W, l, r = super().lc_d()
        x0 = 560 - self.V
        return self.g(union(p, self.flag(x0, self.A)), W, l, r)

    def lc_r(self):
        p, W, l, r = super().lc_r()
        return self.g(union(p, self.flag(0, self.X + self.os)), W, l, r)

    def lc_b(self):
        p, W, l, r = super().lc_b()
        return self.g(union(p, self.flag(0, self.A)), W, l, r)

    def lc_k(self):
        X, V, hw, t, W, A = self.X, self.V, self.hw, self.thin, 500, self.A
        p = union(rect(0, 0, V, A), self._kk(X, W))
        return self.g(union(p, self.flag(0, A)), W, None, self.side_d)

    def lc_p(self):
        p, W, l, r = super().lc_p()
        return self.g(union(p, self.flag(0, self.X + self.os), self.foot(0, self.Dd)), W, l, r)

    def lc_q(self):
        p, W, l, r = super().lc_q()
        x0 = 560 - self.V
        return self.g(union(p, self.foot(x0, self.Dd)), W, l, r)

    def lc_j(self):
        p, W, l, r = super().lc_j()
        x0 = W - self.V  # the stem is the rightmost part of j after its shift
        return self.g(union(p, self.flag(x0, self.X)), W, l, r)

    def lc_v(self):
        X, hw, t, W = self.X, self.hw, self.thin, 520
        bot = W / 2 - hw / 2
        return self.g(union(diag(bot, 0, 0, X, hw), self.thinl(bot + hw - t, 0, W - t, X), self.flag(0, X)), W, self.side_d, self.side_d)

    def lc_w(self):
        X, hw, t, W = self.X, self.hw, self.thin, 780
        a, b = W * 0.28, W * 0.72
        p = union(diag(a - hw / 2, 0, 0, X, hw), self.thinl(a + hw / 2 - t, 0, W / 2 - hw / 2, X),
                  diag(b - hw / 2, 0, W / 2 - hw / 2, X, hw), self.thinl(b + hw / 2 - t, 0, W - t, X), self.flag(0, X))
        return self.g(p, W, self.side_d, self.side_d)

    def lc_x(self):
        X, hw, t, W = self.X, self.hw, self.thin, 520
        return self.g(union(diag(W - hw, 0, 0, X, hw), self.thinl(0, 0, W - t, X), self.flag(0, X)), W, self.side_d, self.side_d)

    def lc_y(self):
        X, hw, t, W, Dd = self.X, self.hw, self.thin, 540, self.Dd
        bot = W / 2 - hw / 2
        slope = (W - t - (bot + hw / 2 - t / 2)) / X
        xr = bot + hw / 2 - t / 2 - slope * (-Dd)
        right = self.thinl(xr, Dd, W - t, X)
        # the thick arm runs on into the tail and is cut along the tail's outer edge, so the right side is one
        # straight line and the arm has no flat foot sticking out either side of the tail
        arm = diag(bot * (X - Dd) / X, Dd, 0, X, hw)
        arm = inter(arm, poly([(-10, Dd), (xr + t, Dd), (W, X), (W, X + 1), (-10, X + 1)]))
        return self.g(union(arm, right, self.flag(0, X)), W, self.side_d, self.side_d)
