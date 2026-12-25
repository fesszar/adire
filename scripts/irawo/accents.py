"""Irawo accents for Polish and Yoruba: marks, precomposed letters and mark positioning.

Marks are drawn centred on x = 0 with zero advance. Top marks sit with their bottom on y = 0, bottom marks hang
with their top on y = 0, so a composite or a GPOS anchor only has to say where on the letter they go.
"""
from geom import diag, inter, poly, rect, union

TOP, BOTTOM, OGONEK = "top", "bottom", "ogonek"
CASE_GAP, CASE_H = 24, 86   # capital marks sit CASE_GAP above the cap height and are CASE_H tall
CASE = ("gravecomb", "acutecomb", "macroncomb", "dotaccentcomb")

MARKS = {  # glyph name: (unicode, kind)
    "gravecomb": (0x0300, TOP), "acutecomb": (0x0301, TOP), "dotaccentcomb": (0x0307, TOP),
    "dotbelowcomb": (0x0323, BOTTOM), "ogonekcomb": (0x0328, OGONEK), "macroncomb": (0x0304, TOP),
}

# precomposed letter: (unicode, base glyph, [marks])
COMPOSITES = {
    # Polish
    "aogonek": (0x0105, "a", ["ogonekcomb"]), "Aogonek": (0x0104, "A", ["ogonekcomb"]),
    "cacute": (0x0107, "c", ["acutecomb"]), "Cacute": (0x0106, "C", ["acutecomb"]),
    "eogonek": (0x0119, "e", ["ogonekcomb"]), "Eogonek": (0x0118, "E", ["ogonekcomb"]),
    "nacute": (0x0144, "n", ["acutecomb"]), "Nacute": (0x0143, "N", ["acutecomb"]),
    "oacute": (0x00F3, "o", ["acutecomb"]), "Oacute": (0x00D3, "O", ["acutecomb"]),
    "sacute": (0x015B, "s", ["acutecomb"]), "Sacute": (0x015A, "S", ["acutecomb"]),
    "zacute": (0x017A, "z", ["acutecomb"]), "Zacute": (0x0179, "Z", ["acutecomb"]),
    "zdotaccent": (0x017C, "z", ["dotaccentcomb"]), "Zdotaccent": (0x017B, "Z", ["dotaccentcomb"]),
    # Yoruba
    "agrave": (0x00E0, "a", ["gravecomb"]), "aacute": (0x00E1, "a", ["acutecomb"]),
    "Agrave": (0x00C0, "A", ["gravecomb"]), "Aacute": (0x00C1, "A", ["acutecomb"]),
    "egrave": (0x00E8, "e", ["gravecomb"]), "eacute": (0x00E9, "e", ["acutecomb"]),
    "Egrave": (0x00C8, "E", ["gravecomb"]), "Eacute": (0x00C9, "E", ["acutecomb"]),
    "edotbelow": (0x1EB9, "e", ["dotbelowcomb"]), "Edotbelow": (0x1EB8, "E", ["dotbelowcomb"]),
    "igrave": (0x00EC, "dotlessi", ["gravecomb"]), "iacute": (0x00ED, "dotlessi", ["acutecomb"]),
    "Igrave": (0x00CC, "I", ["gravecomb"]), "Iacute": (0x00CD, "I", ["acutecomb"]),
    "ograve": (0x00F2, "o", ["gravecomb"]), "Ograve": (0x00D2, "O", ["gravecomb"]),
    "odotbelow": (0x1ECD, "o", ["dotbelowcomb"]), "Odotbelow": (0x1ECC, "O", ["dotbelowcomb"]),
    "sdotbelow": (0x1E63, "s", ["dotbelowcomb"]), "Sdotbelow": (0x1E62, "S", ["dotbelowcomb"]),
    "ugrave": (0x00F9, "u", ["gravecomb"]), "uacute": (0x00FA, "u", ["acutecomb"]),
    "Ugrave": (0x00D9, "U", ["gravecomb"]), "Uacute": (0x00DA, "U", ["acutecomb"]),
    "ngrave": (0x01F9, "n", ["gravecomb"]), "Ngrave": (0x01F8, "N", ["gravecomb"]),
    "macute": (0x1E3F, "m", ["acutecomb"]), "Macute": (0x1E3E, "M", ["acutecomb"]),
    # Yoruba mid tone (macron), optional in Yoruba orthography but part of the standard
    "amacron": (0x0101, "a", ["macroncomb"]), "Amacron": (0x0100, "A", ["macroncomb"]),
    "emacron": (0x0113, "e", ["macroncomb"]), "Emacron": (0x0112, "E", ["macroncomb"]),
    "imacron": (0x012B, "dotlessi", ["macroncomb"]), "Imacron": (0x012A, "I", ["macroncomb"]),
    "omacron": (0x014D, "o", ["macroncomb"]), "Omacron": (0x014C, "O", ["macroncomb"]),
    "umacron": (0x016B, "u", ["macroncomb"]), "Umacron": (0x016A, "U", ["macroncomb"]),
}


