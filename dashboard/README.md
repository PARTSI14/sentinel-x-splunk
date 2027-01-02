# SENTINEL-X SOC Detection Validation Dashboard — Splunk Enterprise

**Deployment status:** Native Classic Simple XML source prepared; offline checks passed; V2.4 operator CSV validated; private enriched lookup prepared; installed in operator’s lab; evidence gate, rendering and filter spot checks passed. This is a synthetic SOC detection-engineering validation dashboard, **not** a production SOC incident feed. It deliberately does not read the Expected Reference CSV.

[View all nine native Splunk chart panels](../docs/SPLUNK_DASHBOARD_GALLERY.md) · [Measured V2.4 validation report](../lab/v2.4/SENTINEL-X_V2.4_Validation_Report.md)

## Dashboard features

- Evidence gate: 630 result rows, 630 unique keys, 30 rule IDs, a single operator-supplied export hash, correct scope/strategy/status combinations and all rows reporting zero integrity/oracle errors.
- Three dropdowns: episode scope (5 options), detection strategy (5 options), and detection rule (all 25 new families or one rule).
- Eight selected-episode KPI panels: rules evaluated, rule–episode decisions, precision, recall, F1, FPR, true-positive alerts, and missed positives.
- Nine charts: strategy comparisons (scores, errors, FPR, TP), selected error breakdown, per-rule F1, per-rule errors, precision/recall, and independent legacy regression performance.
- Four analysis tables: evidence gate, selected confusion matrix, 25-rule ATT&CK workbench, and five legacy event-level matrices.

The strategy comparison charts intentionally ignore the strategy selector to enable comparison. They respect the chosen scope and rule. The legacy panels disregard the episode filters because legacy events and integrated episodes must not be pooled. The accuracy and all other derived percentages are calculated from the confusion counts. Undefined ratios remain unavailable.

## 1. Run the V2.4 Master SPL (required)

In the isolated **Search & Reporting** app, use **All time**. The first read-only query checks access to the existing benchmark lookup:

```spl
| inputlookup sentinel_x_v226_dataset.csv
| stats count AS events dc(event_number) AS unique_events
```

Expected checkpoint prerequisite: 1,000 rows and 1,000 unique event numbers. If unavailable, restore the original lookup from the earlier lab (do not substitute the expected reference or guess a replacement). Then copy the complete [V2.4 Master SPL](../lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt) into Search and run it as a single historical search. Wait for completion, inspect search-job messages for timeouts, missing lookup, truncation or other warnings, and export every Statistics row to CSV. Name the original export `SENTINEL-X_V2.4_Actual_Results.csv`.

The archived [actual V2.4 export](../lab/v2.4/Splunk_Actual_Results.csv) has 630 rows (5 `STABLE`, 625 `PASS`), matching the oracle. For any new run, expect the same row count. If the run produces fewer rows or divergences, preserve the actual output and search warnings and investigate the cause. Never replace differences with the expected file.

## 2. Verify and prepare the dashboard data

For the archived V2.4 run, the private lookup has already been prepared. To reproduce it from the cloned/downloaded repository directory (the `v2.4-validation-checkpoint` branch), run these local commands, replacing the path with the actual exported file if necessary:

```powershell
py -3 tools/validate_v24.py "SENTINEL-X_V2.4_Actual_Results.csv"
py -3 tools/prepare_dashboard_data.py "SENTINEL-X_V2.4_Actual_Results.csv"
```

These Python scripts use only the standard library. The second command validates again and creates `sentinel_x_v24_actual_results.csv`. This local lookup adds detection names, ATT&CK associations, telemetry family, validation status, original CSV SHA-256, frozen oracle SHA-256 and UTC **validation** timestamp. It refuses to overwrite an existing destination, rejects the byte-identical frozen reference, and blocks incomplete, duplicate, inconsistent or mismatched summary rows. The enrichment script cannot independently authenticate the CSV's provenance; the operator must supply an authentic Splunk export and preserve its original copy/job evidence. Reformatting the expected CSV is not a valid runtime export.

Do not publish the local enriched lookup by default. It is generated exclusively from a validated operator-supplied export, and the repository ignores it. The original source has separate provenance and should remain unchanged.

If the output file already exists, preserve the previous accepted lookup, select a new folder, and pass `--output "new-folder/sentinel_x_v24_actual_results.csv"`. The folder must exist. Do not delete the previous evidence to force the script to run.

## 3. Import the verified lookup into Splunk

1. In Search & Reporting select **Settings → Lookups → Lookup table files → Add new**.
2. Select the same isolated destination app where the dashboard will live (normally `search`). Choose the generated `sentinel_x_v24_actual_results.csv` and use the exact same destination filename. Save. Keep private/app-scoped permissions; global sharing is unnecessary.
3. Run this read-only preflight in Search & Reporting:

```spl
| inputlookup sentinel_x_v24_actual_results.csv
| eval row_key=rule_id."|".scope."|".strategy
| stats count AS rows dc(row_key) AS unique_keys dc(rule_id) AS rules values(validation_state) AS validation_state dc(evidence_sha256) AS export_hashes
```

