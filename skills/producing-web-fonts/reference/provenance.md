# Provenance

Provenance is where a design comes from. The agent asks the user about it in the brief phase, records the answer in `PROVENANCE.md`, and flags what the user must resolve. The skill never calls the user's choice lawful. It asks, records and flags. The `PROVENANCE.md` template is in `spec-and-delivery.md`.

## The three modes

Every design has exactly one provenance mode.

- **Original.** The design comes from the user's own description, with no reference to an existing font. `PROVENANCE.md` records the user's description and the user's statement that no existing font was used as a reference.
- **Open licence.** The design starts from a font under a licence that allows modification, such as the SIL Open Font License. `PROVENANCE.md` records the source font's name, where it was obtained, the licence name and version, the source font's copyright notice, and any reserved font names the licence lists. A copy of the licence text goes into the delivery folder.

  The skill records the licence name, its version and the attribution text. It has no tool for importing outlines from a font file. The user supplies the outlines already in the source format described in `glyph-model.md`.
- **Reference-matched.** The design imitates the look of an existing font, taken from screenshots or specimens. `PROVENANCE.md` records what the reference was: the font's name and maker if known, the reference images (kept in the delivery folder), where they came from, and which features are being matched.

If the user's answer does not fit one mode, the agent asks again. It does not pick a mode for the user.

## The gate

The skill treats outlines that came out of a font file as off limits unless the provenance mode is Open licence.

- The agent must not trace, convert or copy outlines from an installed, downloaded or commercial font file.
- The agent must not make small coordinate changes to such outlines.
- This holds in the Reference-matched mode too. The agent draws from the parametric model while looking at the reference images. It does not open the reference font's file to read its outlines.

No script in this skill imports outlines from a font file. Converting someone else's font file is out of scope for the first version.

## The statement for Reference-matched designs

For the Reference-matched mode, the agent tells the user in plain language that imitating an existing design raises questions the skill cannot answer, that the user is responsible for resolving them, and that `PROVENANCE.md` records what the reference was. The agent says this before drawing the seed set:

> Imitating the look of an existing font raises questions that this skill cannot answer. You are responsible for resolving them. PROVENANCE.md records what the reference was.

The agent does not state or imply that the result is lawful, original, or free of third-party rights. It does not add reassurance, such as "this should be fine because the outlines are new". `PROVENANCE.md` records that the statement was given and the date.

## Licence, copyright, embedding permission and version

Four keys in the font source are decisions the user makes: `license`, `copyright`, `fsType` and `version`. The agent asks the user about each one, records the answer in `PROVENANCE.md` and `SPEC.md`, and copies it into the generator. The agent never fills one in itself. In particular it must not choose a licence, and must not write a copyright holder the user did not name.

`compile_font.py` has no default for any of the four. A source that leaves one out, or gives an empty licence or copyright text, stops with an error naming the key. `verify_metadata.py` then checks that the compiled font carries the recorded values (`metadata-names` for the version, `metadata-license-and-embedding` for the other three).

The agent asks these four questions:

1. **Licence.** "What licence should the font carry?" The answer goes into `license`, which the compiler writes into the licence description (name ID 13).
2. **Copyright.** "What copyright notice should the font carry, and who is the copyright holder?" The answer goes into `copyright`, which the compiler writes into name ID 0. If the user says there is no holder to name, the text says that in the user's terms, for example "No copyright holder named". The agent never makes up a holder.
3. **Embedding permission.** "Which embedding permission should the font file carry?" The answer goes into `fsType` in the OS/2 table. The values are 0 (installable embedding), 2 (restricted licence embedding), 4 (preview and print embedding) and 8 (editable embedding). The answer also goes into the README. This question sets a field in the font file. It does not settle whether the font may be used on web pages. That is a separate question, described in the next section.
4. **Version.** "What version number should this release carry?" The answer goes into `version`, a number with three decimals such as `1.000`. The compiler writes it into name ID 5 and the head table's font revision.

If the user cannot be reached, the agent marks all four Default in `SPEC.md` and `PROVENANCE.md`, flags them in the README, and the run is a DRAFT. Default values are placeholders that say no decision was made, not decisions:

- `license`: "No licence chosen by the user; see PROVENANCE.md". It must not be the SIL Open Font License or any other real licence.
- `copyright`: "No copyright holder named by the user; see PROVENANCE.md".
- `fsType`: 2 (restricted licence embedding). A number cannot say that no decision was made, so the agent uses the most restrictive value and the README's embedding-permission line asks the user to confirm it before publishing. A choice of fsType 0 is only ever the user's. The agent never writes 0 as a default.
- `version`: "1.000" for a first release.

## Cleared for embedding in web pages

The "Cleared for embedding in web pages" line in `PROVENANCE.md` and the `fsType` value are separate fields. Neither is derived from the other.

- The "Cleared for embedding in web pages" line is the user's recorded decision about each face. The agent asks the user "Is this face cleared for embedding in web pages?" and writes the answer, yes or no, in `PROVENANCE.md`.
- The `fsType` value records the permission the user chose for the font file. An fsType of 2, 4 or 8 does not mean that the face is not cleared, and an fsType of 0 does not mean that it is cleared.

The skill does not decide whether a result may be published. The rule "do not deliver the WOFF2 and CSS for a face" applies only when the user has explicitly marked that face not cleared. In that case the delivery README says so, and the agent does not produce web files for that face. The WOFF2 and the `@font-face` CSS for it are left out of the delivery folder, and the Behavior category for it is recorded as not applicable, with that reason.

A DRAFT run, where the user could not be reached, still builds the TTF, the WOFF2 and the CSS for every face, so the user can review them. The "Cleared for embedding in web pages" line reads "not confirmed (DRAFT)". The README says, under the status line, that the files are not cleared for use or embedding until the user confirms the licence and the fsType.
