#!/usr/bin/env node
/**
 * Zero-dependency production build for the J Sans showcase.
 *
 * The app's generated output is a static site that is self-contained inside app/:
 *   - rules/*.json           runtime rule database (copied from the repo's canonical rules/)
 *   - fonts/*                generated copies of the canonical ../font/binaries
 *   - data/research_charts.json
 *   - assets/logo.png        J-with-hat brand mark used by nav, hero, Downloads, favicon, and social metadata
 *
 * Fonts are synchronized by scripts/sync-fonts.mjs during the automatic
 * prebuild step. This script validates the runtime files, generates
 * data/downloads.json from the copied binaries, and packages a ZIP bundle.
 */
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { APP_ROOT, REQUIRED_FONT_BINARIES } from "./font-assets.mjs";

function fail(message) {
  console.error(`Build failed: ${message}`);
  process.exit(1);
}

function readJson(relPath) {
  const abs = path.join(APP_ROOT, relPath);
  if (!fs.existsSync(abs)) fail(`missing required file: ${relPath}`);
  try {
    return JSON.parse(fs.readFileSync(abs, "utf8"));
  } catch (err) {
    fail(`invalid JSON in ${relPath}: ${err.message}`);
  }
}

function requireFile(relPath) {
  const abs = path.join(APP_ROOT, relPath);
  if (!fs.existsSync(abs) || !fs.statSync(abs).isFile() || fs.statSync(abs).size === 0) {
    fail(`missing or empty required file: ${relPath}`);
  }
  return abs;
}

// --- 1. Validate runtime assets -------------------------------------------------
requireFile("index.html");
requireFile("app.js");
requireFile("engine.js");
requireFile("styles/main.css");
requireFile("assets/logo.png");
requireFile("data/research_charts.json");
requireFile("fonts/LICENSE.txt");
for (const name of REQUIRED_FONT_BINARIES) {
  requireFile(path.join("fonts", name));
}

const requiredRules = ["style_rules.json", "spelling_deviations.json", "exclusions.json"];
for (const name of requiredRules) readJson(path.join("rules", name));

// Parse every rule/profile JSON shipped with the app so a broken file cannot deploy.
const rulesDir = path.join(APP_ROOT, "rules");
for (const entry of fs.readdirSync(rulesDir).filter((n) => n.endsWith(".json")).sort()) {
  readJson(path.join("rules", entry));
}
readJson("data/research_charts.json");

// --- 2. Build the download catalogue from real binaries -------------------------
const FONT_DIR = "fonts";
const FONT_MIME = {
  ".ttf": { format: "TTF", mime: "font/ttf" },
  ".otf": { format: "OTF", mime: "font/otf" },
  ".woff2": { format: "WOFF2", mime: "font/woff2" },
  ".woff": { format: "WOFF", mime: "font/woff" },
};
const FORMAT_ORDER = { TTF: 0, OTF: 1, WOFF2: 2, WOFF: 3 };
const STYLE_META = {
  Regular: { weight: "400", weightNumber: 400, note: "Core text weight", order: 0 },
  Medium: { weight: "500", weightNumber: 500, note: "Light emphasis", order: 1 },
  Semibold: { weight: "600", weightNumber: 600, note: "Subheads and UI emphasis", order: 2 },
  Bold: { weight: "700", weightNumber: 700, note: "Headlines and display", order: 3 },
  Variable: { weight: "100–900", weightNumber: 400, note: "Continuous wght axis (TTF only)", order: 4 },
};

