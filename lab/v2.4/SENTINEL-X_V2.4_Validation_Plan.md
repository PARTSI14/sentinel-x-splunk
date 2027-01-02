# SENTINEL-X V2.4 — Integrated Detection and Context Validation

**State:** READY FOR LOCAL SPLUNK EXECUTION — NOT YET LIVE-VALIDATED  
**Prepared:** 2026-12-29  
**Prior checkpoint:** V2.3 had 230 confirmed CSV result rows, 5 stable existing rules and 25 normalized fixture suites.

## Execution

Run the complete contents of `SENTINEL-X_V2.4_Master_SPL.txt` as one Splunk Enterprise Search & Reporting search with time range **All time**. The first pipeline reads the existing `sentinel_x_v226_dataset.csv` lookup using the verified TEST 11 rule logic. An appended pipeline generates a new shared synthetic event stream, derives features, joins contextual records within host/source/action/time windows, and evaluates all 25 new rule IDs.

The search is read-only except for temporary search-job state created normally by Splunk. It does not create or modify lookup files, security settings, accounts, real scheduled tasks, registry entries or network traffic. No executable Windows script, Python installation or API credentials are required.

Export the full Statistics result as CSV and provide the export for verification. The supplied `SENTINEL-X_V2.4_Expected_Reference.csv` is an OFFLINE EXPECTED ORACLE, **not measured Splunk output**. Do not mistake it for the actual result.

## Coverage

| Component | Count |
|---|---:|
| Existing regression rule IDs | 5 |
| New integrated rule IDs | 25 |
| Synthetic episodes (unique host/window/source/action groups) | 475 |
| Development episodes | 200 |
| Challenge episodes | 275 |
| Event-level records (observations and contextual telemetry) | 4,486 |
| Development records | 1,999 |
| Challenge records | 2,487 |
| Rule-by-episode decisions per integrated strategy | 11,875 |
| Strategies per new rule | 5 |
| Scopes per new rule | 5 |
| Expected result rows | 630 |

The original 1,000-event benchmark and the new episode-based tests have different evaluation units and must NOT be pooled. The five legacy rules are replayed on the existing lookup; the 25 new families operate together on the separate shared synthetic episode stream.

### Raw observations and integration

- The generator emits timestamped observation records, a contextual change record per episode, and optional corroborating sensor records. The group is based on host, fixed 5-minute window, source family and action type; the scenario label and fixture ID are not used in detector predicates.
- IPs and query names are synthetic; DNS uses the reserved .example suffix.
- Network discovery uses actual distinct synthetic destination/port counts in the observation window.
- DNS rules use parsed synthetic first-label lengths, unique first labels, full query lengths and digit counts. Digit count is a simple proxy, not a Shannon entropy estimate.
- Periodicity uses sorted observation timestamps, previous-event intervals and population standard deviation divided by mean. It requires at least eight observations and seven intervals.
- Transfer uses sums of synthetic bytes; query discovery and file rename use counts of observed events; enumeration uses distinct synthetic account identifiers.
- This is event-level synthetic telemetry, not raw production XML/EDR/NetFlow input. Source/action tags, semantic fields, change verification and sensor types are simulated rather than validated against real products.
- The suites share flow and DNS source/action families, enabling cross-rule alert overlap. Strict scenario labels classify non-target rule alerts as false positives; these overlaps can also be plausible alerts and require review.

## Strategies

| Strategy | Decision |
|---|---|
| BASELINE | Eligible event window and primary indicator |
| V23_CANDIDATE | Primary OR contextual indicator (V2.3-style) |
| V24_TUNED | Two indicators, generic corroboration, or at least one indicator without verified change context |
| V24_SCOPED | As above, but corroboration must match a rule-relevant sensor type |
| HIGH_ONLY | V24_SCOPED alert with both primary/context indicators, or matching corroboration plus at least one indicator |

Verified-change-only exceptions in this lab move single-indicator, non-corroborated cases out of the alert tier. Approved change metadata is not proof of benign activity; production decisions require independently authenticated evidence and retained monitoring. In the challenge dataset, some positive and negative episodes contain misleading or conflicting context. A subset of corroboration categories is deliberately misaligned independently of the truth label. No automatic remediation is performed.

## Result scopes

- **LEGACY_1000**: five existing event-level rules, exact benchmark matrices.
- **SUITE_DEVELOPMENT / SUITE_CHALLENGE / SUITE_ALL**: respective episodes assigned to the intended rule, using strict per-rule ground truth.
- **INTEGRATED_ALL / INTEGRATED_CHALLENGE**: all shared episodes for each rule; these scopes include cross-family negatives and rule overlaps. The cross_rule_FP column counts strict-label false positives outside the intended suite.

PASS means the intended-suite eligibility and primary/context feature oracle matched, and row counts, raw record identity, label coverage and confusion matrix arithmetic are consistent. The full actual CSV must also be compared with the separate 630-row offline reference. PASS does not mean zero FP/FN or production readiness.

## Predeclared offline reference — not live results

Micro aggregation of the 25 integrated rule families, using the same episodes within each row:

| Integrated all strategy | TP | FP | FN | Precision % | Recall % | F1 % | Cross-rule FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| BASELINE | 132 | 108 | 106 | 55.00 | 55.46 | 55.23 | 0 |
| V23_CANDIDATE | 185 | 160 | 53 | 53.62 | 77.73 | 63.46 | 0 |
| V24_TUNED | 209 | 150 | 29 | 58.22 | 87.82 | 70.02 | 43 |
| V24_SCOPED | 201 | 110 | 37 | 64.63 | 84.45 | 73.22 | 7 |
| HIGH_ONLY | 102 | 53 | 136 | 65.81 | 42.86 | 51.91 | 0 |

On the harder integrated challenge, the offline V23_CANDIDATE F1 is 66.07%, V24_TUNED is 61.24%, and V24_SCOPED is 64.62%. Thus a candidate improvement on the pooled cases cannot be assumed to generalize: scoped context is expected to reduce false alerts relative to generic corroboration, but trade away some recall. Keep both strategies for comparison rather than silently selecting the best on the challenge data.

## QA and limitations

- An independent Python reference implementation generated the individual raw records, computed window statistics and evaluated every rule against every episode; it verifies the designed oracle and expected result matrix. This is offline reference computation, not a Splunk engine test.
- The serialized SPL seed panel was round-trip checked for 475 episodes. Static checks confirmed balanced delimiters and no mutating SPL commands. All 630 expected keys and matrix sums were checked.
- The new challenge was constructed separately from the V2.3 fixtures but by the same author, and its offline results were inspected while building this package. It is not a blind, statistically independent holdout; no empirical generalization claim should be made.
- Before a production dashboard or deployment, validate real-source extraction, source mappings, genuine independent data, label overlap, thresholds, time-window boundary behavior and incident-level coverage.

Official SPL references:
- https://help.splunk.com/en/splunk-enterprise/spl-search-reference/9.1/search-commands/streamstats
- https://help.splunk.com/en/splunk-enterprise/spl-search-reference/9.3/statistical-and-charting-functions/aggregate-functions
