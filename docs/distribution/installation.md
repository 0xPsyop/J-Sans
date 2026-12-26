# Installation guide

## Desktop fonts (TTF / OTF)

Both formats are installable desktop font files with `fsType=0` (unrestricted embedding). Choose OTF for CFF/PostScript workflows and TTF for TrueType workflows; their outlines and OpenType features are equivalent.

### Windows 10/11

1. Open `font/binaries/EpsteinSans-Regular.ttf` (or the desired weight/OTF).
2. Click **Install** (or **Install for all users**), or copy the files to `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and register them via Settings → Personalization → Fonts.
3. Select **Epstein Sans** in any application. Weight variants appear as separate faces or via the weight selector.

Installation was verified in this repository's test suite using `AddFontResourceExW(FR_PRIVATE)` + GDI `CreateFontW`/`GetFontData` (`tests/font/test_installation.py`).

### macOS

1. Open `font/binaries/` and double-click the desired font file(s), then click **Install Font** in Font Book.
2. Or copy to `~/Library/Fonts` (user) or `/Library/Fonts` (system).
3. Enable **Epstein Sans** in Font Book if it is disabled.

### Linux

1. Copy TTF/OTF files to `~/.local/share/fonts/epstein-sans/` (user) or `/usr/local/share/fonts/epstein-sans/` (system).
2. Run `fc-cache -f -v`.
3. Verify with `fc-list | grep -i "Epstein Sans"`.

### Variable font

`font/binaries/EpsteinSans[wght].ttf` installs as **Epstein Sans** with a continuous `wght` axis (100–900). Applications supporting variable fonts expose a weight slider; others fall back to the default Regular (400) instance, for which the four static files are provided.

## Enabling the smart features in applications

`calt` is applied by default in most OpenType shapers; `ss01`–`ss05` must be enabled manually in applications that expose typography controls (see `browser_compatibility.md`). To use the full corpus-derived behaviour including real text rewriting, run the local showcase (`python scripts/serve_app.py`).

## Browser use

WOFF2 files in `font/binaries/` are intended for `@font-face` embedding (see `app/styles/main.css` for a working example). No server-side components or API keys are needed.
