---
name: producing-web-fonts
description: Use when asked to create, design, or revise a typeface or font for a website or for print, including a symbols-only or icon font, or when TTF, WOFF2, `@font-face`, glyphs, kerning, a custom or self-hosted web font, or "a font that looks like X" is mentioned.
---

# Producing Web Fonts

## Overview

A generator script draws every glyph from shared parameters. `compile_font.py` turns its output into a TTF (desktop and print) and a WOFF2 (web pages), and `fonts.css` loads them in a browser.

**Core principle:** the editable glyph source (the generator in `source/` and its parameters) is the source of truth. The TTF and WOFF2 files are deliverables you verify. A font is done when it parses, covers the characters in the spec, renders in a real browser without falling back to another font, and the user has approved the look.

The user decides how the letters look, the character set, the provenance and the four decisions below. You decide tooling, file structure and numeric tuning.

This skill is not for choosing an existing font, or for drawing lettering as a one-off image.

**REQUIRED BACKGROUND:** superpowers:brainstorming for the interview. Where this skill and it disagree, this skill wins.

## Start

Run `bash scripts/preflight.sh`. If it exits non-zero, show the user its install instructions and stop. Keep its output: the tool versions go into `VERIFICATION.md`.

Run every script through `bash scripts/run.sh <script.py> ...`. Run the generator with `uv run --no-project --isolated python -I source/make_font.py`. If it imports a package outside the standard library, such as `skia-pathops` to merge overlapping strokes (it reverses contour direction, see `reference/glyph-model.md`), add `--with <package>` for each one: `uv run --no-project --isolated --with skia-pathops python -I source/make_font.py`. List those packages in the README rebuild step. Never call the system Python directly: it has none of the font libraries.

Paths in `scripts/`, `reference/` and `examples/` are relative to this skill's folder. Paths in `source/`, `versions/` and `specimens/`, and `fonts.css`, `SPEC.md`, `PROVENANCE.md`, `VERIFICATION.md` and `README.md`, are relative to the delivery folder. The delivery folder layout and every template are in `reference/spec-and-delivery.md`.

## Phases

| # | Phase | Do | Done when |
|---|---|---|---|
| 1 | Brief and provenance | Interview for what has no reference or default: use (web, print, both), styles, the full character set, mood, reference material. Ask the provenance question and the four decisions (below). | Every look item is marked Approved, Reference or Default, and `PROVENANCE.md` exists with the mode and source. |
| 2 | Spec and test plan | Write `SPEC.md` from the template. Split a subjective requirement into observable parts plus one user-approval row. Write the contents and metadata requirements files from `SPEC.md` and `PROVENANCE.md`, never from the generator. | `SPEC.md` is shown to the user. |
| 3 | Seed set | Propose the seed set (below). Draw it from the parametric model, render a specimen, show it. | The user approves the seed set in a message. Your own review does not count. |
| 4 | Extend, space, kern | Generate the other glyphs from the same parameters, apply the optical corrections in `reference/glyph-model.md`, set sidebearings by rule, add kerning pairs. Render the full specimen and the kerning-pair sheet and read both. | You have looked at the final rendering of every glyph and the pair sheet after your last edit. |
| 5 | Compile | `bash scripts/run.sh compile_font.py <source.json> <out_dir>` for each style. Write `fonts.css` from the template. | Both files exist for every style and the build exits zero. |
| 6 | Verify | Run the checks and the Presentation step (below). Fill in `VERIFICATION.md`. | Every row in `SPEC.md` has a recorded result, and every failure is fixed or listed under known limitations. |
| 7 | Deliver and freeze | Save the build in `versions/<Family>_V<n>/`. Write `README.md` from the template. | Every deliverable exists. |

Do not start a phase until the previous phase's exit is met. When a Phase 6 check fails, fix the generator or its parameters, save the repair as a new version folder (the failed one stays), and go back to Phase 5.

## Provenance gate

Ask where the design comes from and record exactly one mode in `PROVENANCE.md` (details in `reference/provenance.md`):

- **Original.** The user's own description, with no reference to an existing font.
- **Open licence.** Starts from a font whose licence allows modification. Record the licence name, version and attribution text. The user supplies the outlines in the source format of `reference/glyph-model.md`; no script imports outlines from a font file.
- **Reference-matched.** Imitates the look of an existing font, from screenshots or specimens.

