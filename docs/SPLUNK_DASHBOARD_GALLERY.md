# SENTINEL-X V2.4 — Native Splunk dashboard gallery

Nine native chart panels extracted (cropped render, not redrawn) from the operator-supplied dashboard PDF, exported 2 January 2027. The source PDF was reviewed privately; only its chart regions are published here. The selected scope is Integrated All, V2.4 Scoped, all 25 episode rules; strategy comparison panels show all five strategies. The five legacy rows use event-level regression separately. All charts are synthetic lab evidence, not live SOC data.

[Actual CSV](../lab/v2.4/Splunk_Actual_Results.csv) · [Measured report](../lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md) · [15 detailed analytic charts and two workflow diagrams](VISUAL_ANALYTICS.md) · [Dashboard source](../dashboard/sentinel_x_soc_validation.xml)

## Selected error counts

![Selected error counts from the operator-supplied dashboard PDF](visuals/splunk-native/01-selected-errors.png)

110 FP, 37 FN and seven cross-rule FP (a subset of FP), for the default scoped strategy. (Source PDF page 3.)

## Strategy precision, recall and F1

![Strategy precision, recall and F1 from the operator-supplied dashboard PDF](visuals/splunk-native/02-strategy-metrics.png)

Compares all five strategies; scoped has the best pooled F1 and tuned has the best recall. (Source PDF page 4.)

## Strategy false positives and false negatives

![Strategy false positives and false negatives from the operator-supplied dashboard PDF](visuals/splunk-native/03-strategy-errors.png)

Compare total FP, FN and the cross-rule subset; cross-rule FP must not be added again. (Source PDF page 4.)

## Strategy false-positive rate

![Strategy false-positive rate from the operator-supplied dashboard PDF](visuals/splunk-native/04-strategy-fpr.png)

Integrated FPR uses all negative rule–episode decisions, not the event-level workload. (Source PDF page 5.)

## Strategy true positives

![Strategy true positives from the operator-supplied dashboard PDF](visuals/splunk-native/05-strategy-tp.png)

Tuned catches 209 labelled positives versus 201 for scoped. (Source PDF page 5.)

## Rule-specific F1

![Rule-specific F1 from the operator-supplied dashboard PDF](visuals/splunk-native/06-rule-f1.png)

Default strategy: 25 integrated rule families. Dense axis labels are abbreviated by PDF export; see the full [F1 heatmap](visuals/06-v24-measured-rule-heatmap.svg). (Source PDF page 6.)

## Rule-specific errors

![Rule-specific errors from the operator-supplied dashboard PDF](visuals/splunk-native/07-rule-errors.png)

Compare FP, FN and cross-rule FP; use the [rule catalog](../lab/v2.4/RULE_CATALOG.md) and actual CSV for exact per-rule labels and values. (Source PDF page 6.)

## Rule-specific precision and recall

![Rule-specific precision and recall from the operator-supplied dashboard PDF](visuals/splunk-native/08-rule-precision-recall.png)

The 25 selected rule-level metrics are reproduced in the actual CSV; the PDF renderer abbreviated category labels. (Source PDF page 7.)

## Legacy regression

![Legacy regression from the operator-supplied dashboard PDF](visuals/splunk-native/09-legacy-regression.png)

Five separate event-level rules applied to the same 1,000-event lookup; not pooled with integrated episodes. (Source PDF page 8.)

## Exact rule values for the abbreviated native chart axes

All three native per-rule charts sort ascending by rule ID (SX006 through SX030). Values are from the validated actual CSV; the complete chart order and metrics are provided here because the PDF abbreviates the category labels.

| Rule | Precision | Recall | F1 | FP | FN | Cross-rule FP |
|---|---:|---:|---:|---:|---:|---:|
| SX006 | 63.64% | 70.00% | 66.67% | 4 | 3 | 0 |
| SX007 | 72.73% | 88.89% | 80.00% | 3 | 1 | 0 |
| SX008 | 63.64% | 70.00% | 66.67% | 4 | 3 | 0 |
| SX009 | 66.67% | 88.89% | 76.19% | 4 | 1 | 0 |
| SX010 | 69.23% | 90.00% | 78.26% | 4 | 1 | 0 |
| SX011 | 53.33% | 88.89% | 66.67% | 7 | 1 | 2 |
| SX012 | 60.00% | 90.00% | 72.00% | 6 | 1 | 2 |
| SX013 | 58.33% | 77.78% | 66.67% | 5 | 2 | 0 |
| SX014 | 69.23% | 90.00% | 78.26% | 4 | 1 | 1 |
| SX015 | 63.64% | 77.78% | 70.00% | 4 | 2 | 0 |
| SX016 | 66.67% | 80.00% | 72.73% | 4 | 2 | 0 |
| SX017 | 66.67% | 88.89% | 76.19% | 4 | 1 | 0 |
| SX018 | 69.23% | 90.00% | 78.26% | 4 | 1 | 0 |
| SX019 | 61.54% | 88.89% | 72.73% | 5 | 1 | 0 |
| SX020 | 66.67% | 80.00% | 72.73% | 4 | 2 | 0 |
| SX021 | 72.73% | 88.89% | 80.00% | 3 | 1 | 0 |
| SX022 | 63.64% | 70.00% | 66.67% | 4 | 3 | 0 |
| SX023 | 61.54% | 88.89% | 72.73% | 5 | 1 | 0 |
| SX024 | 69.23% | 90.00% | 78.26% | 4 | 1 | 0 |
| SX025 | 61.54% | 88.89% | 72.73% | 5 | 1 | 0 |
| SX026 | 69.23% | 90.00% | 78.26% | 4 | 1 | 0 |
| SX027 | 58.33% | 77.78% | 66.67% | 5 | 2 | 0 |
| SX028 | 64.29% | 90.00% | 75.00% | 5 | 1 | 2 |
| SX029 | 58.33% | 77.78% | 66.67% | 5 | 2 | 0 |
| SX030 | 69.23% | 90.00% | 78.26% | 4 | 1 | 0 |
