/**
 * Epstein Sans — browser-side rule-driven transformation engine.
 *
 * Local-only, no API key, no network calls after loading the shared rules JSON.
 * Mirrors src/transformation_engine/engine.py (cross-checked by automated tests).
 */

export const INTENSITY_LEVEL = { light: 1, medium: 2, heavy: 3 };

export const FILLERS_LIGHT = [
  /^I hope this (?:email|message) finds you well[,.\s]*/,
  /^Just following up on (?:this|our|the)\b[,]?\s*/,
  /^I just wanted to (?:let you know|check in|follow up|say)\s+that\s+/,
  /^I am writing to (?:let you know|inform you|follow up on)\s+/,
  /^Please be advised that\s+/,
  /^Thank you for your (?:email|message|reply|note)[,.\s]*/,
  /^I appreciate your (?:email|message|note)[,.\s]*/,
  /^As discussed[,]?\s*/,
];

export const FILLERS_MEDIUM = [
  /\bfor the purpose of\b/i, /\bdue to the fact that\b/i, /\bin the event that\b/i,
  /\bat this point in time\b/i, /\bwith regard to\b/i, /\bin spite of the fact that\b/i,
  /\bhas the ability to\b/i, /\bis able to\b/i, /\bin order to\b/i,
  /\bmake a decision\b/i, /\bprior to\b/i, /\bsubsequent to\b/i,
  /\ba number of\b/i, /\bhowever,?\s+in fact\b/i, /\bI think that\b/i,
  /\bI believe that\b/i, /\bI would say that\b/i, /\bjust to let you know\b/i,
  /\bas a matter of fact\b/i,
];

export const FILLERS_HEAVY = [
  /\bIt is important to note that\b/i, /\bIt should be noted that\b/i,
  /\bPlease note that\b/i, /\bFor your information\b/i, /\bAs I mentioned earlier\b/i,
  /\bfrom my perspective\b/i, /\bin my opinion\b/i, /\bkindly\b/i,
];

export const FILLER_REPLACEMENTS = {
  "for the purpose of": "for", "due to the fact that": "because",
  "in the event that": "if", "at this point in time": "now",
  "with regard to": "about", "in spite of the fact that": "despite",
  "has the ability to": "can", "is able to": "can", "in order to": "to",
  "make a decision": "decide", "prior to": "before", "subsequent to": "after",
  "a number of": "several", "however, in fact": "but",
  "i think that": "", "i believe that": "", "i would say that": "",
  "just to let you know": "", "as a matter of fact": "",
};

export const PROTECTED_PROPER_NOUNS = new Set([
  "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
  "january", "february", "march", "april", "may", "june", "july", "august",
  "september", "october", "november", "december",
  "google", "yahoo", "blackberry", "microsoft", "apple", "amazon", "facebook",
  "iphone", "ipad", "android", "windows", "linux", "america", "american",
  "europe", "european", "london", "paris", "berlin", "new", "york", "washington",
  "california", "florida", "caribbean", "senate", "congress", "supreme", "court",
  "god", "jesus", "chrome", "safari", "firefox", "python", "javascript", "opentype",
]);
const TITLE_PREFIXES = new Set(["mr", "mrs", "ms", "dr", "prof", "sir", "lord", "president", "senator"]);

export const PROFILE_RATES = {
  core:       { msg_lower: 0.738, sent_lower: 0.513, contraction: 0.117, double_comma: 0.0,   space_before_comma: 0.0,   double_period: 0.0,   question_only: 0.061 },
  yahoo:      { msg_lower: 0.800, sent_lower: 0.590, contraction: 0.067, double_comma: 0.270, space_before_comma: 0.210, double_period: 0.231, question_only: 0.037 },
  blackberry: { msg_lower: 0.500, sent_lower: 0.410, contraction: 0.326, double_comma: 0.022, space_before_comma: 0.118, double_period: 0.083, question_only: 0.155 },
  experimental:{ msg_lower: 0.740, sent_lower: 0.513, contraction: 0.326, double_comma: 0.270, space_before_comma: 0.210, double_period: 0.231, question_only: 0.155 },
};