If the answer fits no mode, ask again. Never pick the mode yourself, unless the user cannot be reached (see below).

Unless the mode is Open licence, never trace, convert or copy outlines from an installed, downloaded or commercial font file, and never make small coordinate changes to such outlines. In Reference-matched mode, draw from the parametric model while looking at the reference images.

In Reference-matched mode, before the seed set, give the user the statement in `reference/provenance.md` word for word, and record it with the date. Never state or imply that the result is lawful, original, or free of third-party rights.

## The four user decisions

Four values in the font are the user's to decide: the licence (`license`), the copyright notice (`copyright`), the embedding permission (`fsType`) and the version (`version`). Ask each one with the questions in `reference/provenance.md`, record the answer in `SPEC.md` and `PROVENANCE.md`, and copy it into the generator.

Never fill one in yourself. Do not choose a licence, do not write a copyright holder the user did not name, and do not pick an `fsType`. `compile_font.py` has no default for any of them and stops when one is missing.

Separately, ask whether each face is cleared for embedding in web pages. The `fsType` value does not answer that question, and the answer does not set `fsType`. If the user marks a face not cleared, deliver no WOFF2 or CSS for it, and say so in the README.

## Seed set

You propose the seed set; the user can change it.

- **Alphabetic:** always `n`, `o`, `H`, `0` and `7`, plus up to three characters the style depends on. If the font lacks one, use its own equivalent: for a capitals-only font, `N` and `O` in place of `n` and `o`. Include `0` and `7` only if the font has digits.
- **Symbols-only:** about five symbols of different kinds: one filled, one outlined, one stroke-only, one diagonal or curved, and one composite of several parts.

## The parametric model

Every glyph is a function of shared parameters (stem weight, x-height, cap height, ascender, descender, contrast, corner and terminal style, slant) plus its own shape rules. The generator is `source/make_font.py` in the delivery folder. It writes the JSON source that `compile_font.py` reads. Start it from `examples/mini-alpha/make_font.py` or `examples/mini-symbols/make_font.py`.

Re-run the generator for every revision. Never edit the JSON source by hand. The source format and the symbols-only rules (symbol box, vertical alignment, Unicode or Private Use Area codepoints, uniform advance) are in `reference/glyph-model.md`.

## Checks

Run these for every style:

```
bash scripts/run.sh verify_structure.py <font.ttf> <font.woff2>
bash scripts/run.sh verify_contents.py <font.ttf> <requirements.json>
bash scripts/run.sh verify_metadata.py <font.ttf> <metadata.json>
bash scripts/run.sh verify_browser.py <font.woff2> <family> <sample> --css fonts.css
```

Each script prints a JSON list of results. Exit 0 means no check failed, exit 1 means a check failed, and exit 2 means the script could not run: fix the cause and run it again. Exit 2 is never a pass. For a symbols-only family, the browser sample is the family's own characters.

Write every result into `VERIFICATION.md` from the template, with every field filled in: the input or action, the expected result, the actual result copied from the output, the check id, and PASS or FAIL. Record the test environment from the preflight output, the OS and the date. A check that does not apply, such as kerning in a monospaced face, is recorded as not applicable with the reason.

Results count only for the files you deliver. After any edit to a glyph, a parameter, the generator, the CSS or a compile setting, run every check again and re-render every specimen you cite.

## Presentation step

1. Write the specimens with `bash scripts/run.sh make_specimen.py <kind> <family> <out.html> <items.json> <font.woff2> ...`: kind `text` (12, 16 and 48 px) and `pairs` (the kerning-pair sheet), or `symbols-grid` for symbols. Render each with `bash scripts/shoot.sh <page.html> <out.png> <width> <height>` into `specimens/`.
2. Read each PNG for stated properties: clipped or missing glyphs, letters that touch, pairs that are closer with kerning on.
3. When a subagent tool exists, dispatch one fresh critic. Give it the specimen image and the brief only: not the generator, the spec or the history. Ask for a summary under 150 words of the faults it sees. Record the summary in `VERIFICATION.md` with what changed because of it. Its findings are advice, never approval.
4. Show the specimens to the user and ask for approval. The look is approved only when the user says so in a message.

## When the user cannot be reached

In a non-interactive run, or when the user does not reply, neither your review nor the critic's is approval. Choose defaults, mark each one Default in `SPEC.md`, and continue through Phase 7 as a **draft**. The first line of `README.md` and the first line of your final report both read `DRAFT: look not approved by the user`. Never write "approved" for something the user has not approved.

