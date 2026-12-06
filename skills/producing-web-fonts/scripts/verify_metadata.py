"""Metadata checks for a compiled font, compared against SPEC.md and PROVENANCE.md.

Usage: bash scripts/run.sh verify_metadata.py <font.ttf> <requirements.json>

The requirements file is one JSON object with exactly these keys:
  family       str      the family name
  style        str      the style name, such as "Regular" or "Bold Italic"
  weightClass  int      the OS/2 weight class, 1 to 1000
  italic       bool     whether the face is italic
  italicAngle  number   the slant in degrees, negative for a face that leans right
  fsType       int      the OS/2 embedding permission
  copyright    str      the copyright text (name ID 0)
  license      str      the licence description (name ID 13)
  version      str      the version, such as "1.000"

Prints the check list as JSON. Exits 0 when no check fails, 1 when any check
fails, and 2 when it cannot run (missing file, malformed requirements).
"""

import json
import re
import sys
import traceback
from pathlib import Path

from fontTools.ttLib import TTFont

REQ_KEYS = ["family", "style", "weightClass", "italic", "italicAngle", "fsType", "copyright", "license", "version"]

# The four style names that legacy applications group into one family through name IDs 1 and 2.
RIBBI_STYLES = {"Regular", "Bold", "Italic", "Bold Italic"}

VERSION_PATTERN = re.compile(r"^[0-9]+\.[0-9]{3}$")

# Metadata is read from the font's own tables by fontTools, so it is tier 5.
TIER = 5


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_req(req) -> None:
    if not isinstance(req, dict):
        raise ValueError("requirements must be a JSON object")
    missing = [key for key in REQ_KEYS if key not in req]
    if missing:
        raise ValueError(f"requirements are missing keys {missing}")
    unknown = sorted(set(req) - set(REQ_KEYS))
    if unknown:
        raise ValueError(f"requirements have unknown keys {unknown}")
    for key in ("family", "style", "copyright", "license", "version"):
        if not isinstance(req[key], str) or not req[key].strip():
            raise ValueError(f"requirement '{key}' must be a non-empty string, got {req[key]!r}")
    for key in ("weightClass", "fsType"):
        if not _is_int(req[key]):
            raise ValueError(f"requirement '{key}' must be an int, got {req[key]!r}")
    if not isinstance(req["italic"], bool):
        raise ValueError(f"requirement 'italic' must be true or false, got {req['italic']!r}")
    if isinstance(req["italicAngle"], bool) or not isinstance(req["italicAngle"], (int, float)):
        raise ValueError(f"requirement 'italicAngle' must be a number, got {req['italicAngle']!r}")
    if not VERSION_PATTERN.match(req["version"]):
        raise ValueError(f"requirement 'version' must look like \"1.000\", got {req['version']!r}")


def _check(check_id: str, expected: str, actual: str, passed: bool) -> dict:
    return {
        "id": check_id,
        "category": "metadata",
        "tier": TIER,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if passed else "FAIL",
    }


def _name(font: TTFont, name_id: int) -> str | None:
    """The English text of one name record, or None if the font has no such record."""
    return font["name"].getDebugName(name_id)


def _show(value) -> str:
    return "missing" if value is None else repr(value)


def _compare(check_id: str, wanted: dict, found: dict) -> dict:
    """One check that passes when every field in `found` equals the same field in `wanted`."""
    mismatched = [field for field in wanted if found[field] != wanted[field]]
    expected = ", ".join(f"{field}={wanted[field]!r}" for field in wanted)
    if mismatched:
        actual = "; ".join(f"{field}={_show(found[field])} (expected {wanted[field]!r})" for field in mismatched)
    else:
        actual = ", ".join(f"{field}={_show(found[field])}" for field in found)
    return _check(check_id, expected, actual, not mismatched)


def _names(font: TTFont, req: dict) -> dict:
    # Name IDs 16 and 17 hold the family and style when the style is not one of
    # the four legacy styles. A font without them uses IDs 1 and 2 for both.
    typographic_family = font["name"].getDebugName(16) or _name(font, 1)
    typographic_style = font["name"].getDebugName(17) or _name(font, 2)
    wanted = {
        "family (name ID 16, or 1 when 16 is absent)": req["family"],
        "style (name ID 17, or 2 when 17 is absent)": req["style"],
    }
    found = {
        "family (name ID 16, or 1 when 16 is absent)": typographic_family,
        "style (name ID 17, or 2 when 17 is absent)": typographic_style,
    }
    if req["style"] in RIBBI_STYLES:
        wanted["family (name ID 1)"] = req["family"]
        wanted["style (name ID 2)"] = req["style"]
        found["family (name ID 1)"] = _name(font, 1)
        found["style (name ID 2)"] = _name(font, 2)
    # The OpenType spec says name ID 5 starts with "Version <number>"; text after a
    # semicolon, such as a tool name, is allowed.
    version_text = _name(font, 5)
    wanted["version (name ID 5)"] = f"Version {req['version']}"
    found["version (name ID 5)"] = None if version_text is None else version_text.split(";")[0]
    wanted["version (head fontRevision)"] = req["version"]
    found["version (head fontRevision)"] = f"{font['head'].fontRevision:.3f}"
    return _compare("metadata-names", wanted, found)


def _weight_and_italic(font: TTFont, req: dict) -> dict:
    wanted = {
        "usWeightClass": req["weightClass"],
        "italic (OS/2 fsSelection bit 0)": req["italic"],
        "italic (head macStyle bit 1)": req["italic"],
        "italicAngle (post)": round(float(req["italicAngle"]), 2),
    }
    # The post table stores italicAngle as 16.16 fixed point, so -11.3 reads back
    # as -11.300003051757812. Compare both sides rounded to 2 decimals.
    found = {
        "usWeightClass": font["OS/2"].usWeightClass,
        "italic (OS/2 fsSelection bit 0)": bool(font["OS/2"].fsSelection & 0x01),
        "italic (head macStyle bit 1)": bool(font["head"].macStyle & 0x02),
        "italicAngle (post)": round(float(font["post"].italicAngle), 2),
    }
    return _compare("metadata-weight-and-italic", wanted, found)


def _license_and_embedding(font: TTFont, req: dict) -> dict:
    wanted = {
        "fsType (OS/2)": req["fsType"],
        "copyright (name ID 0)": req["copyright"],
        "license (name ID 13)": req["license"],
    }
    found = {
        "fsType (OS/2)": font["OS/2"].fsType,
        "copyright (name ID 0)": _name(font, 0),
        "license (name ID 13)": _name(font, 13),
    }
    return _compare("metadata-license-and-embedding", wanted, found)


def verify_metadata(ttf: Path, req: dict) -> list[dict]:
    ttf = Path(ttf)
    if not ttf.is_file():
        raise FileNotFoundError(f"font file not found: {ttf}")
    validate_req(req)

    font = TTFont(str(ttf))
    return [
        _names(font, req),
        _weight_and_italic(font, req),
        _license_and_embedding(font, req),
    ]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_metadata.py <font.ttf> <requirements.json>", file=sys.stderr)
        return 2
    req_path = Path(argv[1])
    try:
        req = json.loads(req_path.read_text())
        checks = verify_metadata(Path(argv[0]), req)
    except Exception:  # noqa: BLE001
        # Exit 1 means "a check failed", so a crash must not exit 1 too.
        traceback.print_exc()
        print(f"ERROR: verify_metadata.py could not check {argv[0]} against {req_path}", file=sys.stderr)
        return 2
    print(json.dumps(checks, indent=2))
    return 1 if any(check["status"] == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
