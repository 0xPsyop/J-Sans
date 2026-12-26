# Punctuation Analysis — Validation of Punctuation Findings

**Unit of analysis.** Unless stated, rates are per-message proportions with Wilson 95% CIs; "pooled per-1,000-token" figures are shown for comparability with the original study but inference rests on the per-message analyses. EP = Epstein-attributed corpus (n=2,222), OC = same-archive correspondent corpus (n=4,020).

---

## 1. Double commas (original: 21.9% vs 3.7%)

**Presence.** EP 21.9% [Wilson 0.201, 0.238] vs OC 3.7% [0.031, 0.043]; RR 5.94 [4.9, 7.2]; Cohen's h 0.59; p = 3.0e-110. Thread-aware cluster bootstrap CI for the EP rate: [0.201, 0.235] — the naive interval and the thread-aware interval coincide because double-comma messages are spread across many conversations.

**Volume and form.** 900 comma-runs in EP vs 247 in OC. Run lengths in EP: exactly two 79%, three 19%, four+ 2%. Per-1,000-token pooled rate: EP 9.7 vs OC 0.7. 7.6% of EP messages (168/2,222) contain **two or more** double-comma runs in the same message.

**Position — do they replace conventional commas?** Yes: 82% of runs sit **directly attached to the preceding word** (no space), 86% are followed by a normal space, only 5% occur at a sentence end (45/900), and the rest are mid-sentence. **67% of EP runs occupy the exact `word,, word` position** of a conventional single comma (directly after a word character, before whitespace + word character), vs 56% of OC runs. Double commas are a **doubled delimiter** typed where a single comma belongs, not a spacing variant of any other punctuation.

**Length dependence.** The rate rises with message length: ≤50 chars 6.7% (vs OC 1.6%); 51–100: 24.9%; 101–300: 43.1%; >300: 53.6% (vs OC 3.3%) — the rate ratio grows from 4.2 to 16.1. Double commas appear where commas appear: in comma-bearing (longer) messages. This is an **opportunity effect**, not a change of habit.

**Concentration — stable habit or subset?** Distributed, not idiosyncratic to one correspondent: the highest-rate frequent correspondent writes 51% double-comma messages but accounts for only 10% of all double-comma messages while writing 4.2% of messages; the next frequent correspondents sit at 32%, 29%, 24%, 23%, 20%. Per-year EP rates: 2005–2008 = 23%, 27%, 30%, 22% (stable within the era), then the collapse.

**Era.** 27.0% (jeeproject, 2002–08) → 2.2% (jeevacation, 2013–19); era RR 0.081 [0.04, 0.15]; the correspondents' rate also falls (4.1% → 1.5%) but far less.

**Verdict.** A genuine, stable, widely distributed writing habit **of the Yahoo webmail era only**. It is a reliable marker for 2002–2008 material and its *absence* is expected in 2013–2019 material. Practical distinctiveness within the Yahoo era is moderate (message-level AUC 0.59). Confidence tier 2 (era-conditional).

## 2. Comma frequency and placement (original: 77.9 vs 47.1 per 1,000 tokens)

**The aggregation paradox.** The original pooled comparison is arithmetically correct but statistically and practically misleading:
- **Typical message:** EP median **0 commas** vs OC median 2; 57% of EP messages contain no comma at all vs 37% of OC. The rank comparison of per-message comma density gives rank-biserial −0.046 (p = 0.0015): the *typical* Epstein message is slightly **less** comma-dense than the typical correspondent message.
- **Comma-bearing messages:** when he does use commas, he uses more (per-message density mean 70.8 vs 43.9 per 1,000 tokens among all messages; pooled 77.9 vs 47.1). His long messages are comma-rich — 53.6% of his >300-character messages carry a double comma — and his comma-less messages are the majority.

The original p-value (≈1e-280) came from treating 470,898 tokens as independent observations; the honest per-message test gives p = 0.0015 with a trivial effect and AUC 0.523. **Comma rate is not a usable discriminator**; it is a real descriptive property (comma-dense long messages, comma-less short messages) driven by message composition.

**Placement.** EP: 7,241 commas — 1,273 preceded by a space (17.6% of commas), 1,375 glued to the following word (",word" without space, 19.0% of commas), 43 at line start, 86 in `, ,` patterns, comma-run doubling covered above. OC: 17,846 commas — 591 space-preceded (3.3%), 1,869 glued (10.5%). The dominant EP signature is **spacing irregularity around commas** rather than elevated frequency.

