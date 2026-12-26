#!/usr/bin/env node
/** Cross-check the browser JS engine against the Python reference engine. */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { transform } from "../../app/engine.js";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const read = n => JSON.parse(fs.readFileSync(path.join(root, "rules", n), "utf8"));
const db = { style: read("style_rules.json"), spelling: read("spelling_deviations.json"), exclusions: read("exclusions.json") };
const cases = JSON.parse(fs.readFileSync(path.join(root, "tests/transformations/python_outputs.json"), "utf8"));
let failures = 0;
for (const c of cases) {
  const r = transform(c.original, db, { profile: c.profile, intensity: c.intensity, seed: c.seed });
  if (r.transformed !== c.transformed) {
    failures++;
    if (failures <= 12) {
      console.log(`MISMATCH [${c.profile}/${c.intensity}/seed=${c.seed}/#${c.idx}]`);
      console.log("  in :", JSON.stringify(c.original));
      console.log("  py :", JSON.stringify(c.transformed));
      console.log("  js :", JSON.stringify(r.transformed));
      console.log("  rules py/js:", c.rules.join(","), "|", r.changes.map(x => x.rule_id).join(","));
    }
  }
}
console.log(`Checked ${cases.length} cases, ${failures} mismatches.`);
process.exit(failures ? 1 : 0);
