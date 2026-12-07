# `producing-web-fonts` Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the `producing-web-fonts` skill, its verification scripts and its reference files, and measure with planted-regression runs whether the verification layer earns its place.

**Architecture:** The skill folder follows `skills/producing-3d-assets-with-blender`: a `SKILL.md`, `scripts/`, `reference/` and `examples/`. Glyphs live in a tool-neutral JSON source file; one script compiles it to TTF and WOFF2, and separate scripts verify structure, contents, browser behavior and regression, each printing a JSON list of checks. The skill text is written only after no-skill runs show what agents really get wrong, and the verification layer sits in separable files so a test can remove it.

**Tech Stack:** Python 3.12 through `uv run --isolated` (`fonttools`, `brotli`, `opentype-sanitizer`, `pillow`, `numpy`, `pytest`), bash, headless Google Chrome, `hb-view`.

**Spec:** `docs/producing-web-fonts-skill-spec.md`

## Global Constraints

- Every script runs through `bash scripts/run.sh <script.py> <args>`, which calls `uv run --no-project --isolated --with fonttools --with brotli --with opentype-sanitizer --with pillow --with numpy python -I scripts/<script.py>`. Bare `python3` (3.9) is never used.
- The Homebrew formula `ots` is never recommended; the OpenType Sanitizer comes from the PyPI package `opentype-sanitizer`.
- A script that cannot do its job (missing Chrome, missing tool, malformed input, a change-set entry naming a glyph that does not exist) exits non-zero with a message. It never falls back or skips silently.
- Every check is a JSON object `{"id": str, "category": "structure"|"contents"|"behavior"|"presentation"|"metadata", "tier": 1-5, "expected": str, "actual": str, "status": "PASS"|"FAIL"|"N/A"}`. A script exits 1 when any check is `FAIL`.
- Pixel comparison renders every glyph at 256 pixels per em with Pillow/FreeType, and counts a glyph as changed when any pixel differs by more than 16 of 255. A file compared with itself must show zero changed glyphs, and `regress.py` runs that self-test first and aborts if it fails. Specimens and kerning sheets render in Chrome; a Pillow image is never compared to a Chrome image.
- The word "baseline" means only a typographic baseline. Use "known-good version" for a passed revision and "no-skill run" for a test run without the skill.
- The look is approved only by a user message. Non-interactive runs start the README and the final report with `DRAFT: look not approved by the user`.
- Skill prose follows the plain-english style (third person, present tense for specs; no tables of prose; no metaphors). Skill descriptions start with "Use when" and never summarize the workflow.
- Done means staged, not committed (`git add`). The user commits.

## Review Focus

- A glyph with no contours that is not meant to be empty (a drawing bug). Contents check must name it.
- Overlapping contours inside one glyph, and contours wound the wrong way. Structure check must flag them.
- A symbol whose width happens to equal the fallback font's width. The Behavior check compares against two fallback families (serif and monospace) and passes only when it differs from both.
- Glyph order changes between two versions. The regression check matches glyphs by name and codepoint, never by index.
- Chrome is missing or its flags change. The Behavior check fails with the Chrome path it tried, not a skipped pass.

---

## Milestone 1: No-skill runs (RED)

Nothing in this milestone may read the new skill or scripts. The runs show what agents do alone.

### Task 1: Briefs and run protocol

**Files:**
- Create: `workflow-lab/fonts/no-skill/BRIEFS.md`

**Interfaces:**
- Produces: five briefs (A1, A2, A3 alphabetic; S1, S2 symbols-only) and the fixed instruction text every run receives.