**Sentence length and commas.** Both corpora couple sentence length to comma count (Spearman rho EP 0.653, OC 0.550). The first comma in a sentence appears at a similar relative position in both corpora (0.345 vs 0.326 of sentence length).

**Era.** Median per-message density is 0.0 in both eras; the between-era Mann-Whitney on densities is significant (p = 1.2e-6) but the practical difference is invisible at the message level.

**Verdict.** Confidence tier 3 (descriptively interesting, not a discriminator). The original "strong marker" classification is withdrawn; the *placement* irregularities (space before comma, no space after) are the supported part of the comma story and are reported separately below.

## 3. Double periods (original: 20.1% vs 12.6%)

**Presence.** EP 20.1% [0.184, 0.219] vs OC 12.6%; RR 1.59 [1.40, 1.81]; Cohen's h 0.20; AUC 0.537 — the weakest of the "strong" markers.

**Forms and placement.** Exact `..`: 424 EP messages (900 occurrences; 9.7 vs 2.1 per 1,000 tokens pooled). `. .` (dot-space-dot): 65 EP vs 39 OC messages. Three-dot runs: 262 EP vs 512 OC messages; four-plus runs: 106 vs 292. Position of `..` in EP: 96% mid-message, 93% attached to the preceding word, 81% followed by a space, 97% before a lowercase letter or end — i.e. a **mid-sentence pause** ("word.. next"), not a sentence boundary. These are several distinct behaviours sharing one detector: `..` as doubled period, `. .` as spaced variant, and 3+/4+ runs as ellipsis-family.

**Relationship with double commas.** Co-occur in the same messages: phi = 0.287 (p = 4.8e-37); 203 EP messages carry both, 283 double-comma only, 243 double-period only — overlapping but distinct habits.

**Length interaction (decisive).** In ≤50-character messages EP **does not differ** from OC (3.6% vs 5.1%); the difference emerges only in longer messages (101–300: 39.7% vs 14.0%; >300: 73.2% vs 14.0%). Like comma doubling, `..` is an **opportunity** behaviour: more sentence boundaries, more chances to double one.

**Era.** 23.1% → 8.3% (era RR 0.359).

**Verdict.** Confidence tier 3: statistically supported, genuinely present, but a weak discriminator (AUC 0.54) whose aggregate difference is largely a length/opportunity effect and which is era-limited. One consistent behaviour family: the doubled-delimiter typing habit (`..`, `,,`) of the Yahoo era.

## 4. Space before comma (original: 13.7 vs 1.56 per 1,000 tokens)

**Presence.** EP 19.1% vs OC 7.6% of messages; RR 2.50 [2.0, 3.1]; AUC 0.557. Totals: 1,273 EP vs 591 OC occurrences; pooled 13.7 vs 1.56 per 1,000 tokens (8.8×).

**Positional distribution.** What precedes the space: a letter in 81% of EP cases (1,033), punctuation 14% (183), digit 2%. 158 EP occurrences (12%) are part of a comma run (" ,,"), 153 are standalone " ,". The behaviour is not a numeric-formatting artifact (dates/prices): it attaches to ordinary words.

**Relationship to double commas.** Strong co-occurrence (phi 0.424) — the two habits travel together in the Yahoo era, but the space-before-comma survives the era change far better.

**Era and stability.** 21.0% → 11.8% (era RR 0.56): declines but persists. Per-year: 11–25% across 2005–2008, 2–17% across 2013–2019. Concentration: rate varies by frequent correspondent between 17% and 40%.

**Artifact check.** The corpus cleaning replaces URLs with a single space and collapses multiple spaces; URL removal consumes trailing non-space characters (including commas) and **cannot create** a space-before-comma. No artifact pathway exists.

**Verdict.** Confidence tier 2 (supported, era-sensitive, moderate discriminator).

## 5. Combined punctuation picture

The supported punctuation core of the Yahoo era is a **doubled-delimiter habit** — `,` typed as `,,` and `.` typed as `..`, both attached directly to the preceding word, both appearing in comma/period-rich (longer) messages, both co-occurring in the same messages — plus **spacing irregularity** around commas (space before, no space after). All of these collapse or shrink after 2008 (device/client change is one candidate cause; the analysis in `era_comparison.md` separates what is Epstein-specific from what changed for everyone). The comma *frequency* finding of the original study does not survive proper units of analysis; the comma *placement* findings do.
