# Browser and application compatibility

## Verified environments

| Environment | Status | Notes |
|---|---|---|
| Chromium (in-app browser, Windows) | Verified | All four WOFF2 faces load; `calt`/`ss01`–`ss05` shaping confirmed visually and via HarfBuzz; Epsteinmaxx profile uses `ss05` only |
| HarfBuzz (uharfbuzz 0.57) | Verified | Every TTF/OTF/WOFF2 weight and the variable TTF; standalone `ss05` matches the pre-change composite baseline; individual-feature and disabled-feature regression tests |
| Windows GDI font installation | Verified | `AddFontResourceExW` + `CreateFontW` + `GetFontData` succeeded on Regular TTF |
| Safari, Firefox, macOS TextEdit/Pages, Word, LibreOffice Writer | Not directly executed in this Windows environment | OpenType support and controls vary by application/version. Word for Windows has a manual verification guide in `installation.md`; do not infer universal compatibility from HarfBuzz results |

## Feature enablement by environment

- **Chrome / Edge / Firefox / Safari:** `font-feature-settings: "calt" 1, "ss01" 1, "ss02" 1, ...` works with WOFF2. `calt` is on by default; stylistic sets require CSS. The showcase's Epsteinmaxx preview uses `"calt" 0, "ss01" 0, "ss02" 0, "ss03" 0, "ss04" 0, "ss05" 1`.
- **Microsoft Word:** Font dialog (`Ctrl + D`) → Advanced → OpenType Features → Stylistic Sets 1–5. For Epsteinmaxx choose **5** only. **Awaiting manual verification** in Word for Windows; see `installation.md`.
- **LibreOffice Writer:** Format → Character → OpenType Features.
- **macOS applications:** Fonts / Typography panel (support varies by app).
- **Plain text editors / terminals:** typically do not apply GSUB; the base sans-serif remains usable, and the companion transformer produces real text instead.

## Known cross-environment limitations

- Soft line wrapping starts a new shaping run: `calt` message-opening detection will trigger on the first glyph of each visual line. OpenType cannot see across line breaks.
- Proper-noun protection in GSUB uses structural guards plus a curated generic list; an unusual proper name or email account name at the start of a run may be lowercased. Use *Reveal original text* / disable `calt` when exact casing matters, or use the companion transformer which preserves proper names and protected spans.
- Stylistic sets are not automatically enabled by operating systems; users must opt in through their application or the browser playground. `ss05` is the exception to the old "enable several sets" workflow only in the sense that it is already a composite: it must still be explicitly enabled, and no other set is needed.
- The font cannot change the underlying text: copying from an application copies what was typed. Use **Copy transformed** in the transformation playground for actual rewritten text.
- Variation-aware shaping (`wght` axis + GSUB) is preserved in `JSans[wght].ttf`; some older applications ignore variable GSUB features, in which case use the four static TTF/OTF files.

## Data privacy in the browser

The showcase loads only same-origin files bundled inside `app/` (`app/rules/*.json`, `app/data/*.json`, `app/fonts/*.woff2`, `app/assets/*`). In development these are served from the repository root by `scripts/serve_app.py`; in production they are served from the `app/` Vercel project root. No analytics, external fonts, APIs or model calls are made; user text never leaves the browser.
