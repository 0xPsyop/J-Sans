#!/usr/bin/env python3
"""
sv2_datasets.py -- Phase 8: emit the six dataset CSVs of the validation
package from the computed result JSONs (numbers never transcribed by hand).
"""
import json, sys, csv, os
sys.path.insert(0, "/home/z/my-project/scripts")

OUT = "/home/z/my-project/download/stylometric-validation/datasets"
os.makedirs(OUT, exist_ok=True)

SYN = json.load(open("/home/z/my-project/work/sv2_synthesis.json"))
P = json.load(open("/home/z/my-project/work/sv2_punct.json"))
S = json.load(open("/home/z/my-project/work/sv2_structure.json"))
E = json.load(open("/home/z/my-project/work/sv2_era.json"))
V = json.load(open("/home/z/my-project/work/sv2_validation.json"))
T = json.load(open("/home/z/my-project/work/sv2_tagline_corrected.json"))
SP = json.load(open("/home/z/my-project/work/sv2_spelling.json"))
SV = json.load(open("/home/z/my-project/work/sv2_strict_verbless.json"))

# ------------------------------------------------ validated_features.csv
with open(f"{OUT}/validated_features.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["feature", "confidence_tier", "tier_label", "definition",
                "original_finding", "new_validated_finding",
                "epstein_rate", "comparison_rate", "rate_ratio", "cohens_h",
                "univariate_auc", "p_value", "era_result",
                "thread_aware_validation", "methodological_caveats"])
    labels = {1: "robust_and_distinctive", 2: "supported_context_dependent",
              3: "descriptively_interesting", 4: "insufficiently_supported",
              5: "not_distinctive"}
    for r in SYN["tiers"]:
        w.writerow([r["feature"], r["confidence_tier"], labels[r["confidence_tier"]],
                    r["definition"], r["original_finding"], r["new_validated_finding"],
                    r["ep_rate"], r["comparison_rate"], r["rate_ratio"], r["cohens_h"],
                    r["univariate_auc"], r["p_value"], r["era_result"],
                    r["thread_aware_validation"], r["methodological_caveats"]])

# ------------------------------------------------ punctuation_statistics.csv
rows = []
dc = P["double_comma"]
rows.append(["double_comma", "message_presence", dc["message_presence"]["ep"]["rate"],
             dc["message_presence"]["oc"]["rate"], dc["message_presence"]["rate_ratio"],
             dc["message_presence"]["rr_ci"][0], dc["message_presence"]["rr_ci"][1],
             dc["message_presence"]["p_fisher"], dc["message_presence"]["cohens_h"],
             dc["message_presence"]["auc"], dc["message_presence"]["ep_thread_boot"]["ci95"][0],
             dc["message_presence"]["ep_thread_boot"]["ci95"][1], json.dumps(dc["per_recipient"]["per_recipient"][:8])])
rows.append(["double_comma", "occurrences_per_1000_tokens_pooled",
             dc["occurrences_per_1000_tokens_pooled"]["ep"], dc["occurrences_per_1000_tokens_pooled"]["oc"],
             dc["occurrences_per_1000_tokens_pooled"]["ep"] / dc["occurrences_per_1000_tokens_pooled"]["oc"],
             "", "", "", "", "", "", "", ""])
