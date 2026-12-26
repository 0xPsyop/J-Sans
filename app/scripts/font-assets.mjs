import path from "node:path";
import { fileURLToPath } from "node:url";

/**
 * Shared locations for the app's build-time font synchronization.
 *
 * The ONLY canonical source of truth is the repository's font/binaries/
 * directory. app/fonts/ is a generated copy and is ignored by Git.
 */
export const APP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const REPO_ROOT = path.resolve(APP_ROOT, "..");
export const SOURCE_FONT_DIR = path.join(REPO_ROOT, "font", "binaries");
export const SOURCE_LICENSE = path.join(REPO_ROOT, "font", "LICENSE");
export const GENERATED_FONT_DIR = path.join(APP_ROOT, "fonts");
export const GENERATED_LICENSE = path.join(GENERATED_FONT_DIR, "LICENSE.txt");

export const FONT_EXTENSIONS = new Set([".ttf", ".otf", ".woff2", ".woff"]);

/** Files that must exist in every production build. */
export const REQUIRED_FONT_BINARIES = [
  "JSans-Regular.ttf",
  "JSans-Regular.otf",
  "JSans-Regular.woff2",
  "JSans-Medium.ttf",
  "JSans-Medium.otf",
  "JSans-Medium.woff2",
  "JSans-Semibold.ttf",
  "JSans-Semibold.otf",
  "JSans-Semibold.woff2",
  "JSans-Bold.ttf",
  "JSans-Bold.otf",
  "JSans-Bold.woff2",
  "JSans[wght].ttf",
];

export function displayPath(absolutePath) {
  const relative = path.relative(REPO_ROOT, absolutePath);
  return relative && !relative.startsWith("..") ? relative.replaceAll("\\", "/") : absolutePath;
}
