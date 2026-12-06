"""Accented letters for Latin-1, assembled from base letters and accents."""
import unicodedata

MARKS = {
    "GRAVE": "grave", "ACUTE": "acute", "CIRCUMFLEX": "circumflex",
    "TILDE": "tilde", "DIAERESIS": "dieresis", "RING ABOVE": "ring",
    "CEDILLA": "cedilla", "CARON": "caron", "MACRON": "macron",
}

CHARS = ("ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿŸŠšŽž")


def make():
    """name -> (codepoint, base glyph, accent glyph)."""
    out = {}
    for ch in CHARS:
        decomp = unicodedata.decomposition(ch).split()
        base = chr(int(decomp[0], 16))
        mark_name = unicodedata.name(chr(int(decomp[1], 16))).replace("COMBINING ", "").replace(" ACCENT", "")
        accent = MARKS[mark_name]
        if base == "i":
            base = "dotlessi"
        name = "uni%04X" % ord(ch)
        out[name] = (ord(ch), base, accent)
    return out
