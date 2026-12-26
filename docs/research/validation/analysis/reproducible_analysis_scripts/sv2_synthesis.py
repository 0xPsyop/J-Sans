#!/usr/bin/env python3
"""
sv2_synthesis.py -- Phase 7: consolidate all validated findings into the
final feature table with confidence tiers 1-5.

Tier definitions:
  1 robust_and_distinctive    consistently observed, statistically supported,
                              meaningfully different from correspondents
  2 supported_context_dependent  supported but materially affected by writing
                              era, message type or measurement context
  3 descriptively_interesting recurring characteristic with limited ability to
                              separate the corpora
  4 insufficiently_supported  weak, unstable, or affected by measurement issues
  5 not_distinctive           no reliable separation from the comparison corpus

Writes work/sv2_synthesis.json.
"""
import json, sys
sys.path.insert(0, "/home/z/my-project/scripts")

P = json.load(open("/home/z/my-project/work/sv2_punct.json"))
S = json.load(open("/home/z/my-project/work/sv2_structure.json"))
E = json.load(open("/home/z/my-project/work/sv2_era.json"))
V = json.load(open("/home/z/my-project/work/sv2_validation.json"))
T = json.load(open("/home/z/my-project/work/sv2_tagline_corrected.json"))
SV = json.load(open("/home/z/my-project/work/sv2_strict_verbless.json"))
SP = json.load(open("/home/z/my-project/work/sv2_spelling.json"))

def era_of(name):
    for r in E["features"]:
        if r["feature"] == name:
            return r
    return None

rows = []

def add(feature, definition, original, new, ep, oc, rr, h, auc, p, era, tier, thread_val, caveats):
    rows.append({
        "feature": feature, "definition": definition,
        "original_finding": original, "new_validated_finding": new,
        "ep_rate": ep, "comparison_rate": oc,
        "rate_ratio": rr, "cohens_h": h, "univariate_auc": auc,
        "p_value": p, "era_result": era, "confidence_tier": tier,
        "thread_aware_validation": thread_val, "methodological_caveats": caveats,
    })

fam = P["orthography_family"]
eraf = {r["feature"]: r for r in E["features"]}

add("msg_initial_lowercase",
    "messages whose first character is lowercase",
    "strong marker: 73.8% vs 12.7%, RR 5.83",
    "confirmed: 73.8% vs 12.7%; RR 5.83; Wilson CIs [0.719,0.756]/[0.117,0.137]; thread-bootstrap CI [0.201,0.235] for the EP rate",
    0.738, 0.127, 5.83, 1.339, fam["msg_initial_lowercase"]["auc"],
    fam["msg_initial_lowercase"]["p_fisher"],
    "era-dependent: 0.800 (2002-08) -> 0.500 (2013-19), q_BH<1e-30; persists in both eras; DiD -0.313 (EP-specific decline beyond the correspondents' change)",
    1,
    "grouped CV holds; stable under all six robustness variants",
    "must be era-matched for use; the BB-era rate is still 4x the contemporaries'"),

add("sent_initial_lowercase",
    "sentences beginning with a lowercase letter (per-sentence rate; presence version for discrimination)",
    "strong marker: 51.3% vs 9.5% of sentences",
    "confirmed: per-sentence 51.3% vs 9.5% (RR 5.41); message-presence version 82.1% vs 30.7% (RR 2.68, h 1.09, AUC 0.757)",
    0.513, 0.095, 5.41, 1.094, fam["sent_initial_lowercase"]["auc"],
    fam["sent_initial_lowercase"]["p_fisher"],
    "era-dependent: 0.881 -> 0.590 (presence); DiD -0.135",
    1, "grouped CV holds", "era-matched use"),

add("single_sentence_messages",
    "messages containing exactly one sentence (original segmentation A)",
    "64.0% vs 17.6%",
    "confirmed and strengthened by measurement audit: 64.0% vs 17.6% raw; tagline-corrected 65.1% vs 20.4% (RR 3.19); robust across segmentation variants B (62.7% vs 16.9%) and C (56.2% vs 8.7%)",
    0.640, 0.176, 3.64, None, None,
    S["single_sentence"]["single_rate_A"]["p_fisher"],
    "era-STABLE: 0.641 (jeeproject) vs 0.635 (jeevacation); the single most era-robust structural signature",
    1,
    "grouped CV holds; stable under all robustness variants except single-message-thread subsets where it weakens (0.446 vs 0.172)",
    "sentence counts in the OC corpus are inflated by surviving non-authored taglines; the corrected contrast is the honest one"),

