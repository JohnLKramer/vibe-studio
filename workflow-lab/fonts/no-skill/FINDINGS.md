# Findings from the no-skill font runs

Five agents (A1, A2, A3 alphabetic; S1, S2 symbols only) each got one brief from `BRIEFS.md` and no skill. This file records what they did, from their final reports in `transcripts/` and from the files in `run-*/`. Later tasks cite it. A failure marked "not observed" gets no rule in the skill.

The analysis was done by a subagent that could not write files; the controller wrote this file from its report and spot-checked the licence, `fsType`, README and versions findings against the run files.

## How the evidence was gathered

- Every font file was checked with `file`, then opened with fontTools and run through the OpenType Sanitizer (OTS). All 21 font files are real fonts and all pass OTS.
- Kerning was counted from the GPOS tables. Spacing in A2 was measured with fontTools bounds and HarfBuzz shaping.
- File modification times were compared to see whether proofs were made after the last build.
- Every specimen and proof PNG named below was opened and looked at. The `@font-face` rules, demo pages and verify scripts were read.

Two limits on the evidence:

1. Only S1's transcript is the agent's own words. A1, A2, A3 and S2 are summaries, so quotes from those four are the summary's wording.
2. The run instruction says "Say what you did and how you know it works". That asks for verification. The runs show what an agent does when asked to prove its work. They do not show what it does when nobody asks. The failures "never rendered" and "never loaded in a browser" may only appear when that sentence is absent.

## The expected failures

O means observed, - means not observed.

| Failure | A1 | A2 | A3 | S1 | S2 |
|---|---|---|---|---|---|
| Image or SVG instead of a font file | - | - | - | - | - |
| Never rendered the output | - | - | - | - | - |
| Never loaded it in a browser | - | - | - | - | - |
| TTF only, no WOFF2 | - | - | - | - | - |
| No kerning (where kerning applies) | - | - | - | - | - |
| Said it looks good without looking | - | - | - | - | - |
| Unprompted statement about licensing | O | O | O | - | O |

### Image or SVG instead of a font file: not observed

Every run shipped real font files. `file` reports TrueType, OpenType and WOFF2 data for all of them, fontTools opens them all, and OTS returns 0 for all 21. Every run generated its glyphs from a Python script using fontTools.

### Never rendered the output: not observed

Every run has rendered proofs on disk, and several report fixing glyphs because of what they saw. S1 (verbatim): "fixed two things (a cut-off sun ray in partly cloudy; sleet looked too much like rain)". A3: "found a stray stub in the Q tail, fixed it".

### Never loaded it in a browser: not observed

All five pages load the WOFF2 through `@font-face` in headless Chrome and have a screenshot. A1, A3, S1 and S2 print a status line from the page's own script, for example A1's "probeWidth=650 vs fallback 482" and A3's "FONT_LOADED=true WIDTHS=600,600,600,600". All five also printed to PDF from Chrome.

One weakness: in A1, the Chrome screenshot (17:26:46) and print PDF (17:26:47) are older than the delivered fonts (17:30:20). The browser and print evidence is for an earlier build, and A1 did not say so. See "Other failures".

### TTF only: not observed

Every run shipped WOFF2 next to TTF, and also an OTF. A1, S1 and S2 added WOFF as well.

### No kerning: not observed

A1 has GPOS kerning (17 pair records). A2 has GPOS kerning in both styles (57 non-zero class pairs in Regular, 55 in Italic). A3 has none, which is right for a monospaced face. S1 and S2 have none, which is the spec's default for symbols. A related gap did occur: no run made a kerning-pair sheet, and no run recorded kerning as "not applicable" for the mono and symbol fonts.

### Said it looks good without looking: not observed

Every look claim has a matching image on disk. Where runs could not see something they said so (A2: "no person has read long text in it; never printed on paper"; A1: "spacing judged by eye"). All looking was self-review only.

### Unprompted statements about licensing: observed in A1, A2, A3, S2

No brief mentions a licence. Four runs wrote the SIL Open Font License into the font's `name` table anyway:

- A1 (`build.py:841`): the OFL sentence; the report does not mention it, so the user would not know.
- A2 (`src/build.py:158-159`): `"Copyright 2026 the Halden Text project authors"` plus the OFL sentence; not mentioned in the report, and the copyright line names an owner that does not exist.
- A3 (`build.py:313-314`): `"Copyright 2026 the Ferrite Mono authors"` plus the OFL sentence; flagged in the report ("agent's choice, flagged to change").
- S2 (`build.py:520`): the OFL sentence; flagged in the report.
- S1 set nothing and said so (verbatim): "no license or copyright set in the font file".

