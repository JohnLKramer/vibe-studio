"""Class kerning written as an OpenType feature file (GPOS 'kern')."""

ROUND_LC = ["c", "d", "e", "g", "o", "q", "uni00E7", "uni00E8", "uni00E9", "uni00EA",
            "uni00EB", "uni00F2", "uni00F3", "uni00F4", "uni00F5", "uni00F6"]
A_LIKE = ["A", "uni00C0", "uni00C1", "uni00C2", "uni00C3", "uni00C4", "uni00C5"]
O_LIKE = ["O", "C", "G", "Q", "uni00D2", "uni00D3", "uni00D4", "uni00D5", "uni00D6", "uni00C7"]
a_LIKE = ["a", "uni00E0", "uni00E1", "uni00E2", "uni00E3", "uni00E4", "uni00E5"]
DIAG_LC = ["v", "w", "y", "uni00FD", "uni00FF"]
PUNCT_LOW = ["period", "comma", "ellipsis", "quotesinglbase", "quotedblbase"]
QUOTES = ["quoteright", "quotedblright", "quotesingle", "quotedbl"]

# (left class, right class, value); negative tightens
PAIRS = [
    ("A", "V", -70), ("A", "W", -50), ("A", "Y", -70), ("A", "T", -60),
    ("V", "A", -70), ("W", "A", -50), ("Y", "A", -70), ("T", "A", -60),
    ("A", "O", -20), ("O", "A", -20), ("A", "dv", -40), ("A", "Q", -10),
    ("T", "rl", -70), ("V", "rl", -50), ("W", "rl", -40), ("Y", "rl", -70),
    ("T", "al", -70), ("V", "al", -50), ("W", "al", -40), ("Y", "al", -70),
    ("T", "nl", -50), ("Y", "nl", -40), ("V", "nl", -30),
    ("T", "dv", -40), ("T", "pl", -90), ("V", "pl", -80), ("W", "pl", -60), ("Y", "pl", -90),
    ("F", "pl", -80), ("P", "pl", -90), ("P", "A", -50), ("F", "A", -40),
    ("L", "T", -70), ("L", "V", -70), ("L", "W", -50), ("L", "Y", -70), ("L", "q", -90),
    ("L", "dv", -40), ("L", "O", -20),
    ("rl", "pl", -60), ("dv", "pl", -50), ("q", "A", -70),
    ("f", "q", 40), ("f", "pl", -30),
    ("K", "O", -25), ("K", "rl", -15), ("X", "O", -20), ("R", "V", -20), ("R", "T", -20),
    ("O", "T", -15), ("O", "V", -20), ("O", "Y", -20), ("O", "X", -20), ("O", "pl", -20),
]


def fea(names, style):
    classes = {
        "A": A_LIKE, "O": O_LIKE, "Q": ["Q"], "rl": ROUND_LC, "al": a_LIKE,
        "nl": ["m", "n", "r", "u", "s", "z"], "dv": DIAG_LC, "pl": PUNCT_LOW, "q": QUOTES,
        "T": ["T"], "V": ["V"], "W": ["W"], "Y": ["Y", "uni00DD"], "F": ["F"], "P": ["P"],
        "L": ["L"], "K": ["K"], "X": ["X"], "R": ["R"], "f": ["f"],
    }
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
    for k, members in classes.items():
        m = [x for x in members if x in names]
        lines.append("@k_%s = [%s];" % (k, " ".join(m)))
    lines.append("feature kern {")
    for a, b, v in PAIRS:
        if style == "Italic" and a == "f":
            continue   # the italic f has its own descending shape
        lines.append("  pos @k_%s @k_%s %d;" % (a, b, v))
    lines.append("} kern;")
    return "\n".join(lines) + "\n"
