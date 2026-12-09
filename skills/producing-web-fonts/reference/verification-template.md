## Test record (VERIFICATION.md)

Every requirement gets one block with all six fields. A block that says only PASS is not accepted.

```markdown
# <Family> verification

**Build under test:** <Family>_V<n>
**Known-good version:** <Family>_V<n> | none (a required check failed)

## Files checked (SHA-256)
- <Family>-Regular.ttf: <hash>
- <Family>-Regular.woff2: <hash>

## Test environment
- Date:
- Operating system and version:
- Browser and version: Google Chrome <version>, headless
- Tools and versions: uv <v>, fonttools <v>, brotli <v>, opentype-sanitizer <v>, pillow <v> (FreeType), numpy <v>, hb-view <v> (only if preflight.sh found it)
  (copy these from the output of preflight.sh)

## Results

### R4. Every character in the character set is mapped
- Input or action: `bash scripts/run.sh verify_contents.py <Family>-Regular.ttf requirements.json`
- Expected: cmap maps all <n> required codepoints
- Actual: <the check's actual text, copied>
- Check id: `cmap-coverage`
- Evidence tier: 4 (known reference)
- Result: PASS | FAIL

### R12. The user approves the look
- Input or action: specimens/<file>.png shown to the user on <date>
- Expected: the user approves in a message
- Actual: "<the user's words>" (<date>) | no reply: DRAFT
- Check id: manual: the user's approval message
- Evidence tier: user approval
- Result: PASS | FAIL | NOT APPROVED (DRAFT)

## Not applicable
- <category or requirement>: <reason>

## Regression (from V2 on)
- Compared: <Family>_V<old> against <Family>_V<new>, style <style>
- Change set: versions/<Family>_V<new>/change_set.json, written before the revision; extended after the check: no | yes, by the user's message of <date>
- Result per check id, with every offending glyph and its old and new values

## Fresh critic
- Input: <specimen image> and the brief only
- Summary (under 150 words): <copied>
- What changed because of it: <changes, or none>. This is advice, not approval.

## Scope
- Checked: <what the results above cover, at the tiers they reached>
- Self-review only: <requirements that reached only tier 1>
- Not checked: hinting; print output; scripts other than those listed in SPEC.md; <anything else not run>
- This record does not claim that the font is bug-free, hinted, complete for any script not listed in SPEC.md, or cleared for any use.
```

