"""Irawo letter drawings. Each function returns (path, width, left side, right side) for one weight.

The design: squared rounds (superellipse bowls), flat horizontal terminals, square dots, single-storey a and g.
Metrics follow Imole so Irawo headlines sit on the same cap height: cap 719, x-height 540.
"""
from geom import diag, diff, inter, poly, rect, shift, squircle, transform, union


class Irawo:
    def __init__(self, V, H, k=0.80, kin=0.86):
        self.V = V            # vertical stem
        self.H = H            # horizontal bar
        self.k, self.kin = k, kin
        self.C = 719          # cap height
        self.X = 540          # x-height
        self.A = 760          # ascender
        self.Dd = -205        # descender
        self.os = 6           # overshoot of rounds
        self.hw = round(V * 1.16)  # horizontal width of a diagonal stroke
        s = max(V, 118) / 145  # spacing follows the stem down to SemiBold; lighter weights keep SemiBold's sides, so their counters don't crowd
        self.side_s = round(72 * s)   # side next to a straight stem
        self.side_r = round(50 * s)   # side next to a round
        self.side_d = round(24 * s)   # side next to a diagonal
        self.tail_side = round(62 * s)  # side after a tail's flat cut
        self.wide = round((V - 145) * 1.0)  # diagonal letters gain width with the stem, so heavy weights stay open

    # ----- building blocks -------------------------------------------------------------------------------
    def ring(self, x0, y0, x1, y1, V=None, H=None, sq=""):
        """A squared-round ring. sq names outer corners to square off ("tl", "tr", "bl", "br"), so a stem
        that meets the bowl there joins a flat edge instead of leaving a notch in the curve."""
        V = V or self.V
        H = H or self.H
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        quad = {"tl": (x0, cy, cx, y1), "tr": (cx, cy, x1, y1), "bl": (x0, y0, cx, cy), "br": (cx, y0, x1, cy)}
        outer = union(squircle(x0, y0, x1, y1, self.k), *[rect(*quad[c]) for c in sq.split()]) if sq else squircle(x0, y0, x1, y1, self.k)
        return diff(outer, squircle(x0 + V, y0 + H, x1 - V, y1 - H, self.kin))

    def dbowl(self, x0, y0, x1, y1):
        """A D-shaped bowl: straight left side, squared-round right side."""
        V, H = self.V, self.H
        mid = (x0 + x1) / 2
        outer = union(squircle(x0, y0, x1, y1, self.k), rect(x0, y0, mid, y1))
        inner = union(squircle(x0 + V, y0 + H, x1 - V, y1 - H, self.kin), rect(x0 + V, y0 + H, mid, y1 - H))
        return diff(outer, inner)

    def g(self, p, w, l=None, r=None):
        return (p, w, self.side_s if l is None else l, self.side_s if r is None else r)

    # ----- capitals -------------------------------------------------------------------------------------
    def cap(self, ch):
        V, H, C, hw, os = self.V, self.H, self.C, self.hw, self.os
        S, R, Dg = self.side_s, self.side_r, self.side_d
        m = getattr(self, "cap_" + ch, None)
        return m() if m else None

    def cap_H(self):
        V, H, C, W = self.V, self.H, self.C, 640
        y = C * 0.5 - H / 2
        return self.g(union(rect(0, 0, V, C), rect(W - V, 0, W, C), rect(0, y, W, y + H)), W)

    def cap_I(self):
        return self.g(rect(0, 0, self.V, self.C), self.V)

    def cap_L(self):
        V, H, C, W = self.V, self.H, self.C, 500
        return self.g(union(rect(0, 0, V, C), rect(0, 0, W, H)), W, None, self.side_d)

    def cap_E(self):
        V, H, C, W = self.V, self.H, self.C, 520
        y = C * 0.5 - H / 2
        return self.g(union(rect(0, 0, V, C), rect(0, C - H, W, C), rect(0, y, W - 40, y + H), rect(0, 0, W, H)), W, None, self.side_d)

    def cap_F(self):
        V, H, C, W = self.V, self.H, self.C, 500
        y = C * 0.47 - H / 2
        return self.g(union(rect(0, 0, V, C), rect(0, C - H, W, C), rect(0, y, W - 40, y + H)), W, None, self.side_d)

    def cap_T(self):
        V, H, C, W = self.V, self.H, self.C, 600
        return self.g(union(rect(0, C - H, W, C), rect(W / 2 - V / 2, 0, W / 2 + V / 2, C)), W, self.side_d, self.side_d)

    def cap_O(self):
        C, os, W = self.C, self.os, 720
        return self.g(self.ring(0, -os, W, C + os), W, self.side_r, self.side_r)

    def cap_Q(self):
        C, os, W, H, V = self.C, self.os, 720, self.H, self.V
        tail = rect(W * 0.56, -os - H * 0.38, W + V * 0.55, -os + H * 0.62)
        return self.g(union(self.ring(0, -os, W, C + os), tail), W + round(V * 0.4), self.side_r, self.side_d)

    def cap_C(self):
        C, os, W = self.C, self.os, 660
        p = diff(self.ring(0, -os, W, C + os), rect(W * 0.5, C * 0.33, W + 10, C * 0.67))
        return self.g(p, W, self.side_r, self.side_d)

    def cap_G(self):
        C, os, W, H, V = self.C, self.os, 700, self.H, self.V
        p = diff(self.ring(0, -os, W, C + os, sq="br"), rect(W * 0.5, C * 0.47, W + 10, C * 0.70))
        bar = rect(W * 0.46, C * 0.47 - H, W, C * 0.47)
        return self.g(union(p, bar, rect(W - V, -os, W, C * 0.47)), W, self.side_r, self.side_s)

    def cap_D(self):
        C, W = self.C, 680
        return self.g(self.dbowl(0, 0, W, C), W, None, self.side_r)

    def cap_B(self):
        C, H, W = self.C, self.H, 640
        y = C * 0.5 + H / 2
        top = self.dbowl(0, C * 0.5 - H / 2 + 2, W - 40, C)  # 2 up, so it can't show inside the lower counter
        bot = self.dbowl(0, 0, W, y)
        return self.g(union(top, bot), W, None, self.side_r)

    def cap_P(self):
        C, H, V, W = self.C, self.H, self.V, 620
        return self.g(union(self.dbowl(0, C * 0.42 - H / 2, W, C), rect(0, 0, V, C)), W, None, self.side_r)

    def cap_R(self):
        C, H, V, hw, W = self.C, self.H, self.V, self.hw, 640
        yb = C * 0.44 - H / 2
        bowl = self.dbowl(0, yb, W, C)
        leg = diag(W - hw - 10, 0, W * 0.38, yb + H, hw)
        leg = inter(leg, rect(0, 0, W + 10, yb + H))
        return self.g(union(bowl, rect(0, 0, V, C), leg), W, None, self.side_d)

    def cap_A(self):
        C, H, hw, W = self.C, self.H * 0.88, self.hw, 690 + max(0, self.wide) * 2
        top = W / 2 - hw / 2
        legs = union(diag(0, 0, top, C, hw), diag(W - hw, 0, top, C, hw))
        hull = poly([(0, 0), (top, C), (top + hw, C), (W, 0)])
        bar = inter(rect(0, C * 0.22, W, C * 0.22 + H), hull)
        return self.g(union(legs, bar), W, self.side_d, self.side_d)

    def cap_V(self):
        C, hw, W = self.C, self.hw, 680
        bot = W / 2 - hw / 2
        return self.g(union(diag(bot, 0, 0, C, hw), diag(bot, 0, W - hw, C, hw)), W, self.side_d, self.side_d)

    def cap_W(self):
        C, hw, W = self.C, self.hw, 980
        a, b = W * 0.28, W * 0.72
        p = union(diag(a - hw / 2, 0, 0, C, hw), diag(a - hw / 2, 0, W / 2 - hw / 2, C, hw),
                  diag(b - hw / 2, 0, W / 2 - hw / 2, C, hw), diag(b - hw / 2, 0, W - hw, C, hw))
        return self.g(p, W, self.side_d, self.side_d)

    def cap_M(self):
        C, V, hw, W = self.C, self.V, self.hw, 800
        mid = W / 2 - hw / 2
        p = union(rect(0, 0, V, C), rect(W - V, 0, W, C), diag(mid, 0, 0, C, hw), diag(mid, 0, W - hw, C, hw))
        return self.g(p, W)

    def cap_N(self):
        C, V, hw, W = self.C, self.V, self.hw, 660
        p = union(rect(0, 0, V, C), rect(W - V, 0, W, C), diag(W - hw, 0, 0, C, hw))
        return self.g(p, W)

    def cap_X(self):
        C, hw, W = self.C, self.hw, 660
        return self.g(union(diag(0, 0, W - hw, C, hw), diag(W - hw, 0, 0, C, hw)), W, self.side_d, self.side_d)

    def cap_Y(self):
        C, V, hw, W = self.C, self.V, self.hw, 660
        y = C * 0.42
        # the arms run on below the crotch until their outer edges reach the stem, so they join it with no ledge
        xb = W / 2 - hw / 2
        y2 = y - (hw - V) / 2 * (C - y) / xb   # where the outer edge of an arm reaches the side of the stem
        sl, sr = W / 2 - V / 2, W / 2 + V / 2
        arms = union(diag(sl, y2, 0, C, hw), diag(sr - hw, y2, W - hw, C, hw), rect(sl, 0, sr, y2 + 2))
        hull = poly([(0, C + 1), (sl, y2), (sl, -1), (sr, -1), (sr, y2), (W, C + 1)])
        return self.g(inter(arms, hull), W, self.side_d, self.side_d)

    def _zdiag(self, W, top, h):
        """The diagonal of Z and z, corner to corner, with its ends inside the bars so the joins leave no step."""
        H = self.H
        return poly([(0, H), (W - h, top - H), (W - h / 2, top - H + 5), (W, top - H), (h, H), (h / 2, H - 5)])

    def cap_Z(self):
        C, H, hw, W = self.C, self.H, self.hw, 600
        d = self._zdiag(W, C, hw * 1.05)
        return self.g(union(rect(0, C - H, W, C), rect(0, 0, W, H), d), W, self.side_d, self.side_d)

    def cap_K(self):
        C, V, hw, W = self.C, self.V, self.hw, 640
        return self.g(self._k(C, C, W), W, None, self.side_d)

    def _k(self, top, stem_top, W):
        """K arms: the upper arm runs from the stem to the top right; the lower arm ends inside the upper arm."""
        V, hw = self.V, self.hw
        # the arm's lower edge runs from a quarter of the way up the stem to the top right corner, in every weight
        yl = top * 0.25
        m = (top - yl) / (W - V)
        xs = V * 0.6 - hw
        up = inter(diag(xs, yl + m * (xs + hw - V), W - hw, top, hw), rect(V * 0.5, 0, W + 5, top))
        yt = top * 0.62
        xt = V - hw + (yt - yl) / m            # the leg starts on the arm's left edge, so its top stays inside the arm
        dn = inter(diag(W - hw, 0, xt, yt, hw), rect(V * 0.5, 0, W + 5, top))
        return inter(union(rect(0, 0, V, stem_top), up, dn), rect(0, 0, W + 5, max(top, stem_top)))

    def cap_J(self):
        C, V, H, W = self.C, self.V, self.H, 560
        hook = inter(self.ring(0, -self.os, W, C * 0.62), rect(-5, -50, W + 5, C * 0.28))
        return self.g(union(hook, rect(W - V, C * 0.28 - 1, W, C)), W, self.side_d, self.side_s)

    def cap_U(self):
        C, V, W = self.C, self.V, 650
        h = C * 0.72
        bowl = inter(self.ring(0, -self.os, W, h), rect(-5, -50, W + 5, h / 2))
        return self.g(union(bowl, rect(0, h / 2 - 1, V, C), rect(W - V, h / 2 - 1, W, C)), W)

    def _s(self, top, W, terminal=0.70):
        """Squared S: two stacked rings, each kept on one side, joined at the centre."""
        H = min(self.H, top * 0.225)  # lighter bars in the heaviest s, so its apertures stay open
        mid0, mid1 = top / 2 - H / 2, top / 2 + H / 2
        cx = W / 2
        upper = inter(self.ring(0, mid0, W, top + self.os, H=H), union(rect(-5, -300, cx + 1, top + 50), rect(-5, top * terminal, W + 5, top + 50)))
        lower = inter(self.ring(0, -self.os, W, mid1, H=H), union(rect(cx - 1, -300, W + 5, top + 50), rect(-5, -300, W + 5, top * (1 - terminal))))
        return union(upper, lower)

    def cap_S(self):
        W = 620
        return self.g(self._s(self.C, W), W, self.side_r, self.side_r)

    # ----- lowercase ------------------------------------------------------------------------------------
    def low(self, ch):
        m = getattr(self, "lc_" + ch, None)
        return m() if m else None

    def arch(self, x0, W, top):
        """n-shoulder: the top half of a ring from x0 to x0+W plus the right stem."""
        V = self.V
        a = inter(self.ring(x0, -top, x0 + W, top + self.os), rect(x0 - 5, 0, x0 + W + 5, top + 50))
        return union(a, rect(x0 + W - V, 0, x0 + W, top * 0.2))

    def lc_n(self):
        X, V, W = self.X, self.V, 540
        sh = inter(self.ring(0, X * 0.1, W, X + self.os, sq="tl"), rect(-5, X * 0.55, W + 5, X + 50))
        return self.g(union(rect(0, 0, V, X * 0.6), sh, rect(W - V, 0, W, X * 0.56)), W)

    def lc_m(self):
        X, V, W = self.X, self.V, 820
        h = W / 2 + V / 2
        sh1 = inter(self.ring(0, X * 0.1, h, X + self.os, sq="tl"), rect(-5, X * 0.55, h + 5, X + 50))
        sh2 = inter(self.ring(W - h, X * 0.1, W, X + self.os), rect(W - h - 5, X * 0.55, W + 5, X + 50))
        return self.g(union(rect(0, 0, V, X * 0.6), sh1, sh2, rect(h - V, 0, h, X * 0.56), rect(W - V, 0, W, X * 0.56)), W)

    def lc_h(self):
        p, W, l, r = self.lc_n()
        return self.g(union(p, rect(0, 0, self.V, self.A)), W)

    def lc_u(self):
        """u drawn directly: the bottom half of a ring, a left stem, and a right stem that ends in a tail."""
        X, os, V, W = self.X, self.os, self.V, 540
        bowl = inter(self.ring(0, -os, W, X * 0.9, sq="br" if self.BOWL_SQ else ""), rect(-5, -os - 5, W + 5, X * 0.45))
        p = union(bowl, rect(0, X * 0.44, V, X), rect(W - V, X * 0.2, W, X),
                  self.tail_stem(W - V, X, bowl_left=W * 0.5))
        return self.g(p, W + V * self.A_TAIL, None, self.tail_side)

    def lc_r(self):
        X, V, W = self.X, self.V, 360
        sh = inter(self.ring(0, X * 0.1, W * 2, X + self.os, sq="tl"), rect(-5, X * 0.55, W, X + 50))
        return self.g(union(rect(0, 0, V, X * 0.6), sh), W, None, self.side_d)

    def lc_o(self):
        X, os, W = self.X, self.os, 560
        return self.g(self.ring(0, -os, W, X + os), W, self.side_r, self.side_r)

    def lc_c(self):
        X, os, W = self.X, self.os, 520
        return self.g(diff(self.ring(0, -os, W, X + os), rect(W * 0.5, X * 0.33, W + 10, X * 0.67)), W, self.side_r, self.side_d)

    def lc_e(self):
        X, os, H, W = self.X, self.os, self.H, 550
        y = X * 0.5 - H / 2 + 8
        p = union(self.ring(0, -os, W, X + os), rect(self.V / 2, y, W - self.V / 2, y + H))
        return self.g(diff(p, rect(W * 0.5, H - os + 2, W + 10, y)), W, self.side_r, self.side_r)

    A_TAIL = 0.6  # how far a tail reaches past its stem, in stems (1.0 read as an underline in 0.060)
    BOWL_SQ = "tr br"  # a and d: the bowl is flat where it meets the stem and the foot
    TAILED = ("a", "d", "u", "t", "l")  # letters whose stem turns out to the right at the baseline

    def tail_stem(self, x0, top, bowl_left=None):
        """A stem from x0 that turns out to the right at the baseline in a squared-round tail, ending in a flat
        vertical cut. With bowl_left, the bottom of a bowl runs straight into the tail from that x."""
        X, os, V, H = self.X, self.os, self.V, self.H
        tw = V * self.A_TAIL
        bh = X * 0.62  # height of the turn's ring; the stem is straight above bh / 2
        turn = inter(self.ring(x0, -os, x0 + 2 * (V + tw), bh), rect(x0 - 5, -os - 5, x0 + V + tw, bh / 2))
        parts = [rect(x0, bh / 2 - 1, x0 + V, top), turn]
        if bowl_left is not None and self.BOWL_SQ:
            parts.append(rect(x0, -os, x0 + V + tw, -os + H * 0.5))  # flat foot, level with the squared bowl
        return union(*parts)

    def lc_a(self):
        """Single-storey a whose stem turns out to the right at the baseline in a squared-round tail."""
        X, os, V, W = self.X, self.os, self.V, 560
        p = union(self.ring(0, -os, W, X + os, sq=self.BOWL_SQ), self.tail_stem(W - V, X + os, bowl_left=W * 0.5))
        return self.g(p, W + V * self.A_TAIL, self.side_r, self.tail_side)

    def lc_d(self):
        X, os, V, W = self.X, self.os, self.V, 560
        p = union(self.ring(0, -os, W, X + os, sq=self.BOWL_SQ), self.tail_stem(W - V, self.A, bowl_left=W * 0.5))
        return self.g(p, W + V * self.A_TAIL, self.side_r, self.tail_side)

    def lc_q(self):
        X, os, V, W = self.X, self.os, self.V, 560
        return self.g(union(self.ring(0, -os, W, X + os, sq="tr"), rect(W - V, self.Dd, W, X + os)), W, self.side_r, None)

    def lc_b(self):
        """b keeps a straight stem: the tail is only for stems on the right."""
        X, os, V, W = self.X, self.os, self.V, 560
        return self.g(union(self.ring(0, -os, W, X + os, sq="tl bl"), rect(0, -os, V, self.A)), W, None, self.side_r)

    def lc_p(self):
        p, W, l, r = self.lc_q()
        return self.g(transform(p, (-1, 0, 0, 1, W, 0)), W, r, l)

    def lc_g(self):
        X, os, V, W, Dd = self.X, self.os, self.V, 560, self.Dd
        cy = Dd - os + (X * 0.62 + os) / 2
        hook = inter(self.ring(0, Dd - os, W, Dd + X * 0.62), rect(-5, Dd - 50, W + 5, cy))
        return self.g(union(self.ring(0, -os, W, X + os, sq="tr"), rect(W - V, cy - 1, W, X + os), hook), W, self.side_r, None)

    def dot(self, cx, y):
        s = self.V * 1.08
        return rect(cx - s / 2, y, cx + s / 2, y + s)

    def lc_i(self):
        V, X = self.V, self.X
        return self.g(union(rect(0, 0, V, X), self.dot(V / 2, X + 70)), V)

    def lc_j(self):
        V, X, Dd = self.V, self.X, self.Dd
        rw, y1 = 3.4 * V, Dd + X * 0.62          # the l tail's hook, mirrored, joined where the ring's side is vertical
        cy = (Dd - self.os + y1) / 2
        hook = inter(self.ring(V - rw, Dd - self.os, V, y1), rect(V - rw / 2, Dd - 60, V + 5, cy))
        p = union(rect(0, cy - 1, V, X), hook, self.dot(V / 2, X + 70))
        left = rw / 2 - V
        return self.g(shift(p, left), left + V, self.side_d, self.side_s)

    def dotless_i(self):
        """ı: the i without its dot, at i's width, for accents and ccmp."""
        V, X = self.V, self.X
        return self.g(rect(0, 0, V, X), V)

    def lc_l(self):
        V = self.V
        return self.g(self.tail_stem(0, self.A), V + V * self.A_TAIL, None, self.tail_side)

    def lc_t(self):
        V, H, X, W = self.V, self.H, self.X, 340
        x = 80
        W = max(W, x + V + V * self.A_TAIL)
        return self.g(union(self.tail_stem(x, X + 150), rect(0, X - H, W, X)), W, self.side_d, self.tail_side)

    def lc_f(self):
        V, H, X, A, W = self.V, self.H, self.X, self.A, 380
        x = 70
        y0 = X * 0.6
        cy = (y0 + A + self.os) / 2
        hook = inter(self.ring(x, y0, x + 2 * (W - x), A + self.os), rect(x - 5, cy, W, A + 50))
        return self.g(union(rect(x, 0, x + V, cy + 1), hook, rect(0, X - H, W - 30, X)), W, self.side_d, self.side_d)

    def lc_k(self):
        X, V, hw, W, A = self.X, self.V, self.hw, 520, self.A
        return self.g(self._k(X, A, W), W, None, self.side_d)

    def lc_v(self):
        X, hw, W = self.X, self.hw, 540 + self.wide
        bot = W / 2 - hw / 2
        return self.g(union(diag(bot, 0, 0, X, hw), diag(bot, 0, W - hw, X, hw)), W, self.side_d, self.side_d)

    def lc_w(self):
        X, hw, W = self.X, self.hw, 800 + self.wide
        a, b, t = W * 0.28, W * 0.72, hw * 0.82
        apex = X * 0.86
        p = union(diag(a - hw / 2, 0, 0, X, hw), diag(a + hw / 2 - t, 0, W / 2 - t / 2, apex, t),
                  diag(b - hw / 2, 0, W / 2 - t / 2, apex, t), diag(b - hw / 2, 0, W - hw, X, hw))
        return self.g(p, W, self.side_d, self.side_d)

    def lc_x(self):
        X, hw, W = self.X, self.hw, 540 + self.wide
        return self.g(union(diag(0, 0, W - hw, X, hw), diag(W - hw, 0, 0, X, hw)), W, self.side_d, self.side_d)

    def lc_y(self):
        X, hw, W, Dd = self.X, self.hw, 560 + self.wide, self.Dd
        bot = W / 2 - hw / 2
        slope = (W - hw - bot) / X
        right = diag(bot - slope * (-Dd), Dd, W - hw, X, hw)
        return self.g(union(diag(bot, 0, 0, X, hw), right), W, self.side_d, self.side_d)

    def lc_z(self):
        X, H, hw, W = self.X, self.H, self.hw, 500 + self.wide
        d = self._zdiag(W, X, hw * 1.05)
        return self.g(union(rect(0, X - H, W, X), rect(0, 0, W, H), d), W, self.side_d, self.side_d)

    def lc_s(self):
        W = 500
        return self.g(self._s(self.X, W), W, self.side_r, self.side_r)

    # ----- figures (lining, all one width so columns line up) -----------------------------------------------
    SLASH = 1.0
    FIG = 660
    PROP_FIGS = True  # Irawo is a display face: proportional figures by default, tabular through tnum

    def fig(self, ch):
        m = getattr(self, "fig_" + ch, None)
        return m() if m else None

    def fig_0(self):
        C, os, W = self.C, self.os, 560
        return self.g(self.ring(0, -os, W, C + os), W, 50, 50)

    def fig_1(self):
        C, V, H, W = self.C, self.V, self.H, 560
        x = W / 2 - V / 2 + 40
        return self.g(union(rect(x, 0, x + V, C), rect(x - 150, C - H, x + 1, C)), W, 50, 50)

    def fig_2(self):
        C, H, V, W = self.C, self.H, self.V, 560
        mid0 = C / 2 - H / 2
        cx = W / 2
        upper = inter(self.ring(0, mid0, W, C + self.os), union(rect(cx - 1, -50, W + 5, C + 50), rect(-5, C * 0.70, W + 5, C + 50)))
        lower = union(rect(0, 0, V, C / 2 + H / 2), rect(0, mid0, cx + 2, C / 2 + H / 2), rect(0, 0, W, H))
        return self.g(union(upper, lower), W, 50, 50)

    def fig_3(self):
        C, H, W = self.C, self.H, 560
        mid0, mid1 = C / 2 - H / 2, C / 2 + H / 2
        cx = W / 2
        upper = inter(self.ring(0, mid0, W, C + self.os), union(rect(cx - 1, -50, W + 5, C + 50), rect(-5, C * 0.70, W + 5, C + 50)))
        lower = inter(self.ring(0, -self.os, W, mid1), union(rect(cx - 1, -50, W + 5, C + 50), rect(-5, -50, W + 5, C * 0.30)))
        return self.g(union(upper, lower, rect(W * 0.28, mid0, cx + 2, mid1)), W, 50, 50)

    def fig_4(self):
        C, H, V, W = self.C, self.H, self.V, 560
        y = C * 0.30
        x = W - V - 40
        return self.g(union(rect(0, y, V, C), rect(0, y, W, y + H), rect(x, 0, x + V, C * 0.86)), W, 50, 50)

    def fig_5(self):
        C, H, V, W = self.C, self.H, self.V, 560
        mid0, mid1 = C * 0.52 - H / 2, C * 0.52 + H / 2
        cx = W / 2
        lower = inter(self.ring(0, -self.os, W, mid1), union(rect(cx - 1, -50, W + 5, C), rect(-5, -50, W + 5, C * 0.30)))
        return self.g(union(rect(0, C - H, W - 20, C), rect(0, mid0, V, C), rect(0, mid0, cx + 2, mid1), lower), W, 50, 50)

    def fig_6(self):
        C, H, V, W = self.C, self.H, self.V, 560
        mid1 = C * 0.55
        cyF = C / 2
        cyL = (-self.os + mid1 + H / 2) / 2
        hook = inter(self.ring(0, -self.os, W, C + self.os), union(rect(-5, cyF, W / 2, C + 50), rect(-5, C * 0.70, W + 5, C + 50)))
        return self.g(union(hook, rect(0, cyL, V, cyF + 1), self.ring(0, -self.os, W, mid1 + H / 2)), W, 50, 50)

    def fig_9(self):
        p, W, l, r = self.fig_6()
        return self.g(transform(p, (-1, 0, 0, -1, W, self.C)), W, 50, 50)

    def fig_8(self):
        C, H, W = self.C, self.H, 560
        return self.g(union(self.ring(20, C / 2 - H / 2, W - 20, C + self.os), self.ring(0, -self.os, W, C / 2 + H / 2)), W, 50, 50)

    def fig_7(self):
        C, H, hw, W = self.C, self.H, self.hw, 560
        d = poly([(W * 0.18, 0), (W - hw, C - H), (W - hw / 2, C - H + 5), (W, C - H), (W * 0.18 + hw, 0)])
        return self.g(union(rect(0, C - H, W, C), d), W, 50, 50)

    # ----- punctuation ----------------------------------------------------------------------------------
    def punct(self):
        V, H, C, X = self.V, self.H, self.C, self.X
        s = V * 1.08
        sq = lambda y: rect(0, y, s, y + s)
        comma = union(sq(0), poly([(s * 0.25, 0), (s, 0), (s * 0.55, -s * 0.9), (-s * 0.15, -s * 0.9)]))
        excl = union(rect(s / 2 - V / 2, s + 90, s / 2 + V / 2, C), sq(0))
        q_hook = inter(self.ring(0, C * 0.45, 460, C + self.os), union(rect(-5, C * 0.78, 470, C + 50), rect(230, C * 0.3, 470, C + 50)))
        quest = union(q_hook, rect(230 - V / 2, s + 64, 230 + V / 2, C * 0.45 + self.H), rect(230 - s / 2, 0, 230 + s / 2, s))
        quest = union(quest, rect(230 - V / 2, C * 0.45, 235, C * 0.45 + self.H))
        out = {
            "period": (sq(0), s, 50, 50), "comma": (comma, s, 50, 50),
            "colon": (union(sq(0), sq(X - s)), s, 50, 50), "semicolon": (union(comma, sq(X - s)), s, 50, 50),
            "exclam": (excl, s, 50, 50), "question": (quest, 460, 30, 30),
            "hyphen": (rect(0, X * 0.5 - H / 2, 300, X * 0.5 + H / 2), 300, 40, 40),
            "quotesingle": (rect(0, C - 260, V, C), V, 50, 50),
            "quotedbl": (union(rect(0, C - 260, V, C), rect(V + 70, C - 260, 2 * V + 70, C)), 2 * V + 70, 50, 50),
            "slash": (diag(0, -100, 360 - self.hw * self.SLASH, C + 60, self.hw * self.SLASH), 360, 10, 10),
        }
        return out
