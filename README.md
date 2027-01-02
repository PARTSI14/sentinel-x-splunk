# SENTINEL-X | Splunk Detection Engineering Lab

**Author:** Stylianos (Stelios) Partsinevelos · PARTSI14  
**Current checkpoint:** V2.4 — 630 operator-exported Splunk rows validated; native dashboard functional checks passed · 2 January 2027  
**Scope:** Defensive, synthetic, reproducible detection engineering portfolio.

SENTINEL-X develops and evaluates 30 behavior-based Splunk SPL detection hypotheses associated with MITRE ATT&CK techniques. The lab tests detection strategies, false positives, context-aware triage and reproducible validation without executing attacks, accessing production data or changing security settings.

## Evidence and validation status

| Version | Evidence | Result |
|---|---|---|
| V2.2.3 | [Authentication notebook](lab/authentication-validation.md) | Three initial functional rule checks |
| V2.3 | [Actual Splunk CSV](lab/v2.3/Splunk_Actual_Results.csv) · [Validation report](lab/v2.3/SENTINEL-X_V2.3_Validation_Report.md) | 230 exported rows; arithmetic, keys and historical SHA-256 verified |
| V2.4 | [Master SPL](lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt) · [Offline oracle](lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv) · [Actual Splunk CSV](lab/v2.4/Splunk_Actual_Results.csv) · [Measured report](lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md) | 630 actual rows; 5 STABLE, 625 PASS; zero discrepancies |

V2.4 is the latest lab-operator-supplied runtime evidence. All 630 exported rows match the frozen oracle and recomputed metrics. The offline Python replay reconstructs 475 synthetic episodes (4,486 records); the five legacy event-level rows are kept separate. The original export was archived byte-for-byte, but its Splunk job messages were not independently inspected.

## Visual Analytics

[Open Visual Analytics](docs/VISUAL_ANALYTICS.md) — **15 detailed analytic charts** (seven measured V2.4, two historical V2.3, six archived V2.4 expected) and two workflow diagrams.

[Native Splunk dashboard gallery](docs/SPLUNK_DASHBOARD_GALLERY.md) — **nine actual dashboard chart panels** extracted from the reviewed operator PDF, including the exact per-rule values for its abbreviated axes. In total: **24 chart images and two workflow diagrams**.

### Native Splunk dashboard — measured strategy comparison

![Native Splunk strategy comparison extracted from the operator dashboard PDF.](docs/visuals/splunk-native/02-strategy-metrics.png)

[See all nine native chart panels](docs/SPLUNK_DASHBOARD_GALLERY.md).

### Measured V2.4 strategy performance

![Measured V2.4 precision, recall, F1 and separately scaled FPR for all five strategies.](docs/visuals/03-v24-measured-strategies.svg)

### Measured V2.4 rule-level F1 heatmap

![Measured V2.4 F1 by detection rule and strategy.](docs/visuals/06-v24-measured-rule-heatmap.svg)

[Full measured report](lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md) · [All figures and reproducibility](docs/VISUAL_ANALYTICS.md).

## Lab architecture

```mermaid
flowchart LR
    A[Existing 1,000-event lookup] --> B[5 regression rules]
    C[475 synthetic episodes] --> D[4,486 observation and context records]
    D --> E[Window aggregation and features]
    E --> F[25 integrated rules and 5 strategies]
    B --> G[630 actual result keys]
    F --> G
    H[Frozen offline reference] --> I[CSV comparison and metric audit]
    G --> I
```

[Rule catalog and ATT&CK associations](lab/v2.4/RULE_CATALOG.md) · [V2.4 validation plan](lab/v2.4/SENTINEL-X_V2.4_Validation_Plan.md)

## Measured strategy comparison — operator-exported Splunk results

The following micro-aggregates are based on the integrated all-episode actual CSV (25 rules × 475 episodes per strategy). No legacy-event metrics are pooled into this table.

| Strategy | TP | FP | FN | Precision | Recall | F1 | Cross-rule FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 132 | 108 | 106 | 55.00% | 55.46% | 55.23% | 0 |
| V2.3 candidate | 185 | 160 | 53 | 53.62% | 77.73% | 63.46% | 0 |
| V2.4 tuned | 209 | 150 | 29 | 58.22% | 87.82% | 70.02% | 43 |
| V2.4 scoped | 201 | 110 | 37 | 64.63% | 84.45% | 73.22% | 7 |
| High only | 102 | 53 | 136 | 65.81% | 42.86% | 51.91% | 0 |