def draw_marks(f):
    """Return {name: path} for the marks, drawn for weight f."""
    V, H = f.V, f.H
    s = V * 1.08
    t = V * 0.8           # horizontal thickness of an acute
    w, h = t + 125, 175   # footprint: the lean is 125 in every weight, so an acute never reads as a dot
    acute = poly([(-w / 2, 0), (-w / 2 + t, 0), (w / 2, h), (w / 2 - t, h)])
    grave = poly([(w / 2 - t, 0), (w / 2, 0), (-w / 2 + t, h), (-w / 2, h)])
    dot = rect(-s / 2, 0, s / 2, s)
    sb = min(s, 148)      # marks below stop at -205, the descender, so they clear capital accents at line-height 1.05
    below = rect(-sb / 2, -sb, sb / 2, 0)
    # ogonek: a short stub down from the letter with a foot turning right. Shorter than a descender and footed,
    # so ą on the single-storey a doesn't read as q.
    d = min(120, 200 - H * 0.75)
    o = union(rect(-V * 0.42, -d, V * 0.42, 2), rect(-V * 0.42, -d - H * 0.75, V * 1.05, -d + 1))
    mt = max(H, V * 0.55)  # a macron needs a visible bar even where H is a hairline (Adire)
    mw, mb = max(120, V * 0.95), min(mt, 105)  # long and thin enough in ExtraBold not to read as a dot
    macron = rect(-mw, 30, mw, 30 + mb)
    out = {"gravecomb": grave, "acutecomb": acute, "dotaccentcomb": dot, "dotbelowcomb": below, "ogonekcomb": o,
           "macroncomb": macron}
    # capital forms: the full stroke weight of the lowercase marks, flatter and wider. Every mark on a capital
    # tops out at 719 + CASE_GAP + CASE_H = 829, so it clears the descenders of the line above from
    # line-height 1.05 (1050 - 211 = 839). At 1.0 they can touch: the minimum line height is 1.05.
    ch = CASE_H
    ct = t
    cw = 300
    out["acutecomb.case"] = poly([(-cw / 2, 0), (-cw / 2 + ct, 0), (cw / 2, ch), (cw / 2 - ct, ch)])
    out["gravecomb.case"] = poly([(cw / 2 - ct, 0), (cw / 2, 0), (-cw / 2 + ct, ch), (-cw / 2, ch)])
    out["macroncomb.case"] = rect(-130, 0, 130, min(mt, ch))
    cs = min(s, ch)                     # Polish dot: square, no taller than the tone marks
    cdw = max(cs, min(s, 140))          # as tall as it can be, wider in the heavy weights
    out["dotaccentcomb.case"] = rect(-cdw / 2, 0, cdw / 2, cs)
    return out


def anchors(f, name, b, is_cap):
    """Anchor positions on a base glyph with final bounds b = (xMin, yMin, xMax, yMax)."""
    x0, y0, x1, y1 = b
    cx = (x0 + x1) / 2
    if name in getattr(f, "FLAGGED", ()):
        x0 += f.V * 0.55  # centre on the letter without its entry flag
    tailed = name in f.TAILED or (name == "dotlessi" and "i" in f.TAILED)
    tail = f.V * f.A_TAIL if tailed else 0  # a tail reaches past its stem
    cx = (x0 + x1 - tail) / 2              # a: the bowl and stem together, without the tail
    if name in ("d", "q", "g"):
        cx = (x0 + x1 - tail - f.V) / 2  # centre of the bowl, not the bowl plus stem
    top = f.C + CASE_GAP if is_cap else f.X + 75
    # on a, under the bowl, so ą can't read as q; elsewhere far enough in that the foot stays inside the letter
    og = x1 - tail - f.V * (1.15 if name == "a" else 1.15)
    return {TOP: (round(cx), round(top)), BOTTOM: (round(cx), -55), OGONEK: (round(og), 0)}


def stroke_l(f, base_path, top):
    """ł and Ł: a slanted bar across the stem at mid-height."""
    V, H = f.V, f.H
    y = top * 0.40
    t = H * 0.85
    rise = H * 1.1
    x0, x1 = -V * 0.6, V * 1.6
    bar = poly([(x0, y), (x0, y + t), (x1, y + t + rise), (x1, y + rise)])
    return union(base_path, bar)


def fea(marks_used, base_anchors):
    """GPOS mark-to-base for the top and bottom marks, and a GDEF that knows which glyphs are marks."""
    lines = []
    for m, (cp, kind) in MARKS.items():
        lines.append(f"markClass {m} <anchor 0 0> @{kind.upper()};")
    for m in CASE:
        lines.append(f"markClass {m}.case <anchor 0 0> @TOP;")
    lines.append("feature mark {")
    for g, a in base_anchors.items():
        lines.append(f"  pos base {g} <anchor {a[TOP][0]} {a[TOP][1]}> mark @TOP <anchor {a[BOTTOM][0]} {a[BOTTOM][1]}> mark @BOTTOM"
                     f" <anchor {a[OGONEK][0]} {a[OGONEK][1]}> mark @OGONEK;")
    lines.append("} mark;")
    # ccmp: i loses its dot under a tone mark, so ì í ī typed as i + mark don't stack a mark on the dot
    tops = " ".join(m for m, (cp, kind) in MARKS.items() if kind == TOP)
    lines.append("lookup DOTLESS { sub i by dotlessi; } DOTLESS;")
    caps = " ".join(g for g in base_anchors if g[0].isupper())
    case_in = " ".join(CASE)
    case_out = " ".join(m + ".case" for m in CASE)
    lines.append(f"@CAPS = [{caps}];")
    lines.append(f"lookup CASEMARK {{ sub [{case_in}] by [{case_out}]; }} CASEMARK;")
    lines.append("feature ccmp {")
    lines.append(f"  sub i' lookup DOTLESS [{tops}];")
    lines.append(f"  sub @CAPS [{case_in}]' lookup CASEMARK;")
    lines.append(f"  sub @CAPS dotbelowcomb [{case_in}]' lookup CASEMARK;")
    lines.append(f"  sub @CAPS [{case_out}] [{case_in}]' lookup CASEMARK;")
    lines.append("} ccmp;")
    bases = " ".join(base_anchors)
    marks = " ".join(list(MARKS) + [m + ".case" for m in CASE])
    lines.append(f"table GDEF {{ GlyphClassDef [{bases}], , [{marks}], ; }} GDEF;")
    return "\n".join(lines)
