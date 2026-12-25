"""Irawo symbols, drawn with the same squared rounds, flat cuts and square dots as the letters.

symbols(f) returns {glyph name: (path, width, left side, right side, character)}.
"""
import math

from geom import diag, diff, inter, poly, rect, squircle, transform, union


def rot(p, deg, cx, cy):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return transform(p, (c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy))


def mirror(p, w):
    return transform(p, (-1, 0, 0, 1, w, 0))


def symbols(f):
    V, H, C, X, os, hw = f.V, f.H, f.C, f.X, f.os, f.hw
    s = V * 1.08                     # square dot
    mid = X * 0.5                    # maths and dashes sit on the x-height centre
    sv, sh = V * 0.85, H * 0.9       # lighter strokes for brackets and signs
    out = {}

    def add(name, ch, p, w, l=40, r=40):
        out[name] = (p, w, l, r, ch)

    # brackets ---------------------------------------------------------------------------------------------
    top, bot = C + 70, -150
    paren = inter(f.ring(0, bot, 640, top, sv, sh), rect(-5, bot - 5, 300, top + 5))
    add("parenleft", "(", paren, 300, 60, 20)
    add("parenright", ")", mirror(paren, 300), 300, 20, 60)
    br = union(rect(0, bot, sv, top), rect(0, top - sh, 250, top), rect(0, bot, 250, bot + sh))
    add("bracketleft", "[", br, 250, 70, 20)
    add("bracketright", "]", mirror(br, 250), 250, 20, 70)
    add("bar", "|", rect(0, bot, sv, top), sv, 70, 70)
    add("backslash", "\\", diag(360 - hw * f.SLASH, -100, 0, C + 60, hw * f.SLASH), 360, 10, 10)

    # dashes and maths -------------------------------------------------------------------------------------
    add("endash", "–", rect(0, mid - H / 2, 500, mid + H / 2), 500, 30, 30)
    add("emdash", "—", rect(0, mid - H / 2, 940, mid + H / 2), 940, 30, 30)
    add("underscore", "_", rect(0, -150, 520, -150 + H), 520, 10, 10)
    add("minus", "−", rect(0, mid - sh / 2, 520, mid + sh / 2), 520, 50, 50)
    add("plus", "+", union(rect(0, mid - sh / 2, 520, mid + sh / 2), rect(260 - sv / 2, mid - 260, 260 + sv / 2, mid + 260)), 520, 50, 50)
    gap = 70
    add("equal", "=", union(rect(0, mid + gap / 2, 520, mid + gap / 2 + sh), rect(0, mid - gap / 2 - sh, 520, mid - gap / 2)), 520, 50, 50)
    m = 220
    mul = union(diag(0, mid - m, 2 * m - hw * 0.85, mid + m, hw * 0.85), diag(2 * m - hw * 0.85, mid - m, 0, mid + m, hw * 0.85))
    add("multiply", "×", mul, 2 * m, 50, 50)

    # dots, star, degree ----------------------------------------------------------------------------------
    add("periodcentered", "·", rect(0, mid - s / 2, s, mid + s / 2), s, 50, 50)
    add("ellipsis", "…", union(rect(0, 0, s, s), rect(s + 90, 0, 2 * s + 90, s), rect(2 * s + 180, 0, 3 * s + 180, s)), 3 * s + 180, 50, 50)
    rw = min(sv, 95)                 # thinner rays in the heavy weights, so the star doesn't fill in
    ray = rect(190 - rw / 2, C - 400, 190 + rw / 2, C)
    star = union(ray, rot(ray, 60, 190, C - 200), rot(ray, 120, 190, C - 200))
    add("asterisk", "*", star, 380, 30, 30)
    add("degree", "°", f.ring(0, C - 280, 280, C, sv * 0.8, sh * 0.8), 280, 40, 40)

    # quotes (comma shapes, raised and turned) --------------------------------------------------------------
    comma = union(rect(0, 0, s, s), poly([(s * 0.25, 0), (s, 0), (s * 0.55, -s * 0.9), (-s * 0.15, -s * 0.9)]))
    lift = C - s
    qr = transform(comma, (1, 0, 0, 1, 0, lift))
    ql = rot(qr, 180, s / 2, lift + s / 2 - s * 0.45)
    dq = s + 70
    add("quoteright", "’", qr, s, 50, 50)
    add("quoteleft", "‘", ql, s, 50, 50)
    add("quotedblright", "”", union(qr, transform(qr, (1, 0, 0, 1, dq, 0))), s + dq, 50, 50)
    add("quotedblleft", "“", union(ql, transform(ql, (1, 0, 0, 1, dq, 0))), s + dq, 50, 50)
    add("quotesinglbase", "‚", comma, s, 50, 50)
    add("quotedblbase", "„", union(comma, transform(comma, (1, 0, 0, 1, dq, 0))), s + dq, 50, 50)

    # guillemets ------------------------------------------------------------------------------------------
    ch, cw, ct = 190, 250, hw * 0.62   # open chevrons: thinner strokes so the two arms stay apart
    chev = union(diag(0, mid, cw - ct, mid + ch, ct), diag(cw - ct, mid - ch, 0, mid, ct))
    add("guilsinglleft", "‹", chev, cw, 40, 40)
    add("guilsinglright", "›", mirror(chev, cw), cw, 40, 40)
    dbl = union(chev, transform(chev, (1, 0, 0, 1, cw * 0.72, 0)))
    add("guillemetleft", "«", dbl, cw * 1.75, 40, 40)
    add("guillemetright", "»", mirror(dbl, cw * 1.75), cw * 1.75, 40, 40)

    # the rest of ASCII: < > ^ ` { } ~ ---------------------------------------------------------------
    lw, lh, lt = 440, 210, hw * 0.75
    less = union(diag(0, mid, lw - lt, mid + lh, lt), diag(lw - lt, mid - lh, 0, mid, lt))
    add("less", "<", less, lw, 50, 50)
    add("greater", ">", mirror(less, lw), lw, 50, 50)
    cw3, ch3 = 420, 250
    caret = union(diag(0, C - ch3, cw3 / 2 - lt / 2, C, lt), diag(cw3 - lt, C - ch3, cw3 / 2 - lt / 2, C, lt))
    add("asciicircum", "^", caret, cw3, 40, 40)
    gw, gh, gt = V * 0.8 + 125, 175, V * 0.8
    grave_sp = poly([(gw - gt, C - gh), (gw, C - gh), (gt, C), (0, C)])
    add("grave", "`", grave_sp, gw, 60, 60)
    bw = 280
    brace = union(rect(bw * 0.35, bot, bw * 0.35 + sv, top), rect(bw * 0.35, top - sh, bw, top), rect(bw * 0.35, bot, bw, bot + sh),
                  rect(0, (top + bot) / 2 - sh / 2, bw * 0.35 + 1, (top + bot) / 2 + sh / 2))
    add("braceleft", "{", brace, bw, 40, 20)
    add("braceright", "}", mirror(brace, bw), bw, 20, 40)
    tw_, tg = 520, 70  # a squared tilde: a raised bar, a step down, a lowered bar
    tilde = union(rect(0, mid + tg / 2, tw_ / 2 + sv / 2, mid + tg / 2 + sh), rect(tw_ / 2 - sv / 2, mid - tg / 2 - sh, tw_ / 2 + sv / 2, mid + tg / 2 + sh),
                  rect(tw_ / 2 - sv / 2, mid - tg / 2 - sh, tw_, mid - tg / 2))
    add("asciitilde", "~", tilde, tw_, 50, 50)

    # #, %, $, €, & and @ ---------------------------------------------------------------------------------
    W = 620
    num = union(rect(0, C * 0.30, W, C * 0.30 + sh), rect(0, C * 0.64, W, C * 0.64 + sh),
                diag(150, 0, 230, C, sv * 1.1), diag(370, 0, 450, C, sv * 1.1))
    add("numbersign", "#", num, W, 30, 30)

    W, ow = 760, 300   # rings large enough to keep an open counter next to the slash
    o1 = f.ring(0, C * 0.52, ow, C, sv * 0.7, sh * 0.7)
    o2 = f.ring(W - ow, 0, W, C * 0.48, sv * 0.7, sh * 0.7)
    add("percent", "%", union(o1, o2, diag(130, 0, W - 130 - hw * 0.75, C, hw * 0.75)), W, 30, 30)

    sp, sw, _, _ = f.cap_S()
    cx = sw / 2
    dollar = union(sp, rect(cx - sv * 0.4, -110, cx + sv * 0.4, H), rect(cx - sv * 0.4, C - H, cx + sv * 0.4, C + 110))
    add("dollar", "$", dollar, sw, f.side_r, f.side_r)

    cp, cw2, _, _ = f.cap_C()
    euro = union(cp, rect(-90, C * 0.56, cw2 * 0.62, C * 0.56 + sh * 0.8), rect(-90, C * 0.36, cw2 * 0.56, C * 0.36 + sh * 0.8))
    add("Euro", "€", euro, cw2 + 90, f.side_r, f.side_d)

    # ampersand: a small bowl, a lower bowl whose flat base runs into the leg, and a bar for the arm
    uw = 2 * V + 115                 # bowls grow with the stroke, so the counters stay open in ExtraBold
    lw = 2 * V + 300
    W = lw + 130
    ub = C * 0.53 - max(0, H - 110) * 0.6      # bottom of the small bowl
    cx, lt = lw / 2, min(C * 0.56, ub + H * 0.6)  # the leg's top stays inside that bowl's stroke
    up = f.ring(70, ub, 70 + uw, C + os, H=H * 0.92)
    leg = diag(W - hw, 0, 150, lt, hw)
    inside = poly([(-10, -10), (W, -10), (W, 0), (150 + hw, lt), (150 + hw, C), (-10, C)])  # left of the leg's outer edge
    low = union(inter(f.ring(0, 0, lw, C * 0.60), rect(-5, -5, cx + 1, C)), inter(rect(cx - 1, 0, W, H), inside))
    hole = squircle(70 + V, ub + H * 0.92, 70 + uw - V, C + os - H * 0.92, f.kin)  # keeps the small counter clear
    ay = C * 0.27
    lx = 150 + (W - hw - 150) * (1 - ay / lt) + hw * 0.3   # the arm starts inside the leg
    arm = rect(lx, ay, W, ay + max(H * 0.85, V * 0.3))
    add("ampersand", "&", diff(union(up, low, leg, arm), hole), W, f.side_r, f.side_d)

    # at: a single-storey a inside a squared ring that opens at the lower right
    W = 900
    ring = diff(f.ring(0, -170, W, C + 30, sv * 0.85, sh * 0.85), rect(W * 0.62, -180, W + 10, 130))
    ap, aw, _, _ = f.lc_a()
    sc = 0.72
    inner = transform(ap, (sc, 0, 0, sc, W / 2 - (aw * sc) / 2 + 10, C * 0.5 - X * sc / 2 - 20))
    tail = rect(W * 0.5, -170, W * 0.62 + 2, -170 + sh * 0.85)
    add("at", "@", union(ring, inner, tail), W, 40, 40)
    return out