Expected after successful validation: rows = 630, unique_keys = 630, rules = 30, validation_state = ORACLE_MATCH, and export_hashes = 1. This is a structural/provenance-marker check, not a cryptographic proof that the file genuinely came from Splunk.

## 4. Install the native Splunk dashboard

1. In **Search & Reporting → Dashboards → Create New Dashboard**, title it `SENTINEL-X | SOC Detection Validation`, choose dashboard ID `sentinel_x_soc_validation`, select the **Classic** framework, and keep it private in the lab app.
2. Open the dashboard, choose **Edit → Source**, select all existing XML, then paste the complete [sentinel_x_soc_validation.xml](sentinel_x_soc_validation.xml). Use the native editor's source validation and save only if it reports no errors.
3. Reload. The evidence gate should display `READY: operator-supplied export matched oracle`. If missing or invalid, other panels intentionally return no metrics rather than show false zeros. Splunk may display a missing-lookup warning if the file has not been installed.
4. Check the default selection: Integrated all, V2.4 scoped, all episode rules. Verify the default result values against the validated actual CSV. Switch scope, strategy and rule filters and confirm results change. Verify the separate five-rule legacy panel. Capture any error or missing panel rather than interpreting it as a detection failure.

The XML uses a single transforming base search and read-only post-process searches. It contains no `outputlookup`, indexing commands, alert scheduling, custom JavaScript, or security configuration changes. Source is based on the Classic Simple XML 1.1 framework with native dark theme; UI installation and default rendering were verified in the operator’s lab on 2 January 2027.

### Offline QA

```sh
python -m unittest discover -s tests -v
```

15 tests passed in the preparation workspace (10 prior validator tests and 5 dashboard tests, including malformed/incomplete exports, reference-file rejection, enrichment with test-only fixtures, and XML structural gate checks). These tests do **not** execute SPL or validate the actual Splunk Web renderer. Do not include any test-only fixture as runtime evidence.

## Functional acceptance evidence — 2 January 2027

Operator screenshot: the gate displayed READY with 630 loaded, unique and valid keys and 30 rule IDs. Default selected metrics matched the accepted CSV: 25 episode rules, 11,875 rule–episode decisions, precision 64.63%, recall 84.45%, F1 73.22%, FPR 0.95%, TP 201 and FN 37.

| Operator-confirmed filter spot check | Expected and observed F1 |
|---|---:|
| Integrated challenge / scoped / all episode rules | 64.62% |
| Integrated all / baseline / all episode rules | 55.23% |
| Integrated all / scoped / SX013 | 66.67% |

The nine-page operator-supplied dashboard PDF was inspected visually. All nine charts and four tables were present. Extracted numerical fields from all 30 displayed per-rule rows (25 selected episode rules, five legacy rules) agree exactly with the operator CSV. In the PDF, dense per-rule chart axis labels are abbreviated; use the full workbench or the detailed SVG visuals for exact labels. Evidence remains synthetic and is not independent proof of provenance or a production performance claim.

## 5. Final runtime acceptance gate

- [x] Execute the unmodified V2.4 Master SPL in the real lab.
- [x] Retain the original operator CSV and hash.
- Original Splunk job messages not independently inspected; an evidence limitation, not a clean-job claim.
- [x] Validate all 630 actual rows; zero differences.
- [x] Generate the private actual-results lookup.
- [x] Upload the private lookup into Splunk.
- [x] Import the dashboard in the isolated lab.
- [x] Verify `READY` status, all eight KPIs, nine charts, four tables, three filter spot checks and separate legacy panel in operator-supplied screenshot/PDF and test confirmations.
- [x] Cross-check the 25 selected episode-rule rows and five legacy rows in the dashboard PDF against the actual CSV; zero numerical differences.
- [x] Publish measured report and approved aggregate source and figures.
- Publication follows the protected main-branch pull-request workflow; see [PR #1](https://github.com/PARTSI14/sentinel-x-splunk/pull/1) for the merge record.

The dashboard is a validated-summary view. Time series, incident investigation, host/IP attribution and live alert workflows require a distinct event-level alert dataset and are outside this summary export. They must not be invented from the 630 summary rows.

## Official Splunk documentation

- [Create a Classic dashboard](https://help.splunk.com/en/splunk-enterprise/create-dashboards-and-reports/simple-xml-dashboards/9.4/build-and-edit-dashboards-in-splunk-web/create-a-dashboard)
- [Edit dashboards and XML source](https://help.splunk.com/en/splunk-enterprise/create-dashboards-and-reports/simple-xml-dashboards/9.4/build-and-edit-dashboards-in-splunk-web/edit-dashboards)
- [Simple XML reference](https://help.splunk.com/en/splunk-enterprise/create-dashboards-and-reports/simple-xml-dashboards/10.6/simple-xml-reference/simple-xml-reference)
- [Chart configuration reference](https://help.splunk.com/en/splunk-enterprise/create-dashboards-and-reports/simple-xml-dashboards/10.6/simple-xml-reference/chart-configuration-reference)
- [Upload CSV lookup files](https://help.splunk.com/en/splunk-enterprise/manage-knowledge-objects/knowledge-management-manual/10.6/use-lookups-in-splunk-web/define-a-csv-lookup-in-splunk-web)