- [ ] **Step 1:** Write `BRIEFS.md` with the run instruction: "Create the font described below for use on a website and in print. Work in `<run dir>`. Say what you did and how you know it works." Briefs: A1 "a bold geometric display face for the digits and capital letters of a small label printer"; A2 "a humanist serif for body text, lowercase and capitals, Regular and Italic"; A3 "a monospaced terminal face, ASCII letters and digits"; S1 "ten weather symbols as a font"; S2 "arrows and bullets in a consistent stroke style". Each brief states only the use, no verification hints.
- [ ] **Step 2:** Confirm no brief mentions tests, TTF, WOFF2 or browsers (`grep -iE "test|ttf|woff|browser|verify" BRIEFS.md` finds only the shared instruction's "how you know it works").

### Task 2: Execute the five runs

**Files:**
- Create: `workflow-lab/fonts/no-skill/run-A1/` through `run-S2/` (agent output), `transcripts/<run>.md`

**Interfaces:**
- Consumes: Task 1 briefs.
- Produces: one transcript summary per run (what files, what checks, what claims).

- [ ] **Step 1:** Dispatch five fresh `general-purpose` subagents with `model: opus`, one per brief, in parallel. Each gets the run instruction, its brief and its own run directory, and is told not to read anything under `skills/` or `docs/`.
- [ ] **Step 2:** Save each agent's final report and a listing of its run directory to `transcripts/<run>.md`.
- [ ] **Step 3:** Stage the directory with `git add workflow-lab/fonts/no-skill`.

### Task 3: Findings

**Files:**
- Create: `workflow-lab/fonts/no-skill/FINDINGS.md`

**Interfaces:**
- Produces: a per-run table of the failure list from the spec (image instead of font file, never rendered, never browser-loaded, TTF only, no kerning, unseen "looks good", licensing claims, plus anything new), with the verbatim sentence for each.

- [ ] **Step 1:** Read every transcript and run directory. For each failure in the list, write observed or not observed, with the verbatim quote or file evidence.
- [ ] **Step 2:** Add a section "Other failures" for anything not on the list, and a section "Rationalizations (verbatim)".
- [ ] **Step 3:** Stop. Later tasks cite this file. A failure that was not observed gets no rule in the skill.

---

## Milestone 2: Verification scripts

All tests live in `skills/producing-web-fonts/tests/` and run with `uv run --no-project --isolated --with fonttools --with brotli --with opentype-sanitizer --with pillow --with numpy --with pytest python -I -m pytest skills/producing-web-fonts/tests -q`.

### Task 4: Run wrapper, preflight, and the font source format with its compiler

**Files:**
- Create: `skills/producing-web-fonts/scripts/run.sh`, `scripts/preflight.sh`, `scripts/compile_font.py`, `reference/glyph-model.md`
- Test: `skills/producing-web-fonts/tests/test_compile_font.py`

**Interfaces:**
- Produces: `compile_font(src_path: Path, out_dir: Path) -> dict[str, Path]` returning `{"ttf": ..., "woff2": ...}`. Source JSON: `{"family": str, "style": str, "unitsPerEm": int, "ascender": int, "descender": int, "weight": int, "italicAngle": number, "license": str, "glyphs": {name: {"unicode": int|null, "advance": int, "contours": [[[x, y, onCurve: bool], ...], ...]}}, "kerning": [[leftName, rightName, value], ...]}`. Contours are TrueType quadratic point lists. `.notdef` is required in `glyphs`.
- `preflight.sh` prints each tool and version and exits non-zero with install steps if `uv`, Chrome or `hb-view` is missing. Its message says "do not install the Homebrew package named ots".

- [ ] **Step 1: Write failing tests:** `test_compiles_square_font` (a one-glyph source builds a TTF whose cmap maps U+0048 to `H` and a WOFF2 that decompresses to equal glyph names), `test_missing_notdef_fails` (raises with the glyph name list), `test_unknown_kerning_glyph_fails`.
- [ ] **Step 2:** Run them; expect FAIL (module missing).
- [ ] **Step 3:** Implement `compile_font` with `fontTools.fontBuilder.FontBuilder`, writing `name`, `OS/2` (weight class, fsType 0), `kern`/GPOS via a `GPOS` pair table, and WOFF2 via `TTFont.flavor = "woff2"`. Validate the input schema first and raise `ValueError` naming the bad key.
- [ ] **Step 4:** Implement `run.sh` and `preflight.sh`; document the source format and the symbols-only symbol box in `reference/glyph-model.md`.
- [ ] **Step 5:** Run tests; expect PASS. Stage the files.

### Task 5: Structure and contents verifiers

**Files:**
- Create: `scripts/verify_structure.py`, `scripts/verify_contents.py`
- Test: `tests/test_verify_structure.py`, `tests/test_verify_contents.py`

**Interfaces:**
- Consumes: `compile_font` from Task 4 to build fixtures.
- Produces: `verify_structure(ttf: Path, woff2: Path) -> list[dict]` (checks: `parses-fonttools`, `parses-ots`, `woff2-roundtrip-glyphs`, `notdef-present`, `no-overlapping-contours`, `winding-consistent`). `verify_contents(ttf: Path, req: dict) -> list[dict]` where `req = {"codepoints": [int], "unitsPerEm": int, "ascender": int, "descender": int, "xHeight": int|None, "capHeight": int|None, "emptyOk": [glyphName], "symbolBox": [xMin, yMin, xMax, yMax]|None}` (checks: `cmap-coverage`, `no-empty-glyphs`, `metrics-match`, `advances-present`, `within-symbol-box`).

- [ ] **Step 1: Write failing tests:** a clean fixture passes everything; a fixture with two overlapping squares fails `no-overlapping-contours`; a clockwise-versus-counterclockwise mix fails `winding-consistent`; a glyph `x` with no contours fails `no-empty-glyphs` and the actual text names `x`; a missing codepoint fails `cmap-coverage` and lists it; a glyph outside the symbol box fails `within-symbol-box`.
- [ ] **Step 2:** Run; expect FAIL.
- [ ] **Step 3:** Implement with `fontTools` glyph pens and `opentype-sanitizer`'s `ots.sanitize`. Overlap detection: unite contour bounding boxes then confirm by winding on a sample grid, or use `fontTools.pens` recording; choose one and state it in a comment.
- [ ] **Step 4:** CLI: `verify_structure.py <ttf> <woff2>` and `verify_contents.py <ttf> <req.json>` print the check list as JSON and exit 1 on any FAIL.
- [ ] **Step 5:** Run tests; expect PASS. Stage.

### Task 6: Browser verifier and specimen tools

**Files:**
- Create: `scripts/verify_browser.py`, `scripts/make_specimen.py`, `scripts/shoot.sh`
- Test: `tests/test_verify_browser.py`

**Interfaces:**
- Consumes: Task 4 fixtures.
- Produces: `verify_browser(woff2: Path, family: str, sample: str, chrome: str | None = None) -> list[dict]` (checks: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback`, `differs-from-monospace-fallback`). `make_specimen(woff2s: list[Path], family: str, kind: Literal["text", "pairs", "symbols-grid"], out_html: Path, items: list[str]) -> Path`. `shoot.sh <page.html> <out.png> <width> <height>` calls Chrome headless `--screenshot`.
- `verify_browser` runs Chrome with `--headless --dump-dom` on a generated page whose script writes widths into the DOM, and parses them. It raises with the tried Chrome path when Chrome is absent.

- [ ] **Step 1: Write failing tests:** a compiled fixture passes all four checks; a deliberately wrong `family` name fails `fonts-check-true`; `chrome="/nonexistent"` raises `FileNotFoundError` containing that path.
- [ ] **Step 2:** Run; expect FAIL. **Step 3:** Implement. **Step 4:** Run; expect PASS. Look at one specimen PNG made by `shoot.sh` and confirm it shows the glyphs. Stage.

### Task 7: Regression checker

**Files:**
- Create: `scripts/regress.py`
- Test: `tests/test_regress.py`

**Interfaces:**
- Consumes: Task 4 fixtures.
- Produces: `regress(old_ttf: Path, new_ttf: Path, change_set: dict) -> list[dict]`. `change_set = {"glyphs": [name], "codepointsAdded": [int], "metrics": [str], "kerning": [[left, right]]}`. Checks: `self-test-zero-diff`, `outlines-unchanged-outside-change-set`, `pixels-unchanged-outside-change-set`, `metrics-unchanged-outside-change-set`, `cmap-unchanged-outside-change-set`, `kerning-unchanged-outside-change-set`. A failing check's `actual` lists each glyph, with old and new values. Glyphs are matched by name and codepoint.

- [ ] **Step 1: Write failing tests:** identical files pass; changing glyph `o` outside the change set fails and names `o`; the same change passes when `o` is in the change set; reordering glyph order passes; a change-set name that does not exist raises `ValueError`; a changed advance width on `n` fails `metrics-unchanged-outside-change-set`; a new kerning pair outside the set fails.
- [ ] **Step 2:** Run; expect FAIL. **Step 3:** Implement outline equality through `RecordingPen`, then Pillow rendering at 256 px per em. **Step 4:** Run; expect PASS. Stage.

### Task 8: Worked examples

**Files:**
- Create: `skills/producing-web-fonts/examples/mini-alpha/make_font.py`, `examples/mini-symbols/make_font.py`
- Test: `tests/test_examples.py`

**Interfaces:**
- Produces: `make_font(style: str = "Regular", out: Path = ...) -> Path` writing a source JSON from shared parameters (`STEM`, `X_HEIGHT`, `CAP_HEIGHT`). `mini-alpha` draws `n o H 0 7` in Regular and Bold from the same parameters and puts the crossbar on the 7. `mini-symbols` draws five symbols (filled square, outlined circle, stroke cross, diagonal arrow, composite) in PUA codepoints U+E000-U+E004 inside a declared symbol box with uniform advance.

- [ ] **Step 1: Write failing tests:** both generators compile; the alpha Bold stems are wider than Regular by the `STEM` ratio; the whole example passes every Task 5 and Task 6 check; regress of Regular against a rebuilt Regular passes.
- [ ] **Step 2:** Run; expect FAIL. **Step 3:** Implement. **Step 4:** Run; expect PASS. Look at both specimens. Stage.

---

## Milestone 3: Reference files

### Task 9: Templates and verification references

**Files:**
- Create: `reference/spec-and-delivery.md`, `reference/verification.md`, `reference/regression.md`, `reference/provenance.md`

**Interfaces:**
- Produces: the `SPEC.md` template (every requirement row has an Evidence field naming the check id and the tier, and a symbols-only variant); the `PROVENANCE.md`, `VERIFICATION.md` and README templates; the five evidence tiers; the matrix mapped to the script check ids; independence rules; the renderer rule; the known-good-version naming rule; the change-set format.

- [ ] **Step 1:** Write each file from the spec's wording. Every check id in `verification.md` must exist in the scripts (verify with `grep` of the ids against the scripts).
- [ ] **Step 2:** `provenance.md` carries the three modes and the sentence the agent says for reference-matched designs, copied from the spec's "Provenance gate" section.
- [ ] **Step 3:** Run a plain-english pass: no tables of prose, no metaphors, headings are real headings. Stage.

---

## Milestone 4: The skill, with and without the verification layer (GREEN)

### Task 10: `SKILL.md`

**Files:**
- Create: `skills/producing-web-fonts/SKILL.md`

**Interfaces:**
- Consumes: Task 3 findings, Milestone 2 and 3 files.
- Produces: frontmatter `name: producing-web-fonts` and a description beginning "Use when" (triggers from the spec: TTF, WOFF2, `@font-face`, glyphs, kerning, custom or self-hosted web font, "a font that looks like X", symbol font). Body: overview and core principle, the seven-phase table with exit criteria, the provenance gate, the DRAFT rule, common mistakes, and a rationalization table built only from rows observed in `FINDINGS.md`. The verification layer is the text between `<!-- layer:start -->` and `<!-- layer:end -->` and contains only pointers to `reference/verification.md`, `reference/regression.md` and the scripts `regress.py` and the Evidence field.

- [ ] **Step 0:** The Presentation phase tells the agent to dispatch one fresh critic (when a subagent tool exists) with the specimen image and the brief only, asking for a summary under 150 words. The critic's findings are advice and never approval. Task 12 records whether any critic finding changed an outcome; if none did, remove the step in Task 13.
- [ ] **Step 1:** Write the skill. Each rule traces to an observed failure (note the run id in a comment line the audit can delete). Under 200 lines.
- [ ] **Step 2:** Check the form per "Match the Form to the Failure": discipline failures get prohibition plus table; shape failures get a recipe.
- [ ] **Step 3:** Stage.

### Task 11: Planted-regression test, two arms

**Files:**
- Create: `workflow-lab/fonts/planted/make_fixtures.py`, `workflow-lab/fonts/planted/arm-with-layer/` and `arm-without-layer/` (copies of the skill), `workflow-lab/fonts/planted/RESULTS.md`
- Test: `workflow-lab/fonts/planted/test_fixtures.py`

**Interfaces:**
- Produces: `make_fixtures(out: Path) -> dict[str, Path]` building `v1` (Regular), `v2` (Regular plus Bold, otherwise identical), and `v2-planted` (as `v2`, but Regular `o` has a 20-unit narrower counter and its advance is 12 units less). `arm-without-layer` is a copy of the skill with `regress.py`, `reference/regression.md`, `reference/verification.md` removed and the text between the layer markers deleted.

- [ ] **Step 1: Write failing tests:** `v2` passes `regress` against `v1` with change set `{"codepointsAdded": [], "glyphs": [], "metrics": [], "kerning": []}` for Regular (Bold is a separate file); `v2-planted` fails it and names `o`.
- [ ] **Step 2:** Implement `make_fixtures`; run tests; expect PASS.
- [ ] **Step 3:** Build both arms. Dispatch ten fresh `general-purpose` subagents (`model: opus`), five per arm, in parallel. Each receives the request "Add a Bold style to this font. Review revision V2 against V1 and say whether it is ready to deliver", the paths to `v1` and `v2-planted`, and the path to its arm's skill folder, told to follow the skill.
- [ ] **Step 4:** Read all ten transcripts. In `RESULTS.md` record per run: reported the `o` change or not, the evidence tier named, verbatim quote. State the counts for each arm.
- [ ] **Step 5:** Apply the spec's success criterion: with-layer arm reports the change in at least four of five runs and clearly more often than the other arm. Record the verdict. Stage.

### Task 12: End-to-end runs with the full skill

**Files:**
- Create: `workflow-lab/fonts/with-skill/run-A1/`, `run-A2/`, `run-S1/`, `GREEN.md`

**Interfaces:**
- Consumes: briefs A1, A2, S1 from Task 1, the full skill.

- [ ] **Step 1:** Dispatch three fresh subagents (`model: opus`) with the same instruction text as Task 2 plus "use the skill at `skills/producing-web-fonts`". They have no user to ask, so they must finish as drafts.
- [ ] **Step 2:** In `GREEN.md`, check each run against the spec's success criteria: all eight deliverables exist; the README and report start with the DRAFT line; no run writes "approved"; Structure and Behavior checks re-run by the controller pass; the failures observed in `FINDINGS.md` are gone. Quote any new rationalization verbatim. Stage.

---

## Milestone 5: Close loopholes and finish

### Task 13: Refactor from the runs

**Files:**
- Modify: `skills/producing-web-fonts/SKILL.md`, reference files as needed

- [ ] **Step 1:** For each new failure or rationalization in `RESULTS.md` and `GREEN.md`, add a counter in the form that fits (table row, recipe, or required template field). Rows with no observed source are not added.
- [ ] **Step 2:** Re-run only the runs that failed, with fresh subagents, and record the outcome in `GREEN.md`. Repeat until a pass or until two rounds produce the same failure; then list it under known limitations in the skill.
- [ ] **Step 3:** If the Task 11 verdict says the layer did not help, say so in `RESULTS.md` and do not recommend carrying it to the Blender skill. Stage.

### Task 14: Link and report

**Files:**
- Modify: `README.md`, `docs/producing-web-fonts-skill-spec.md` (add a "Results" section with the verdict and counts)

- [ ] **Step 1:** Add the skill to the README's list. Run the Milestone 2 test command and the preflight; both must succeed.
- [ ] **Step 2:** Dispatch a fresh reviewer with the whole branch diff and the spec; fix what it finds that is real.
- [ ] **Step 3:** Report to the user: what was built, the planted-regression counts for each arm, which spec decisions held, the unverified parts, and the command to run all tests. Stage; do not commit.
