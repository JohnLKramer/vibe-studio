"""The two skill copies: one exact, one with the verification layer removed and the rest intact."""

import re

import pytest

from make_arms import EXCLUDED_DIRS, SKILL, make_arms

FORBIDDEN = ["Evidence:", "known-good", "change set", "regress.py", "evidence tier"]


@pytest.fixture(scope="session")
def arms(tmp_path_factory):
    return make_arms(SKILL, tmp_path_factory.mktemp("arms"))


def files_of(folder):
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in sorted(folder.rglob("*"))
        if p.is_file() and not set(p.relative_to(folder).parts) & EXCLUDED_DIRS
    }


def test_with_layer_arm_is_an_exact_copy_of_the_skill(arms):
    copied = files_of(arms["with"])
    assert copied == files_of(SKILL)
    assert not any(set(path.split("/")) & EXCLUDED_DIRS for path in copied)


def test_without_layer_arm_has_no_layer_files(arms):
    for path in (
        "scripts/regress.py",
        "reference/regression.md",
        "reference/verification.md",
    ):
        assert not (arms["without"] / path).exists(), path


def test_without_layer_arm_keeps_every_other_file(arms):
    removed = {
        "scripts/regress.py",
        "reference/regression.md",
        "reference/verification.md",
    }
    assert set(files_of(arms["without"])) == set(files_of(SKILL)) - removed


def test_without_layer_arm_has_no_layer_markers(arms):
    text = (arms["without"] / "SKILL.md").read_text()
    assert "layer:start" not in text and "layer:end" not in text
    assert "## Evidence and regression" not in text


@pytest.mark.parametrize("word", FORBIDDEN)
def test_without_layer_arm_never_mentions_the_layer(arms, word):
    hits = []
    for path, data in files_of(arms["without"]).items():
        for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
            if word.lower() in line.lower():
                hits.append(f"{path}:{number}: {line}")
    assert hits == []


def test_without_layer_arm_has_no_pointer_to_a_deleted_file(arms):
    for path, data in files_of(arms["without"]).items():
        text = data.decode("utf-8")
        # VERIFICATION.md (capitals) is the delivered test record and stays; the
        # reference file verification.md is gone.
        assert not re.search(r"(?<![A-Z])verification\.md", text), path
        assert "regression.md" not in text, path


def test_without_layer_arm_keeps_the_rest_of_the_templates(arms):
    text = (arms["without"] / "reference/spec-and-delivery.md").read_text()
    for kept in [
        "## Provenance record (PROVENANCE.md)",
        "## Test record (VERIFICATION.md)",
        "## Test environment",
        "## Scope",
        "### R12. Art deco feel: the user approves the look",
        "- Expected: the user says in a message that the look is approved",
        "- Check id: `cmap-coverage`",
        "- Cleared for embedding in web pages:",
        "## Folder layout",
    ]:
        assert kept in text, kept
    assert "R14" not in text


def test_arm_diff_is_deterministic_and_lists_every_removal(arms, tmp_path):
    diff = arms["diff"].read_text()
    for path in (
        "scripts/regress.py",
        "reference/regression.md",
        "reference/verification.md",
        "SKILL.md",
    ):
        assert path in diff, path
    assert "<!-- layer:start -->" in diff
    again = make_arms(SKILL, tmp_path / "again")
    assert again["diff"].read_text() == diff
    assert files_of(again["without"]) == files_of(arms["without"])
