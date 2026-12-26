# Typeface design rationale

## Visual direction

J Sans is a restrained editorial grotesk / humanist sans-serif hybrid designed for ordinary email and document environments:

- Clearly sans-serif, clean, modern, functional; compact without being condensed.
- Moderately generous x-height and open counters for small-size readability.
- Well-defined lowercase forms, balanced letter spacing, consistent stroke weight.
- Readable punctuation, conventional metrics and kerning.
- No decorative serifs, handwritten traits, geometric exaggeration, distress or intentionally broken letterforms.

The linguistic personality is carried by **OpenType substitutions and the companion transformation engine**, not by distorting the letterforms. With all stylistic features disabled, J Sans is an ordinary, professional sans-serif.

**Important distinction:** The email corpus does not establish the actual typeface the author used. This visual design is an original artistic direction for the project; no historical typography claim is made.

## Base font selection and licence audit

Candidates were assessed against four criteria: (1) actual licence text, (2) Reserved Font Name restrictions, (3) permission to modify and redistribute, (4) availability of genuine weight masters.

| Candidate | Licence | Reserved Font Name | Decision |
|---|---|---|---|
| Public Sans | SIL OFL 1.1 | **None** | **Selected** |
| Inter | SIL OFL 1.1 | None | Viable alternative |
| Source Sans 3 | SIL OFL 1.1 | `Source` | Avoided (RFN) |
| IBM Plex Sans | SIL OFL 1.1 | `Plex` | Avoided (RFN) |

Public Sans (derived from the Libre Franklin lineage, USWDS) provides a variable `[wght]` axis 100–900, comprehensive Latin + combining-mark coverage, GPOS kerning and upstream mark anchors, and an OFL 1.1 licence with no Reserved Font Name. Its utilitarian, slightly humanist proportions match the desired editorial direction.

Upstream notice retained in `font/LICENSE` and `LICENSE`:
> Copyright 2015 The Public Sans Project Authors (https://github.com/uswds/public-sans) — SIL Open Font License, Version 1.1.

The derived family is named **J Sans** (`JSans-Regular` etc.), does not use any reserved name, and includes the required copyright and licence notices in its `name` table.

## Modifications made

- Exact quadratic→cubic degree elevation into editable UFO3 cubic masters so a single source compiles cleanly to both `glyf` (TTF) and `CFF` (OTF).
- Reconstructed UFO anchors from upstream GPOS `mark`/`mkmk` tables so diacritic positioning survives the UFO round-trip.
- Added directional arrows (U+2190–2193) with identical point structures across masters.
- Added hidden (non-cmap) helper glyphs for GSUB: lowercase display glyphs `*.lc`, whole-word collectors `*.box`, and `eps.zwspace`.
- Authored Adobe feature syntax (`font/features/JSans.fea`) implementing the six smart-font features. `ss05` is the complete standalone Epsteinmaxx composite: it directly contains the `calt`, `ss01`, `ss02`, `ss03`, `ss04` and epsteinmaxx punctuation lookups.
- Proper SFNT metadata: family, subfamily, full name, PostScript name, version 1.100, designer/project attribution, copyright, OFL licence reference, unique ID, `fsType=0`.

All master generation and binary compilation is reproducible via `scripts/build_font.py`.