add("short_message_le50",
    "messages of 50 characters or fewer",
    "50.6% vs 12.7% (median 49 vs 254 chars)",
    "confirmed: 50.6% vs 12.7%, RR 4.0, h 0.86; length AUC 0.79; median 49 vs 254 chars (234 after tagline correction); paired-correspondent control: Epstein's median is shorter than the same correspondent's in 18 of 19 matched pairs",
    0.506, 0.127, 4.0, 0.86, V["heldout_discrimination"]["ablations"]["structure_only"]["cv_auc_mean"],
    S["length"]["share_le50"]["p_fisher"],
    "era-STABLE: 0.508 (2002-08) vs 0.500 (2013-19); DiD -0.267 driven by the OC late-era corpus having longer messages",
    1,
    "grouped CV holds; stable under dedupe and metadata filters; weakens in single-message-thread subsets (0.337 vs 0.223)",
    "the comparison corpus contains quoted chains that lengthen messages; direction of bias is documented"),

add("greeting_absence",
    "messages opening with a greeting word",
    "0.5% vs 12.0% (RR 0.04)",
    "confirmed: 0.5% vs 12.0%, RR 0.041, h -0.57; reply-context control holds (in reply-context messages: 0.46% vs 11.9%); not a thread-context artifact",
    0.005, 0.120, 0.041, -0.57, fam["greeting_start"]["auc"] if "greeting_start" in fam else 0.562,
    S["greeting"]["presence"]["p_fisher"],
    "era-STABLE: 0.005 vs 0.004",
    1, "grouped CV holds",
    "the greeting measure detects greeting WORDS; personalised openings are not separately classified"),

add("verbless_fragment",
    "short (<=8-token) messages containing no verb (corrected strict definition: extended verb lexicon + contraction tokens)",
    "24.5% vs 5.9% (RR 4.14)",
    "confirmed with measurement correction: original definition overestimates by ~1/3 (manual audit: 10 of 30 sampled flags were false positives); strict definition: 20.1% vs 4.5%, RR 4.47, h 0.50",
    0.201, 0.045, 4.47, 0.50, None, SV["strict_verbless"]["p"],
    "era-STABLE: 0.240 vs 0.264 (original def); 0.204 vs 0.221 (strict)",
    1,
    "grouped CV holds; weakens when <=20-char messages are excluded (0.108 vs 0.034) -- the phenomenon lives in the shortest messages by definition",
    "lexicon-based verb detection always risks gaps; the strict variant fixes the audited error classes (contraction tokens carry verbs)"),

add("double_comma",
    "messages containing ',,'",
    "strong marker: 21.9% vs 3.7% (RR 5.94)",
    "confirmed as a genuine Yahoo-era habit: 21.9% vs 3.7%, RR 5.94, h 0.59, thread-bootstrap CI [0.201,0.235]; 900 runs in EP vs 247 in OC; 79% are exactly-two runs attached directly to the preceding word -- a doubled delimiter replacing a conventional comma (67% sit in word,,word position); spread across recipients (top recipient holds 10% of double-comma messages while writing 4.2% of messages); rises with message length (6.7% in <=50-char to 53.6% in >300-char)",
    0.219, 0.037, 5.94, 0.59, P["double_comma"]["message_presence"]["auc"],
    P["double_comma"]["message_presence"]["p_fisher"],
    "ERA-SPECIFIC: 0.270 (2002-08) -> 0.022 (2013-19), era RR 0.08 [0.04,0.15]; per-year rates 22-30% in 2005-08 vs 0-7% in 2013-19; OC also declines (0.041->0.015)",
    2,
    "grouped CV holds",
    "era-collapse makes it unusable for 2013-19 documents; message-level AUC 0.59 is moderate"),

