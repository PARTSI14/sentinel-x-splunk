# SENTINEL-X V2.4 — Validation report
**Date:** 2 January 2027 · **Author:** Stylianos Partsinevelos · **Evidence:** operator-provided Splunk Statistics CSV, synthetic detection engineering lab.

## Executive outcome

The operator confirmed the 1,000-event preflight (1,000 unique event numbers), ran the V2.4 Master SPL in the lab and supplied the complete exported CSV. The independent Python validator accepted all 630 expected keys and metrics with zero discrepancies. This validates agreement with the frozen reference for this synthetic experiment. It does not independently authenticate the source or establish real-world detection efficacy.

| Check | Observed |
|---|---:|
| Exported rows / unique keys | 630 / 630 |
| Detection-rule IDs | 30 |
| Legacy STABLE rows | 5 |
| Integrated episode PASS rows | 625 |
| Reported integrity errors | 0 |
| Reported oracle mismatches | 0 |
| Independent comparison discrepancies | 0 |
| Export SHA-256 | `3eef5d740a901b65fbae1e2189ccd6610880c7e27d7bb8837f688a7d33a2052b` |
| Expected reference SHA-256 | `b75f1a03fdc2e7c4056f61ef24b46e39aef2a5b0e70a651ca7324d4417c67d9f` |

Evidence: [unaltered V2.4 Statistics export](Splunk_Actual_Results.csv) · [frozen offline reference](SENTINEL-X_V2.4_Expected_Reference.csv) · [validator](../../tools/validate_v24.py) · [Master SPL](SENTINEL-X_V2.4_Master_SPL.txt). The archive was copied byte-for-byte, not generated from the reference.

## Integrated benchmark — all episodes

For each strategy, 25 rules are evaluated against 475 episodes (11,875 rule–episode decisions). These decisions share episodes and are not independent samples. Metrics are micro-averaged from confusion counts, never averages of percentages.

| Strategy | TP | TN | FP | FN | Cross-rule FP | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASELINE | 132 | 11529 | 108 | 106 | 0 | 55.00% | 55.46% | 55.23% | 0.93% |
| V23_CANDIDATE | 185 | 11477 | 160 | 53 | 0 | 53.62% | 77.73% | 63.46% | 1.37% |
| V24_TUNED | 209 | 11487 | 150 | 29 | 43 | 58.22% | 87.82% | 70.02% | 1.29% |
| V24_SCOPED | 201 | 11527 | 110 | 37 | 7 | 64.63% | 84.45% | 73.22% | 0.95% |
| HIGH_ONLY | 102 | 11584 | 53 | 136 | 0 | 65.81% | 42.86% | 51.91% | 0.46% |

![Strategy metrics from actual V2.4 CSV](../../docs/visuals/03-v24-measured-strategies.svg)

![False-positive and false-negative counts](../../docs/visuals/04-v24-measured-errors.svg)

V2.4 scoped has the highest pooled F1 in this experiment (73.22%), up 17.99 percentage points from baseline and 3.20 pp from tuned. Relative to tuned it removes 40 FP (26.67%), including 36 of 43 cross-rule FP (83.72%), at the cost of eight additional FN. Tuned has higher recall. The high-only strategy trades substantial recall for precision. The low integrated FPR reflects the many negative rule–episode decisions, not actual SOC analyst workload.

## Challenge subset — not independent holdout

| Strategy | TP | TN | FP | FN | Cross-rule FP | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASELINE | 82 | 6679 | 58 | 56 | 0 | 58.57% | 59.42% | 58.99% | 0.86% |
| V23_CANDIDATE | 110 | 6652 | 85 | 28 | 0 | 56.41% | 79.71% | 66.07% | 1.26% |
| V24_TUNED | 109 | 6628 | 109 | 29 | 27 | 50.00% | 78.99% | 61.24% | 1.62% |
| V24_SCOPED | 105 | 6655 | 82 | 33 | 4 | 56.15% | 76.09% | 64.62% | 1.22% |
| HIGH_ONLY | 56 | 6709 | 28 | 82 | 0 | 66.67% | 40.58% | 50.45% | 0.42% |

