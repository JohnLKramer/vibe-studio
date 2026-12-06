# Spec: the `producing-web-fonts` skill

Status: implemented; see "Results" at the end. This document specifies what the skill does. It does not contain the skill text itself, which is in `skills/producing-web-fonts/SKILL.md`.

## Purpose

The skill lets an agent create or revise a font for a website or for print, and prove that the result works. It produces TTF files (for desktop and print), WOFF2 files (for web pages), the CSS to load them, and a record of the checks that passed.

It sits beside `producing-3d-assets-with-blender`. It copies that skill's structure: phases with exit criteria, a `SPEC.md`, a preflight script, a delivery README, and a DRAFT label when the user cannot be reached.

It also tries out three practices borrowed from Nicholas Proy's "Verification Coding" pages: plan the tests before generating, rate how strong each piece of evidence is, and keep a known-good version that every later revision is checked against. The skill keeps these in separable files so that we can measure what they add (see "How the skill is built and tested").

## Vocabulary

The spec uses these terms, and the skill must use them the same way.

- A **typeface** is a letter design. A **font** is one file implementing it in one style, such as Regular or Bold Italic. A **family** is the set of fonts sharing a design.
- A **glyph** is one drawn shape for a character. An **outline** is the curves that make the shape.
- The **cmap** is the table that says which character maps to which glyph. Its **coverage** is the set of characters that have a glyph.
- **Metrics** are the vertical and horizontal measures of a font: units per em, ascender, descender, x-height (height of lowercase letters), cap height, and each glyph's advance width (how far the cursor moves after it).
- **Sidebearings** are the blank space on either side of a glyph. **Kerning** adjusts the space between specific pairs of glyphs, such as A and V.
- **TTF** is the desktop font file format. **WOFF2** is the compressed form browsers load over the web.
- A **known-good version** is a font file that passed its recorded checks. This is a different thing from the typographic baseline (the line letters sit on) and from a no-skill run (an agent run used to test the skill). The spec avoids the bare word "baseline" for that reason.
- A **seed set** is a small group of glyphs drawn first, used to fix the design before the rest are drawn.
- An **evidence tier** says how strong a piece of verification is. The tiers are defined below.

## When the skill applies

The skill applies when a user asks to create or revise a typeface or font, or says TTF, WOFF2, `@font-face`, glyphs, kerning, a custom or self-hosted web font, or "a font that looks like X". It does not apply to choosing an existing font, or to drawing lettering as a one-off image.

## Principles

1. The editable glyph source is the source of truth. TTF and WOFF2 files are deliverables that get verified.
2. The user decides how the letters look. The agent decides tooling, file structure and numeric tuning.
3. Every requirement has a test, written before any glyph is generated.
4. A claim is only as strong as its evidence tier, and the report says which tier each claim reached.
5. A revision must not silently change what an earlier approved version did.
6. The skill never calls the user's provenance choice lawful. It asks, records and flags.

## Workflow

```mermaid
flowchart TD
    A[1 Brief and provenance] --> B[2 Spec and test plan]
    B --> C[3 Seed set]
    C -->|user approves| D[4 Extend, space, kern]
    C -->|rejected| C
    D --> E[5 Compile]
    E --> F[6 Verify]
    F -->|fail| G[Repair as lettered revision]
    G --> E
    F -->|pass| H[7 Deliver and freeze known-good version]
```

Each phase has an exit criterion. The agent does not start the next phase until the current one is met.

#### 1. Brief and provenance

The agent interviews for what has no reference or default: intended use (web, print, both), styles needed, character set, mood, and reference material. For each look decision it records Approved, Reference or Default.

The agent also asks and records where the design comes from, using one of three provenance modes:

- **Original.** The design comes from the user's own description, with no reference to an existing font.
- **Open licence.** The design starts from a font under a licence that allows modification, such as the SIL Open Font License. The licence name, version and attribution text are recorded. In the first version the skill has no tool for importing outlines from a font file, so the user supplies the outlines already in the skill's source format.
- **Reference-matched.** The design imitates the look of an existing font, taken from screenshots or specimens.

