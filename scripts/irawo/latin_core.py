"""Irawo and Adire: the characters Google Fonts' GF Latin Core asks for beyond English, Polish and Yoruba.

Everything here is built from each family's own parts, so Adire's serifs, flags and contrast come along:
- marks(f): the extra combining marks (circumflex, caron, tilde, diaeresis, ring, breve, double acute, cedilla,
  comma below, turned comma) with capital forms of the top marks, drawn like the marks in accents.py;
- letters(f, g): ß ẞ æ Æ œ Œ ø Ø þ Þ ð Ð Đ đ ħ Ħ ȷ, the letters with a caron at the side (ď ľ ť Ľ), ģ, and the
  symbols ¡ ¿ § ¶ • ¢ £ ¥ © ® ™ ª º ÷ and the spacing accents;
- COMPOSITES: every other Latin Core letter, as a base letter plus marks, found by Unicode decomposition.
"""
import unicodedata

from geom import diag, diff, inter, poly, rect, shift, transform, union
from accents import CASE_GAP, CASE_H, TOP, BOTTOM, OGONEK

# combining marks added for Latin Core: glyph name -> (unicode, kind)
MARKS = {
    "circumflexcomb": (0x0302, TOP), "tildecomb": (0x0303, TOP), "brevecomb": (0x0306, TOP),
    "dieresiscomb": (0x0308, TOP), "ringcomb": (0x030A, TOP), "hungarumlautcomb": (0x030B, TOP),
    "caroncomb": (0x030C, TOP), "commaaccentcomb": (0x0326, BOTTOM), "cedillacomb": (0x0327, BOTTOM),
}
CASE = ("circumflexcomb", "tildecomb", "brevecomb", "dieresiscomb", "ringcomb", "hungarumlautcomb", "caroncomb")
MARK_OF = {0x0300: "gravecomb", 0x0301: "acutecomb", 0x0304: "macroncomb", 0x0307: "dotaccentcomb",
           0x0323: "dotbelowcomb", 0x0328: "ogonekcomb", **{cp: n for n, (cp, _) in MARKS.items()}}
LATVIAN = set("ĢĶķĻļŅņŖŗ")   # Unicode spells these with a cedilla; Latvian writes a comma below
SIDE_CARON = set("ďľťĽ")      # the caron becomes an apostrophe beside the ascender
DRAWN = SIDE_CARON | {"ģ"}

# Latin Core letters that are a base plus marks, minus those drawn whole
_CORE = ("ÂÃÄÅÇÊËÎÏÑÔÕÖÛÜÝâãäåçêëîïñôõöûüýÿĂăĊċČčĎďĖėĚěĞğĠġĢģĮįİĶķĹĺĻļĽľŅņŇňŐőŔŕŘřŞşŠšŤťŮůŰűŲųŴŵŶŷŸŽžȘșȚț"
         "ẀẁẂẃẄẅỲỳ")


def _composites():
    out = {}
    for ch in _CORE:
        if ch in DRAWN:
            continue
        d = unicodedata.normalize("NFD", ch)
        base, marks = d[0], [ord(m) for m in d[1:]]
        if ch in LATVIAN:
            marks = [0x0326 if m == 0x0327 else m for m in marks]
        tops = any(MARK_OF.get(m) and m < 0x0323 for m in marks)
        if base == "i" and tops:
            base = "dotlessi"
        out[f"uni{ord(ch):04X}"] = (ord(ch), base, [MARK_OF[m] for m in marks])
    return out


COMPOSITES = _composites()


def scale(p, sx, sy=None, dx=0, dy=0):
    return transform(p, (sx, 0, 0, sx if sy is None else sy, dx, dy))