The defaults for the four decisions are placeholders that say no decision was made (`reference/provenance.md`):

- `license`: "No licence chosen by the user; see PROVENANCE.md"
- `copyright`: "No copyright holder named by the user; see PROVENANCE.md"
- `fsType`: 2
- `version`: "1.000"

In `PROVENANCE.md`, record the provenance mode the brief describes, marked "Default: the user could not be reached". Mark the four defaults Default in `SPEC.md` and `PROVENANCE.md`, and list them under known limitations in the README. A draft still builds the TTF, WOFF2 and CSS for every face. The "Cleared for embedding in web pages" line in `PROVENANCE.md` reads "not confirmed (DRAFT)". Under its status line, the README says the files are not cleared for use or embedding until the user confirms the licence and the `fsType`.

<!-- layer:start -->
## Evidence and regression

- Evidence tiers, the verification matrix, the independence rules, the stale-evidence rule and the test-record format are in `reference/verification.md`. Follow it in Phases 2, 6 and 7.
- Every requirement row in `SPEC.md` carries an Evidence field naming the check that proves it and the evidence tier that check reaches, as in `reference/spec-and-delivery.md`. A row with no Evidence entry is a question for the user.
- The final report states the evidence tier of each claim. A claim that rests on tier 1 alone is reported as self-review, not as verified.
- Known-good versions, the declared change set and the regression check are in `reference/regression.md`. On every revision after the first, write `change_set.json` before editing any glyph, then run `bash scripts/run.sh regress.py <old.ttf> <new.ttf> <change_set.json>` for each style that has an earlier known-good version.
<!-- layer:end -->

## Deliverables (all required)

1. `SPEC.md`, filled in
2. `PROVENANCE.md`
3. `source/`, with the generator and its parameters
4. `versions/`, with every revision, including failed ones
5. A `.ttf` and a `.woff2` for each style, and `fonts.css`
6. `specimens/`, with the rendered images and the kerning-pair sheet
7. `VERIFICATION.md`
8. `README.md`, with the status line, file list, known limitations and how to rebuild. A family with Private Use Area characters includes the section on what the symbols mean to screen readers.

## Common mistakes

| Mistake | Fix |
|---|---|
| Writing a licence or copyright holder into the `name` table | Ask the user. Unreachable: use the placeholder defaults above. |
| Setting `fsType` 0 because the font is meant for the web | `fsType` is the user's choice. The unreachable default is 2. |
| Delivering your own design choices as final | Get approval in a message, or label the run DRAFT. |
| Dropping characters from the set (such as punctuation) | The character set is the user's. Ask, and list it in full in `SPEC.md`. |
| Results only in terminal output or the report | Write `VERIFICATION.md` from the template. |
| Overwriting the last build | Save each build in `versions/`; never overwrite a version folder. |
| A screenshot or specimen older than the delivered font | Re-run the checks and re-render after the last build. |
| No kerning-pair sheet, or kerning silently skipped | Render `pairs`. Without pairs, record kerning as not applicable with the reason. |
| No README or no stand-alone `fonts.css` | Both are deliverables. |
| Private Use Area symbols with no note on meaning | Add the README section from the template. |
| x-height and cap height in a symbols-only font | Declare a symbol box and vertical alignment instead. |

## Rationalizations

| Excuse | Reality |
|---|---|
| "The licence is flagged in my summary, so choosing it myself is fine" | The user chooses it. Ask, or write the placeholder default. |
| "fsType 0 is OK for print and web" | What the file should allow is the user's decision. |
| "The user isn't here, so my choices are final" | Your review is not approval. Ship a labelled DRAFT. |
| "All checks pass" | A count is not a record. Write each result with its expected and actual values. |
| "The screenshot exists" | It shows the build it was taken from. Re-render after the last build. |
| "Spacing judged by eye" | That is self-review. Render the pair sheet, run the critic, ask the user. |

## Red flags

- You are about to write a licence, copyright holder, `fsType` or version the user did not give you.
- You are about to write "approved", "final" or "done" and the user has not said so in a message.
- A specimen or screenshot you cite is older than the font file it shows.
- A check result exists only in terminal output.
- A build is about to replace an earlier one outside `versions/`.
- A deliverable from the list above does not exist yet.
