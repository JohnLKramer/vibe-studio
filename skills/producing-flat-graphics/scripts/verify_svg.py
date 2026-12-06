"""Structure and content checks for a delivered SVG.

Usage: bash scripts/run.sh verify_svg.py <file.svg> [--features FILE.json]

Checks (ids in the output):
  well-formed       the file parses as XML and its root is <svg>
  viewbox           the root has a viewBox with positive width and height
  no-live-text      no <text>, <tspan> or <textPath> element: all lettering is outlines
  no-font-reference no font-family in any attribute or style
  self-contained    no <image>, <foreignObject>, <script>, <use> or url() pointing outside
                    the file, no @import, no href that is not a #fragment
  features          with --features, the number of elements carrying each data-feature
                    value equals the count in the JSON ({"pip": 6, "star": 12})

The expected counts must come from looking at the reference, never from the generator.
Prints a JSON list of results. Exit 0: no check failed. Exit 1: a check failed.
Exit 2: the script could not run (missing file, bad arguments).
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

LIVE_TEXT = {"text", "tspan", "textPath"}
FORBIDDEN = {"image", "foreignObject", "script"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def check(cid, ok, expected, actual):
    return {"id": cid, "result": "PASS" if ok else "FAIL", "expected": expected, "actual": actual}


def verify(path, features=None):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [check("well-formed", False, "parses as XML", str(e))]
    results = [check("well-formed", local(root.tag) == "svg", "root element is svg", local(root.tag))]
    vb = root.get("viewBox", "").replace(",", " ").split()
    try:
        ok = len(vb) == 4 and float(vb[2]) > 0 and float(vb[3]) > 0
    except ValueError:
        ok = False
    results.append(check("viewbox", ok, "viewBox with positive width and height", root.get("viewBox")))

    elems = list(root.iter())
    names = Counter(local(e.tag) for e in elems)
    live = sorted(n for n in names if n in LIVE_TEXT)
    results.append(check("no-live-text", not live, "no text elements", live or "none"))

    font_hits = []
    for e in elems:
        for k, v in e.attrib.items():
            if "font-family" in k or "font-family" in v:
                font_hits.append(local(e.tag))
        if local(e.tag) == "style" and e.text and "font-family" in e.text:
            font_hits.append("style")
    results.append(check("no-font-reference", not font_hits, "no font-family", sorted(set(font_hits)) or "none"))

    bad = sorted(n for n in names if n in FORBIDDEN)
    for e in elems:
        for k, v in e.attrib.items():
            if local(k) == "href" and not v.startswith("#"):
                bad.append(f"href={v[:40]}")
            for m in re.findall(r"url\(\s*['\"]?([^)'\"]+)", v):
                if not m.startswith("#"):
                    bad.append(f"url({m[:40]})")
        if local(e.tag) == "style" and e.text:
            if "@import" in e.text:
                bad.append("@import")
            bad += [f"url({m[:40]})" for m in re.findall(r"url\(\s*['\"]?([^)'\"]+)", e.text) if not m.startswith("#")]
    results.append(check("self-contained", not bad, "no raster, script, or outside reference", sorted(set(bad)) or "none"))

    if features is not None:
        counted = Counter(v for e in elems for k, v in e.attrib.items() if k == "data-feature")
        for name, want in sorted(features.items()):
            results.append(check(f"features:{name}", counted.get(name, 0) == want, want, counted.get(name, 0)))
    return results


def main(argv):
    args = argv[1:]
    features = None
    if "--features" in args:
        i = args.index("--features")
        try:
            features = json.load(open(args[i + 1]))
        except (IndexError, OSError, ValueError) as e:
            print(f"ERROR: cannot read features file: {e}", file=sys.stderr)
            return 2
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        results = verify(args[0], features)
    except OSError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    print(json.dumps(results, indent=2))
    return 1 if any(r["result"] == "FAIL" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
