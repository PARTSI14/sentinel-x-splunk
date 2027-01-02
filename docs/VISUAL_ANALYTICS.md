# SENTINEL-X — Visual Analytics

**Evidence status:** V2.3 = archived operator-supplied Splunk lab export. V2.4 = archived operator-supplied Splunk lab export (630 rows, zero reference differences), with the frozen offline expected reference retained independently. These are synthetic laboratory cases, not enterprise telemetry or measured production effectiveness.

This report separates event-based legacy regression, V2.3 normalized fixture tests and V2.4 integrated episode decisions. Click any analytic chart to inspect its full-resolution vector image. The [native dashboard gallery](SPLUNK_DASHBOARD_GALLERY.md) separately includes all nine chart panels from the operator’s reviewed Splunk PDF, for 24 chart images total plus two workflow diagrams.

## 1. Architecture and data lineage

```mermaid
flowchart TD
  subgraph L[Legacy event regression]
    L1[Existing lookup: 1,000 synthetic events] --> L2[SX001–SX005: event-level checks]
    L2 --> L3[5 regression summary rows]
  end
  subgraph E[Integrated episode benchmark]
    E1[25 rule families × 19 episode cases] --> E2[475 episodes]
    E2 --> E3[4,486 observation and context records]
    E3 --> E4[Group by host, window, source and action]
    E4 --> E5[Derive counts, intervals, lengths and context]
    E5 --> E6[25 detection rules × 5 alert strategies]
    E6 --> E7[5 scopes, 625 episode-level summary rows]
  end
  L3 --> R[630 result keys]
  E7 --> R
  R --> B[Actual Statistics CSV: 630 rows exported]
  O[Frozen offline reference: 630 expected rows] --> C[Independent CSV validator]
  B --> C
  C --> D{Counts, status, metrics and oracle match?}
  D -->|Yes| P[Document verified lab outcome]
  D -->|No| Q[Inspect warnings, logic and labels; rerun]
  Q --> B
```

The fixture design generates 200 development episodes and 275 challenge episodes. Each integrated strategy is evaluated against 11,875 rule–episode decisions (25 × 475); the challenge scope evaluates 6,875 (25 × 275). Scope rows overlap. Do not sum `SUITE_ALL`, `SUITE_CHALLENGE`, `SUITE_DEVELOPMENT`, `INTEGRATED_ALL` and `INTEGRATED_CHALLENGE` as independent data points.

## 2. Detection decision and review workflow

```mermaid
flowchart TD
  A[Normalized synthetic episode] --> B{Rule-specific eligibility}
  B -->|No| N[No alert for rule]
  B -->|Yes| C[Evaluate primary and contextual indicators]
  C --> D[Assess simulated approved-change and secondary sensor records]
  D --> E[Baseline: primary indicator]
  D --> F[V2.3 candidate: primary OR context]
  D --> G[V2.4 tuned: generic corroboration / context-aware threshold]
  D --> H[V2.4 scoped: rule-relevant corroboration]
  D --> I[High only: strongest scoped signals]
  E --> J[Binary alert decision per strategy]
  F --> J
  G --> J
  H --> J
  I --> J
  K[Independent rule-specific label] --> M[Compare alert with strict ground truth]
  J --> M
  N --> M
  M --> O[TP / TN / FP / FN and derived metrics]
  O --> P[Review cross-rule overlaps, missed detections and false alerts]
```

All strategies are compared on the same relevant cases. A verified approval record is only simulated contextual evidence; it does not prove benign behavior. The full predicates are in the [Master SPL](../lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt).

## 3. Measured V2.4 results — latest evidence

[Validation report](../lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md) · [Original actual CSV](../lab/v2.4/Splunk_Actual_Results.csv). All 630 exported rows passed the independent reference/metric comparison; these figures are generated directly from that operator export. Job messages were not independently inspected.

### Legacy regression

![V2.4 measured legacy regression](visuals/01-v24-measured-legacy.svg)

Five legacy event-level results remain stable against V2.3; do not combine them with episode metrics.

### Strategy trade-offs

![Measured five-strategy comparison](visuals/03-v24-measured-strategies.svg)

Scoped has the best pooled F1 in this synthetic benchmark (73.22%), while tuned has higher recall (87.82% versus 84.45%).

### Cross-rule overlap and errors

![Measured false positives and false negatives](visuals/04-v24-measured-errors.svg)

Compared with tuned, scoped reduces cross-rule FP from 43 to 7, and all FP from 150 to 110, but raises FN from 29 to 37.

### Challenge subset

![Measured all and challenge F1 comparison](visuals/05-v24-measured-challenge.svg)

Scoped does not outperform the V2.3-style candidate on the authored challenge cases (64.62% versus 66.07%).

### Per-rule heatmap

![Measured rule-strategy F1 heatmap](visuals/06-v24-measured-rule-heatmap.svg)

Compare all 25 new rule families and the five strategies.

### Confusion matrices

![Measured scoped confusion matrices](visuals/07-v24-measured-confusion.svg)

Separate integrated all and challenge matrices; classes are normalized separately. Negatives are rule-specific labels.

### Intended-suite challenge diagnostics

![Measured challenge precision, recall, F1, FP and FN by rule](visuals/08-v24-measured-rule-challenge.svg)

Only 11 intended-suite challenge episodes per rule; SX008, SX022 and SX029 are notable weak points.

## 4. Historical measured V2.3 results

### Legacy event-level regression (SX001–SX005)

![Measured precision, recall, F1 score, false positives and false negatives for five V2.3 legacy detection rules.](visuals/01-v23-measured-legacy.svg)