add("contraction_no_apostrophe",
    "apostrophe-less contractions among contraction tokens (corrected: ambiguous homographs removed)",
    "12.6% vs 7.0% (RR 1.81)",
    "measurement error found and corrected: 12 ambiguous plain occurrences were manually classified (8 of 12 EP false positives incl. noun 'ID'; 31 of 138 OC false positives incl. quoted 'Message ID' header remnants); corrected: 11.7% vs 5.5%, RR 2.13 -- the correction STRENGTHENS the contrast because the OC baseline was more contaminated",
    0.117, 0.055, 2.13, P["contractions"]["aggregate_corrected"]["cohens_h"], P["contractions"]["per_message_rate"]["auc"],
    P["contractions"]["aggregate_corrected"]["p_fisher"],
    "ERA-SPECIFIC (rises): 6.7% -> 32.6% corrected (era RR 4.9); OC unchanged (0.023->0.026); DiD +0.058 EP-specific",
    2, "grouped CV holds",
    "within the BlackBerry era the contrast vs contemporaries is large; within the Yahoo era it is small (6.7% vs 2.3%)"),

add("question_only_messages",
    "messages consisting entirely of short questions",
    "6.1% vs 1.9% (RR 3.15)",
    "confirmed: 6.1% vs 1.9%, RR 3.07 after tagline correction (3.15 raw); single-word questions included ('price?', 'schedule?')",
    0.061, 0.019, 3.07, None, None, T["question_only"]["corrected"]["p_fisher"],
    "ERA-SPECIFIC (rises): 0.037 -> 0.155; DiD +0.079 EP-specific",
    2, "grouped CV holds", "tagline questions removed from both sides"),

add("space_before_comma",
    "messages containing a space immediately before a comma",
    "13.7 vs 1.56 per 1000 tokens (RR 8.8 pooled)",
    "confirmed with qualifications: message-presence 19.1% vs 7.6% (RR 2.5); 1,273 EP occurrences vs 591 OC; 81% follow a letter (not digits); 12% are part of comma runs; correlates with double commas (phi 0.42); not a URL-removal artifact (regex semantics verified)",
    0.191, 0.076, 2.5, None, P["space_before_comma"]["per_message_presence"]["auc"],
    P["space_before_comma"]["per_message_presence"]["p_fisher"],
    "era-dependent: 0.210 -> 0.118 (persists in the BB era, unlike double commas); per-year 11-25% (2005-08), 2-17% (2013-19)",
    2, "grouped CV holds", "pooled per-token rate overstates the per-message contrast"),

add("please_usage",
    "messages containing 'please'",
    "1.85 vs 3.61 per 1000 tokens (RR 0.51)",
    "confirmed: message-presence 6.9% vs 24.5% (RR 0.28) -- the per-message contrast is much larger than the per-token one",
    0.069, 0.245, 0.28, None, None, fam["please_presence"]["p_fisher"] if "please_presence" in fam else None,
    "era-dependent: 0.081 -> 0.022; DiD +0.015 (EP-specific decline)",
    2, "grouped CV holds", ""),

add("exclamation_reduction",
    "messages containing '!'",
    "3.43 vs 10.36 per 1000 tokens (RR 0.33)",
    "partially confirmed with a major measurement discovery: a surviving Yahoo tagline ('Tired of spam? Yahoo! Mail has the best spam protection around') contaminated 822/4020 OC and 90/2222 EP messages, adding 971 OC / 103 EP spurious exclamations; tagline-corrected density: 2.32 vs 7.78 per 1000 tokens (RR 0.30); message-presence 7.2% vs 37.3% (RR 0.19, h -0.77, AUC 0.65)",
    0.072, 0.373, 0.19, -0.77, fam["exclaim_presence"]["auc"],
    fam["exclaim_presence"]["p_fisher"],
    "era/period effect: EP 0.084 -> 0.022; OC 0.433 -> 0.062; DiD +0.311 means the OC decline is larger -- the raw early-era contrast is inflated by the tagline contamination",
    2, "grouped CV holds",
    "direction of the bias is documented and corrected"),

add("allcaps_reduction",
    "messages containing an ALL-CAPS word (>=3 letters)",
    "3.83 vs 22.12 per 1000 tokens (RR 0.17)",
    "confirmed: presence 6.4% vs 35.1% (RR 0.18, h -0.76, AUC 0.64)",
    0.064, 0.351, 0.18, -0.76, fam["allcaps_presence"]["auc"], fam["allcaps_presence"]["p_fisher"],
    "EP stable across eras (0.058 vs 0.083); OC early-era rate inflated by quoted header/proper-noun remnants",
    2, "grouped CV holds",
    "the original's caveat about OC inflation is confirmed and extended to the message-presence level"),

