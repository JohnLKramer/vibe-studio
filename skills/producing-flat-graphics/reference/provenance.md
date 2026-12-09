# Provenance

Provenance is where a design comes from. The agent asks about it in Phase 1, records the answer in `PROVENANCE.md`, and flags what the user must resolve. The skill never calls the user's choice lawful. It asks, records and flags.

## The three modes

Exactly one mode per graphic.

- **Original.** The design comes from the user's description or the user's own artwork, with no reference to another maker's work. `PROVENANCE.md` records the user's description and their statement that no existing artwork was used.
- **Open licence.** The design starts from artwork or a font under a licence that allows modification. Record the source, where it was obtained, the licence name and version, the attribution text, and keep a copy of the licence in the delivery folder.
- **Reference-matched.** The design imitates the look of existing artwork, such as a logo, a printed card, or a table layout, shown in the supplied images. Record what the reference is (item, maker if known), the image files (kept in `reference/`), where they came from, and which features are matched.

If the user's answer fits no mode, ask again. Never pick the mode yourself, unless the user cannot be reached (see SKILL.md).

## Rules that hold in every mode

- Do not auto-trace, and do not embed the reference or any raster in the SVG. Draw from the generator while looking at the reference.
- Do not copy path data from another SVG or outlines from a font file, unless the mode is Open licence and the source is the one recorded.
- Reading colors and positions from the reference by sampling is allowed in every mode.

## The statement for Reference-matched graphics

Before the seed region, say this to the user word for word, and record it with the date in `PROVENANCE.md`:

> Imitating the look of existing artwork raises questions that this skill cannot answer, such as trademarks and copyright in logos, card designs and lettering. You are responsible for resolving them. PROVENANCE.md records what the reference was.

Do not state or imply that the result is lawful, original, or free of third-party rights. Do not add reassurance.

## Cleared for publishing

Ask: "Is this graphic cleared for publishing on a website?" Record yes or no in `PROVENANCE.md`. A DRAFT run records "not confirmed (DRAFT)" and still builds every file so the user can review it. If the user answers no, deliver the source and sheets for review and no web-ready SVG; the README says so.

## When the user cannot be reached

Neither your review nor the critic's is approval. Choose defaults, mark each one Default in `SPEC.md`, record the Phase 3 approval as `not approved (DRAFT)` in `VERIFICATION.md`, and continue through Phase 6 as a **draft**. When the mode is Reference-matched, copy the provenance statement into `README.md` under the status line, since no one heard it. The first line of `README.md` and the first line of your final report both read `DRAFT: look not approved by the user`. The hard-region decision defaults to stylized (`reference/hard-regions.md`). In `PROVENANCE.md` record the mode the brief describes, marked "Default: the user could not be reached", and under its status line say the files are not cleared for publishing until the user confirms the source. Never write "approved" for something the user has not approved.