**Interpretation:** SX001 has 15 strict-label false positives, previously documented as cross-scenario overlaps; SX002 misses nine positives. SX003's perfect result is limited to five positive events in the fixture. The 1,000-event lookup is reused per rule, so these rows are not independent samples and must not be added to episode-level performance.

### Normalized fixture strategy comparison

![Measured V2.3 micro-average precision, recall, F1 and FPR for baseline, candidate and high-only strategies.](visuals/02-v23-measured-strategies.svg)

The measured V2.3 candidate improves recall (86.30%) and F1 (72.83%) versus its baseline, but also produces a higher FPR (51.39%). High-only triage has higher precision (74.07%) and substantially lower recall (36.53%). These are results on the 435 designed fixture cases, not production alert rates. See the [archived CSV](../lab/v2.3/Splunk_Actual_Results.csv) and [validation report](../lab/v2.3/SENTINEL-X_V2.3_Validation_Report.md) for all 230 rows and exact values.

## 5. Archived expected V2.4 integrated episode performance

### Strategy trade-offs

![Expected V2.4 precision, recall, F1 and separately scaled integrated FPR for all five strategies.](visuals/03-v24-expected-strategies.svg)

The offline scoped strategy has the highest pooled F1 (73.22%) among the five candidates, compared with tuned (70.02%) and the V2.3-style candidate (63.46%). Tuned has higher expected recall than scoped (87.82% versus 84.45%). The low integrated FPR reflects the many negative rule–episode decisions, not a low SOC workload. Do not compare it directly with V2.3's intended-suite FPR.

### Alert quality and cross-rule overlap

![Expected V2.4 false positives within and outside each intended suite, and false negatives by strategy.](visuals/04-v24-expected-errors.svg)

Scoped changes the expected alert count from 150 FP / 29 FN to 110 FP / 37 FN relative to tuned. Cross-rule FP falls from 43 to 7, while eight more positives are missed. Cross-rule FP uses strict assigned labels; plausible multi-technique behavior needs adjudication rather than automatic suppression.

### Challenge subset

![Expected F1 score on integrated all episodes and integrated challenge episodes, by strategy.](visuals/05-v24-expected-challenge.svg)

On the challenge subset, scoped yields an expected F1 of 64.62%, below the V2.3-style candidate (66.07%). That distinction is important: the pooled result is not proof of a generally better detector. Challenge cases are a subset of the full cases, and all are synthetic, authored fixtures.

## 6. Archived expected per-rule analysis

### Detection-level F1 heatmap

![Expected integrated all F1 percentages for SX006 through SX030 across five strategies. Bold marks the highest F1 for each rule.](visuals/06-v24-expected-rule-heatmap.svg)

This reveals rule-specific heterogeneity: the scoped strategy is especially useful on the designed network discovery, C2 beaconing, data transfer and long-DNS cases, where unrelated corroboration can cause additional false positives. Tuning must consider each rule, scope, classification trade-off and test-set limitations rather than optimizing pooled F1 alone. Technique associations and caveats are in the [rule catalog](../lab/v2.4/RULE_CATALOG.md).

### Confusion matrices: selected scoped strategy

![Expected scoped-strategy confusion matrices for integrated all and challenge subsets, showing TP, TN, FP and FN with class-normalized percentages.](visuals/07-v24-expected-confusion.svg)

The all-episode matrix contains 201 TP, 11,527 TN, 110 FP and 37 FN. On the challenge subset, it contains 105 TP, 6,655 TN, 82 FP and 33 FN. The matrix normalizes each actual class separately, so missed positives remain visible despite the imbalance. A negative decision label means the episode is not assigned positive for that rule; it does not necessarily mean the original episode is benign.

### Scoped strategy challenge diagnostics by rule

![Expected precision, recall, F1, false positive and false negative counts for all 25 rule-specific challenge suites.](visuals/08-v24-expected-rule-challenge.svg)

This is the intended-suite challenge view (11 episodes per rule), not the all-rule integrated matrix. It exposes small denominators and error counts that would otherwise be hidden by micro-averages. In particular, SX008, SX022 and SX029 have expected F1 of 50.0% under this strategy and deserve follow-up review in the lab.

## 7. Reproducibility and metrics

Charts are derived directly from versioned result CSVs, not hand-entered data. The generator is [tools/generate_visuals.py](../tools/generate_visuals.py) and the frozen input tables are [V2.3 actual](../lab/v2.3/Splunk_Actual_Results.csv), [V2.4 actual](../lab/v2.4/Splunk_Actual_Results.csv) and [V2.4 expected](../lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv). It checks the historical SHA-256, source row counts, V2.4 reference audit, actual SHA-256 and actual/reference agreement before rendering.

```sh
python -m pip install matplotlib
python tools/generate_visuals.py
```

| Metric | Definition |
|---|---|
| Precision | TP / (TP + FP) |
| Recall | TP / (TP + FN) |
| F1 | 2 × TP / (2 × TP + FP + FN) |
| FPR | FP / (FP + TN) |
| Cross-rule FP | FP where the evaluated rule differs from the intended suite |

Pooled metrics are micro-averaged from summed confusion counts within one scope and one strategy. Percentages in figures are rounded for readability; the CSVs retain their original reported precision. Undefined ratios are shown as unavailable rather than converted to zero. The chart titles distinguish measured from offline expected evidence.

**Runtime gate:** The actual V2.4 Statistics export has been validated and measured figures are archived independently of the expected figures. The native dashboard was installed and passed functional acceptance checks in the operator’s lab (including the full nine-page PDF review and three filter spot checks). Inspection of the original Splunk job messages remains pending. See the [validation report](../lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md) for the details.
