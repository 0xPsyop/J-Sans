#!/usr/bin/env node
/**
 * Build-time font synchronizer.
 *
 * Canonical source: ../font/binaries (never modified, renamed, or re-encoded).
 * Generated destination: app/fonts (cleared and recreated on every run).
 *
 * The script validates every expected source file BEFORE touching the
 * destination, copies to a staging directory, verifies each copy byte-for-byte
 * with SHA-256, and only then replaces app/fonts.
 */
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import {
  APP_ROOT,
  FONT_EXTENSIONS,
  GENERATED_FONT_DIR,
  GENERATED_LICENSE,
  REQUIRED_FONT_BINARIES,
  SOURCE_FONT_DIR,
  SOURCE_LICENSE,
  displayPath,
} from "./font-assets.mjs";

const STAGING_DIR = path.join(APP_ROOT, ".fonts-sync-tmp");

function fail(message) {
  throw new Error(message);
}

function sha256(filePath) {
  return crypto.createHash("sha256").update(fs.readFileSync(filePath)).digest("hex");
}

function sourceProblem(message) {
  return [
    message,
    `Canonical source: ${displayPath(SOURCE_FONT_DIR)}`,
    "On Vercel, set Root Directory to app and enable",
    '"Include Source Files Outside of the Root Directory in the Build Step"',
    "so the build can read the canonical font/ directory.",
  ].join("\n");
}

function main() {
  fs.rmSync(STAGING_DIR, { recursive: true, force: true });

  if (!fs.existsSync(SOURCE_FONT_DIR) || !fs.statSync(SOURCE_FONT_DIR).isDirectory()) {
    fail(sourceProblem(`Canonical font directory is missing: ${displayPath(SOURCE_FONT_DIR)}`));
  }
  if (!fs.existsSync(SOURCE_LICENSE) || !fs.statSync(SOURCE_LICENSE).isFile()) {
    fail(sourceProblem(`Canonical font license is missing: ${displayPath(SOURCE_LICENSE)}`));
  }

  const sourceNames = fs
    .readdirSync(SOURCE_FONT_DIR, { withFileTypes: true })
    .filter((entry) => entry.isFile() && FONT_EXTENSIONS.has(path.extname(entry.name).toLowerCase()))
    .map((entry) => entry.name)
    .sort((a, b) => a.localeCompare(b));

  const missing = REQUIRED_FONT_BINARIES.filter(
    (name) => !sourceNames.includes(name) || fs.statSync(path.join(SOURCE_FONT_DIR, name)).size === 0
  );
  if (missing.length) {
    fail(
      sourceProblem(
        `Required canonical font binaries are missing or empty:\n${missing.map((name) => `  - ${name}`).join("\n")}`
      )
    );
  }

  // Copy everything the family currently ships, so new variations are picked up
  // automatically by the build's download catalogue. All required files above
  // must exist first; unexpected additional binaries are still valid releases.
  try {
    fs.mkdirSync(STAGING_DIR, { recursive: true });
    for (const name of sourceNames) {
      fs.copyFileSync(path.join(SOURCE_FONT_DIR, name), path.join(STAGING_DIR, name));
    }
    fs.copyFileSync(SOURCE_LICENSE, path.join(STAGING_DIR, "LICENSE.txt"));

    // Verify the staged copies are exact byte-for-byte copies before replacing
    // the destination. This also guarantees the built downloads match /font/.
    for (const name of sourceNames) {
      const source = path.join(SOURCE_FONT_DIR, name);
      const staged = path.join(STAGING_DIR, name);
      if (fs.statSync(source).size !== fs.statSync(staged).size || sha256(source) !== sha256(staged)) {
        fail(`Copy verification failed for ${name}: source and destination bytes differ.`);
      }
    }
    if (sha256(SOURCE_LICENSE) !== sha256(path.join(STAGING_DIR, "LICENSE.txt"))) {
      fail("Copy verification failed for the font license.");
    }

    fs.rmSync(GENERATED_FONT_DIR, { recursive: true, force: true });
    fs.renameSync(STAGING_DIR, GENERATED_FONT_DIR);
  } catch (error) {
    fs.rmSync(STAGING_DIR, { recursive: true, force: true });
    throw error;
  }

  const missingFromOutput = REQUIRED_FONT_BINARIES.filter(
    (name) => !fs.existsSync(path.join(GENERATED_FONT_DIR, name))
  );
  if (missingFromOutput.length) {
    fail(`Synchronization completed but output is missing: ${missingFromOutput.join(", ")}`);
  }

  console.log(
    `Synced ${sourceNames.length} font binaries from ${displayPath(SOURCE_FONT_DIR)} ` +
      `to ${displayPath(GENERATED_FONT_DIR)} (SHA-256 verified).`
  );
}

try {
  main();
} catch (error) {
  console.error(`Font synchronization failed: ${error?.message || error}`);
  process.exit(1);
}