add("double_period",
    "messages containing exactly-two dots '..' or dot-space-dot",
    "strong marker: 20.1% vs 12.6% (RR 1.59)",
    "statistically supported but practically weak: RR 1.59, h 0.20, AUC 0.54; mostly a mid-sentence pause (96% mid-message, 97% before lowercase) co-occurring with double commas (phi 0.29); strong length interaction -- in <=50-char messages the rate is 3.6% vs 5.1% (no difference), in >300-char messages 73.2% vs 14%",
    0.201, 0.126, 1.59, 0.20, P["double_period"]["message_presence"]["auc"],
    P["double_period"]["message_presence"]["p_fisher"],
    "era-dependent: 0.231 -> 0.083",
    3, "grouped CV holds",
    "the aggregate difference is largely a length/opportunity effect; not a usable per-message marker"),

add("comma_rate",
    "comma frequency per 1000 tokens (pooled) and per-message density",
    "strong marker: 77.9 vs 47.1 per 1000 tokens (RR 1.65, p ~1e-280)",
    "aggregation paradox documented: the pooled per-token test (invalid unit of analysis) hides that the TYPICAL Epstein message has ZERO commas (median 0 vs 2; 57% vs 37% comma-less) while his comma-bearing messages are denser; per-message density MW p=0.0015 but rank-biserial -0.046 and AUC 0.523 -- statistically present, practically non-distinctive",
    None, None, 1.65, None, P["comma_frequency"]["density_per_1000tokens"]["auc"],
    P["comma_frequency"]["density_per_1000tokens"]["mw"]["p"],
    "era: median per-message density is 0 in both eras; MW between eras p=1.2e-6",
    3, "grouped CV holds",
    "the original's p-value treated 470k tokens as independent observations; the honest per-message analysis demotes this feature"),

add("ellipsis_4plus",
    "messages with runs of 4+ dots",
    "strong marker: 4.8% vs 7.3% (RR 0.66)",
    "statistically supported (q_BH 1.4e-4 after FDR) but practically trivial: h -0.105, AUC 0.512; the OC rate is itself inflated by quoted-article remnants; era DiD +0.041 (OC ellipsis use collapsed more than EP's -- a period effect, not an Epstein trait)",
    0.048, 0.073, 0.66, -0.105, fam["ellipsis_4plus"]["auc"], fam["ellipsis_4plus"]["p_fisher"],
    "period effect dominates: OC 0.187 -> 0.031",
    3, "grouped CV holds", ""),

add("imperative_start",
    "sentences opening with a base-form imperative verb",
    "strong marker: 6.2% vs 3.8% of sentences (RR 1.62)",
    "weaker than reported: the original detector counts interrogatives ('do you have photos...?' without a question mark) and surviving Yahoo ad taglines ('Check out ... on Yahoo!'); strict detector (questions and ad remnants excluded): 4.96% vs 2.89% per sentence (RR 1.72); message-presence 16.2% vs 18.8% -- NO message-level difference",
    0.050, 0.029, 1.72, None, None, None,
    "era-dependent: 0.181 -> 0.087 message-presence (halves)",
    3, "grouped CV holds",
    "per-sentence habit is real but it does not separate messages; concentrated in short messages (14.2% of sentences in <=50-char messages)"),

add("i_lowercase",
    "lowercase standalone 'i' among i-tokens",
    "moderate marker: 13.8% vs 9.7% of i-tokens",
    "fails at the message level: message-presence 8.8% vs 7.5%, RR 1.17, q_BH 0.071 (not significant after FDR); per-token RR 1.42 rests on pooled token counts; AUC 0.507",
    0.088, 0.075, 1.17, 0.048, fam["i_lowercase"]["auc"], fam["i_lowercase"]["p_fisher"],
    "era-STABLE: 0.089 vs 0.085",
    4, "", "downgraded from the original 'moderate'; token-level significance does not survive message-level analysis"),