function labelBytes(bytes) {
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${bytes} B`;
}

const fontFiles = fs
  .readdirSync(path.join(APP_ROOT, FONT_DIR))
  .filter((name) => Object.hasOwn(FONT_MIME, path.extname(name).toLowerCase()))
  .sort();

if (fontFiles.length === 0) fail("no font binaries found in app/fonts");

const variationsById = new Map();
for (const filename of fontFiles) {
  const ext = path.extname(filename).toLowerCase();
  const fmt = FONT_MIME[ext];
  const stem = filename.slice(0, -ext.length);
  let style;
  if (/^JSans\[wght\]$/i.test(stem)) style = "Variable";
  else if (/^JSans-/i.test(stem)) style = stem.replace(/^JSans-/i, "");
  else style = stem;

  const meta = STYLE_META[style] || { weight: "—", weightNumber: 999, note: "Additional font binary", order: 99 };
  const id = style.toLowerCase();
  if (!variationsById.has(id)) {
    variationsById.set(id, {
      id,
      family: "J Sans",
      style,
      weight: meta.weight,
      weight_number: meta.weightNumber,
      note: meta.note,
      sort_order: meta.order,
      files: [],
    });
  }
  const abs = path.join(APP_ROOT, FONT_DIR, filename);
  const size = fs.statSync(abs).size;
  variationsById.get(id).files.push({
    format: fmt.format,
    file: `${FONT_DIR}/${filename}`,
    filename,
    mime: fmt.mime,
    size_bytes: size,
    size_label: labelBytes(size),
    order: FORMAT_ORDER[fmt.format] ?? 9,
  });
}

const variations = [...variationsById.values()]
  .map((v) => {
    v.files.sort((a, b) => a.order - b.order || a.filename.localeCompare(b.filename));
    delete v.order;
    for (const f of v.files) delete f.order;
    return v;
  })
  .sort((a, b) => a.sort_order - b.sort_order || a.style.localeCompare(b.style))
  .map((v) => {
    delete v.sort_order;
    return v;
  });

// --- 3. Create the complete ZIP bundle ------------------------------------------
const crcTable = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf) {
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) crc = crcTable[(crc ^ buf[i]) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

function createZip(entries) {
  const DOS_TIME = 0;
  const DOS_DATE = ((2020 - 1980) << 9) | (1 << 5) | 1; // deterministic 2020-01-01
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const { name, data } of entries) {
    const nameBuf = Buffer.from(name, "utf8");
    const compressed = zlib.deflateRawSync(data, { level: 9 });
    const checksum = crc32(data);

    const local = Buffer.alloc(30);
    local.writeUInt32LE(0x04034b50, 0);
    local.writeUInt16LE(20, 4);
    local.writeUInt16LE(0x0800, 6); // UTF-8 filenames
    local.writeUInt16LE(8, 8); // deflate
    local.writeUInt16LE(DOS_TIME, 10);
    local.writeUInt16LE(DOS_DATE, 12);
    local.writeUInt32LE(checksum, 14);
    local.writeUInt32LE(compressed.length, 18);
    local.writeUInt32LE(data.length, 22);
    local.writeUInt16LE(nameBuf.length, 26);
    local.writeUInt16LE(0, 28);
    localParts.push(local, nameBuf, compressed);

    const central = Buffer.alloc(46);
    central.writeUInt32LE(0x02014b50, 0);
    central.writeUInt16LE(20, 4);
    central.writeUInt16LE(20, 6);
    central.writeUInt16LE(0x0800, 8);
    central.writeUInt16LE(8, 10);
    central.writeUInt16LE(DOS_TIME, 12);
    central.writeUInt16LE(DOS_DATE, 14);
    central.writeUInt32LE(checksum, 16);
    central.writeUInt32LE(compressed.length, 20);
    central.writeUInt32LE(data.length, 24);
    central.writeUInt16LE(nameBuf.length, 28);
    central.writeUInt16LE(0, 30);
    central.writeUInt16LE(0, 32);
    central.writeUInt16LE(0, 34);
    central.writeUInt16LE(0, 36);
    central.writeUInt32LE(0, 38);
    central.writeUInt32LE(offset, 42);
    centralParts.push(central, nameBuf);

    offset += local.length + nameBuf.length + compressed.length;
  }

  const centralSize = centralParts.reduce((sum, part) => sum + part.length, 0);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(0, 4);
  end.writeUInt16LE(0, 6);
  end.writeUInt16LE(entries.length, 8);
  end.writeUInt16LE(entries.length, 10);
  end.writeUInt32LE(centralSize, 12);
  end.writeUInt32LE(offset, 16);
  end.writeUInt16LE(0, 20);

  return Buffer.concat([...localParts, ...centralParts, end]);
}

const INSTALL_TEXT = `J Sans — FONT PACKAGE
=====================

J Sans is an experimental typeface derived from stylometric analysis of the
Epstein email corpus. This archive contains every shipped font binary plus the
SIL Open Font License and these installation notes.

CONTENTS
--------
Static weights (400 Regular, 500 Medium, 600 Semibold, 700 Bold):
  - JSans-{Regular,Medium,Semibold,Bold}.ttf
  - JSans-{Regular,Medium,Semibold,Bold}.otf
  - JSans-{Regular,Medium,Semibold,Bold}.woff2
Variable weight (wght axis 100–900):
  - JSans[wght].ttf

FORMAT GUIDE
------------
TTF / OTF  Install on your computer for desktop applications.
WOFF2      For web embedding via @font-face (usually paired with the TTF/OTF).
Variable   Install the variable TTF to get continuous weights in apps that
           support variable fonts; static instances are provided for the rest.

INSTALL ON YOUR COMPUTER
------------------------
Windows   Select the .ttf/.otf files, right-click, then "Install" or
          "Install for all users". (Double-clicking also opens the font preview.)
macOS     Double-click a .ttf/.otf file and choose "Install Font" in Font Book,
          or copy the files into ~/Library/Fonts.
Linux     Copy the .ttf/.otf files into ~/.local/share/fonts (or
          /usr/local/share/fonts) and run: fc-cache -f -v

OPENTYPE FEATURES
-----------------
  calt   Core lowercase message openings (on by default in most apps)
  ss01   Stable sentence openings / corpus orthographic profile
  ss02   Yahoo-era double commas and comma spacing
  ss03   BlackBerry-era supported apostrophe-less contractions
  ss04   73 verified recurring spelling deviations
  ss05   Complete epsteinmaxx composite profile (standalone)

EPSTEINMAXX IN DESKTOP APPS
---------------------------
Enable Stylistic Set 5 (ss05) in the application's OpenType controls.
No other stylistic set is required: ss05 contains the core, stable, Yahoo,
BlackBerry, verified-spelling and epsteinmaxx punctuation substitutions.
Software support and OpenType control locations vary by application/version.

LICENSE
-------
SIL Open Font License 1.1. See LICENSE.txt in this archive.
Base outlines derive from Public Sans (OFL 1.1, no Reserved Font Name).

DISCLAIMER
----------
This is an independent experimental typography project. It is not affiliated
with, endorsed by, or associated with Jeffrey Epstein, his estate, any related
organisation, Jmail, or the J-Suite team. It is inspired by the J-Suite naming
and visual language. All generated text is synthetic. The research describes
aggregate surface-level patterns only and does not establish the authorship of
any individual message.
`;

const bundleEntries = [
  { name: "JSans/LICENSE.txt", data: fs.readFileSync(path.join(APP_ROOT, "fonts/LICENSE.txt")) },
  { name: "JSans/INSTALL.txt", data: Buffer.from(INSTALL_TEXT, "utf8") },
  ...fontFiles.map((filename) => ({
    name: `JSans/${filename}`,
    data: fs.readFileSync(path.join(APP_ROOT, FONT_DIR, filename)),
  })),
];
const zipBuffer = createZip(bundleEntries);
const zipRel = "downloads/j-sans-fonts.zip";
fs.rmSync(path.join(APP_ROOT, "downloads"), { recursive: true, force: true });
fs.mkdirSync(path.join(APP_ROOT, "downloads"), { recursive: true });
fs.writeFileSync(path.join(APP_ROOT, zipRel), zipBuffer);

// --- 4. Write the manifest consumed by the UI -----------------------------------
const manifest = {
  family: "J Sans",
  license: "SIL Open Font License 1.1",
  bundle: {
    format: "ZIP",
    file: zipRel,
    filename: "j-sans-fonts.zip",
    mime: "application/zip",
    size_bytes: zipBuffer.length,
    size_label: labelBytes(zipBuffer.length),
    description: `All ${fontFiles.length} font binaries, LICENSE.txt and INSTALL.txt in one archive.`,
  },
  variations,
};
fs.mkdirSync(path.join(APP_ROOT, "data"), { recursive: true });
fs.writeFileSync(path.join(APP_ROOT, "data/downloads.json"), `${JSON.stringify(manifest, null, 2)}\n`);

// --- 5. Validate the built catalogue against real files -------------------------
for (const variation of manifest.variations) {
  for (const entry of variation.files) {
    const output = requireFile(entry.file);
    const actualSize = fs.statSync(output).size;
    if (actualSize !== entry.size_bytes) {
      fail(`${entry.file} is ${actualSize} bytes but the catalogue records ${entry.size_bytes}`);
    }
  }
}
const bundlePath = requireFile(manifest.bundle.file);
if (fs.statSync(bundlePath).size !== manifest.bundle.size_bytes) {
  fail("generated ZIP bundle size does not match the download catalogue");
}
for (const name of REQUIRED_FONT_BINARIES) {
  requireFile(path.join("fonts", name));
}

console.log(
  `Built download catalogue: ${variations.length} variations, ${fontFiles.length} binaries, ` +
    `bundle ${labelBytes(zipBuffer.length)} (${zipRel}).`
);