def marks(f):
    """{name: path} for the extra marks. Top marks sit on y = 0, bottom marks hang from y = 0, centred on x = 0."""
    V, H = f.V, f.H
    s = V * 1.08                       # square dot, as in accents.py
    t = V * 0.8                        # horizontal thickness of an acute
    h = 175                            # lowercase mark height
    out = {}

    def chevron(w, hh, tw, up=True):
        left = diag(-w / 2, 0, -tw / 2, hh, tw)
        right = diag(w / 2 - tw, 0, -tw / 2, hh, tw)
        c = union(left, right)
        return c if up else scale(c, 1, -1, 0, hh)

    cw = t + 260
    out["circumflexcomb"] = chevron(cw, h * 0.8, t)
    out["caroncomb"] = chevron(cw, h * 0.8, t, up=False)
    gap = max(60, s * 0.7)
    dd = union(rect(-gap / 2 - s, 0, -gap / 2, s), rect(gap / 2, 0, gap / 2 + s, s))
    out["dieresiscomb"] = dd
    rw = max(170, V * 1.5)
    out["ringcomb"] = f.ring(-rw / 2, 0, rw / 2, rw * 0.9, V * 0.55, max(H * 0.75, V * 0.45))
    # squared tilde: an arch then a trough, two squared half rings joined at the middle
    def tilde(w, hh, th, tv):
        half = w / 2 + tv / 2
        arch = inter(f.ring(-w / 2, 0, tv / 2, hh * 2 - th, tv, th), rect(-w, hh - th - 1, w, hh * 2))
        arch = shift(arch, 0, -hh + th)   # its top at hh, its feet at 0
        arch = inter(f.ring(-w / 2, -hh + th, tv / 2, hh, tv, th), rect(-w, (th) / 2, w, hh + 1))
        trough = inter(f.ring(-tv / 2, 0, w / 2, 2 * hh - th, tv, th), rect(-w, -1, w, hh - th / 2))
        return union(arch, trough)

    out["tildecomb"] = tilde(max(320, V * 2.4), 120, min(max(H * 0.8, V * 0.45), 58), V * 0.75)
    bw = max(260, V * 2.0)
    bh = 140
    out["brevecomb"] = inter(f.ring(-bw / 2, 0, bw / 2, bh * 2, V * 0.75, max(H * 0.8, V * 0.5)), rect(-bw, -5, bw, bh))
    aw = t + 90
    ac = poly([(-aw / 2, 0), (-aw / 2 + t * 0.85, 0), (aw / 2, h), (aw / 2 - t * 0.85, h)])
    sep = t * 0.85 + 45
    out["hungarumlautcomb"] = union(shift(ac, -sep / 2 - 10), shift(ac, sep / 2 + 10))
    # bottom marks hang from the BOTTOM anchor, which sits 55 below the baseline
    sb = min(s, 148)
    comma = union(rect(-sb / 2, -sb, sb / 2, 0), poly([(-sb * 0.25, -sb + 1), (sb / 2, -sb + 1), (0, -sb * 1.9), (-sb * 0.75, -sb * 1.9)]))
    out["commaaccentcomb"] = scale(comma, 0.85)
    d = min(120, 200 - H * 0.75)
    ced = union(rect(-V * 0.42, -d + 55 - H * 0.75, V * 0.42, 55 + 2), rect(-V * 1.0, -d + 55 - H * 0.75, V * 0.42, -d + 55))
    out["cedillacomb"] = ced
    # capital forms of the top marks: no taller than CASE_H, wider and flatter, like the Polish and Yoruba ones
    for m in CASE:
        p = out[m]
        x0, y0, x1, y1 = p.bounds
        sy = min(1.0, CASE_H / (y1 - y0))
        out[m + ".case"] = scale(p, 1.15 if m in ("circumflexcomb", "caroncomb", "brevecomb", "tildecomb") else 1.0, sy)
    # the capital tilde is drawn to the capital mark height, not squeezed
    out["tildecomb.case"] = tilde(max(340, V * 2.6), CASE_H, min(max(H * 0.75, V * 0.4), CASE_H * 0.4), V * 0.75)
    return out


def _slabs(f, p, ch):
    return f.slabs(p, ch) if hasattr(f, "slabs") else p


def _side_apostrophe(f, g, base, top):
    """ď ľ ť Ľ: the caron drawn as an apostrophe beside the stem top. The letter gets wider by the mark."""
    p, w, l, r, _ = g[base]
    s = f.V * 1.08 * 0.85
    a = union(rect(0, -s, s, 0), poly([(s * 0.25, -s), (s, -s), (s * 0.55, -s * 1.8), (-s * 0.15, -s * 1.8)]))
    b = p.bounds
    stem_r = b[2] if base != "d" else b[2] - f.V * f.A_TAIL
    if base == "t":
        stem_r = b[0] + (b[2] - b[0]) * 0.55
    x = stem_r + max(40, f.V * 0.35)
    q = union(p, shift(a, x, top))
    w2 = q.bounds[2] - q.bounds[0]
    return (q, w2, l, max(r, 40))


