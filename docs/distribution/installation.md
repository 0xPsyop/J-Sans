# Installation guide

## Desktop fonts (TTF / OTF)

Both formats are installable desktop font files with `fsType=0` (unrestricted embedding). Choose OTF for CFF/PostScript workflows and TTF for TrueType workflows; their outlines and OpenType features are equivalent.

### Windows 10/11

1. Open `font/binaries/JSans-Regular.ttf` (or the desired weight/OTF).
2. Click **Install** (or **Install for all users**), or copy the files to `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and register them via Settings → Personalization → Fonts.
3. Select **J Sans** in any application. Weight variants appear as separate faces or via the weight selector.

Installation was verified in this repository's test suite using `AddFontResourceExW(FR_PRIVATE)` + GDI `CreateFontW`/`GetFontData` (`tests/font/test_installation.py`).

### macOS

1. Open `font/binaries/` and double-click the desired font file(s), then click **Install Font** in Font Book.
2. Or copy to `~/Library/Fonts` (user) or `/Library/Fonts` (system).
3. Enable **J Sans** in Font Book if it is disabled.

### Linux

1. Copy TTF/OTF files to `~/.local/share/fonts/j-sans/` (user) or `/usr/local/share/fonts/j-sans/` (system).
2. Run `fc-cache -f -v`.
3. Verify with `fc-list | grep -i "J Sans"`.

### Variable font

`font/binaries/JSans[wght].ttf` installs as **J Sans** with a continuous `wght` axis (100–900). Applications supporting variable fonts expose a weight slider; others fall back to the default Regular (400) instance, for which the four static files are provided.

## Enabling the smart features in applications

`calt` is applied by default in most OpenType shapers; `ss01`–`ss05` must be enabled manually in applications that expose typography controls (see `browser_compatibility.md`). To use the full corpus-derived behaviour including real text rewriting, run the local showcase (`python scripts/serve_app.py`).

### Epsteinmaxx: enable only Stylistic Set 5

The regenerated font's `ss05` is a **complete composite OpenType feature**. Enabling **Stylistic Set 5** alone applies the core contextual openings, stable profile, Yahoo profile, BlackBerry contractions, verified spelling deviations and epsteinmaxx punctuation. Do not enable Stylistic Sets 1–4 for this profile.

Application support and access to OpenType controls vary by application and version; not every application exposes stylistic sets. The instructions below are provided for compatible desktop applications, not as a claim of universal support.

#### Microsoft Word for Windows (manual verification required)

A Microsoft Word for Windows installation was found, but it reports **“Unlicensed Product” / an expired licence** and its automation interface refuses document operations. No Word rendering result is claimed. Manual verification is still required on a licensed Word installation. To perform it:

1. Install `font/binaries/JSans-Regular.otf` (right-click → **Install** or **Install for all users**).
2. Open Word, select **J Sans**, and type or paste:
   `The meeting is tomorrow, we should discuss the statements! I'm absolutely sure it's available. Monday would be better.. Don't worry.`
3. Select the text and press `Ctrl + D` to open the **Font** dialog.
4. Open the **Advanced** tab.
5. Set **Stylistic Set 5** (some versions show a numbered **Stylistic sets** list).
6. Ensure Stylistic Sets **1, 2, 3 and 4** are disabled.
7. Compare the rendered glyphs with the website Font Playground's **epsteinmaxx** profile (which activates only `ss05`), using the same text, weight and size.
8. Copy the text back out of Word: the underlying characters should remain the original typed text. OpenType performs visual substitutions only.

Record the Word version, the result, and any discrepancy. If Word does not expose the stylistic-set control, use a version/application that does; the font's GSUB behaviour itself is covered by the FontTools/HarfBuzz validation suite.

## Browser use

WOFF2 files in `font/binaries/` are intended for `@font-face` embedding (see `app/styles/main.css` for a working example). No server-side components or API keys are needed.
