# Browser and application compatibility

## Verified environments

| Environment | Status | Notes |
|---|---|---|
| Chromium (in-app browser, Windows) | Verified | All four WOFF2 faces load; `calt`/`ss01`–`ss05` shaping confirmed visually and via HarfBuzz; playground controls verified |
| HarfBuzz (uharfbuzz 0.57) | Verified | TTF, OTF, WOFF2 (decompressed), Bold and variable binaries across 30 shaping tests |
| Windows GDI font installation | Verified | `AddFontResourceExW` + `CreateFontW` + `GetFontData` succeeded on Regular TTF |
| Safari, Firefox, macOS TextEdit/Pages, Word, LibreOffice Writer | Not directly executed in this Windows environment | Standard `ss01`–`ss05` OpenType features are supported by their shapers; enable via CSS or application typography panels as documented below |

## Feature enablement by environment

- **Chrome / Edge / Firefox / Safari:** `font-feature-settings: "calt" 1, "ss01" 1, "ss02" 1, ...` works with WOFF2. `calt` is on by default; stylistic sets require CSS.
- **Microsoft Word:** Font dialog → Advanced → OpenType Features → Stylistic Sets 1–5.
- **LibreOffice Writer:** Format → Character → OpenType Features.
- **macOS applications:** Fonts / Typography panel (support varies by app).
- **Plain text editors / terminals:** typically do not apply GSUB; the base sans-serif remains usable, and the companion transformer produces real text instead.

## Known cross-environment limitations

- Soft line wrapping starts a new shaping run: `calt` message-opening detection will trigger on the first glyph of each visual line. OpenType cannot see across line breaks.
- Proper-noun protection in GSUB uses structural guards plus a curated generic list; an unusual proper name or email account name at the start of a run may be lowercased. Use *Reveal original text* / disable `calt` when exact casing matters, or use the companion transformer which preserves proper names and protected spans.
- Stylistic sets are not automatically enabled by operating systems; users must opt in through their application or the browser playground.
- The font cannot change the underlying text: copying from an application copies what was typed. Use **Copy transformed** in the transformation playground for actual rewritten text.
- Variation-aware shaping (`wght` axis + GSUB) is preserved in `EpsteinSans[wght].ttf`; some older applications ignore variable GSUB features, in which case use the four static TTF/OTF files.

## Data privacy in the browser

The showcase loads only same-origin files bundled inside `app/` (`app/rules/*.json`, `app/data/*.json`, `app/fonts/*.woff2`, `app/assets/*`). In development these are served from the repository root by `scripts/serve_app.py`; in production they are served from the `app/` Vercel project root. No analytics, external fonts, APIs or model calls are made; user text never leaves the browser.