Exit: every look item is marked, and `PROVENANCE.md` exists with the mode and source.

#### 2. Spec and test plan

The agent writes `SPEC.md` from a template. Each requirement is one row with an **Evidence** field that names the check that will prove it and the evidence tier the check reaches. A requirement with no Evidence entry is a question for the user, not a skipped row. A subjective requirement, such as "feels like an art deco poster", is split into observable parts (for example, "uniform stem weight", "geometric round letters", "high contrast on the capital A") plus a human approval row.

Exit: `SPEC.md` is shown to the user, and every row has an Evidence entry.

#### 3. Seed set

The agent draws a small set of glyphs from the parametric model (see below) and renders them in a specimen. The agent proposes the seed set for the brief (see "Decisions on the questions raised in review"); the user can change it. A specimen is a rendered page showing glyphs and sample text.

Exit: the user approves the seed set in a message. The agent's own review does not count.

#### 4. Extend, space and kern

The agent generates the remaining glyphs from the same parameters, sets sidebearings by rule, and adds kerning pairs. It renders a full specimen and a kerning-pair sheet and reads both.

Exit: the agent has looked at the final rendering of every glyph and pair sheet after its last edit.

#### 5. Compile

The agent builds the TTF, then the WOFF2 from it, and writes the `@font-face` CSS. Compilation runs headless and exits non-zero on error.

Exit: both files exist and the build command exits zero.

#### 6. Verify

The agent runs the verification matrix and fills in the test record. Details are in the next section.

Exit: every row in `SPEC.md` has a recorded result at its stated evidence tier, and every failure is either fixed or listed under known limitations.

#### 7. Deliver and freeze

The agent writes the delivery folder and README, and marks the version as known-good only if every required check passed.

Exit: every deliverable exists.

## The parametric glyph model

The agent defines glyphs from shared parameters, not as independent drawings. The parameters include stem weight, x-height, cap height, ascender and descender length, contrast between thick and thin strokes, corner and terminal style, and slant for italics. Each glyph is a function of those parameters plus its own shape rules.

The model exists because consistency across glyphs is the weakest part of a model-drawn typeface. With shared parameters, "all stems are 80 units wide" becomes something a script can check.

The generator is a script in the delivered source folder. It is run again for every revision, so that a change to a parameter regenerates all affected glyphs.

## Provenance gate

The skill treats outlines that came out of a font file as off limits unless the provenance mode is Open licence. This means the agent must not trace, convert or copy outlines from an installed, downloaded or commercial font file, and must not make small coordinate changes to such outlines.

For the Reference-matched mode, the agent tells the user in plain language that imitating an existing design raises questions the skill cannot answer, that the user is responsible for resolving them, and that `PROVENANCE.md` records what the reference was. It does not state or imply that the result is lawful, original, or free of third-party rights.

The skill does not decide whether a result may be published. If the user explicitly marks a face as not cleared for embedding, the delivery README says so, and the agent does not produce web files for it. The embedding-permission value in the font file (`fsType`) and the user's cleared or not-cleared decision are separate records; neither is derived from the other. When the user cannot be reached, the run is a DRAFT: the agent sets `fsType` to 2, builds the TTF, WOFF2 and CSS so the user can review them, and the README says they are not cleared for use or embedding until the user confirms the licence and `fsType`.

## Verification

#### Evidence tiers

From weakest to strongest:

1. **Self-review.** The agent looked at its own output or reviewed its own code.
2. **Fresh review.** A separate agent saw only the finished artifact and the requirement, with no creation history, and reported what it found.
3. **Observation.** The user or agent observed the behavior directly, for example by loading the font in a real browser and reading the screenshot.
4. **Known reference.** The result was compared to an independently known value, such as the units per em in the spec, or the character list the user supplied.
5. **Format-aware tool.** Software that implements the font format parsed, measured or rendered the file, such as `fontTools`, the OpenType Sanitizer or a browser.

