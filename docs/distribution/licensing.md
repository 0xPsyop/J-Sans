# Licensing

## Epstein Sans

Epstein Sans is distributed under the **SIL Open Font License, Version 1.1** (`LICENSE` and `font/LICENSE`). You may use, study, modify and redistribute the font and its source, including bundling with software, subject to the OFL conditions (no sale of the font by itself, retain copyright and licence notices, rename modified versions if Reserved Font Names apply, and do not use reserved names for derived families).

## Upstream base font audit

| Field | Value |
|---|---|
| Base font | Public Sans variable `[wght]` (USWDS / Libre Franklin lineage) |
| Source | `https://github.com/google/fonts/tree/main/ofl/publicsans` |
| Upstream licence | SIL OFL 1.1 (`font/source/upstream/PublicSans-OFL.txt`, copied to `font/LICENSE` and `LICENSE`) |
| Upstream copyright | Copyright 2015 The Public Sans Project Authors (https://github.com/uswds/public-sans) |
| Reserved Font Name | **None** |
| Modification / redistribution | Permitted under OFL 1.1 |

Other candidates considered and rejected due to Reserved Font Name restrictions: Source Sans 3 (`Source`), IBM Plex Sans (`Plex`). Inter (no RFN) was a viable alternative.

## Required notices preserved

- `LICENSE` and `font/LICENSE` contain the complete OFL 1.1 text with the upstream Public Sans copyright line.
- Font `name` table: nameID 0 (copyright), nameID 13 (licence description), nameID 14 (licence URL `https://openfontlicense.org/`), nameID 9 (designer/project attribution).
- `font/source/upstream/` retains the upstream OFL text and METADATA.pb.

## Family naming

Derived family name **Epstein Sans** / PostScript prefix `EpsteinSans` does not contain any Reserved Font Name from the upstream font or any other OFL font.

## Research and code

The sanitised research documentation is provided for study; the original email archive and parsed message bodies are **not** distributed. Implementation code in `src/`, `app/`, `scripts/` and `tests/` is part of this experimental project under the same repository terms; no third-party runtime dependencies are bundled (fontTools, fontmake, defcon, uharfbuzz, pytest are build/test tools installed separately).
