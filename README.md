# SENTINEL-X | Splunk Detection Engineering Lab

**Author:** Stylianos (Stelios) Partsinevelos · PARTSI14  
**Current checkpoint:** V2.4 — offline QA passed; Splunk runtime verification pending · 2 January 2027  
**Scope:** Defensive, synthetic, reproducible detection engineering portfolio.

SENTINEL-X develops and evaluates 30 behavior-based Splunk SPL detection hypotheses associated with MITRE ATT&CK techniques. The lab tests detection strategies, false positives, context-aware triage and reproducible validation without executing attacks, accessing production data or changing security settings.

## Evidence and validation status

| Version | Evidence | Result |
|---|---|---|
| V2.2.3 | [Authentication notebook](lab/authentication-validation.md) | Three initial functional rule checks |
| V2.3 | [Actual Splunk CSV](lab/v2.3/Splunk_Actual_Results.csv) · [Validation report](lab/v2.3/SENTINEL-X_V2.3_Validation_Report.md) | 230 exported rows; arithmetic, keys and historical SHA-256 verified |
| V2.4 | [Master SPL](lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt) · [Offline oracle](lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv) | 630 expected rows verified offline; actual V2.4 CSV **not yet available** |

V2.3 is the latest lab-operator-supplied runtime evidence. V2.4 is the next execution target, not a measured release. The offline Python replay reconstructs 475 synthetic episodes (4,486 records) and matches all 625 episode-level oracle rows. Five legacy event-level rows are compared to the V2.3 export; the existing Splunk lookup still needs to be replayed. The two evaluation units must remain separate.

## Visual Analytics

[Open the full Visual Analytics report](docs/VISUAL_ANALYTICS.md) — **eight detailed charts** and two workflow diagrams covering measured V2.3 evidence and offline V2.4 expectations, including a 25-rule × five-strategy F1 heatmap, cross-rule false positives, challenge diagnostics and confusion matrices.

### Measured V2.3 regression

![Measured Splunk V2.3 precision, recall, F1 and error counts for five legacy detection rules.](docs/visuals/01-v23-measured-legacy.svg)

### Offline V2.4 strategy expectations

![Expected V2.4 strategy precision, recall, F1 and false-positive rates, not actual Splunk measurements.](docs/visuals/03-v24-expected-strategies.svg)

[See all figures, interpretations and the reproducible chart generator](docs/VISUAL_ANALYTICS.md).

## Lab architecture

```mermaid
flowchart LR
    A[Existing 1,000-event lookup] --> B[5 regression rules]
    C[475 synthetic episodes] --> D[4,486 observation and context records]
    D --> E[Window aggregation and features]
    E --> F[25 integrated rules and 5 strategies]
    B --> G[630 expected result keys]
    F --> G
    H[Frozen offline reference] --> I[CSV comparison and metric audit]
    G --> I
```

[Rule catalog and ATT&CK associations](lab/v2.4/RULE_CATALOG.md) · [V2.4 validation plan](lab/v2.4/SENTINEL-X_V2.4_Validation_Plan.md)

## Expected strategy comparison — offline, not Splunk measurements

The following micro-aggregates are based on the integrated all-episode oracle (25 rules × 475 episodes per strategy). No legacy-event metrics are pooled into this table.

| Strategy | TP | FP | FN | Precision | Recall | F1 | Cross-rule FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 132 | 108 | 106 | 55.00% | 55.46% | 55.23% | 0 |
| V2.3 candidate | 185 | 160 | 53 | 53.62% | 77.73% | 63.46% | 0 |
| V2.4 tuned | 209 | 150 | 29 | 58.22% | 87.82% | 70.02% | 43 |
| V2.4 scoped | 201 | 110 | 37 | 64.63% | 84.45% | 73.22% | 7 |
| High only | 102 | 53 | 136 | 65.81% | 42.86% | 51.91% | 0 |

Scoped corroboration is expected to reduce cross-rule overlap compared with generic corroboration, but loses some recall. On the challenge-only oracle, scoped F1 (64.62%) does not exceed the V2.3 candidate (66.07%). The challenge cases are authored synthetic fixtures, not an independent enterprise holdout. Strict labels may classify plausible cross-rule alerts as false positives.

## Native Splunk SOC Detection Validation Dashboard

[Deployment and execution guide](dashboard/README.md) · [Classic Simple XML source](dashboard/sentinel_x_soc_validation.xml) · [Actual-export lookup preparation utility](tools/prepare_dashboard_data.py)

The dashboard source includes eight KPI panels, nine charts, a confusion matrix, per-rule ATT&CK workbench table, separate legacy regression and three filters (scope, strategy, detection rule). It reads only an enriched, validator-accepted operator CSV; it does not read the frozen reference. **Runtime installation and rendering are pending the V2.4 lab execution and validated actual export.** This is a synthetic lab validation dashboard, not a production incident feed.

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
- [x] Visual Analytics report, eight charts, data lineage and decision workflow
- [ ] Execute V2.4 Master SPL in the operator's Splunk and archive the complete actual export
- [ ] Compare all 630 rows, investigate warnings or differences, publish measured report
- [x] Prepare native Splunk dashboard source, actual-only lookup gate and offline tests
- [ ] Install and verify the dashboard against actual V2.4 output in Splunk; test on independent real-source mappings before any production claim

## Limitations

The experiment uses engineered synthetic data with known labels and simulated context. It is not a production SOC deployment, a security product certification, or proof of coverage of all ATT&CK procedures. Lab thresholds and documentation IP addresses are not deployable policies. No real credentials, customer records, production logs or malware are included.

[MITRE ATT&CK](https://attack.mitre.org/) · [Splunk Enterprise Search Reference](https://help.splunk.com/en/splunk-enterprise/spl-search-reference)