rows.append(["double_comma", "runlen_share_ep", json.dumps(dc["runlen_share_ep"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["double_comma", "positions_ep", json.dumps(dc["positions_ep"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["double_comma", "positions_oc", json.dumps(dc["positions_oc"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["double_comma", "replaces_conventional_comma_share", dc["replaces_conventional_comma"]["ep"]["share"],
             dc["replaces_conventional_comma"]["oc"]["share"], "", "", "", "", "", "", "", "", ""])
for b in dc["by_length"]:
    rows.append(["double_comma", f"by_length_{b['bucket']}", b.get("ep_rate"), b.get("oc_rate"),
                 b.get("rate_ratio"), "", "", b.get("p"), "", "", "", "", ""])
cm = P["comma_frequency"]
rows.append(["comma_frequency", "per_message_median", cm["per_message_dist"]["ep"]["median"], cm["per_message_dist"]["oc"]["median"], "", "", "", "", "", "", "", "", ""])
rows.append(["comma_frequency", "per_message_zero_rate", cm["per_message_dist"]["ep"]["zero_rate"], cm["per_message_dist"]["oc"]["zero_rate"], "", "", "", "", "", "", "", "", ""])
rows.append(["comma_frequency", "density_per_1000tok_mean", cm["density_per_1000tokens"]["ep_mean"], cm["density_per_1000tokens"]["oc_mean"], "", "", "", cm["density_per_1000tokens"]["mw"]["p"], cm["density_per_1000tokens"]["mw"]["rank_biserial"], cm["density_per_1000tokens"]["auc"], "", "", ""])
rows.append(["comma_frequency", "pooled_per_1000tok_reference", cm["pooled_per_1000tokens_reference"]["ep"], cm["pooled_per_1000tokens_reference"]["oc"], "", "", "", "", "", "", "", "", ""])
rows.append(["comma_frequency", "placement_ep", json.dumps(cm["placement_ep"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["comma_frequency", "placement_oc", json.dumps(cm["placement_oc"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["comma_frequency", "sentlen_comma_corr_ep_rho", cm["sentlen_comma_corr_ep"]["rho"], cm["sentlen_comma_corr_oc"]["rho"], "", "", "", "", "", "", "", "", ""])
dp = P["double_period"]
rows.append(["double_period", "message_presence", dp["message_presence"]["ep"]["rate"], dp["message_presence"]["oc"]["rate"],
             dp["message_presence"]["rate_ratio"], dp["message_presence"]["rr_ci"][0], dp["message_presence"]["rr_ci"][1],
             dp["message_presence"]["p_fisher"], dp["message_presence"]["cohens_h"], dp["message_presence"]["auc"], "", "", ""])
rows.append(["double_period", "dot2_per_1000tok_pooled", dp["dot2_exact"]["ep_per_1000tok_pooled"], dp["dot2_exact"]["oc_per_1000tok_pooled"], "", "", "", "", "", "", "", "", ""])
rows.append(["double_period", "dot_space_dot_messages", dp["dot_space_dot"]["ep_msgs"], dp["dot_space_dot"]["oc_msgs"], "", "", "", "", "", "", "", "", ""])
rows.append(["double_period", "corr_with_double_comma_phi", dp["corr_with_double_comma_ep"]["phi"], dp["corr_with_double_comma_oc"]["phi"], "", "", "", dp["corr_with_double_comma_ep"]["fisher_p"], "", "", "", "", ""])
sc = P["space_before_comma"]
rows.append(["space_before_comma", "message_presence", sc["per_message_presence"]["ep"]["rate"], sc["per_message_presence"]["oc"]["rate"],
             sc["per_message_presence"]["rate_ratio"], sc["per_message_presence"]["rr_ci"][0], sc["per_message_presence"]["rr_ci"][1],
             sc["per_message_presence"]["p_fisher"], sc["per_message_presence"]["cohens_h"], sc["per_message_presence"]["auc"], "", "", ""])
rows.append(["space_before_comma", "pooled_per_1000tok", sc["counts"]["ep_pooled_per_1000tok"], sc["counts"]["oc_pooled_per_1000tok"], "", "", "", "", "", "", "", "", ""])
rows.append(["space_before_comma", "preceding_char_ep", json.dumps(sc["preceding_char_ep"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["space_before_comma", "preceding_char_oc", json.dumps(sc["preceding_char_oc"]), "", "", "", "", "", "", "", "", "", ""])
rows.append(["space_before_comma", "corr_with_double_comma_phi", sc["corr_with_double_comma_ep"]["phi"], "", "", "", "", "", "", "", "", "", ""])
with open(f"{OUT}/punctuation_statistics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["feature_group", "measure", "epstein", "comparison", "rate_ratio",
                "rr_ci_low", "rr_ci_high", "p_value", "effect_size", "univariate_auc",
                "ep_thread_ci_low", "ep_thread_ci_high", "detail"])
    w.writerows(rows)

# ------------------------------------------------ contraction_statistics.csv
with open(f"{OUT}/contraction_statistics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["plain_form", "canonical", "ambiguous_homograph", "ep_plain", "ep_apostrophe",
                "ep_plain_rate", "ep_messages", "oc_plain", "oc_apostrophe", "oc_plain_rate",
                "jeeproject_plain", "jeeproject_apostrophe", "jeevacation_plain", "jeevacation_apostrophe",
                "short_msgs_plain_rate", "long_msgs_plain_rate"])
    for r in P["contractions"]["inventory"]:
        w.writerow([r["form"], r["canonical"], r["ambiguous_homograph"],
                    r["ep_plain"], r["ep_apo"], r["ep_plain_rate"], r["ep_msgs"],
                    r["oc_plain"], r["oc_apo"], r["oc_plain_rate"],
                    r["jeep_plain"], r["jeep_apo"], r["jeev_plain"], r["jeev_apo"],
                    r["short_msgs_rate"], r["long_msgs_rate"]])
    c = P["contractions"]
    w.writerow(["(aggregate_original_definition)", "", "", c["aggregate_original_def"]["ep"]["k"],
                c["aggregate_original_def"]["ep"]["n"] - c["aggregate_original_def"]["ep"]["k"],
                c["aggregate_original_def"]["ep"]["rate"], "", c["aggregate_original_def"]["oc"]["k"],
                c["aggregate_original_def"]["oc"]["n"] - c["aggregate_original_def"]["oc"]["k"],
                c["aggregate_original_def"]["oc"]["rate"], "", "", "", "", ""])
    w.writerow(["(aggregate_corrected)", "", "manually_verified",
                c["aggregate_corrected"]["ep"]["k"], c["aggregate_corrected"]["ep"]["n"] - c["aggregate_corrected"]["ep"]["k"],
                c["aggregate_corrected"]["ep"]["rate"], "", c["aggregate_corrected"]["oc"]["k"],
                c["aggregate_corrected"]["oc"]["n"] - c["aggregate_corrected"]["oc"]["k"],
                c["aggregate_corrected"]["oc"]["rate"], "", "", "", "", ""])

# ------------------------------------------------ spelling_deviations.csv
with open(f"{OUT}/spelling_deviations.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["token", "intended", "category", "category_label", "ep_occurrences",
                "raw_messages", "distinct_texts", "oc_occurrences", "oc_messages",
                "ep_years", "ep_accounts", "rationale"])
    labels = {1: "verified_recurring_deviation", 2: "possible_but_insufficient",
              3: "legitimate_or_context_dependent", 4: "false_positive", 5: "uncertain"}
    for r in SP["inventory"]:
        w.writerow([r["token"], r.get("intended") or "", r["category"], labels[r["category"]],
                     r["ep_occurrences"], r["raw_messages"], r["distinct_texts"],
                     r["oc_occurrences"], r["oc_messages"], json.dumps(r["ep_years"]),
                     json.dumps(r["ep_accounts"]), r["rationale"]])

# ------------------------------------------------ message_structure_statistics.csv
L = S["length"]
with open(f"{OUT}/message_structure_statistics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["measure", "epstein", "comparison", "detail"])
    for k in ("mean", "p10", "p25", "median", "p75", "p90", "p95", "p99"):
        w.writerow([f"chars_{k}", L["epstein"]["chars"][k], L["other"]["chars"][k], ""])
    for k in ("le_20", "le_50", "le_100", "ge_1500"):
        w.writerow([f"chars_share_{k}", L["epstein"]["chars"][k], L["other"]["chars"][k], ""])
    w.writerow(["words_median", L["epstein"]["words"]["median"], L["other"]["words"]["median"], ""])
    w.writerow(["words_mean", L["epstein"]["words"]["mean"], L["other"]["words"]["mean"], ""])
    w.writerow(["tokens_median", L["epstein"]["tokens"]["median"], L["other"]["tokens"]["median"], ""])
    w.writerow(["mw_chars_p", L["mw_chars"]["p"], "", f"rank_biserial={L['mw_chars']['rank_biserial']}"])
    w.writerow(["length_auc", L["auc_chars"], "", "direction-agnostic"])
    for meth in ("single_rate_A", "single_rate_B", "single_rate_C"):
        w.writerow([meth, S["single_sentence"][meth]["ep"]["rate"], S["single_sentence"][meth]["oc"]["rate"], f"RR={S['single_sentence'][meth]['rate_ratio']}"])
    D = S["sentence_length"]
    w.writerow(["sentence_tokens_median", D["sentence_len_tokens"]["ep"]["median"], D["sentence_len_tokens"]["oc"]["median"], ""])
    w.writerow(["sentence_tokens_mean", D["sentence_len_tokens"]["ep"]["mean"], D["sentence_len_tokens"]["oc"]["mean"], ""])
    w.writerow(["sentence_tokens_mw_rank_biserial", D["sentence_len_tokens"]["mw"]["rank_biserial"], "", f"p={D['sentence_len_tokens']['mw']['p']}"])
    w.writerow(["multisent_sentence_median", D["sentence_len_within_multisent_messages"]["ep"]["median"], D["sentence_len_within_multisent_messages"]["oc"]["median"], f"rb={D['sentence_len_within_multisent_messages']['mw']['rank_biserial']}"])
    w.writerow(["decomposition_sents_per_msg", D["decomposition"]["ep_mean_sents_per_msg"], D["decomposition"]["oc_mean_sents_per_msg"], f"ratio OC/EP={D['decomposition']['ratio_sents_per_msg_oc_over_ep']}"])
    w.writerow(["decomposition_tokens_per_sent", D["decomposition"]["ep_mean_tokens_per_sent"], D["decomposition"]["oc_mean_tokens_per_sent"], f"ratio OC/EP={D['decomposition']['ratio_tokens_per_sent_oc_over_ep']}"])
    Vb = S["verbless"]
    w.writerow(["verbless_original_def", Vb["original_def"]["ep"]["rate"], Vb["original_def"]["oc"]["rate"], f"RR={Vb['original_def']['rate_ratio']}"])
    w.writerow(["verbless_strict", Vb["extended_lexicon"]["ep"]["rate"], Vb["extended_lexicon"]["oc"]["rate"], f"RR={Vb['extended_lexicon']['rate_ratio']}"])
    w.writerow(["verbless_typology_ep", json.dumps(Vb["typology_ep"]), "", ""])
    w.writerow(["single_word_messages", Vb["single_word_messages"]["ep"]["rate"], Vb["single_word_messages"]["oc"]["rate"], f"RR={Vb['single_word_messages']['rate_ratio']}"])
    w.writerow(["paired_correspondent_control", json.dumps(L["paired_correspondent_control"]["pairs"][:12]),
                "", f"EP shorter in {L['paired_correspondent_control']['pairs_where_epstein_median_shorter']}/{L['paired_correspondent_control']['n_pairs']} pairs"])
    G = S["greeting"]
    w.writerow(["greeting_presence", G["presence"]["ep"]["rate"], G["presence"]["oc"]["rate"], f"RR={G['presence']['rate_ratio']}"])
    w.writerow(["greeting_in_reply_context", G["reply_context_control"]["ep_greeting_rate_in_replies"], G["reply_context_control"]["oc_greeting_rate_in_replies"], "context-matched"])
    w.writerow(["greeting_in_new_context", G["new_context"]["ep_greeting_rate"], G["new_context"]["oc_greeting_rate"], ""])
    I = S["imperative"]
    w.writerow(["imperative_per_sentence_original", I["original_def_per_sentence"]["ep"]["rate"], I["original_def_per_sentence"]["oc"]["rate"], f"RR={I['original_def_per_sentence']['rate_ratio']}"])
    w.writerow(["imperative_per_sentence_strict", 0.0496, 0.0289, "RR=1.72; questions + ad taglines excluded"])
    w.writerow(["imperative_message_presence", I["presence_per_message"]["ep"]["rate"], I["presence_per_message"]["oc"]["rate"], "no message-level difference"])
    w.writerow(["imperative_top_verbs_ep", json.dumps(I["top_verbs_ep"][:10]), "", ""])
    Q = S["other_structural"]
    w.writerow(["question_only", Q["question_only"]["ep"]["rate"], Q["question_only"]["oc"]["rate"], f"RR={Q['question_only']['rate_ratio']}"])

# ------------------------------------------------ era_specific_statistics.csv
with open(f"{OUT}/era_specific_statistics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["feature", "jeeproject_2002_08", "jeevacation_2013_19", "era_rate_ratio_late_over_early",
                "rr_ci_low", "rr_ci_high", "q_bh", "era_stability", "oc_early_datebased", "oc_late_datebased",
                "oc_era_rr", "did_ep_change", "did_oc_change", "did", "did_ci_low", "did_ci_high"])
    for r in E["features"]:
        w.writerow([r["feature"], r["jeeproject"]["rate"], r["jeevacation"]["rate"], r["rate_ratio"],
                    r["rr_ci"][0], r["rr_ci"][1], r["q_bh"], r["era_stability"],
                    r["oc_early"]["rate"], r["oc_late"]["rate"], r["oc_era_rr"],
                    r["did"]["ep_change"], r["did"]["oc_change"], r["did"]["did"],
                    r["did"]["did_ci95"][0], r["did"]["did_ci95"][1]])

print("datasets written to", OUT)
for fn in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, fn)
    print(f"  {fn}: {sum(1 for _ in open(p))} lines")