def letters(f, g):
    """New glyphs for collect(): {name: (path, width, left, right, char)}."""
    V, H, C, X, A, Dd, os, hw = f.V, f.H, f.C, f.X, f.A, f.Dd, f.os, f.hw
    s = V * 1.08
    out = {}

    def add(name, ch, p, w=None, l=None, r=None):
        b = p.bounds
        out[name] = (p, (b[2] - b[0]) if w is None else w, f.side_r if l is None else l, f.side_r if r is None else r, ch)

    def low(ch):
        return f.low(ch)

    # ---- capitals ------------------------------------------------------------------------------------
    Op, Ow, _, _ = f.cap_O()
    slash_t = hw * 0.62
    add("Oslash", "Ø", union(Op, diag(-40, -60, Ow + 40 - slash_t, C + 60, slash_t)))
    Dp, Dw, Dl, Dr = f.cap("D")
    bar = rect(-V * 0.55, C * 0.5 - H * 0.42, V * 1.9, C * 0.5 + H * 0.42)
    add("Eth", "Ð", union(Dp, bar), None, max(20, Dl - V * 0.4), Dr)
    add("Dcroat", "Đ", union(Dp, bar), None, max(20, Dl - V * 0.4), Dr)
    Hp, Hw, Hl, Hr = f.cap("H")
    hb = rect(Hp.bounds[0] - V * 0.45, C * 0.74, Hp.bounds[2] + V * 0.45, C * 0.74 + H * 0.85)
    add("Hbar", "Ħ", union(Hp, hb), None, max(20, Hl - V * 0.45), max(20, Hr - V * 0.45))
    # Þ: a P whose bowl sits between a fifth and four fifths of the cap height
    W = 600
    thorn = union(rect(0, 0, V, C), f.dbowl(0, C * 0.20, W, C * 0.80))
    add("Thorn", "Þ", _slabs(f, thorn, "Þ"), None, f.side_s, f.side_r)
    # Æ: A's left leg rising into E's stem
    Ep, Ew, _, _ = f.cap_E()
    dx = 360
    leg = diag(0, 0, dx + V - hw, C, hw)
    ab = rect(dx * 0.18, C * 0.22, dx + V, C * 0.22 + H * 0.88)
    ab = inter(ab, poly([(0, 0), (dx + V - hw, C), (dx + V, C), (dx + V, 0)]))
    ae = union(leg, ab, shift(Ep, dx))
    add("AE", "Æ", _slabs(f, ae, "Æ"), None, f.side_d, f.side_d)
    # Œ: O's bowl closed by E's stem
    ow = 660
    oe = union(f.ring(0, -os, ow, C + os, sq="tr br"), shift(Ep, ow - V))
    add("OE", "Œ", _slabs(f, oe, "Œ"), None, f.side_r, f.side_d)
    # ẞ: a stem, a flat top that turns down in a diagonal, and a lower bowl
    W1, W2 = 520, 600
    ym = C * 0.52
    top = union(rect(0, C - H, W1, C), rect(0, 0, V, C))
    dg = diag(W1 * 0.42, ym, W1 - hw, C - H + 1, hw)
    low_b = diff(f.dbowl(W1 * 0.30, 0, W2, ym + H * 0.5), rect(W1 * 0.30 - 1, H, W1 * 0.30 + V + 2, ym + H * 0.5 - H))
    low_b = diff(low_b, rect(W1 * 0.30 - 5, -10, W1 * 0.30 + V * 0.3, H + 1))
    add("Germandbls", "ẞ", _slabs(f, union(top, dg, low_b), "ẞ"), None, f.side_s, f.side_r)

    # ---- lowercase -----------------------------------------------------------------------------------
    op, ow2, _, _ = f.lc_o()
    add("oslash", "ø", union(op, diag(-30, -50, ow2 + 30 - slash_t, X + 50, slash_t)))
    ep, ew, _, _ = f.lc_e()
    aw = 560
    a_bowl = union(f.ring(0, -os, aw, X + os, sq=f.BOWL_SQ), rect(aw - V, -os, aw, X + os))
    add("ae", "æ", union(a_bowl, shift(ep, aw - V)))
    add("oe", "œ", union(op, shift(ep, ow2 - V)))
    bp, bw2, bl, br = low("b")
    thorn_l = union(bp, rect(bp.bounds[0] if not hasattr(f, "flag") else 0, Dd, V, 10))
    if hasattr(f, "foot"):
        thorn_l = union(thorn_l, f.foot(0, Dd))
    add("thorn", "þ", thorn_l, None, bl, br)
    dp, dw2, dl, dr = low("d")
    stem_x = dp.bounds[2] - V - (V * f.A_TAIL if "d" in f.TAILED else 0)
    yb = (X + A) / 2 + 20
    add("dcroat", "đ", union(dp, rect(stem_x - V * 0.85, yb, stem_x + V * 1.85, yb + H * 0.85)), None, dl, dr)
    hp, hw2, hl, hr = low("h")
    add("hbar", "ħ", union(hp, rect(-V * 0.6, yb, V * 2.0, yb + H * 0.85)), None, hl, hr)
    # ð: an o with a stem that leans back over the bowl and a short cross stroke
    # the stem rises from the right of the bowl and leans back to the left, as in a hand-drawn eth
    eth = union(op, diag(ow2 - hw * 0.9 - V * 0.2, X * 0.55, ow2 * 0.30, A, hw * 0.9))
    eth = union(eth, rect(ow2 * 0.22, A * 0.78, ow2 * 0.86, A * 0.78 + H * 0.85))
    add("eth", "ð", eth)
    # ß: a tall stem, a rounded top lobe and a lower bowl, at ascender height
    W1, W2 = 470, 520
    ym = X * 0.62
    upper = f.ring(0, ym - H / 2, W1, A + os, sq="br bl")
    lower = diff(f.dbowl(0, 0, W2, ym + H / 2), rect(V, H, W2 * 0.4, ym))
    lower = diff(lower, rect(-5, -10, V + max(60, V * 0.5), H + 1))   # the bowl's foot stops short of the stem
    stem = rect(0, 0, V, A * 0.8)
    germ = union(upper, lower, stem)
    if hasattr(f, "foot"):
        germ = union(germ, rect(-V * 0.45, 0, V * 1.2, H * 1.1))
    add("germandbls", "ß", germ, None, f.side_s, f.side_r)
    jp, jw, jl, jr = low("j")
    add("uni0237", "ȷ", diff(jp, rect(-500, X + 20, 2000, 2000)), jw, jl, jr)

    # ---- the caron beside the stem, and ģ ------------------------------------------------------------
    for ch, base, top in (("ď", "d", A), ("ľ", "l", A), ("ť", "t", A * 0.92), ("Ľ", "L", C)):
        q, w2, l2, r2 = _side_apostrophe(f, g, base, top)
        add(f"uni{ord(ch):04X}", ch, q, w2, l2, r2)
    gp, gw, gl, gr, _ = g["g"]
    sb = min(s, 148) * 0.85
    turned = union(rect(-sb / 2, 0, sb / 2, sb), poly([(-sb / 2, sb - 1), (sb * 0.25, sb - 1), (sb * 0.75, sb * 1.9), (0, sb * 1.9)]))
    gc = gp.bounds
    add("uni0123", "ģ", union(gp, shift(turned, (gc[0] + gc[2] - V) / 2, X + 60)), gw, gl, gr)

    # ---- punctuation and symbols ---------------------------------------------------------------------
    pu = f.punct()
    ex, exw, _, _ = pu["exclam"]
    add("exclamdown", "¡", shift(scale(ex, -1, -1, exw, C), 0, Dd + 10), exw, 50, 50)
    qu, quw, _, _ = pu["question"]
    add("questiondown", "¿", shift(scale(qu, -1, -1, quw, C), 0, Dd + 10), quw, 30, 30)
    add("bullet", "•", rect(0, X * 0.5 - s * 0.7, s * 1.4, X * 0.5 + s * 0.7), s * 1.4, 60, 60)
    cp_, cw_, _, _ = f.lc_c()
    cx = cw_ / 2
    add("cent", "¢", union(cp_, rect(cx - V * 0.35, -110, cx + V * 0.35, X + 110)), cw_, f.side_r, f.side_d)
    yp, yw, yl, yr = f.cap("Y")
    yy = rect(yw * 0.18, C * 0.26, yw * 0.82, C * 0.26 + H * 0.8)
    add("yen", "¥", union(yp, yy, rect(yw * 0.18, C * 0.44, yw * 0.82, C * 0.44 + H * 0.8)), yw, yl, yr)
    # £: a stem with a hook at the top, a cross bar and a flat foot
    W = 560
    sx = W * 0.22
    hook = inter(f.ring(sx, C * 0.40, sx + W * 0.70, C + os), rect(sx - 5, (C * 0.40 + C + os) / 2, sx + W, C + os + 5))
    hook = diff(hook, rect(sx + W * 0.45, (C * 0.40 + C + os) / 2 - 1, sx + W + 10, C * 0.80))
    pound = union(rect(0, 0, W, H), rect(sx, 0, sx + V, (C * 0.40 + C + os) / 2 + 1), hook, rect(0, C * 0.42, sx + W * 0.42, C * 0.42 + H * 0.85))
    add("sterling", "£", pound, W, f.side_s, f.side_d)
    # §: two small s shapes overlapping
    sp_ = f._s(X * 0.78, 420)
    sec = union(shift(sp_, 0, X * 0.50), shift(sp_, 0, -X * 0.06))
    add("section", "§", sec, 420, f.side_r, f.side_r)
    # ¶: a solid bowl on two stems
    W = 520
    from geom import squircle
    bw_ = W - V * 2.2
    bowl = inter(squircle(0, C * 0.42, bw_ * 2, C, f.k), rect(-5, C * 0.42 - 5, bw_ + 1, C + 5))
    para = union(bowl, rect(W - V * 2.2, Dd, W - V * 1.4, C), rect(W - V * 0.8, Dd, W, C), rect(W * 0.3, C - H, W, C))
    add("paragraph", "¶", para, W, f.side_r, f.side_s)
    # © ®: a ring around a small C or R
    R = 820
    ringp = f.ring(0, -os, R, C + os, V * 0.55, max(H * 0.6, V * 0.4))
    for name, ch, letter in (("copyright", "©", "C"), ("registered", "®", "R")):
        lp_, lw_, _, _ = f.cap(letter)
        k = 0.50
        lp2 = scale(lp_, k, k, R / 2 - lw_ * k / 2, C / 2 - C * k / 2)
        add(name, ch, union(ringp, lp2), R, 40, 40)
    # ™: small T and M at the cap height
    k = 0.42
    tp, tw, _, _ = f.cap("T")
    mp, mw, _, _ = f.cap("M")
    tm = union(scale(tp, k, k, 0, C - C * k), scale(mp, k, k, tw * k + 40, C - C * k))
    add("trademark", "™", tm, None, 40, 40)
    # ª º: raised small a and o over a bar
    for name, ch, letter in (("ordfeminine", "ª", "a"), ("ordmasculine", "º", "o")):
        lp_, lw_, _, _ = f.low(letter)
        k = 0.52
        p2 = union(scale(lp_, k, k, 0, C * 0.42), rect(0, C * 0.42 - H * 0.6 - 50, lw_ * k, C * 0.42 - 50))
        add(name, ch, p2, None, 40, 40)
    mid = X * 0.5
    sv, sh = V * 0.85, H * 0.9
    dv = union(rect(0, mid - sh / 2, 520, mid + sh / 2), rect(260 - s / 2, mid + 90, 260 + s / 2, mid + 90 + s),
               rect(260 - s / 2, mid - 90 - s, 260 + s / 2, mid - 90))
    add("divide", "÷", dv, 520, 50, 50)

    # ---- spacing accents: the lowercase marks, standing on their own -----------------------------------
    import accents as AC
    allm = {**AC.draw_marks(f), **marks(f)}
    for name, ch, m, top_mark in (("dieresis", "¨", "dieresiscomb", True), ("macron", "¯", "macroncomb", True),
                                  ("acute", "´", "acutecomb", True), ("cedilla", "¸", "cedillacomb", False),
                                  ("breve", "˘", "brevecomb", True), ("dotaccent", "˙", "dotaccentcomb", True),
                                  ("ring", "˚", "ringcomb", True), ("ogonek", "˛", "ogonekcomb", False),
                                  ("tilde", "˜", "tildecomb", True), ("hungarumlaut", "˝", "hungarumlautcomb", True),
                                  ("circumflex", "ˆ", "circumflexcomb", True), ("caron", "ˇ", "caroncomb", True)):
        p = allm[m]
        x0, y0, x1, y1 = p.bounds
        dy = (X + 75 - y0) if top_mark else (0 - y1 + (55 if m == "cedillacomb" else 0))
        if m == "macroncomb":
            dy = X + 75 - 30
        add(name, ch, shift(p, -x0, dy), x1 - x0, 50, 50)
    return out