![All versus challenge F1](../../docs/visuals/05-v24-measured-challenge.svg)

Scoped F1 falls to 64.62% on challenge episodes and is below the V2.3-style candidate (66.07%). The challenge subset contains 275 authored episodes within the 475-episode corpus (6,875 rule–episode decisions per strategy). It is not independent enterprise validation. Strict rule-specific labels classify some plausible cross-rule alerts as FP.

## Per-rule review

![Integrated rule-by-strategy F1 heatmap](../../docs/visuals/06-v24-measured-rule-heatmap.svg)

![Scoped all and challenge confusion matrices](../../docs/visuals/07-v24-measured-confusion.svg)

![Scoped intended-suite challenge diagnostics](../../docs/visuals/08-v24-measured-rule-challenge.svg)

The intended-suite challenge diagnostics use 11 episodes per rule, unlike the integrated challenge matrix. SX008, SX022 and SX029 have scoped intended-suite challenge F1 of 50.0%; prioritize these for investigation. The heatmap is descriptive, not a basis for deploying thresholds without further validation.

## Legacy event-level regression

| Rule | TP | TN | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| SX001 | 46 | 935 | 15 | 4 | 75.41% | 92.00% | 82.88% |
| SX002 | 41 | 950 | 0 | 9 | 100.00% | 82.00% | 90.11% |
| SX003 | 5 | 995 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| SX004 | 37 | 953 | 7 | 3 | 84.09% | 92.50% | 88.10% |
| SX005 | 20 | 976 | 4 | 0 | 83.33% | 100.00% | 90.91% |

![Measured legacy regression](../../docs/visuals/01-v24-measured-legacy.svg)

Each legacy rule works on the same 1,000 synthetic events. All five are stable against V2.3. Do not pool these event-level results with episode-level results.

## Native dashboard acceptance

On 2 January 2027, the operator imported the validated private lookup and Classic Simple XML dashboard in Splunk Search & Reporting. The operator's screenshot displayed READY with 630 loaded / unique / valid rows and 30 rule IDs. Default KPIs matched the V24_SCOPED integrated-all aggregate. The subsequent nine-page dashboard PDF showed eight KPIs, nine charts and four analysis tables.

| Filter test (operator confirmation) | Expected / observed F1 |
|---|---:|
| Integrated challenge, scoped, all episode rules | 64.62% / 64.62% |
| Integrated all, baseline, all episode rules | 55.23% / 55.23% |
| Integrated all, scoped, SX013 | 66.67% / 66.67% |

Programmatic comparison of the extracted numerical fields in the 25 selected episode-rule table rows and five legacy rows with the accepted actual CSV found **30/30 matching rows, zero differences**. All nine PDF pages were rendered for visual inspection. The nine approved native chart regions are published in the [native Splunk dashboard gallery](../../docs/SPLUNK_DASHBOARD_GALLERY.md), independently of the 15 analytic SVGs; the full PDF remains private. Dense per-rule chart axis labels were abbreviated in the PDF, but the complete rule names and exact metrics remain in the workbench tables and vector charts. No independent Splunk search-job inspection was provided. The operator-provided evidence was reviewed for consistency, not independently authenticated.

## Reproduction and operational status

```sh
python tools/validate_v24.py lab/v2.4/Splunk_Actual_Results.csv
python -m unittest discover -s tests -v
python tools/generate_visuals.py
```

- Actual CSV and numerical comparison: passed in the preparation workspace.
- Splunk search job warnings / job inspector: not independently reviewed; retain the operator's job evidence.
- Private dashboard lookup: prepared from the validated actual export and imported into the operator’s Splunk app; not included in the repository.
- Native Splunk dashboard: installed and functionally verified in the operator’s lab as described above ([deployment guide](../../dashboard/README.md)).
- No production data, real attacks or detection-performance claim. Independent real-source mapping, operational telemetry and human adjudication are needed before operational use.

[Full Visual Analytics](../../docs/VISUAL_ANALYTICS.md) · [rule catalog](RULE_CATALOG.md).