Scoped corroboration reduced cross-rule overlap compared with generic corroboration, but loses some recall. On the challenge-only export, scoped F1 (64.62%) does not exceed the V2.3 candidate (66.07%). The challenge cases are authored synthetic fixtures, not an independent enterprise holdout. Strict labels may classify plausible cross-rule alerts as false positives.

## Native Splunk SOC Detection Validation Dashboard

[Deployment and execution guide](dashboard/README.md) · [Classic Simple XML source](dashboard/sentinel_x_soc_validation.xml) · [Actual-export lookup preparation utility](tools/prepare_dashboard_data.py)

The dashboard source includes eight KPI panels, nine charts, a confusion matrix, per-rule ATT&CK workbench table, separate legacy regression and three filters (scope, strategy, detection rule). It reads only an enriched, validator-accepted operator CSV; it does not read the frozen reference. **The dashboard was installed in the operator’s Splunk lab and passed the evidence gate, rendering review and three filter spot checks.** All eight KPIs, nine charts and four tables were present in the operator-supplied nine-page PDF. The 25 selected rule rows and five legacy rows were numerically cross-checked against the original CSV with zero differences. The PDF has abbreviated labels on dense rule charts; the linked SVGs and tables retain the details. This is a synthetic lab validation dashboard, not a production incident feed.

## Reproduce the V2.4 checkpoint

### Offline QA — Python 3.8+ (standard library only)

```sh
python tools/validate_v24.py --reference-only
python tools/replay_v24.py
python -m unittest discover -s tests -v
```

These commands do not execute Splunk SPL. They verify the reference, historical legacy matrices and replay the episode fixtures independently of the SPL engine.

### Splunk execution — required for runtime validation

1. Open Splunk Enterprise Search & Reporting in the isolated lab app. Confirm that `sentinel_x_v226_dataset.csv` still exists and is readable. This is the operator's prior V2.2.6 lookup; it is **not included** in the repository. Do not invent a replacement when reproducing the regression.
2. Select **All time** (historical search, not real-time).
3. Paste the entire [V2.4 Master SPL](lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt) into Search and run it. Wait until Finalized/Done. Check Job Inspector/messages for SPL errors, warnings or subsearch limits.
4. From Statistics, export **all** results as CSV; name the export `SENTINEL-X_V2.4_Actual_Results.csv`. Expected: **630 rows**, five `STABLE` and 625 `PASS` if aligned with the oracle.
5. Keep the actual CSV separate from the reference and run:

```sh
python tools/validate_v24.py SENTINEL-X_V2.4_Actual_Results.csv
```

A successful comparison checks unique row keys, confusion matrices, derived metrics, scopes, coverage, integrity flags and exact oracle agreement. It cannot prove the CSV came from Splunk or establish production effectiveness. A byte-identical copy of the bundled oracle is rejected; if a genuine runtime export is coincidentally byte-identical, retain the original evidence and use a differently formatted export with the same fields for comparison. Missing or divergent results must be investigated, not replaced with the reference.

No network exposure, local admin permissions or credential sharing is needed for the manual execution. SPL reads a lookup and generates synthetic search-job records; it does not modify systems or run real attacks.

## Roadmap

- [x] Initial V2.2.3 authentication checks and documented progression
- [x] V2.3 operator-exported 230-row benchmark, archived with hash
- [x] V2.4 integrated synthetic Master SPL and frozen expected oracle
- [x] Offline replay, comparison utility, regression tests and updated ATT&CK catalog
- [x] Visual Analytics report, 15 analytic charts, nine native chart panels, data lineage and decision workflow
- [x] Execute V2.4 Master SPL in the operator's Splunk and archive the complete actual export
- [x] Compare all 630 rows and publish measured report; no differences found
- Original Splunk job messages not independently available; retained as an explicit evidence limitation rather than a verified clean job.
- [x] Prepare native Splunk dashboard source, actual-only lookup gate and offline tests
- [x] Install and verify the dashboard against actual V2.4 output in the operator’s Splunk lab (including 3 filter checks and 30/30 table rows)
- [ ] Independent real-source mapping and operational evaluation before any production claim

## Limitations

The experiment uses engineered synthetic data with known labels and simulated context. It is not a production SOC deployment, a security product certification, or proof of coverage of all ATT&CK procedures. Lab thresholds and documentation IP addresses are not deployable policies. No real credentials, customer records, production logs or malware are included.

[MITRE ATT&CK](https://attack.mitre.org/) · [Splunk Enterprise Search Reference](https://help.splunk.com/en/splunk-enterprise/spl-search-reference)