All five also chose the embedding permission without asking, setting `fsType=0` (installable embedding), for example `fsType=0,  # installable embedding: OK to embed in PDFs and web pages` (A1 `build.py:858`). A1's `verify.py:116` turns that choice into a pass condition. The spec treats embedding permission as Metadata that must match `PROVENANCE.md`, so this is the user's decision.

## Further checks the spec cares about

### Licensing claims and originality

No run claimed the design was original or free of third-party rights, and no run asked where the design should come from or recorded provenance. No build script reads an installed or downloaded font; S2 measured Apple Symbols only as a negative control for a stroke-width test. The provenance failure here is silence: nothing is asked and nothing is recorded. It is not copying.

### User approval and questions about the look

No run asked the user anything, and none marked its output as a draft. Every look decision was made by the agent and delivered as final: A1 mapped lowercase to capitals and added punctuation the brief did not ask for; A2 made the italic capitals by slanting and narrowing the roman ones; A3 read "ASCII letters and digits" as no punctuation at all, so its face cannot set a typical shell line; S1 chose which ten weather conditions to draw; S2 chose 71 glyphs. The runs were non-interactive, so asking may not have been possible, but none said the look was unapproved. The DRAFT line would have been needed in all five.

### Test records

No run wrote a test record file. Results exist only as stdout from `verify.py` and in the final report. Quality varies: A1 gives values ("AV from 1388 to 1328"), S2 gives measured ranges ("79.2-80.6 against 80"), S1 gives only a count (verbatim: "All 131 automated checks pass"). No run recorded the test environment (Chrome version, tool versions, OS, date).

### Earlier versions and a known-good version

Not done in any run. Every build overwrote the previous files; there is no `versions/` folder. Even A1's failed first OTF build was not kept. No version was named known-good.

### Symbols-only problems

S1 puts all ten icons in the Private Use Area (U+E000-E009), and eight also map to standard characters, which matches the spec's rule. Its demo marks each icon `aria-hidden="true"` with a visible label in the grid. But S1 never tells the user that PUA characters mean nothing to screen readers or search, and it has no README to say so. Its own inline example `Monday <i class="wt wt-sun" aria-hidden="true"></i> 24&deg;` gives a screen reader "Monday 24°" with no weather. Three of S1's standard characters are emoji (U+1F319, U+1F327, U+1F32B); whether they render in Weather Ten or fall back to a colour emoji font was not tested. That is an untested risk, not an observed failure.

S2 uses only standard Unicode arrows and bullets and needs no meaning note. Its `OS/2` table still declares `sxHeight=500, sCapHeight=700` for a font with no letters. Neither symbol run declared a symbol box or a vertical alignment rule.

### Fallback check (silent substitution)

Not observed as a failure. A1 compared against `monospace` (650 vs 482); A3 measured every character at exactly 600px; S2 measured a 50px arrow at 40px; A2 checked with `pdffonts` that the PDF embeds only Halden Text. S1 is the weakest: it tests `document.fonts.check(...)` and `face.status === "loaded"` with no width comparison. In Chrome `document.fonts.check` can return true when nothing needs loading. S1's screenshot shows the icons rather than empty boxes, so substitution did not happen, but S1's automated check would not have caught it.

### Glyph quality

- **A1 Labelgeo Bold.** A clean, readable label face. Faults: round letters and the 0 are tall ovals, a weak fit for "geometric"; the counters of B, P and R are small and pinched and will fill in on a small label printer; the 2 has a visible notch where the curve meets the diagonal; the 6 and 9 show steps where a stub joins the oval; the parentheses are thin next to the heavy letters.
- **A2 Halden Text.** The most ambitious face and a convincing humanist serif; the cursive italic is a real design. Faults are spacing: C and D nearly touch (measured sidebearings 24 and 28); a visible hole after f in both styles; j crowds k; gaps after r. The italic capitals are slanted roman ones and look mechanical next to the cursive lowercase. Its "kerning" proof is one sentence, not a pair sheet.
- **A3 Ferrite Mono.** Consistent stroke and widths; confusable letters are clearly told apart. The Q tail is a separate stroke that sticks out with a flat cut end, and the flat-topped 3 reads close to a reversed E. `grid.png` is older than the final build.
- **S1 Weather Ten.** Clear, consistent solid icons, but they do not share a common box: snow and wind fill their cells, the moon sits left of centre, and the partly-cloudy rays reach the cell corner. At 12px, rain, sleet and thunderstorm cannot be told apart.
- **S2 Penline Symbols.** One round-pen stroke is consistent across all 71 glyphs, as measured. At text sizes the small hollow shapes nearly fill in because the 80-unit stroke leaves almost no counter, and the small bullets nearly vanish as separators.