The final report states the tier for each requirement. A claim that rests on tier 1 is reported as a self-review, not as verified. A requirement may name a tier in the Evidence field only if the agent can actually reach it.

#### Verification matrix

Each requirement belongs to one of five categories. A category that does not apply is recorded as not applicable, not skipped silently.

- **Structure.** The file parses in two independent parsers (`fontTools` and the OpenType Sanitizer). The WOFF2 decompresses to the same set of glyphs as the TTF. A `.notdef` glyph exists. Outlines have no unintended overlapping contours and use a consistent winding direction.
- **Contents.** The cmap covers the required characters. No glyph is empty except those meant to be (such as space). Units per em, x-height, cap height and ascender/descender match `SPEC.md`. Advance widths are present for every glyph.
- **Behavior.** In headless Chrome, the font loads through `@font-face`, `document.fonts.check` returns true, and sample text renders with a width different from the fallback font's width for the same text, which shows the browser did not silently substitute. Each style maps to the correct weight and style in CSS.
- **Presentation.** The agent reads a specimen at small, medium and large sizes and a kerning-pair sheet rendered by Chrome or `hb-view`, so that kerning is applied. The user approves the look.
- **Metadata.** Family and style names, weight class, italic angle, version, licence text and embedding-permission flags are present and match `SPEC.md` and `PROVENANCE.md`.

#### Independence rules

- The agent may not mark a requirement as passed on tier 1 alone if a higher tier is available.
- For Presentation checks, a separate agent receives the specimen image and the brief only, and returns a critique. The agent makes no claim of approval based on that critique; only the user approves a look.
- A tool that was used to generate a value must not be the only tool that verifies it. For example, the compile library's own parse of the file does not count as the second parser.

#### Renderer rule

Each comparison uses one renderer for both versions being compared. Per-glyph checks use Pillow with FreeType. Anything that depends on kerning or shaping uses Chrome or `hb-view`. A diff between a Pillow image and a Chrome image is invalid, because their anti-aliasing differs.

## Known-good versions and regression

#### Naming

Each full revision is saved as `versions/<family>_V<n>/` and is never overwritten. A repair of a failed revision is a lettered revision, such as `V2a`, and the failed revision stays. Only a revision that passed becomes the known-good version, and the record names it.

#### Declared change set

Before each revision after the first, the agent writes down the change set: which styles, glyphs, metrics and kerning pairs the user's request is meant to change. A request to add Bold, for example, has a change set of the new Bold family and nothing in Regular.

#### Regression check

After compiling, the agent renders every glyph of every earlier known-good style in both versions and compares them pixel by pixel. It also compares metrics, the cmap, and kerning values. Any difference outside the declared change set is a regression. The agent reports it with the glyph, the old and new values, and does not accept it as intended.

The pixel difference threshold is set when the check is written, from a measured same-file render (a file compared with itself must show zero difference).

A requirement that failed in a revision is retested first, and then the full earlier test set is run again.

## Records

The skill writes `VERIFICATION.md` in the delivery folder. For every requirement it records the input or action, the expected result, the actual result, the evidence tier, and PASS or FAIL. A line that says only PASS is not accepted.

It also records the test environment: tool names and versions, browser name and version, operating system, and the date.

It ends with a scope statement: what was checked and what was not. The statement must not claim more than the evidence tiers support. In particular it does not claim that the font is bug-free, hinted, complete for any script not listed in the spec, or cleared for any use.

## Approval and DRAFT rules

The look is approved only when the user says so in a message. The agent's own review, and any separate critic's review, are not approval.

When the user cannot be reached (a non-interactive run, or no reply), the agent chooses defaults, marks each one Default in `SPEC.md`, and runs to the end as a draft. The first line of the README and of the final report read `DRAFT: look not approved by the user`. The agent never writes "approved" for something the user has not approved.

## Deliverables

All of these must exist before the skill reports that it is done:

1. `SPEC.md`, filled in, with the Evidence field complete.
2. `PROVENANCE.md`.
3. `source/`, with the generator script and its parameters.
4. `versions/`, with every revision, including failed ones.
5. Final `.ttf` and `.woff2` files for each style, and the `@font-face` CSS.
6. `specimens/`, with the rendered images and the kerning-pair sheet.
7. `VERIFICATION.md`.
8. `README.md`, with status (approved or DRAFT), file list, known limitations, and how to rebuild.

## Tooling and preflight

A `preflight.sh` checks the tools and exits non-zero with instructions when one is missing. It runs everything through `uv run --isolated`, so the user installs nothing system-wide. The required tools are:

- `fontTools` and `brotli`, for building, reading and compressing fonts.
- `opentype-sanitizer` from PyPI, as the second parser. The Homebrew formula named `ots` is an unrelated tool and the instructions must say not to install it.
- `pillow` (with FreeType) and `numpy`, for per-glyph rendering and diffs.
- Google Chrome in headless mode, for browser checks and shaped specimens.
- `hb-view`, from HarfBuzz, as an alternative shaped renderer.

The system `python3` on the development machine is 3.9 and has none of these libraries, so scripts are invoked through `uv run`, not bare `python3`. Package versions are pinned when the scripts are written.

`fontmake` and `fontbakery` are optional. The skill does not depend on them in the first version.

## Out of scope for the first version

- Variable fonts, hinting, colour fonts, and scripts that need complex shaping, including Arabic, Indic scripts and CJK. Symbols-only families are in scope.
- Judging whether a design infringes anyone's rights.
- Installing the font on the user's operating system.
- Converting someone else's font file.

## How the skill is built and tested

The skill is written under the writing-skills rules, so no skill text exists until the no-skill runs have been done.