add("question_sentence_rate",
    "share of sentences that are questions",
    "moderate marker: 7.6% vs 11.3% (RR 0.67)",
    "fails validation on two fronts: (a) 972 OC questions were tagline artifacts (corrected: 6.2% vs 8.2%, RR 0.76); (b) the OC question rate collapsed after 2008 (0.517 -> 0.264 any-question) -- the era-matched contrast largely disappears (EP late-era 0.255 vs OC late 0.264)",
    0.062, 0.082, 0.76, None, None, T["question_sentence_rate"]["corrected"]["p_fisher"],
    "period-confounded: DiD +0.360 (the OC change dominates); within the late era there is no difference",
    4, "",
    "the original 'reduced question frequency' is an artifact of era mixing plus tagline contamination"),

add("ellipsis_3",
    "messages with a 3-dot ellipsis",
    "not distinctive: 14.2% vs 16.3%",
    "confirmed not distinctive (RR 0.87, AUC 0.511)",
    0.142, 0.163, 0.87, -0.059, fam["ellipsis_3"]["auc"], fam["ellipsis_3"]["p_fisher"],
    "period effect: both corpora decline after 2008",
    5, "", ""),

add("no_terminal_punct",
    "messages ending without terminal punctuation",
    "not distinctive: 75.0% vs 71.2%",
    "confirmed: raw RR 1.05; tagline-corrected 73.5% vs 65.0% (RR 1.13) -- still a shared convention of this correspondence circle, not a separator",
    0.750, 0.712, 1.05, 0.087, fam["no_terminal_punct"]["auc"], fam["no_terminal_punct"]["p_fisher"],
    "both high in both eras",
    5, "", ""),

add("signoff_end",
    "messages ending with a sign-off word",
    "not distinctive: 0.9% vs 0.9%",
    "confirmed: 0.9% vs 0.87%",
    0.009, 0.009, 1.03, None, 0.5, S["greeting"]["signoff"]["p_fisher"],
    "stable, near-zero",
    5, "", ""),

add("sentence_length",
    "median sentence length in tokens",
    "9 vs 10 tokens (not interpreted as a marker)",
    "confirmed as a non-finding and explained: the 9-vs-10 medians are a message-composition effect; within multi-sentence messages EP sentences are marginally LONGER (median 11 vs 10, rb +0.05); mean tokens/sentence 14.6 vs 14.8; the short-message style is produced by 2.22x FEWER sentences per message, not shorter sentences",
    None, None, 1.01, None, None, S["sentence_length"]["sentence_len_tokens"]["mw"]["p"],
    "era: 9 vs 10 tokens both eras",
    5, "", "the decomposition answers the research question: message assembly, not sentence length"),

add("first_person_rate",
    "first-person pronouns per 1000 tokens",
    "not distinctive: 27.0 vs 25.7",
    "confirmed not distinctive",
    None, None, 1.05, None, None, None, "stable", 5, "", ""),

out = {"tiers": rows,
       "tier_counts": {str(t): sum(1 for r in rows if r["confidence_tier"] == t) for t in range(1, 6)},
       "spelling_profile": SP["summary"],
       "headline_validation": {
           "reproduction_audit": "parser re-run byte-identical; measurement layer reproduced every original count exactly (486/148 double commas, 446/507 double periods, 1640/509 lowercase starts, 535,975 chars, 92,908 tokens)",
           "grouped_cv_auc": V["heldout_discrimination"]["ablations"]["all_features"]["cv_auc_mean"],
           "random_holdout_reproduction": V["heldout_discrimination"]["random_holdout_auc_reproduction"],
           "leakage": "no material thread-leakage inflation (random 0.9116 vs grouped 0.9123); the original held-out AUC 0.9153 is reproducible and honest at the AUC level",
           "era_stratified": {"yahoo": V["heldout_discrimination"]["era_stratified"]["yahoo_era_only"]["cv_auc_mean"],
                              "blackberry": V["heldout_discrimination"]["era_stratified"]["blackberry_era_only"]["cv_auc_mean"]},
       }}
json.dump(out, open("/home/z/my-project/work/sv2_synthesis.json", "w"), indent=1, default=str)
print(json.dumps(out["tier_counts"], indent=1))
for r in rows:
    print(f"T{r['confidence_tier']} {r['feature']:28s} RR={r['rate_ratio']} h={r['cohens_h']} auc={r['univariate_auc']}")
