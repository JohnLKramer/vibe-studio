"""Make the two skill copies ("arms") for the planted-regression experiment.

Usage, from the repository root:

    bash skills/producing-web-fonts/scripts/run.sh ../../../workflow-lab/fonts/planted/make_arms.py <out_dir>

It copies skills/producing-web-fonts/ twice into <out_dir>, leaving out the
tests/, __pycache__/, build/ and .ruff_cache/ folders:

- arm-with-layer/: an exact copy of the skill.
- arm-without-layer/: the skill with its verification layer removed. The layer
  is the evidence tiers, the Evidence fields, known-good versions, change sets,
  the regression check and the stale-evidence rule. Everything else stays:
  provenance, the four user decisions, approval, the test record, the test
  environment and the scope section.

It also writes <out_dir>/ARM-DIFF.md, listing every removed file and every
removed or rewritten line with its original text, so a reader can check that
the two arms differ only by the layer. The output is the same on every run.

Every edit names the exact text it expects. If the skill has changed so that an
edit matches nothing, or matches more than once, the script stops rather than
guess. The without-layer arm is not meant to be shown the ARM-DIFF.md file or
the with-layer arm: give each verifier agent a copy of its arm somewhere else.
"""

import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2] / "skills" / "producing-web-fonts"

# Folders that are not part of the skill an agent uses: its own tests, build
# output and tool caches.
EXCLUDED_DIRS = {"tests", "__pycache__", "build", ".ruff_cache"}

# Whole files that exist only for the layer.
REMOVED_FILES = {
    "reference/regression.md": "known-good versions, change sets and the regression check",
    "reference/verification.md": "evidence tiers, the verification matrix, independence and stale-evidence rules",
    "scripts/regress.py": "the regression check script",
}

LAYER_START = "<!-- layer:start -->"
LAYER_END = "<!-- layer:end -->"

# Line edits per file. Each edit is (kind, text, replacement, reason):
#   "line"   the one line equal to text; replaced by replacement, or removed when it is None
#   "block"  the one line equal to text, and every line after it up to and including the next blank line
#   "prefix" every line that starts with text (there must be at least one)
#   "layer"  the layer markers and everything between them, plus the blank line after
SPEC_AND_DELIVERY = "reference/spec-and-delivery.md"
EDITS = {
    "SKILL.md": [
        ("layer", LAYER_START, None, "the verification layer block in SKILL.md"),
    ],
    SPEC_AND_DELIVERY: [
        (
            "line",
            (
                "Check ids and evidence tiers are defined in `verification.md`. Provenance modes and the licence "
                "questions are in `provenance.md`. Version names and change sets are in `regression.md`."
            ),
            "Provenance modes and the licence questions are in `provenance.md`.",
            "pointers to the deleted verification.md and regression.md, and the evidence tiers",
        ),
        (
            "block",
            (
                "Every requirement is one block with an Evidence field. The Evidence field names the check that will "
                "prove the requirement and the evidence tier that check reaches. A check from a script is named by "
                'its check id. A check with no script is described in words, starting with "manual:". A requirement '
                "with no Evidence entry is a question for the user, not a skipped row."
            ),
            None,
            "the Evidence field rule for SPEC.md requirements",
        ),
        # Before the prefix edits, so R14's own Evidence line goes with its block.
        (
            "block",
            "### R14. No unintended change from the known-good version (from V2 on)",
            None,
            "the regression requirement R14",
        ),
        (
            "prefix",
            "- Evidence: ",
            None,
            "Evidence field lines in the SPEC.md template",
        ),
        (
            "prefix",
            "- Evidence tier: ",
            None,
            "evidence tier lines in the VERIFICATION.md template",
        ),
        (
            "line",
            "Every requirement gets one block with all six fields. A block that says only PASS is not accepted.",
            "Every requirement gets one block with all five fields. A block that says only PASS is not accepted.",
            "the field count drops from six to five once the evidence tier field is gone",
        ),
        (
            "line",
            "**Known-good version:** <Family>_V<n> | none (a required check failed)",
            None,
            "the known-good version line in the VERIFICATION.md template",
        ),
        (
            "block",
            "## Regression (from V2 on)",
            None,
            "the regression section of the VERIFICATION.md template",
        ),
        (
            "line",
            "- Checked: <what the results above cover, at the tiers they reached>",
            "- Checked: <what the results above cover>",
            "the evidence tier wording in the Scope section",
        ),
        (
            "line",
            "- Self-review only: <requirements that reached only tier 1>",
            None,
            "the tier 1 (self-review) line in the Scope section",
        ),
        (
            "line",
            "- versions/: every revision, including failed ones. Known-good version: <Family>_V<n>.",
            "- versions/: every revision, including failed ones.",
            "the known-good version in the README template",
        ),
        (
            "line",
            "  versions/<Family>_V2/change_set.json",
            "  versions/<Family>_V2/",
            "the change set file in the folder layout",
        ),
    ],
}


def _copy_skill(skill: Path, dest: Path) -> list[str]:
    """Copy every skill file outside the excluded folders and return their relative paths."""
    copied = []
    for path in sorted(skill.rglob("*")):
        rel = path.relative_to(skill)
        if not path.is_file() or set(rel.parts) & EXCLUDED_DIRS:
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, target)  # keeps the executable bit of the shell scripts
        copied.append(rel.as_posix())
    return copied


def _only_one(lines: list[str], text: str, where: str) -> int:
    hits = [i for i, line in enumerate(lines) if line == text]
    if len(hits) != 1:
        raise RuntimeError(f"{where}: expected exactly one line equal to {text!r}, found {len(hits)}")
    return hits[0]