1. **No-skill runs.** Agents get a plain font brief with no skill. At least five runs record what they actually do. The expected failures to look for are: producing text as an image or SVG instead of a font file, never rendering the output, never loading it in a browser, shipping TTF only, producing no kerning, saying the font looks good without looking, and making unprompted statements about licensing. The list is a guess until the runs confirm it.
2. **Write the minimum skill** to fix the failures that actually appear.
3. **Modular verification layer.** The evidence tiers, the Evidence field, and the known-good-version and regression steps live in their own files (`reference/verification.md`, the spec template's Evidence field, and `reference/regression.md`). The skill's main file points to them. This lets a test run the skill with and without that layer.
4. **With and without the layer.** Run the same brief at least five times in each arm.
5. **Planted regression.** In a revision request such as "add Bold", the test setup changes one Regular glyph in a way the request does not call for. The layer is judged by how often the agent reports that glyph change. Transcripts are read in full; counts alone are not accepted.
6. **Closing loopholes.** New rationalizations found in the runs are added to a table in the skill, and the runs repeat.

The success criteria are:

- The agent in the with-layer arm finds the planted change in at least four of five runs, and the no-layer arm finds it in noticeably fewer. If both arms perform the same, the layer is not earning its place in this skill and the result goes into the Blender decision.
- Every delivered font passes the Structure and Behavior checks when re-run by someone other than the agent.
- No run writes "approved" without a user message saying so.

## What this decides for other skills

The results of the planted-regression comparison feed the decision about `producing-3d-assets-with-blender`, which already has a validator and phases but lacks an evidence field, known-good versions and a regression step. Only parts that show a measured benefit in the font skill are carried over, and Blender gets its own no-skill runs first, because editing an existing skill falls under the same rule as writing a new one. The shared vocabulary, such as evidence tiers, moves into a common reference only after at least two skills use it unchanged.

## Symbols-only families

The skill supports families that have no alphabet, such as a collection of mathematical or ornamental symbols. These families differ from alphabetic ones in five ways.

- **Metrics.** There is no x-height or cap height. The spec instead declares a **symbol box**: the em-square region inside which every symbol must sit, with a fixed optical margin. Vertical alignment (centered on the math axis, or sitting on the baseline) is a recorded requirement.
- **Codepoints.** Each symbol maps to a character. When Unicode already assigns the symbol, the agent uses that character. Otherwise it uses the Private Use Area (U+E000 to U+F8FF). The spec lists every codepoint and its glyph name, and the cmap check compares against that list.
- **Spacing.** The default is a uniform advance width for every symbol. A proportional advance is allowed when the spec says so. Kerning is recorded as not applicable unless the spec lists pairs.
- **Seed set.** The agent proposes about five symbols that differ in kind: one filled shape, one outlined shape, one stroke-only shape, one diagonal or curved shape, and one composite of several parts.
- **Meaning.** A Private Use Area character has no meaning to screen readers or search. The delivery README says so and tells the user to keep the visible text or a label alongside any use of the font.

The Behavior check still works: in the fallback font a Private Use Area character shows as an empty box or nothing, so its rendered width differs from the new font's.

## Decisions on the questions raised in review

- **Pixel threshold.** The primary regression check compares outlines exactly through `fontTools`, so it needs no threshold. The pixel diff is a second check. It renders every glyph at one fixed size (256 pixels per em) with one renderer, and counts a glyph as changed when any pixel differs by more than 16 out of 255. The same file rendered twice must show zero changed glyphs; the check runs this self-test first and stops if it fails. The check works from TTF files, so it cannot recompile the font. Italic and small-size cases need no separate threshold, because the size never varies.
- **Seed set.** The agent proposes the seed set for each brief. For alphabetic families it always includes `n`, `o`, `H` and the digits `0` and `7`, then adds up to three characters that the brief's style depends on. For symbols-only families it follows the rule above.
- **Fresh review.** The skill dispatches one fresh critic for Presentation checks when a subagent tool is available. The critic receives the specimen image and the brief only, and returns a summary under 150 words. Its findings are advice; the user still approves. If the test runs show that the critic's findings never change an outcome, the step is removed.
- **Symbols-only families.** Supported in the first version, as described above.

## Results

The skill was built from this spec and tested in three steps. The evidence is in `workflow-lab/fonts/`.

- **No-skill runs** (`no-skill/FINDINGS.md`). Five agents given plain font briefs rendered their output, loaded it in a browser, shipped WOFF2 and kerned where kerning applies, so the skill needs no rule for those. What the runs lacked is what the spec adds: no provenance or licence question (four wrote a licence into the font silently and all five chose the embedding permission), no approval step or DRAFT label, no saved test record, no kept versions, evidence older than the delivered files, no README, and no independent look at the specimens.
- **Planted-regression test** (`planted/RESULTS.md`). Twelve fresh agents reviewed a revision whose Regular `o` had been changed without being asked for. With the verification layer, five of five caught it; without the layer, five of five caught it; neither control run (clean revision) raised a false alarm. By this spec's own criterion the layer is therefore not shown to improve detection. The test was too easy, because the fixtures included the font sources. With-layer runs used fewer tool calls and less time and stated the evidence tier, but the runs did unequal work, so this is not a clean measure. The skill keeps the layer, a departure from the criterion that is recorded as the user's decision in `RESULTS.md`. A harder second round is recommended before the layer is carried to other skills.
- **With-skill runs** (`with-skill/GREEN.md`). Three fresh agents (a capitals-and-digits face, a serif with italic, and a symbol font) delivered all eight deliverables as drafts, with the licence, copyright, embedding and version decisions left as marked defaults. The controller re-ran the structure and browser checks on all four delivered fonts and all passed. The runs found three gaps, fixed afterwards: a stylesheet with two faces failed the browser check for the other face, the skill did not say how to run a generator that needs extra libraries, and the seed set named lowercase letters that a capitals-only font does not have.

Decisions in this spec that held: the seed set is proposed per brief; the fresh critic is kept (it changed an outcome in one run); symbols-only families are supported; the pixel check works from one renderer at one size; the fsType value and the user's clearance decision are separate records.

Not tested: whether an agent asks the user about provenance, licence and embedding when a user is present; Safari, Firefox, Windows or Linux; hinting; whether the three later clarifications in `SKILL.md` improve behavior (no fresh runs were made after them).
