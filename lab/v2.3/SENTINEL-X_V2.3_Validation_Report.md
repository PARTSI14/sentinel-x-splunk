# SENTINEL-X V2.3 — Automated Detection Validation Report

**Validation date:** 2026-12-29  
**Evidence:** user-supplied Splunk CSV export (`Data.csv`)  
**Verification result:** PASS — all 230 unique summary rows match the expected confusion matrices, scope counts, and calculated metrics.

## Executive summary
- 30 rule IDs represented: five existing regression checks and 25 new normalized fixture rule suites.
- All five V2.2.6 legacy rule matrices are unchanged (STABLE).
- All 225 new scope/strategy summary rows report PASS; total oracle mismatches = 0.
- 435 synthetic cases across 25 rule suites; 200 development cases and 235 challenge cases.
- Each case is evaluated by three strategies; all-scope totals below are computed once per case per strategy, avoiding double-counting the development/challenge rows.
- Candidate retains both medium- and high-priority alerts. It improves pooled F1 but increases the number and rate of false positives.

## Evidence integrity
- CSV SHA-256: `cd5b8fc30b5c229be8a3d04f2e2b46e42fe0b85612906a29bb1a914d54e2785d`
- Expected row IDs: 230; observed: 230; missing or duplicate: 0.
- Independently recomputed all TP/TN/FP/FN values against the fixture manifest and the confirmed TEST 11 baseline.
- Independently recomputed Accuracy, Precision, Recall, F1 and FPR for all 230 rows; no discrepancies.
- The export is evidence supplied by the lab operator; this is a consistency audit, not an independent rerun or cryptographic proof of provenance.

## Legacy V2.2.6 regression
| Rule | TP | TN | FP | FN | Accuracy % | Precision % | Recall % | F1 % | FPR % | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SX001 | 46 | 935 | 15 | 4 | 98.10 | 75.41 | 92.00 | 82.88 | 1.58 | STABLE |
| SX002 | 41 | 950 | 0 | 9 | 99.10 | 100.00 | 82.00 | 90.11 | 0.00 | STABLE |
| SX003 | 5 | 995 | 0 | 0 | 100.00 | 100.00 | 100.00 | 100.00 | 0.00 | STABLE |
| SX004 | 37 | 953 | 7 | 3 | 99.00 | 84.09 | 92.50 | 88.10 | 0.73 | STABLE |
| SX005 | 20 | 976 | 4 | 0 | 99.60 | 83.33 | 100.00 | 90.91 | 0.41 | STABLE |

SX001's 15 false positives remain documented cross-scenario overlaps with account compromise under the strict brute-force scenario label. No relabeling was performed.

## New fixture suites — pooled results (micro-averaged)
| Scope | Strategy | Events | TP | TN | FP | FN | Accuracy % | Precision % | Recall % | F1 % | FPR % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | BASELINE | 435 | 134 | 132 | 84 | 85 | 61.15 | 61.47 | 61.19 | 61.33 | 38.89 |
| all | CANDIDATE | 435 | 189 | 105 | 111 | 30 | 67.59 | 63.00 | 86.30 | 72.83 | 51.39 |
| all | HIGH_ONLY | 435 | 80 | 188 | 28 | 139 | 61.61 | 74.07 | 36.53 | 48.93 | 12.96 |
| development | BASELINE | 200 | 50 | 75 | 25 | 50 | 62.50 | 66.67 | 50.00 | 57.14 | 25.00 |
| development | CANDIDATE | 200 | 75 | 50 | 50 | 25 | 62.50 | 60.00 | 75.00 | 66.67 | 50.00 |
| development | HIGH_ONLY | 200 | 25 | 100 | 0 | 75 | 62.50 | 100.00 | 25.00 | 40.00 | 0.00 |
| challenge | BASELINE | 235 | 84 | 57 | 59 | 35 | 60.00 | 58.74 | 70.59 | 64.12 | 50.86 |
| challenge | CANDIDATE | 235 | 114 | 55 | 61 | 5 | 71.91 | 65.14 | 95.80 | 77.55 | 52.59 |
| challenge | HIGH_ONLY | 235 | 55 | 88 | 28 | 64 | 60.85 | 66.27 | 46.22 | 54.46 | 24.14 |

Across all 435 fixture cases, candidate F1 increases from 61.33% to 72.83% (+11.50 percentage points). Recall increases from 61.19% to 86.30%, and false negatives decrease from 85 to 30. However, false positives increase from 84 to 111; FPR increases from 38.89% to 51.39%.
High-only prioritization produces 108 alerts (80 TP, 28 FP, 74.07% precision), while medium-only produces 192 alerts (109 TP, 83 FP, 56.77% precision). High-only is not an adequate coverage strategy: recall is 36.53%. These are disjoint alert tiers inferred from the candidate and HIGH_ONLY matrices.

