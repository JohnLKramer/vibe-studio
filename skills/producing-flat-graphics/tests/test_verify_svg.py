import json

import pytest

from verify_svg import main, verify

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 10 10">'


def run(tmp_path, body, features=None, head=HEAD):
    p = tmp_path / "a.svg"
    p.write_text(f"{head}{body}</svg>")
    return {r["id"]: r for r in verify(p, features)}


def test_clean_svg_passes_every_check(tmp_path):
    r = run(tmp_path, '<path d="M0,0L1,1"/>')
    assert all(v["result"] == "PASS" for v in r.values())


@pytest.mark.parametrize("body,check", [
    ("<text>hi</text>", "no-live-text"),
    ('<path style="font-family:Georgia" d="M0,0"/>', "no-font-reference"),
    ('<image href="a.png"/>', "self-contained"),
    ('<use xlink:href="other.svg#x"/>', "self-contained"),
    ('<rect fill="url(http://x/y)"/>', "self-contained"),
    ("<style>@import 'x.css';</style>", "self-contained"),
    ("<script>1</script>", "self-contained"),
])
def test_each_violation_fails_its_check(tmp_path, body, check):
    assert run(tmp_path, body)[check]["result"] == "FAIL"


def test_local_fragment_reference_is_allowed(tmp_path):
    r = run(tmp_path, '<defs><g id="a"/></defs><use href="#a"/><rect fill="url(#g)"/>')
    assert r["self-contained"]["result"] == "PASS"


def test_missing_viewbox_fails(tmp_path):
    r = run(tmp_path, "", head='<svg xmlns="http://www.w3.org/2000/svg">')
    assert r["viewbox"]["result"] == "FAIL"


def test_feature_counts_compare_to_expected(tmp_path):
    body = '<path data-feature="pip" d="M0,0"/>' * 5
    r = run(tmp_path, body, {"pip": 6, "star": 0})
    assert r["features:pip"]["result"] == "FAIL" and r["features:pip"]["actual"] == 5
    assert r["features:star"]["result"] == "PASS"


def test_malformed_xml_fails_not_crashes(tmp_path):
    p = tmp_path / "a.svg"
    p.write_text("<svg><path></svg>")
    assert verify(p)[0]["result"] == "FAIL"


def test_exit_codes(tmp_path, capsys):
    good = tmp_path / "g.svg"
    good.write_text(f'{HEAD}<path d="M0,0"/></svg>')
    bad = tmp_path / "b.svg"
    bad.write_text(f"{HEAD}<text>x</text></svg>")
    assert main(["v", str(good)]) == 0
    assert main(["v", str(bad)]) == 1
    assert main(["v", str(tmp_path / "missing.svg")]) == 2
    assert main(["v"]) == 2
    capsys.readouterr()