export const PROFILE_RULE_SETS = {
  core: [
    "core_lowercase_message_openings", "core_lowercase_sentence_openings",
    "ss04_verified_spelling_deviations", "struct_short_message_compression",
    "struct_single_sentence", "struct_greeting_suppression",
    "restraint_exclamation_reduction", "restraint_allcaps_reduction",
  ],
  yahoo: [
    "core_lowercase_message_openings", "core_lowercase_sentence_openings",
    "ss04_verified_spelling_deviations", "struct_short_message_compression",
    "struct_single_sentence", "struct_greeting_suppression",
    "restraint_exclamation_reduction", "restraint_allcaps_reduction",
    "yahoo_double_comma", "yahoo_space_before_comma",
  ],
  blackberry: [
    "core_lowercase_message_openings", "core_lowercase_sentence_openings",
    "ss04_verified_spelling_deviations", "struct_short_message_compression",
    "struct_single_sentence", "struct_greeting_suppression",
    "restraint_exclamation_reduction", "restraint_allcaps_reduction",
    "bb_apostropheless_contractions", "bb_question_only_selection",
  ],
  experimental: [
    "core_lowercase_message_openings", "core_lowercase_sentence_openings",
    "ss04_verified_spelling_deviations", "struct_short_message_compression",
    "struct_single_sentence", "struct_greeting_suppression",
    "restraint_exclamation_reduction", "restraint_allcaps_reduction",
    "yahoo_double_comma", "yahoo_space_before_comma",
    "bb_apostropheless_contractions", "experimental_double_period",
    "struct_verbless_fragments", "experimental_imperative_openings",
    "restraint_please_reduction", "bb_question_only_selection",
  ],
};