## Per-rule fixture results (all scope)
| Rule | Detection | MITRE mapping | Cases | Baseline F1 % | Candidate F1 % | HIGH-only F1 % | Candidate TP | TN | FP | FN | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SX006 | Scheduled Task Persistence | T1053.005 | 17 | 58.82 | 76.19 | 46.15 | 8 | 4 | 4 | 1 | PASS |
| SX007 | Registry Autostart Persistence | T1547.001 | 17 | 58.82 | 70.00 | 50.00 | 7 | 4 | 5 | 1 | PASS |
| SX008 | Windows Log Clearing | T1070.001 | 17 | 62.50 | 70.00 | 50.00 | 7 | 4 | 5 | 1 | PASS |
| SX009 | Security Tool Tampering | T1562.001 | 18 | 63.16 | 72.73 | 53.33 | 8 | 4 | 4 | 2 | PASS |
| SX010 | Suspicious RDP | T1021.001 | 17 | 62.50 | 73.68 | 50.00 | 7 | 5 | 4 | 1 | PASS |
| SX011 | Network Discovery | T1046 | 18 | 55.56 | 66.67 | 46.15 | 7 | 4 | 5 | 2 | PASS |
| SX012 | DNS Tunneling | T1071.004 | 18 | 66.67 | 72.73 | 46.15 | 8 | 4 | 5 | 1 | PASS |
| SX013 | Potential C2 Beaconing | T1071 | 18 | 66.67 | 76.19 | 57.14 | 8 | 5 | 4 | 1 | PASS |
| SX014 | Potential Data Exfiltration | T1041 | 18 | 55.56 | 72.73 | 46.15 | 8 | 4 | 5 | 1 | PASS |
| SX015 | Recovery Inhibition | T1490 | 17 | 58.82 | 70.00 | 46.15 | 7 | 4 | 5 | 1 | PASS |
| SX016 | Obfuscated Execution Indicator | T1027 | 17 | 58.82 | 76.19 | 46.15 | 8 | 4 | 4 | 1 | PASS |
| SX017 | Suspicious Office Child Process | T1204 | 17 | 58.82 | 70.00 | 50.00 | 7 | 4 | 5 | 1 | PASS |
| SX018 | Suspicious HTML Application Execution | T1218.005 | 18 | 63.16 | 72.73 | 53.33 | 8 | 4 | 4 | 2 | PASS |
| SX019 | Windows Service Persistence | T1543.003 | 17 | 58.82 | 70.00 | 46.15 | 7 | 4 | 5 | 1 | PASS |
| SX020 | Other Credential Store Access | T1003 | 17 | 66.67 | 76.19 | 46.15 | 8 | 4 | 4 | 1 | PASS |
| SX021 | System Information Discovery | T1082 | 17 | 58.82 | 70.00 | 50.00 | 7 | 4 | 5 | 1 | PASS |
| SX022 | Account Identity Discovery | T1033 | 17 | 58.82 | 70.00 | 46.15 | 7 | 4 | 4 | 2 | PASS |
| SX023 | Account Enumeration | T1087 | 18 | 66.67 | 76.19 | 57.14 | 8 | 5 | 4 | 1 | PASS |
| SX024 | Network Configuration Discovery | T1016 | 17 | 58.82 | 76.19 | 46.15 | 8 | 4 | 4 | 1 | PASS |
| SX025 | Network Connection Discovery | T1049 | 17 | 62.50 | 73.68 | 50.00 | 7 | 5 | 4 | 1 | PASS |
| SX026 | Remote Service Execution | T1569.002 | 17 | 66.67 | 76.19 | 46.15 | 8 | 4 | 4 | 1 | PASS |
| SX027 | Archive Collected Data | T1560.001 | 18 | 55.56 | 72.73 | 46.15 | 8 | 4 | 5 | 1 | PASS |
| SX028 | Long DNS Query Indicator | T1071.004 | 17 | 58.82 | 70.00 | 46.15 | 7 | 4 | 5 | 1 | PASS |
| SX029 | Mass File Rename / Encryption Indicator | T1486 | 18 | 63.16 | 72.73 | 53.33 | 8 | 4 | 4 | 2 | PASS |
| SX030 | Linux Permission Modification | T1222.002 | 18 | 66.67 | 76.19 | 46.15 | 8 | 5 | 4 | 1 | PASS |

## Limitations and next milestone
- PASS establishes functional agreement with the predeclared test oracles. It does not imply perfect classification or production readiness.
- The 25 new rule families use a separate normalized fixture schema. They are not yet validated end-to-end on the original 1,000-event lookup. Network/DNS/C2/transfer/file activity features are illustrative preaggregated inputs; raw extraction and event-window aggregation remain unvalidated.
- Development and challenge cases were designed by the same author and use intentionally overlapping patterns. They are not independent enterprise telemetry; do not present aggregate precision/recall/F1 as operational performance.
- The 5 existing regression rows use a different dataset and must not be pooled with the 435-case metrics.
- The MITRE IDs describe technique associations, not proof of actual malicious execution. No true attacks were executed.
- The candidate detector has a high false-positive rate in the designed challenge, calling for improved context and triage rather than blanket suppression.
- Suggested V2.4: preserve the V2.3 oracle and results; build a raw-telemetry integration and independently designed challenge set, verify normalization and temporal aggregation, add event- and incident-level coverage tests, and retune using only development data. Then publish the versioned validation report and build the SOC dashboard.

## Reproducibility
Evidence: user-exported CSV from SENTINEL-X V2.3 Master SPL in Splunk Enterprise. Synthetic fixture catalog, SPL and runner are in the V2.3 package. Metrics in this report were recomputed from the supplied CSV rather than copied from expected values.