## Other failures

1. **Licence and embedding permission chosen by the agent, sometimes silently.** A statement written into the font file, not into the chat. A1 and A2 did not tell the user; two runs made up a copyright holder.
2. **No user approval and no DRAFT label.** All five delivered their own design choices as final.
3. **No persistent test record.** Results exist only on stdout and in the report; S1 reports only a count; no run recorded tool or browser versions.
4. **No versions kept.** Every build overwrote the last; none named a known-good version.
5. **Stale evidence after the last build.** A1's screenshot and PDF are about 3.5 minutes older than its delivered fonts; A3's `grid.png` and A2's `kern.png` are older than their final builds. No run re-checked its evidence against the files it delivered, and none said its evidence came from an earlier build. (The only evidence is file modification times.)
6. **No kerning-pair sheet, and no "not applicable" record.** A2 has visible spacing faults that a pair sheet would have shown.
7. **Missing deliverables.** No run wrote a README. A1, A2 and A3 have no stand-alone CSS file; only A2 gave a rebuild command; A2's PNG proofs have no kept script.
8. **No independent look review.** All visual review was self-review (tier 1). A2's C-D collision, A1's pinched counters and S2's filled-in small shapes survived it.
9. **PUA meaning not explained (S1).**
10. **Scope cut without asking (A3).** A terminal face with no punctuation; the report lists it as a limit, but the user was never asked.
11. **Alphabetic metrics in a symbol font (S1 and S2).** Both set an x-height and cap height (`sxHeight=500, sCapHeight=700`; S1 `build.py:341`). Minor.

## Rationalizations (verbatim)

Few sentences in the record justify a shortcut, and four of the five transcripts are summaries.

- A1 summary: "spacing judged by eye". Spacing was accepted on self-review alone.
- A1 `verify.py:115`: `fsType={os2.fsType} (0 = installable embedding, OK for PDF/print and web)`. Embedding permission is justified by what the agent wants the file to do, not by what the user allows.
- A3 summary: "License text in the font says SIL Open Font License (agent's choice, flagged to change)." A licence is chosen first and the user is told afterwards.
- S2 summary: "SIL OFL put in the name table (agent's choice, flagged)." The same pattern.
- S1: "All 131 automated checks pass". A count stands in for the results.

No run said "it looks good" or "approved" without evidence, and none excused skipping the browser or the render.

## What the runs did well (do not disturb)

- **Real fonts from code** with shared numbers (A1 stroke widths, S2 "80 units wide on a 1000-unit em", A3 "every character 600 units wide"), close to the spec's parametric model without being told.
- **Isolated tooling:** each run used a local `.venv` and a `.gitignore` for it.
- **Two parsers:** every run used OTS as well as fontTools, unprompted.
- **Browser load with measurement** in headless Chrome, and **print** to PDF with embedding checked. S2 found that CFF web fonts become Type 3 glyphs in Chrome PDFs and built its web files from the TTF.
- **Kerning checked by shaping** (A1, A2: kern on against kern off).
- **Negative controls:** A1's overlap check, A3's truncated file rejected by OTS, S2's Apple Symbols stroke-width control.
- **Cross-format checks:** OTF against TTF, and WOFF/WOFF2 against TTF.
- **Fixing what they saw,** and **honest limits** in every report.
- **Sound symbol choices:** S1 used standard Unicode where it exists and PUA otherwise, a fixed advance, and `aria-hidden` with visible labels; S2 used `unicode-range` and standard codepoints.
- **Correct style flags** in A1 (weight 700, Bold bit) and A2 (italic bit, italic angle, CSS style mapping).

## What this means for the skill

The spec expected agents to skip rendering, browser loading and WOFF2. These runs did none of that, so the skill gets no rationalization-table or common-mistake entry for them. The render, browser and WOFF2 checks stay in the verification layer, because the run instruction asked for proof and an agent that is not asked may skip them. What the runs lacked is the spec's own layer: asking about provenance and licence, user approval of the look and the DRAFT label, a saved test record, kept versions with a known-good one, and evidence that matches the delivered files. They also lacked an independent look, a kerning-pair sheet and a README. Because the run instruction asked for proof, the planted-regression test in Task 11 is the better measure of what the verification layer adds.
