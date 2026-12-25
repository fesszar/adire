"""Build Irawo or Adire font files from the drawings in glyphs.py and adire.py.

  .venv/bin/python -I scripts/irawo/build.py --family irawo --out build/irawo --version 0.040
  .venv/bin/python -I scripts/irawo/build.py --family adire --out build/adire --version 0.010

One drawing, several weights: each weight is the same construction with its own stem and bar. Adire is drawn
upright and slanted at build time; its accent anchors are placed on the upright drawing and slanted with it.
"""
import math
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fontTools.fontBuilder import FontBuilder  # noqa: E402
from fontTools.pens.areaPen import AreaPen  # noqa: E402
from fontTools.pens.cu2quPen import Cu2QuPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from glyphs import Irawo  # noqa: E402
from adire import Adire  # noqa: E402
import accents as AC  # noqa: E402
import latin_core as LC  # noqa: E402
from symbols import symbols  # noqa: E402
import kern as KN  # noqa: E402
from geom import rect, union  # noqa: E402
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fontfix as FX  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "qa"))
from fqa import charsets as QC  # noqa: E402

# GF Latin Core: the extra marks join the mark tables, and the accented letters join the composites
AC.MARKS.update(LC.MARKS)
AC.CASE = AC.CASE + LC.CASE
AC.COMPOSITES.update(LC.COMPOSITES)

FAMILIES = {
    "irawo": {"name": "Irawo", "cls": Irawo, "slant": 0,
              "weights": [("SemiBold", 600, 118, 100), ("Bold", 700, 145, 122), ("ExtraBold", 800, 172, 144)]},
    "adire": {"name": "Adire", "cls": Adire, "slant": 11, "weights": [("Italic", 400, 104, 28)]},
}
# Google Fonts builds (--gf): OFL, Gideon Awolesi as the only author, a Regular in each family and an upright Adire.
# A fifth tuple item overrides the family's slant for that style.
GF_WEIGHTS = {
    "irawo": [("Regular", 400, 74, 63), ("SemiBold", 600, 118, 100), ("Bold", 700, 145, 122), ("ExtraBold", 800, 172, 144)],
    "adire": [("Regular", 400, 104, 28, 0), ("Italic", 400, 104, 28)],
}
GF_REPO = "https://github.com/fesszar/{}"
OFL_DESC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org")
PUNCT_CP = {"period": ".", "comma": ",", "colon": ":", "semicolon": ";", "exclam": "!", "question": "?",
            "hyphen": "-", "quotesingle": "'", "quotedbl": '"', "slash": "/"}
FIG_NAMES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
TNUM = "feature tnum {\n" + "".join(f"    sub {n} by {n}.tf;\n" for n in FIG_NAMES) + "} tnum;\n"


def to_tt(path, dx, slant=0.0):
    """pathops path -> TrueType glyph, shifted by dx and slanted, outer contours clockwise."""
    ap = AreaPen()
    path.draw(ap)
    reverse = ap.value > 0  # AreaPen is positive for counter-clockwise; TrueType outers are clockwise
    pen = TTGlyphPen(None)
    # slant first, then split curves at their extremes, then convert to TrueType quadratics
    path.draw(TransformPen(FX.ExtremaPen(Cu2QuPen(pen, max_err=0.8, reverse_direction=reverse)), (1, 0, slant, 1, dx, 0)))
    g = pen.glyph()
    FX.dedupe_glyph(g)
    return g


def collect(f):
    out = {}  # name -> (path, width, lsb, rsb, char)
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        r = f.cap(ch)
        if r:
            out[ch] = (*r, ch)
    for ch in "abcdefghijklmnopqrstuvwxyz":
        r = f.low(ch)
        if r:
            out[ch] = (*r, ch)
    for i, n in enumerate(FIG_NAMES):
        r = f.fig(str(i))
        if r:
            p, w, l, rr = r
            w = p.bounds[2] - p.bounds[0]  # the ink: some figures (1) draw narrower than their nominal width
            # proportional by default (a display face: no hole after 1), tabular copies for tnum
            side = (f.FIG - w) / 2
            out[n] = (p, w, l, rr, str(i)) if f.PROP_FIGS else (p, w, side, side, str(i))
            if f.PROP_FIGS:
                out[n + ".tf"] = (p, w, side, side, None)
    for n, (p, w, l, r) in f.punct().items():
        out[n] = (p, w, l, r, PUNCT_CP[n])
    out.update(symbols(f))
    # letters the accents need: dotless i, and l and L with a stroke
    out["dotlessi"] = (*f.dotless_i(), "\u0131")
    lp, lw, ll, lr, _ = out["l"]
    lsp = AC.stroke_l(f, lp, f.A)
    out["lslash"] = (lsp, lsp.bounds[2] - lsp.bounds[0], ll * 0.6, lr * 0.6, "\u0142")
    Lp, Lw, Ll, Lr, _ = out["L"]
    Lsp = AC.stroke_l(f, Lp, f.C)
    out["Lslash"] = (Lsp, Lsp.bounds[2] - Lsp.bounds[0], Ll * 0.6, Lr, "\u0141")
    # the dotted circle that carries a mark typed on its own
    X, r, d = f.X, f.X * 0.43, 46
    pts = [(X / 2 + r * math.cos(math.radians(k * 30 + 15)), X / 2 + r * math.sin(math.radians(k * 30 + 15))) for k in range(12)]
    dc = rect(pts[0][0] - d / 2, pts[0][1] - d / 2, pts[0][0] + d / 2, pts[0][1] + d / 2)
    for x, y in pts[1:]:
        dc = union(dc, rect(x - d / 2, y - d / 2, x + d / 2, y + d / 2))
    out["dottedcircle"] = (dc, dc.bounds[2] - dc.bounds[0], 50, 50, "\u25cc")
    out.update(LC.letters(f, out))
    return out


