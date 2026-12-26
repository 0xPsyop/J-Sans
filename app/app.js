import { loadRules, transform, fetchJson, INTENSITY_LEVEL } from "./engine.js";

const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const pct = v => v === null || v === undefined ? "—" : `${(v * 100).toFixed(1)}%`;
const num = v => v === null || v === undefined ? "—" : Number(v).toFixed(2);

function showBanner(message) {
  let banner = $("#app-error");
  if (!banner) {
    banner = document.createElement("div");
    banner.id = "app-error";
    banner.className = "note error-banner";
    banner.setAttribute("role", "alert");
    document.querySelector("main").prepend(banner);
  }
  banner.innerHTML = `<strong>Some interactive features could not start.</strong> ${esc(message)}`;
}

function showSectionError(selector, message) {
  const el = $(selector);
  if (el) el.innerHTML = `<div class="note error-banner" role="alert"><strong>Could not load this section.</strong> ${esc(message)}</div>`;
}

function sizeLabel(bytes) {
  if (bytes === null || bytes === undefined) return "";
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${bytes} B`;
}

const FEATURE_UI = [
  { tag: "calt", label: "core contextual lowercase message openings", rule: "core_lowercase_message_openings" },
  { tag: "ss01", label: "stable corpus profile (message + sentence openings)", rule: "core_lowercase_sentence_openings" },
  { tag: "ss02", label: "Yahoo 2002–2008 double comma + comma spacing", rule: "yahoo_double_comma" },
  { tag: "ss03", label: "BlackBerry 2013–2019 contractions", rule: "bb_apostropheless_contractions" },
  { tag: "ss04", label: "73 verified spelling deviations", rule: "ss04_verified_spelling_deviations" },
  { tag: "ss05", label: "complete Epsteinmaxx composite profile", rule: "experimental_double_period" },
];

const FONT_PROFILE_FEATURES = {
  core: ["calt", "ss01"],
  yahoo: ["calt", "ss01", "ss02"],
  blackberry: ["calt", "ss01", "ss03"],
  // ss05 is a real composite OpenType feature, not a UI alias: the GSUB
  // table itself contains calt + ss01 + ss02 + ss03 + ss04 + punctuation.
  experimental: ["ss05"],
};

const FONT_PROFILE_STATUS = {
  core: "calt + ss01 — Core",
  yahoo: "calt + ss01 + ss02 — Yahoo",
  blackberry: "calt + ss01 + ss03 — BlackBerry",
  experimental: "ss05 — Epsteinmaxx",
};

function sameFeatureSet(a, b) {
  return a.size === b.size && [...a].every(tag => b.has(tag));
}

function activeFontProfile(active) {
  return Object.keys(FONT_PROFILE_FEATURES).find(
    key => sameFeatureSet(active, new Set(FONT_PROFILE_FEATURES[key]))
  ) || null;
}

function fontProfileStatus(active) {
  const profile = activeFontProfile(active);
  if (profile) return FONT_PROFILE_STATUS[profile];
  return active.size ? `${[...active].join(" + ")} — custom` : "none";
}

function featureSettings(active) {
  return Object.fromEntries(FEATURE_UI.map(f => [f.tag, active.has(f.tag) ? 1 : 0]));
}

function initFontPlayground() {
  const input = $("#font-input");
  const output = $("#font-output");
  const status = $("#font-feature-status");
  const label = $("#font-output-label");
  const toggles = $("#font-features");
  const active = new Set(FONT_PROFILE_FEATURES.experimental);
  let reveal = false;

  toggles.innerHTML = FEATURE_UI.map(f => `
    <label class="toggle ${active.has(f.tag) ? "on" : ""}" data-tag="${f.tag}">
      <input type="checkbox" ${active.has(f.tag) ? "checked" : ""}>
      <span class="tag">${f.tag}</span> ${esc(f.label)}
    </label>`).join("");

  const render = () => {
    output.textContent = input.value;
    output.classList.toggle("smart", !reveal);
    output.classList.toggle("plain", reveal);
    output.style.fontFeatureSettings = reveal
      ? '"calt" 0, "ss01" 0, "ss02" 0, "ss03" 0, "ss04" 0, "ss05" 0'
      : Object.entries(featureSettings(active)).map(([k, v]) => `"${k}" ${v}`).join(", ") + ', "liga" 1';
    status.textContent = reveal ? "ORIGINAL TEXT" : fontProfileStatus(active);
    label.textContent = reveal ? "Original text reveal (features disabled)" : "Rendered output (visual substitutions)";
    $("#font-reveal").textContent = reveal ? "Show smart rendering" : "Reveal original text";
    // Keep the profile selector honest: a manual toggle that no longer matches
    // a preset clears the preset highlight rather than claiming it is active.
    const matchedProfile = activeFontProfile(active);
    document.querySelectorAll("#font-profiles button").forEach(b => {
      b.classList.toggle("active", b.dataset.profile === matchedProfile);
    });
    toggles.querySelectorAll(".toggle").forEach(el => {
      const on = active.has(el.dataset.tag);
      el.classList.toggle("on", on);
      el.querySelector("input").checked = on;
    });
  };

  toggles.addEventListener("change", e => {
    const tag = e.target.closest(".toggle")?.dataset.tag;
    if (!tag) return;
    if (e.target.checked) active.add(tag); else active.delete(tag);
    reveal = false;
    render();
  });
  $("#font-profiles").addEventListener("click", e => {
    const btn = e.target.closest("button[data-profile]");
    if (!btn) return;
    document.querySelectorAll("#font-profiles button").forEach(b => b.classList.toggle("active", b === btn));
    active.clear();
    FONT_PROFILE_FEATURES[btn.dataset.profile].forEach(t => active.add(t));
    reveal = false;
    render();
  });
  $("#font-reveal").addEventListener("click", () => { reveal = !reveal; render(); });
  input.addEventListener("input", render);
  render();
}

/** Word-level diff for transparent highlighting of rewritten text. */
function diffHighlight(original, transformed, categories) {
  const tok = s => s.match(/\s+|[^\s]+/g) || [];
  const a = tok(original), b = tok(transformed);
  const m = a.length, n = b.length;
  // LCS table (inputs are short interactive messages).
  const dp = Array.from({ length: m + 1 }, () => new Uint16Array(n + 1));
  for (let i = m - 1; i >= 0; i--) {
    for (let j = n - 1; j >= 0; j--) {
      dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const added = [];
  let i = 0, j = 0;
  while (i < m && j < n) {
    if (a[i] === b[j]) { i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) i++;
    else { added.push(j); j++; }
  }
  while (j < n) { added.push(j); j++; }
  const addedSet = new Set(added);
  const queue = categories.slice();
  let fallback = 0;
  return b.map((t, idx) => {
    if (!addedSet.has(idx)) return esc(t);
    const cat = queue.length ? queue.shift() : (["orthographic", "punctuation", "structural"][fallback++ % 3]);
    return `<span class="diff-mark ${cat}" title="${cat} substitution">${esc(t)}</span>`;
  }).join("");
}

const RULE_LABELS = {
  core_lowercase_message_openings: "Lowercase message opening",
  core_lowercase_sentence_openings: "Lowercase sentence openings",
  ss04_verified_spelling_deviations: "Verified spelling deviations",
  struct_short_message_compression: "Short-message compression",
  struct_single_sentence: "Single-sentence composition",
  struct_greeting_suppression: "Greeting suppression",
  restraint_exclamation_reduction: "Restrained exclamation marks",
  restraint_allcaps_reduction: "Reduced ALL-CAPS",
  yahoo_double_comma: "Yahoo-era double commas",
  yahoo_space_before_comma: "Yahoo-era comma spacing",
  bb_apostropheless_contractions: "BlackBerry apostrophe-less contractions",
  bb_question_only_selection: "BlackBerry question-only selection",
  experimental_double_period: "epsteinmaxx double periods",
  struct_verbless_fragments: "Verbless fragments (heavy)",
  experimental_imperative_openings: "epsteinmaxx imperative openings",
  restraint_please_reduction: "Reduced 'please'",
};

async function initTransformer(db) {
  const input = $("#tx-input");
  const output = $("#tx-output");
  const intensity = $("#tx-intensity");
  const intensityLabel = $("#tx-intensity-label");
  const seed = $("#tx-seed");
  const toggles = $("#tx-rule-toggles");
  const changes = $("#tx-changes");
  let profile = "experimental";
  let overrides = {};

  toggles.innerHTML = db.style.rules
    .filter(r => r.implementation !== "documentation_only")
    .sort((a, b) => a.tier - b.tier || a.id.localeCompare(b.id))
    .map(r => `
      <div class="rule-toggle-row">
        <div>
          <strong>${esc(RULE_LABELS[r.id] || r.id)}</strong>
          <span class="tier">T${r.tier}${r.opentype_feature ? " · " + r.opentype_feature : " · text"}</span>
          <div class="desc">${esc(r.description)}</div>
        </div>
        <input type="checkbox" data-rule="${r.id}" aria-label="${esc(RULE_LABELS[r.id] || r.id)}">
      </div>`).join("");

  const render = () => {
    const level = Number(intensity.value);
    intensityLabel.textContent = ["", "Light", "Medium", "Heavy"][level];
    const result = transform(input.value, db, {
      profile, intensity: intensityLabel.textContent.toLowerCase(), seed: Number(seed.value) || 0, features: overrides,
    });
    const cats = result.changes.map(c => c.category);
    output.innerHTML = diffHighlight(result.original, result.transformed, cats);
    $("#tx-orig-count").textContent = `${result.stats.original_chars} chars`;
    $("#tx-out-count").textContent = `${result.stats.transformed_chars} chars · ${result.changes.length} edits`;
    changes.innerHTML = result.changes.length
      ? result.changes.map(c => {
          const ev = Object.entries(c.evidence).filter(([k]) => ["epstein_rate", "comparison_rate", "rate_ratio", "univariate_auc"].includes(k))
            .map(([k, v]) => `${k.replace("_", " ")}: ${typeof v === "number" ? num(v) : v}`).join(" · ");
          return `<li><span class="rid">${esc(c.rule_id)}</span> [${c.category}]<br>
            <code>${esc(c.before.slice(0, 60))}</code> → <code>${esc(c.after.slice(0, 60) || "(removed)")}</code>
            ${ev ? `<div class="ev">${esc(ev)}</div>` : ""}</li>`;
        }).join("")
      : `<li style="color:var(--muted)">No rules fired for this input under the current profile and settings.</li>`;
    // Sync toggle checkboxes with profile defaults + overrides.
    toggles.querySelectorAll("input[data-rule]").forEach(cb => {
      const id = cb.dataset.rule;
      cb.checked = id in overrides ? overrides[id] : result.enabled_rules.includes(id);
    });
  };

  toggles.addEventListener("change", e => {
    const id = e.target.dataset.rule;
    if (id) { overrides[id] = e.target.checked; render(); }
  });
  $("#tx-profiles").addEventListener("click", e => {
    const btn = e.target.closest("button[data-profile]");
    if (!btn) return;
    document.querySelectorAll("#tx-profiles button").forEach(b => b.classList.toggle("active", b === btn));
    profile = btn.dataset.profile;
    overrides = {};
    render();
  });
  input.addEventListener("input", render);
  intensity.addEventListener("input", render);
  seed.addEventListener("input", render);
  $("#tx-reset").addEventListener("click", () => {
    input.value = "Hi there, I just wanted to let you know that the meeting is tomorrow. Please call me when you have a chance, we should discuss it! I'm absolutely sure the attorney will be available. Thank you.";
    profile = "experimental"; overrides = {}; seed.value = "2008"; intensity.value = "2";
    document.querySelectorAll("#tx-profiles button").forEach(b => b.classList.toggle("active", b.dataset.profile === "experimental"));
    render();
  });
  $("#tx-copy").addEventListener("click", async e => {
    const text = transform(input.value, db, {
      profile, intensity: ["", "light", "medium", "heavy"][Number(intensity.value)],
      seed: Number(seed.value) || 0, features: overrides,
    }).transformed;
    try { await navigator.clipboard.writeText(text); e.target.textContent = "Copied!"; }
    catch { e.target.textContent = "Select & copy output"; }
    setTimeout(() => { e.target.textContent = "Copy transformed"; }, 1600);
  });
  render();
}

function barRow(label, value, max, cls = "", integer = false) {
  const width = max ? Math.max(1, (value / max) * 100) : 0;
  const shown = integer ? Math.round(value) : (value < 10 ? num(value) : Math.round(value));
  return `<div class="bar-row"><span>${esc(label)}</span><div class="bar-track"><div class="bar-fill ${cls}" style="width:${width.toFixed(1)}%"></div></div><span class="bar-val">${shown}</span></div>`;
}

async function initDownloads() {
  const manifest = await fetchJson(new URL("./data/downloads.json", import.meta.url), "download catalogue");
  if (!manifest || !Array.isArray(manifest.variations) || manifest.variations.length === 0) {
    throw new Error("Download catalogue is empty or malformed.");
  }
  const urlFor = file => new URL(file, import.meta.url).href;
  const bundleEl = $("#download-bundle");
  if (manifest.bundle && bundleEl) {
    const b = manifest.bundle;
    bundleEl.innerHTML = `
      <div>
        <div class="mono-label">Complete family bundle</div>
        <h3>All ${manifest.variations.length} variations, one archive</h3>
        <p>${esc(b.description || "")} Includes the SIL OFL licence and installation notes.</p>
      </div>
      <a class="btn accent download-btn" href="${esc(urlFor(b.file))}" download="${esc(b.filename || "j-sans-fonts.zip")}" type="${esc(b.mime || "application/zip")}">
        Download ${esc(b.format || "ZIP")} · ${esc(b.size_label || sizeLabel(b.size_bytes))}
      </a>`;
  }
  let fileCount = 0;
  $("#download-grid").innerHTML = manifest.variations.map(v => {
    const files = Array.isArray(v.files) ? v.files : [];
    fileCount += files.length;
    return `
      <article class="download-card">
        <div class="download-card-head">
          <div>
            <div class="mono-label">${esc(v.family || "J Sans")} · weight ${esc(v.weight || "—")}</div>
            <h3>${esc(v.style || "Font")}</h3>
          </div>
          <span class="chip accent">${esc(v.weight || "")}</span>
        </div>
        <p class="download-note">${esc(v.note || "")}</p>
        <ul class="download-files">
          ${files.map(f => `
            <li>
              <a class="download-link" href="${esc(urlFor(f.file))}" download="${esc(f.filename || f.file.split("/").pop())}" type="${esc(f.mime || "application/octet-stream")}">
                <span class="download-format">${esc(f.format || "")}</span>
                <span class="download-meta">
                  <code>${esc(f.filename || f.file.split("/").pop())}</code>
                  <span class="download-size">${esc(f.size_label || sizeLabel(f.size_bytes))}</span>
                </span>
                <span class="download-action">Download</span>
              </a>
            </li>`).join("")}
        </ul>
      </article>`;
  }).join("");
  const count = $("#download-count");
  if (count) count.textContent = `${manifest.variations.length} variations · ${fileCount} binary files`;
}

async function initResearch(db) {
  const data = await fetchJson(new URL("./data/research_charts.json", import.meta.url), "research chart data");
  const spelling = db.spelling;
  const styleRules = db.style;
  const d = data.discrimination;

  $("#research-stats").innerHTML = [
    [d.original_heldout_auc.toFixed(4), "Original held-out AUC (reproduced)"],
    [`${d.grouped_cv_auc_mean.toFixed(3)} ± ${d.grouped_cv_auc_sd.toFixed(3)}`, "Thread-aware grouped CV AUC"],
    [String(data.corpus.ep_messages), "Conservatively attributed messages"],
    [String(spelling.category_counts["1_verified_recurring_deviation"]), "Verified recurring spelling deviations"],
  ].map(([fig, cap]) => `<div class="stat"><div class="figure">${fig}</div><div class="caption">${esc(cap)}</div></div>`).join("");

  const maxTier = Math.max(...data.tier_counts);
  $("#chart-tiers").innerHTML = data.tier_bars.map(([l, v]) => barRow(l, v, maxTier, "accent", true)).join("");
  const maxSpell = Math.max(...data.spelling_counts);
  $("#chart-spelling").innerHTML = data.spelling_categories.map(([l, v]) => barRow(l, v, maxSpell, "", true)).join("");

  const comps = data.comparisons;
  const maxRate = Math.max(...comps.flatMap(c => [c[1] ?? 0, c[2] ?? 0]));
  $("#chart-rates").innerHTML = comps.map(([l, ep, oc]) => `
    <div style="margin:8px 0">
      <div class="mono-label" style="letter-spacing:.02em">${esc(l)}</div>
      ${barRow("Epstein", (ep ?? 0) * 100, maxRate * 100)}
      ${barRow("Correspondents", (oc ?? 0) * 100, maxRate * 100, "oc")}
    </div>`).join("");

  const eras = data.era_comparison;
  const maxEra = Math.max(...eras.flatMap(e => [e[1] ?? 0, e[2] ?? 0]));
  $("#chart-era").innerHTML = eras.map(([l, y, b]) => `
    <div style="margin:8px 0">
      <div class="mono-label" style="letter-spacing:.02em">${esc(l)}</div>
      ${barRow("Yahoo 2002–08", (y ?? 0) * 100, maxEra * 100)}
      ${barRow("BlackBerry 2013–19", (b ?? 0) * 100, maxEra * 100, "oc")}
    </div>`).join("");

  $("#feature-table tbody").innerHTML = data.features.map(f => `
    <tr>
      <td><strong>${esc(f.feature)}</strong><div style="color:var(--muted);font-size:11px">${esc(f.definition)}</div></td>
      <td class="tier${f.tier}">Tier ${f.tier}<div style="font-size:10px;font-weight:400">${esc(f.tier_label.replace(/_/g, " "))}</div></td>
      <td>${pct(f.epstein_rate)}</td><td>${pct(f.comparison_rate)}</td><td>${num(f.rate_ratio)}</td><td>${num(f.auc)}</td>
      <td>${esc(f.era_result || "—")}</td><td>${esc(f.caveats || "—")}</td>
    </tr>`).join("");

  $("#spelling-table tbody").innerHTML = spelling.verified_entries.map(e => `
    <tr><td><code>${esc(e.token)}</code></td><td>${esc(e.canonical)}</td><td>${e.ep_occurrences}</td><td>${e.distinct_texts}</td><td>${esc(Object.keys(e.ep_years).join(", "))}</td></tr>`).join("");

  const supportedForms = new Set(styleRules.contraction_forms.filter(c => c.supported_for_substitution).map(c => c.plain));
  $("#contraction-table tbody").innerHTML = data.contractions.map(c => {
    const supported = supportedForms.has(c.plain);
    return `<tr>
      <td><code>${esc(c.plain)}</code></td><td>${esc(c.canonical)}</td><td>${c.ambiguous ? "yes" : "no"}</td>
      <td>${c.ep_plain} / ${c.ep_apostrophe}</td><td>${pct(c.ep_plain_rate)}</td>
      <td>${c.jeeproject_plain}</td><td>${c.jeevacation_plain}</td>
      <td>${supported ? "Yes (ss03 / BB)" : "No — protected or insufficient"}</td>
    </tr>`;
  }).join("");
}

async function main() {
  // These panels only need the bundled webfont and work even if a data file fails.
  initFontPlayground();
  await initDownloads().catch(err => {
    console.error(err);
    showSectionError("#downloads-error", err.message || String(err));
  });

  let db;
  try {
    db = await loadRules();
  } catch (err) {
    console.error(err);
    showBanner(err.message || String(err));
    const toggles = $("#tx-rule-toggles");
    if (toggles) {
      toggles.innerHTML = `<div class="note error-banner" role="alert"><strong>Rule data unavailable.</strong> ${esc(err.message || String(err))}</div>`;
    }
    return;
  }
  try {
    await initTransformer(db);
  } catch (err) {
    console.error(err);
    showBanner(err.message || String(err));
  }
  await initResearch(db).catch(err => {
    console.error(err);
    showSectionError("#research-error", err.message || String(err));
  });
}
main().catch(err => {
  console.error(err);
  showBanner(err?.message || String(err));
});
