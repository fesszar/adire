"""Character sets used by the coverage, spacing and mark checks (rule section 6 and 9)."""

def chars(s):
    return [c for c in s if not c.isspace()]


BASIC_LATIN = [chr(c) for c in range(0x20, 0x7F)]
# The part of Basic Latin that a display face can't ship without (rule 6.1).
BASIC_CORE = chars("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?'\"-()&/") + [" "]

POLISH_LETTERS = chars("ĄĆĘŁŃÓŚŹŻąćęłńóśźż")
POLISH_QUOTES_REQUIRED = ["„", "”"]                    # „ ”
POLISH_PUNCT = ["‚", "’", "«", "»", "–", "—", "…"]  # ‚ ’ « » – — …

# Yoruba (Hyperglot 'yor', primary orthography) plus the syllabic nasals with tone.
YORUBA_REQUIRED = chars("ẸẹỌọṢṣÀàÁáÈèÉéÌìÍíÒòÓóÙùÚúŃńǸǹḾḿ")
YORUBA_MACRON = chars("ĀāĒēĪīŌōŪū")
MARKS_REQUIRED = ["̀", "́", "̣", "̇", "̨"]   # grave, acute, dot below, dot above, ogonek
MARKS_MUST = ["̄"]                                                # macron (mid tone)
MARKS_ADVISORY = ["̩"]                                            # vertical line below, an alternative sub-mark

LATIN1 = [chr(c) for c in range(0xA0, 0x100)]
WESTERN_EXTRA = chars("ŒœŠšŽžŸƒˆ˜") + ["–", "—", "‘", "’", "‚", "“", "”",
                                       "„", "†", "‡", "•", "…", "‰", "‹",
                                       "›", "€", "™", "−"]
SYMBOLS_DATA = chars("€$£%‰#@&+−×÷=±<>°№") + ["₦"]   # ₦ naira is the author's judgement for invoices
SYMBOLS_DISPLAY = chars("€$%#@&+−×=")

# Pair-test alphabet for collisions and kerning (rule 8.4 and 8.7).
PAIR_SET = chars("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz") + POLISH_LETTERS + \
    chars("ẸẹỌọṢṣÀàÁáÈèÉéÌìÍíÒòÓóÙùÚúŃńǸǹḾḿ") + chars(".,:;!?'\"()-/&") + ["„", "”", "’"]

CLASSIC_KERN = ["AV", "AW", "AY", "AT", "LT", "LV", "LY", "PA", "TA", "Ta", "Te", "To", "Tr", "Ty",
                "Va", "Ve", "Vo", "Wa", "Wo", "Ya", "Yo", "FA", "F.", "P.", "T.", "V.", "Y.", "r.", "y.", "L’"]


def mark_sequences():
    """(label, text, kind, severity_if_broken, base_char_for_comparison) for every Yoruba and Polish sequence.
    kind: 'above' (tone or kreska), 'below' (dot below), 'ogonek', 'above+below' (tone over a dot-below vowel)."""
    G, A, M, D = "̀", "́", "̄", "̣"
    seq = []
    for v in "aeiouAEIOU":
        for mark, sev in ((G, "blocker"), (A, "blocker"), (M, "must-fix")):
            seq.append((f"{v}+{hex(ord(mark))}", v + mark, "above", sev, v))
    for v in "eoEO":
        seq.append((f"{v}+0x323", v + D, "below", "blocker", v))
        for mark, sev in ((G, "blocker"), (A, "blocker"), (M, "must-fix")):
            seq.append((f"{v}+0x323+{hex(ord(mark))}", v + D + mark, "above+below", sev, v))
            seq.append((f"{v}+{hex(ord(mark))}+0x323 (reversed order)", v + mark + D, "above+below", sev, v))
            pre = {"e": "ẹ", "o": "ọ", "E": "Ẹ", "O": "Ọ"}[v]
            seq.append((f"U+{ord(pre):04X}+{hex(ord(mark))}", pre + mark, "above+below", sev, v))
    for s in "sS":
        seq.append((f"{s}+0x323", s + D, "below", "blocker", s))
    for nm in "nmNM":
        for mark, sev in ((G, "blocker"), (A, "blocker"), (M, "must-fix")):
            seq.append((f"{nm}+{hex(ord(mark))}", nm + mark, "above", sev, nm))
    for b in "cnoszCNOSZ":
        seq.append((f"{b}+0x301 (Polish kreska)", b + A, "kreska", "blocker", b))
    for b in "zZ":
        seq.append((f"{b}+0x307", b + "̇", "above", "blocker", b))
    for b in "aeAE":
        seq.append((f"{b}+0x328", b + "̨", "ogonek", "blocker", b))
    return seq