def build(family, out_dir, version, gf=True):
    os.makedirs(out_dir, exist_ok=True)
    fam = FAMILIES[family]
    FAM = fam["name"]
    missing = []
    for spec in (GF_WEIGHTS[family] if gf else fam["weights"]):
        style, weight, V, H = spec[:4]
        slant = spec[4] if len(spec) > 4 else fam["slant"]
        S = math.tan(math.radians(slant))
        italic = slant != 0
        f = fam["cls"](V, H)
        g = collect(f)
        order = [".notdef", "space"] + sorted(g)
        glyphs, metrics, cmap = {}, {}, {32: "space"}
        pen = TTGlyphPen(None)
        pen.moveTo((50, 0)); pen.lineTo((50, 700)); pen.lineTo((450, 700)); pen.lineTo((450, 0)); pen.closePath()
        glyphs[".notdef"] = pen.glyph()
        metrics[".notdef"] = (500, 50)
        glyphs["space"] = TTGlyphPen(None).glyph()
        metrics["space"] = (round(220 + V * 0.3), 0)
        glyphs["uni00A0"] = TTGlyphPen(None).glyph()  # no-break space, the width of a space
        metrics["uni00A0"] = metrics["space"]
        cmap[0x00A0] = "uni00A0"
        upright = {}  # bounds before the slant, for placing accents
        for name, (p, w, l, r, ch) in g.items():
            x0 = p.bounds[0] if p.bounds else 0
            if name in getattr(f, "STEM_ALIGN", ()):
                l += x0  # x0 is the flag's overhang: the left side is measured from the stem
                w -= x0
            glyphs[name] = to_tt(p, l - x0, S)
            if p.bounds:
                b = p.bounds
                upright[name] = (l, b[1], l + b[2] - b[0], b[3])
            adv = round(l + w + r)
            metrics[name] = (adv, round(l))
            if ch:
                cmap[ord(ch)] = name
        # marks, precomposed letters and mark positioning
        for m, mp in {**AC.draw_marks(f), **LC.marks(f)}.items():
            glyphs[m] = to_tt(mp, 0, S)
            metrics[m] = (0, 0)
            if m in AC.MARKS:
                cmap[AC.MARKS[m][0]] = m
        base_anchors = {}
        for name in g:
            if name in upright and (name.isalpha() and len(name) == 1 or name in ("dotlessi", "dottedcircle")):
                a = AC.anchors(f, name, upright[name], name.isupper())
                base_anchors[name] = {k: (round(x + S * y), y) for k, (x, y) in a.items()}  # slant with the letter
        for name, (cp, base, marks) in AC.COMPOSITES.items():
            a = base_anchors[base]
            pen = TTGlyphPen(glyphs)
            pen.addComponent(base, (1, 0, 0, 1, 0, 0))
            for m in marks:
                kind = AC.MARKS[m][1]
                if base[0].isupper() and m in AC.CASE:
                    m = m + ".case"
                pen.addComponent(m, (1, 0, 0, 1, a[kind][0], a[kind][1]))
            glyphs[name] = pen.glyph()
            metrics[name] = metrics[base]
            cmap[cp] = name
            base_anchors[name] = a  # so a typed tone mark stacks on a precomposed ẹ or ọ
        cmap[0x00AD] = "hyphen"  # soft hyphen draws as a hyphen where a line breaks
        order = [".notdef", "space"] + sorted(n for n in glyphs if n not in (".notdef", "space"))
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(glyphs)
        for name in order:
            gl = fb.font["glyf"][name]
            gl.recalcBounds(fb.font["glyf"])
            metrics[name] = (metrics[name][0], getattr(gl, "xMin", 0))
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=1066, descent=-300)
        ps = f"{FAM}-{style}"
        ribbi = style in ("Regular", "Bold", "Italic", "Bold Italic")
        repo = GF_REPO.format(family)
        fb.setupNameTable({
            "copyright": f"Copyright 2026 The {FAM} Project Authors ({repo})",
            "familyName": FAM if ribbi else f"{FAM} {style}",
            "styleName": style if ribbi else "Regular",
            "uniqueFontIdentifier": f"{version};FSBN;{ps}",
            "fullName": f"{FAM} {style}", "psName": ps, "version": f"Version {float(version):.3f}",
            "manufacturer": "Gideon Awolesi", "designer": "Gideon Awolesi", "vendorURL": repo, "designerURL": repo,
            **({} if gf and ribbi else {"typographicFamily": FAM, "typographicSubfamily": style}),
        })  # Google Fonts wants no typographic names on Regular, Bold, Italic and Bold Italic
        sel = 1 << 7
        if "Bold" in (style,) or style == "Bold Italic":
            sel |= 1 << 5
        if italic:
            sel |= 1 << 0
        if not italic and style != "Bold":
            sel |= 1 << 6
        fb.setupOS2(sTypoAscender=1066, sTypoDescender=-300, sTypoLineGap=0, usWinAscent=1066, usWinDescent=300,
                    version=4, sxHeight=f.X, sCapHeight=f.C, usWeightClass=weight, achVendID="FSBN", fsSelection=sel, **({"fsType": 0} if gf else {}),
                    ulCodePageRange1=(1 << 0) | (1 << 1), ulCodePageRange2=0)  # Latin 1 and Latin 2 (Polish)
        fb.font["head"].macStyle = (1 if style in ("Bold", "Bold Italic") else 0) | (2 if italic else 0)
        fb.font["head"].fontRevision = float(version)
        fb.setupPost(italicAngle=-slant)
        if italic:
            fb.font["hhea"].caretSlopeRise = 1000
            fb.font["hhea"].caretSlopeRun = round(1000 * S)
        FX.set_licence_names(fb.font, OFL_DESC, "https://openfontlicense.org")
        FX.add_smart_dropout(fb.font)
        if gf:  # STAT, so apps group the styles; Adire also gets an ital axis for its Roman and Italic
            from fontTools.otlLib.builder import buildStatTable
            wname = "Regular" if weight == 400 else style.replace(" Italic", "").replace("Italic", "Regular")
            axes = [dict(tag="wght", name="Weight", values=[dict(value=weight, name=wname, flags=0x2 if weight == 400 else 0)])]
            if family == "adire":
                axes.append(dict(tag="ital", name="Italic", values=[
                    dict(value=1, name="Italic") if italic else dict(value=0, name="Roman", flags=0x2, linkedValue=1)]))
            buildStatTable(fb.font, axes, elidedFallbackName=2)
            fb.font["name"].names = [r for r in fb.font["name"].names if r.platformID == 3]  # STAT adds Mac records; Windows only
        # proportional figures kern against letters (L4, L7) but never against each other, so tnum columns keep
        # lining up; tabular default figures don't kern at all
        names = [n for n in order if n not in (".notdef", "space", "uni00A0", "dotlessi", "dottedcircle") and n not in AC.MARKS and not n.endswith((".case", ".tf"))]
        if f.PROP_FIGS:
            no_pair = lambda a, b: a in FIG_NAMES and b in FIG_NAMES
        else:
            no_pair = lambda a, b: a in FIG_NAMES or b in FIG_NAMES
        if os.environ.get("IRAWO_PROOF"):  # design proofs only: no kerning, so a build takes seconds
            pairs, refs = {}, {}
        else:
            pairs, refs = KN.kerning(fb.font, names, V, tailed=f.TAILED, floor_frac=0.5 if italic else 0.25,
                                     tighten=75 if italic else 0, no_pair=no_pair)
        if os.environ.get("IRAWO_FEA_OUT"):  # the mark and tnum features, for the UFO sources (kerning goes to kerning.plist)
            with open(os.path.join(os.environ["IRAWO_FEA_OUT"], f"{FAM}-{style.replace(' ', '')}.fea"), "w") as fh:
                fh.write(AC.fea(AC.MARKS, base_anchors) + "\n" + (TNUM if f.PROP_FIGS else ""))
        addOpenTypeFeaturesFromString(fb.font, AC.fea(AC.MARKS, base_anchors) + "\n" + KN.fea(pairs, ignore_marks=gf) + "\n" + (TNUM if f.PROP_FIGS else ""))
        print(f"  {style}: {len(pairs)} kerning pairs, reference gaps {({k: round(v) for k, v in refs.items()})}")
        opened = {} if os.environ.get("IRAWO_PROOF") else FX.open_collisions(fb.font, QC.PAIR_SET, min_gap=3)  # the QA pair set, shaped with HarfBuzz
        print(f"  {style}: {len(opened)} pairs opened after shaping {dict(list(opened.items())[:6])}")
        p = os.path.join(out_dir, f"{ps}.ttf")
        fb.save(p)
        print(f"{p}: {len(order)} glyphs")
        missing = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789" if ord(c) not in cmap]
    print("not drawn yet:", "".join(missing) or "none")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", choices=sorted(FAMILIES), default="irawo")
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="0.010")
    ap.add_argument("--gf", action="store_true", default=True, help="Google Fonts build (always on in this repository)")
    a = ap.parse_args()
    build(a.family, a.out, a.version, a.gf)
