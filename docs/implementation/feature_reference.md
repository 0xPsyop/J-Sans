# Feature reference

## OpenType tags in J Sans

| Tag | Name | Enabled by default? | How to enable in applications |
|---|---|---|---|
| `calt` | Contextual Alternates | Yes (shapers applying `calt`) | Usually on automatically; can be disabled in typography panels |
| `ss01` | Stable corpus profile (message + sentence openings) | No | Stylistic Set 1 |
| `ss02` | Yahoo 2002–2008 (double commas, comma spacing) | No | Stylistic Set 2 |
| `ss03` | BlackBerry 2013–2019 (supported contractions) | No | Stylistic Set 3 |
| `ss04` | Verified spelling deviations (73 tokens) | No | Stylistic Set 4 |
| `ss05` | **Complete Epsteinmaxx composite** (`calt` + `ss01` + `ss02` + `ss03` + `ss04` + punctuation) | No | Stylistic Set 5 — standalone |

CSS example (browser playground uses this mechanism):

```css
.j-sans-yahoo {
  font-family: "J Sans", sans-serif;
  font-feature-settings: "calt" 1, "ss01" 1, "ss02" 1;
}
.j-sans-epsteinmaxx {
  font-family: "J Sans", sans-serif;
  /* ss05 alone is the complete composite; no other feature is needed. */
  font-feature-settings: "calt" 0, "ss01" 0, "ss02" 0, "ss03" 0, "ss04" 0, "ss05" 1;
}
.j-sans-plain {
  font-feature-settings: "calt" 0, "ss01" 0, "ss02" 0, "ss03" 0, "ss04" 0, "ss05" 0;
}
```

`font-variant-alternates` can also expose the sets if an `@font-feature-values` block defines them.

`ss05` is a real, standalone composite OpenType stylistic set. Its GSUB lookups contain the core contextual openings, `ss01`, `ss02`, `ss03`, `ss04`, and the original epsteinmaxx punctuation behaviour. Do not manually enable `ss01`–`ss04` to obtain Epsteinmaxx.

## Browser controls

The showcase (`app/index.html`) exposes:
- **Font Playground:** `calt`, `ss01`–`ss05` checkboxes, four profile presets, and a *Reveal original text* toggle. The **epsteinmaxx** preset activates only `ss05`; the font itself performs the full composite GSUB sequence. Rendering is visual only; the input field always contains the exact typed text.
- **Transformation Playground:** profile selector, Light/Medium/Heavy intensity slider, reproducible seed, individual rule toggles for all implemented rules, highlighted diff, copy and reset. Output is actual rewritten text.
- **Downloads:** a manifest-driven catalogue of every shipped font binary (four static weights in TTF/OTF/WOFF2 plus the variable TTF), with file sizes, direct download links, and a generated ZIP bundle containing the fonts, licence and install notes.

## Application notes

- Microsoft Word: Font dialog (`Ctrl + D`) → Advanced → OpenType Features → Stylistic Sets. For Epsteinmaxx select **5** and leave 1–4 off.
- LibreOffice Writer: Format → Character → OpenType Features.
- macOS TextEdit / Pages: Fonts panel → Typography (variable by app).
- Browsers: `font-feature-settings` via CSS (Chrome, Safari, Firefox all support `ss01`–`ss05` on WOFF2).

## Activating Epsteinmaxx with Stylistic Set 5

The completed font makes **Stylistic Set 5 (`ss05`)** the single-switch Epsteinmaxx profile in compatible desktop applications. The user does not need to activate Stylistic Sets 1–4 or `calt` for this profile.

Application support for OpenType stylistic sets and the location of the controls varies by application and version. This repository validates the GSUB behaviour with FontTools and HarfBuzz, but it does not claim universal application compatibility. In particular, Microsoft Word for Windows still requires the manual verification in `docs/distribution/installation.md`: a Word installation is present here, but its expired licence prevents automation.

See `docs/distribution/browser_compatibility.md` for environment-specific limits.