def _plan(lines: list[str], edits, where: str) -> dict[int, tuple]:
    """Decide what happens to each changed line: {index: (replacement or None, reason)}."""
    plan: dict[int, tuple] = {}

    def mark(index, replacement, reason):
        if index in plan:
            raise RuntimeError(f"{where}: line {index + 1} is changed by two edits")
        plan[index] = (replacement, reason)

    for kind, text, replacement, reason in edits:
        if kind == "line":
            mark(_only_one(lines, text, where), replacement, reason)
        elif kind == "block":
            start = _only_one(lines, text, where)
            end = start
            while end < len(lines) and lines[end].strip():
                end += 1
            if end == len(lines):
                raise RuntimeError(f"{where}: block starting {text!r} has no blank line after it")
            for index in range(start, end + 1):
                mark(index, None, reason)
        elif kind == "prefix":
            hits = [i for i, line in enumerate(lines) if line.startswith(text)]
            if not hits:
                raise RuntimeError(f"{where}: no line starts with {text!r}")
            # A matching line inside a block that an earlier edit already removes
            # (the Evidence line of R14) stays with that block.
            for index in hits:
                if index not in plan:
                    mark(index, None, reason)
        elif kind == "layer":
            start = _only_one(lines, LAYER_START, where)
            end = _only_one(lines, LAYER_END, where)
            if end < start or end + 1 >= len(lines) or lines[end + 1].strip():
                raise RuntimeError(f"{where}: layer markers out of order, or no blank line after {LAYER_END}")
            for index in range(start, end + 2):
                mark(index, None, reason)
        else:
            raise ValueError(f"unknown edit kind {kind!r}")
    return plan


def _fence(text: str) -> str:
    """A code fence longer than any run of backticks inside text."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def _runs(plan: dict[int, tuple]):
    """Group changed lines into runs of neighbouring lines with the same reason."""
    run = []
    for index in sorted(plan):
        if run and (index != run[-1] + 1 or plan[index][1] != plan[run[-1]][1]):
            yield run
            run = []
        run.append(index)
    if run:
        yield run


def _edit_file(path: Path, edits, rel: str) -> list[str]:
    """Apply the edits to one file in place and return its ARM-DIFF.md section."""
    text = path.read_text()
    if not text.endswith("\n"):
        raise RuntimeError(f"{rel}: expected the file to end with a newline")
    lines = text[:-1].split("\n")
    plan = _plan(lines, edits, rel)
    kept = []
    for index, line in enumerate(lines):
        if index not in plan:
            kept.append(line)
        elif plan[index][0] is not None:
            kept.append(plan[index][0])
    path.write_text("\n".join(kept) + "\n")

    section = [f"## {rel}: lines removed or rewritten", ""]
    for run in _runs(plan):
        removed = "\n".join(lines[i] for i in run)
        replacements = [plan[i][0] for i in run if plan[i][0] is not None]
        span = f"line {run[0] + 1}" if len(run) == 1 else f"lines {run[0] + 1}-{run[-1] + 1}"
        action = "rewritten" if replacements else "removed"
        section += [
            f"### {span} ({action}): {plan[run[0]][1]}",
            "",
            "Original text:",
            "",
        ]
        fence = _fence(removed)
        section += [fence, removed, fence, ""]
        if replacements:
            new = "\n".join(replacements)
            fence = _fence(new)
            section += ["Replaced with:", "", fence, new, fence, ""]
    return section


def make_arms(skill: Path, out: Path) -> dict[str, Path]:
    skill, out = Path(skill), Path(out)
    with_layer, without_layer, diff_path = (
        out / "arm-with-layer",
        out / "arm-without-layer",
        out / "ARM-DIFF.md",
    )
    for path in (with_layer, without_layer, diff_path):
        if path.exists():
            raise FileExistsError(f"{path} already exists; remove it first, so no old file is mixed in")

    _copy_skill(skill, with_layer)
    copied = _copy_skill(skill, without_layer)

    diff = [
        "# ARM-DIFF: what arm-without-layer leaves out",
        "",
        f"Both arms are copies of `skills/producing-web-fonts/` without the folders {sorted(EXCLUDED_DIRS)}.",
        "`arm-with-layer/` is an exact copy. `arm-without-layer/` differs from it only as listed here.",
        "Line numbers are those of the original file. Generated by `make_arms.py`; do not edit.",
        "",
    ]
    diff += ["## Files removed", ""]
    for rel in sorted(REMOVED_FILES):
        if rel not in copied:
            raise RuntimeError(f"{rel} is not in the skill, so it cannot be removed; the skill changed")
        diff += [f"- `{rel}`: {REMOVED_FILES[rel]}"]
    diff.append("")
    for rel in sorted(EDITS):
        diff += _edit_file(without_layer / rel, EDITS[rel], rel)
    for rel in sorted(REMOVED_FILES):
        path = without_layer / rel
        text = path.read_text()
        path.unlink()
        fence = _fence(text)
        diff += [
            f"## {rel}: whole file removed",
            "",
            fence,
            text.rstrip("\n"),
            fence,
            "",
        ]
    diff_path.write_text("\n".join(diff))
    return {"with": with_layer, "without": without_layer, "diff": diff_path}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: make_arms.py <out_dir>", file=sys.stderr)
        sys.exit(2)
    result = make_arms(SKILL, Path(sys.argv[1]).resolve())
    for key, path in result.items():
        print(f"{key}: {path}")
