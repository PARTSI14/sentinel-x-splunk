# V2.4 checkpoint QA — 2027-01-02

Status: **offline QA passed; actual Splunk execution pending**.

- Frozen Master SPL and Expected Reference retrieved from the saved checkpoint without altering their contents. No SPL-engine execution took place in this environment.
- `validate_v24.py --reference-only`: 630 unique expected keys; schema, scope-specific totals, integrity fields, matrix and metric arithmetic checked.
- `replay_v24.py`: 475 reconstructed episodes / 4,486 raw records; all 625 episode summary rows agree with the oracle. The five 1,000-event legacy matrices agree with the archived V2.3 actual CSV. This is not a fresh legacy lookup replay.
- Historical CSV contains 230 unique summary keys; independently recomputed all metrics, verified matrix totals, checked oracle mismatch flags and SHA-256 against the saved V2.3 report.
- `python -m unittest discover -s tests -v`: 10 tests passed, including missing/duplicate keys, invalid matrices, metrics, status, oracle mismatch, and direct reuse of the reference file.
- ATT&CK catalog reviewed against technique pages; historical IDs retained in the archived V2.3 report, with current associations documented separately.

Runtime risks remaining: local Splunk version and lookup accessibility, search/subsearch timeout or memory truncation, timerange and time-order behavior, null/multivalue semantics, and data-model compatibility. The master uses SPL (not SPL2) `append` with `maxtime=180 maxout=1500`; the expected subsearch output is 625 summary rows, not its expanded intermediate episode decisions. A complete actual export and warning review are required.

## Evidence hashes

```text
9479e57ddae6fd5fc255a538bcae38cbd6879404a476bdb54dd3952d1a70cab4  lab/v2.4/SENTINEL-X_V2.4_Master_SPL.txt
b75f1a03fdc2e7c4056f61ef24b46e39aef2a5b0e70a651ca7324d4417c67d9f  lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv
cd5b8fc30b5c229be8a3d04f2e2b46e42fe0b85612906a29bb1a914d54e2785d  lab/v2.3/Splunk_Actual_Results.csv

```