export class Mulberry32 {
  constructor(seed) { this.state = seed >>> 0; }
  random() {
    this.state = (this.state + 0x6D2B79F5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t ^= (t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
}

const ATOM_PATTERN = new RegExp(
  "(?<fence>```[\\s\\S]*?```)" +
  "|(?<inline>`[^`\\n]+`)" +
  "|(?<url>\\bhttps?://[^\\s<>]+|\\bwww\\.[^\\s<>]+)" +
  "|(?<email>\\b[A-Za-z0-9._%+\\-]+@[A-Za-z0-9.\\-]+\\.[A-Za-z]{2,}\\b)" +
  "|(?<path>(?:\\b[A-Za-z]:\\\\|(?<=[\\s(])/)[A-Za-z0-9_./\\\\:\\-]+)" +
  "|(?<datetime>\\b\\d{1,4}[-/]\\d{1,2}[-/]\\d{1,4}\\b|\\b\\d{1,2}:\\d{2}\\b|\\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\\.?\\s+\\d{1,2}(?:,?\\s+\\d{4})?\\b|\\b\\d{1,2}\\s*(?:am|pm)\\b)" +
  "|(?<money>[$€£¥₹]\\s?\\d[\\d,.]*[kKmMbB]?|\\b\\d[\\d,.]*\\s?(?:USD|EUR|GBP|dollars?|euros?|pounds?)\\b|\\b\\d+[kKmMbB]\\b)" +
  "|(?<number>\\b\\d[\\d,.:]*\\b)" +
  "|(?<word>[A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’][A-Za-zÀ-ÖØ-öø-ÿ]+)?)" +
  "|(?<space>\\s+)" +
  "|(?<punct>[^\\sA-Za-zÀ-ÖØ-öø-ÿ])",
  "gu"
);

const GROUPS = ["fence", "inline", "url", "email", "path", "datetime", "money", "number", "word", "space", "punct"];

export function tokenize(text) {
  const atoms = [];
  const plainWords = [];
  let last = 0;
  for (const m of text.matchAll(ATOM_PATTERN)) {
    if (m.index > last) {
      atoms.push({ text: text.slice(last, m.index), kind: "punct" });
    }
    let kind = GROUPS.find(g => m.groups && m.groups[g] !== undefined) || "punct";
    const val = m[0];
    if (kind === "word") {
      const isAcronym = val.length >= 2 && val === val.toUpperCase() && /^[A-Za-z]+$/.test(val);
      const isProtected = PROTECTED_PROPER_NOUNS.has(val.toLowerCase());
      const prev = plainWords.length ? plainWords[plainWords.length - 1] : "";
      const prevTitle = TITLE_PREFIXES.has(prev.toLowerCase().replace(/\.$/, ""));
      const midCapital = val.length > 1 && val[0] === val[0].toUpperCase() && !!prev && !/[.!?\n]$/.test(prev);
      if (isAcronym || isProtected || prevTitle || midCapital) kind = "proper";
      plainWords.push(val);
    }
    atoms.push({ text: val, kind });
    last = m.index + val.length;
  }
  if (last < text.length) atoms.push({ text: text.slice(last), kind: "punct" });
  return atoms;
}

/**
 * Fetch a JSON resource and fail with a precise error naming the resource,
 * URL, HTTP status and content type. This prevents an HTML fallback or 404
 * page from being mistaken for a confusing JSON syntax error.
 */
export async function fetchJson(urlOrPath, label = "resource", base = import.meta.url) {
  const url = urlOrPath instanceof URL ? urlOrPath : new URL(urlOrPath, base);
  let response;
  try {
    response = await fetch(url);
  } catch (cause) {
    throw new Error(`${label} could not be fetched from ${url.href}: ${cause?.message || cause}`);
  }
  if (!response.ok) {
    throw new Error(`${label} failed to load from ${url.href}: HTTP ${response.status} ${response.statusText || ""}`.trim());
  }
  const contentType = response.headers.get("content-type") || "unknown content type";
  if (!/\bjson\b/i.test(contentType)) {
    let preview = "";
    try {
      preview = (await response.text()).replace(/\s+/g, " ").trim().slice(0, 100);
    } catch { /* preview is best-effort only */ }
    throw new Error(
      `${label} at ${url.href} did not return JSON (HTTP ${response.status}, content-type "${contentType}")` +
      (preview ? `: ${preview}…` : "")
    );
  }
  try {
    return await response.json();
  } catch (cause) {
    throw new Error(`${label} at ${url.href} returned invalid JSON: ${cause?.message || cause}`);
  }
}

export async function loadRules(base = "./rules") {
  const names = ["style_rules.json", "spelling_deviations.json", "exclusions.json"];
  const baseUrl = new URL(base.endsWith("/") ? base : `${base}/`, import.meta.url);
  const parts = await Promise.all(
    names.map(n => fetchJson(new URL(n, baseUrl), `rule data ${n}`))
  );
  return { style: parts[0], spelling: parts[1], exclusions: parts[2] };
}

export function transform(text, db, options = {}) {
  const profile = PROFILE_RULE_SETS[options.profile] ? options.profile : "core";
  const intensity = INTENSITY_LEVEL[options.intensity] ? options.intensity : "medium";
  const level = INTENSITY_LEVEL[intensity];
  const seed = Number.isFinite(options.seed) ? options.seed : 2008;
  const rng = new Mulberry32(seed);
  const enabled = new Set(PROFILE_RULE_SETS[profile]);
  if (options.features) {
    for (const [k, v] of Object.entries(options.features)) {
      if (v) enabled.add(k); else enabled.delete(k);
    }
  }
  const ruleMap = Object.fromEntries(db.style.rules.map(r => [r.id, r]));
  const evidenceOf = id => {
    const ev = ruleMap[id]?.evidence || {};
    const out = {};
    for (const k of ["epstein_rate", "comparison_rate", "rate_ratio", "univariate_auc", "era_yahoo", "era_blackberry"]) {
      if (ev[k] !== undefined && ev[k] !== null) out[k] = ev[k];
    }
    return out;
  };
  const changes = [];
  const log = (rule_id, before, after, category) => {
    if (before === after) return;
    const r = ruleMap[rule_id] || {};
    changes.push({ rule_id, category: category || r.group || "orthographic",
      feature: r.feature || rule_id, before, after, evidence: evidenceOf(rule_id) });
  };
  const on = id => enabled.has(id);
  const rates = PROFILE_RATES[profile];

  let segs = tokenize(text).map(a => ({ text: a.text, kind: a.kind, rule: null }));
  const full = () => segs.map(s => s.text).join("");
  const replaceSpan = (i, j, newText, ruleId, category) => {
    const before = segs.slice(i, j).map(s => s.text).join("");
    if (before === newText) return;
    segs.splice(i, j - i, { text: newText, kind: "changed", rule: ruleId });
    log(ruleId, before, newText, category);
  };
  const rebuild = () => { segs = tokenize(full()).map(a => ({ text: a.text, kind: a.kind, rule: null })); };
  const wordAt = i => (i >= 0 && i < segs.length && segs[i].kind === "word") ? segs[i].text : null;
  const eligibleOpening = (i, prevWord = "") => {
    const w = wordAt(i);
    if (!w || w.length < 2 || w[0] !== w[0].toUpperCase() || w.slice(1) !== w.slice(1).toLowerCase()) return false;
    if (PROTECTED_PROPER_NOUNS.has(w.toLowerCase()) || TITLE_PREFIXES.has(w.toLowerCase().replace(/\.$/, ""))) return false;
    if (TITLE_PREFIXES.has(prevWord.toLowerCase().replace(/\.$/, ""))) return false;
    return true;
  };

  // 1. Greeting suppression
  if (on("struct_greeting_suppression")) {
    const m = full().match(/^(Hi|Hello|Hey|Dear|Good morning|Good afternoon)\b[,!:]?\s*/i);
    if (m) {
      const rest = full().slice(m[0].length);
      const nameM = rest.match(/^([A-Z][a-z]+)\s*[,:]?\s*/);
      const thereM = rest.match(/^there\b[,!:]?\s+/i);
      let next;
      if (m[1].toLowerCase() === "dear" && nameM) next = nameM[0] + rest.slice(nameM[0].length);
      else if (thereM) next = rest.slice(thereM[0].length);
      else next = rest;
      replaceSpan(0, segs.length, next, "struct_greeting_suppression");
      rebuild();
      // A retained recipient name after "Dear <Name>," is a proper noun.
      if (m[1].toLowerCase() === "dear" && nameM) {
        const firstWord = segs.find(s => s.kind === "word");
        if (firstWord) firstWord.kind = "proper";
      }
    }
  }

  // 2. Lowercase message opening
  if (on("core_lowercase_message_openings")) {
    for (let i = 0; i < segs.length; i++) {
      if (segs[i].kind === "space") continue;
      if (eligibleOpening(i) && rng.random() < rates.msg_lower) {
        const w = wordAt(i);
        replaceSpan(i, i + 1, w[0].toLowerCase() + w.slice(1), "core_lowercase_message_openings");
      }
      break;
    }
  }

  // 3. Lowercase sentence openings
  if (on("core_lowercase_sentence_openings")) {
    for (let i = 1; i < segs.length; i++) {
      const prev = segs.slice(Math.max(0, i - 3), i).map(s => s.text).join("");
      if (!/[.!?]\s+$/.test(prev)) continue;
      if (eligibleOpening(i) && rng.random() < rates.sent_lower) {
        const w = wordAt(i);
        replaceSpan(i, i + 1, w[0].toLowerCase() + w.slice(1), "core_lowercase_sentence_openings");
      }
    }
  }

  // 4. Apostrophe-less contractions (supported forms only)
  if (on("bb_apostropheless_contractions")) {
    const supported = {};
    for (const c of db.style.contraction_forms) {
      if (c.supported_for_substitution) supported[c.canonical.toLowerCase()] = c.plain;
    }
    const rate = Math.min(0.5, rates.contraction * (0.75 + 0.12 * level));
    for (let i = 0; i < segs.length; i++) {
      const s = segs[i];
      if (s.kind !== "word" || !/['’]/.test(s.text)) continue;
      const norm = s.text.replace(/’/g, "'").toLowerCase();
      if (!(norm in supported) || rng.random() > rate) continue;
      let plain = supported[norm];
      if (s.text[0] === s.text[0].toUpperCase()) plain = plain[0].toUpperCase() + plain.slice(1);
      replaceSpan(i, i + 1, plain, "bb_apostropheless_contractions");
    }
  }

  // 5. Verified spelling deviations
  if (on("ss04_verified_spelling_deviations")) {
    const spellRate = { 1: 0.08, 2: 0.18, 3: 0.32 }[level];
    const keys = Object.keys(db.spelling.canonical_to_deviations).sort((a, b) => b.length - a.length);
    for (let i = 0; i < segs.length; i++) {
      const s = segs[i];
      if (s.kind !== "word") continue;
      const low = s.text.toLowerCase();
      for (const canon of keys) {
        if (canon.includes(" ") || low !== canon.toLowerCase()) continue;
        const entries = db.spelling.canonical_to_deviations[canon];
        const total = entries.reduce((acc, e) => acc + e.distinct_texts, 0) || 1;
        if (rng.random() >= spellRate) break;
        let pick = rng.random() * total, acc = 0, chosen = entries[0].token;
        for (const e of entries) { acc += e.distinct_texts; if (pick <= acc) { chosen = e.token; break; } }
        const out = s.text[0] === s.text[0].toUpperCase() ? chosen[0].toUpperCase() + chosen.slice(1) : chosen;
        replaceSpan(i, i + 1, out, "ss04_verified_spelling_deviations");
        break;
      }
    }
  }

  // 6. Yahoo double comma
  if (on("yahoo_double_comma")) {
    const eligible = [];
    for (let i = 1; i < segs.length - 1; i++) {
      if (segs[i].text !== "," || segs[i].kind !== "punct") continue;
      const prev = segs[i - 1].text;
      const nxt = segs.slice(i + 1, i + 3).map(s => s.text).join("");
      const prevCh = prev ? prev[prev.length - 1] : "";
      if (/[A-Za-zÀ-ÖØ-öø-ÿ]$/.test(prevCh) && (nxt.startsWith(" ") || /^[A-Za-z]/.test(nxt))) eligible.push(i);
    }
    const pMsg = Math.min(0.95, rates.double_comma * (0.6 + 0.25 * level));
    if (eligible.length && rng.random() < pMsg) {
      const picks = eligible
        .map(idx => ({ idx, key: rng.random() }))
        .sort((a, b) => a.key - b.key)
        .slice(0, level < 3 ? 1 : 2)
        .map(x => x.idx)
        .sort((a, b) => a - b);
      for (const idx of picks) {
        const around = segs.slice(Math.max(0, idx - 1), idx + 2).map(s => s.text).join("");
        if (around.includes(",,")) continue;
        replaceSpan(idx, idx + 1, ",,", "yahoo_double_comma");
      }
    }
  }

  // 7. Yahoo space before comma
  if (on("yahoo_space_before_comma")) {
    const pMsg = Math.min(0.95, rates.space_before_comma * (0.6 + 0.25 * level));
    if (rng.random() < pMsg) {
      for (let i = 1; i < segs.length; i++) {
        if (segs[i].text !== "," || segs[i].kind !== "punct") continue;
        const prev = segs[i - 1].text;
        const around = segs.slice(Math.max(0, i - 1), i + 2).map(s => s.text).join("");
        if (prev && /[A-Za-zÀ-ÖØ-öø-ÿ]$/.test(prev) && !around.includes(",,") && !prev.endsWith(" ")) {
          replaceSpan(i, i + 1, " ,", "yahoo_space_before_comma");
          break;
        }
      }
    }
  }

  // 8. Experimental double period (longer messages only)
  if (on("experimental_double_period") && full().length > 50) {
    const pMsg = rates.double_period * (0.6 + 0.2 * level);
    if (rng.random() < pMsg) {
      for (let i = 1; i < segs.length - 2; i++) {
        if (segs[i].text !== "." || segs[i].kind !== "punct") continue;
        const prev = segs[i - 1].text;
        const after = segs.slice(i + 1, i + 3).map(s => s.text).join("");
        if (prev && /[A-Za-zÀ-ÖØ-öø-ÿ]$/.test(prev) && /^\s+[a-z]/.test(after)) {
          replaceSpan(i, i + 1, "..", "experimental_double_period");
          break;
        }
      }
    }
  }

  // 9. Restrained exclamation
  if (on("restraint_exclamation_reduction")) {
    for (let i = 0; i < segs.length; i++) {
      if (segs[i].text === "!" && segs[i].kind === "punct" && rng.random() < 0.82) {
        replaceSpan(i, i + 1, ".", "restraint_exclamation_reduction");
      }
    }
  }

  // 10. ALL-CAPS reduction
  if (on("restraint_allcaps_reduction")) {
    for (let i = 0; i < segs.length; i++) {
      const w = segs[i].text;
      if (segs[i].kind !== "word" || w.length < 3 || !/^[A-Za-z]+$/.test(w) || w !== w.toUpperCase()) continue;
      if (PROTECTED_PROPER_NOUNS.has(w.toLowerCase()) || w.length <= 4 || rng.random() > 0.88) continue;
      replaceSpan(i, i + 1, w[0].toUpperCase() + w.slice(1).toLowerCase(), "restraint_allcaps_reduction");
    }
  }

  // 11. Generic politeness markers
  if (on("restraint_please_reduction")) {
    for (let i = 0; i < segs.length; i++) {
      if (segs[i].kind !== "word" || segs[i].text.toLowerCase() !== "please" || rng.random() > 0.7) continue;
      const prev = segs.slice(Math.max(0, i - 3), i).map(s => s.text).join("").toLowerCase();
      if (prev.includes("not ") || prev.includes("if ")) continue;
      const nxt = segs.slice(i + 1, i + 3).map(s => s.text).join("");
      replaceSpan(i, i + 1, nxt.startsWith(" ") ? "" : " ", "restraint_please_reduction");
      break;
    }
  }

  // 12. Short-message compression
  if (on("struct_short_message_compression")) {
    const patterns = [...FILLERS_LIGHT];
    if (level >= 2) patterns.push(...FILLERS_MEDIUM);
    if (level >= 3) patterns.push(...FILLERS_HEAVY);
    for (const rx of patterns) {
      const text = full();
      const m = text.match(rx);
      if (!m) continue;
      const start = m.index, end = m.index + m[0].length;
      let pos = 0, si = null, sj = null, blocked = false;
      for (let idx = 0; idx < segs.length; idx++) {
        const a = pos, b = pos + segs[idx].text.length;
        if (b > start && a < end && !["word", "space", "punct", "changed"].includes(segs[idx].kind)) blocked = true;
        if (si === null && b > start) si = idx;
        if (b >= end) { sj = idx + 1; break; }
        pos = b;
      }
      if (blocked || si === null || sj === null) continue;
      const low = m[0].trim().toLowerCase().replace(/,$/, "");
      const repl = FILLER_REPLACEMENTS[low] ?? "";
      const newSeg = repl ? repl + " " : "";
      replaceSpan(si, sj, newSeg, "struct_short_message_compression");
    }
  }

  // 13. Single-sentence composition
  if (on("struct_single_sentence") && level >= 2) {
    const text = full();
    const sentences = text.trim().split(/(?<=[.!?])\s+/);
    if (sentences.length >= 2) {
      const p = level === 2 ? 0.55 : 0.85;
      const out = [];
      for (let i = 0; i < sentences.length; i++) {
        const sent = sentences[i];
        if (i > 0 && rng.random() < p) {
          const prev = sentences[i - 1];
          if (prev.endsWith(".") && !/^(But|However|Although|Otherwise|Yet)\b/.test(sent)
              && prev.length + sent.length < 220 && !sent.toLowerCase().includes(" not ") && !sent.toLowerCase().includes(" if ")) {
            const joiner = prev.length > 45 ? "; " : ", ";
            const combined = out[out.length - 1].replace(/[.!?]+$/, "") + joiner + sent;
            log("struct_single_sentence", out[out.length - 1] + " " + sent, combined);
            out[out.length - 1] = combined;
            continue;
          }
        }
        out.push(sent);
      }
      const joined = out.join(" ");
      if (joined !== text.trim() && segs.every(s => ["word", "space", "punct", "changed"].includes(s.kind))) {
        segs = [{ text: joined, kind: "changed", rule: "struct_single_sentence" }];
      } else {
        for (let k = changes.length - 1; k >= 0; k--) if (changes[k].rule_id === "struct_single_sentence") changes.splice(k, 1);
      }
    }
  }

  // 14. Verbless fragments (heavy + opt-in)
  if (on("struct_verbless_fragments") && level >= 3) {
    const text = full().trim();
    if (text.length <= 90 && segs.every(s => ["word", "space", "punct", "changed"].includes(s.kind))) {
      const patterns = [
        [/^(?:The|A|This)\s+([A-Za-z][A-Za-z ]{1,28}?)\s+is\s+(tomorrow|today|tonight|next \w+|on \w+|at \w+|in \w+|fine|ready|ok|okay|good|possible|confirmed|clear|set)\.?$/i, "$1 $2"],
        [/^That\s+(?:sounds|seems|looks)\s+like\s+(?:a|an)?\s*([A-Za-z][A-Za-z -]{1,28}?)\.?$/i, "$1"],
        [/^The\s+([A-Za-z]+)\s+is\s+(confirmed|approved|ready|scheduled|cancelled|canceled)\.?$/i, "$1 $2"],
        [/^(Yes|No|OK|Okay|Sure|Right|Correct|Thanks|Fine)\.?$/i, null],
      ];
      for (const [rx, repl] of patterns) {
        const m = text.match(rx);
        if (!m) continue;
        let out;
        if (repl) out = text.replace(rx, repl).trim();
        else out = m[1].toLowerCase() === "ok" ? "ok" : m[1].toLowerCase();
        if (out && out !== text && rng.random() < 0.5) {
          segs = [{ text: out, kind: "changed", rule: "struct_verbless_fragments" }];
          log("struct_verbless_fragments", text, out);
        }
        break;
      }
    }
  }

  // 15. Imperative openings (tier 3, opt-in)
  if (on("experimental_imperative_openings") && level >= 3) {
    const text = full();
    const m = text.match(/^(?:Could you|Would you|Can you)\s+(?:please\s+)?(call|send|check|tell|get|ask|take|let|look|email|confirm)\b/i);
    if (m && rng.random() < 0.6) {
      const verb = m[1];
      const out = verb[0].toUpperCase() + verb.slice(1) + text.slice(m[0].length);
      segs = [{ text: out, kind: "changed", rule: "experimental_imperative_openings" }];
      log("experimental_imperative_openings", text.slice(0, m[0].length), verb);
    }
  }

  // 16. Question-only selection (never drops factual statements)
  if (on("bb_question_only_selection") && level >= 3) {
    const text = full().trim();
    const parts = text.split(/(?<=[.!?])\s+/);
    if (parts.length >= 2) {
      const questions = parts.filter(p => p.endsWith("?"));
      const statements = parts.filter(p => !p.endsWith("?"));
      if (questions.length && !statements.length && questions.every(q => q.length <= 60)
          && rng.random() < rates.question_only * 2) {
        const out = questions.join(" ");
        segs = [{ text: out, kind: "changed", rule: "bb_question_only_selection" }];
        log("bb_question_only_selection", text, out);
      }
    }
  }

  const result = full();
  return {
    original: text, transformed: result, profile, intensity, seed,
    changes, enabled_rules: [...enabled].sort(),
    stats: { original_chars: text.length, transformed_chars: result.length, change_count: changes.length },
  };
}
