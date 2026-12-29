# SENTINEL-X | Splunk Detection Engineering Lab

**Version:** V2.2.3 · Authentication validation checkpoint · 29 December 2026  
**Author:** Stelios Partsinevelos (PARTSI14)  
**Status:** Work in progress — 3 of 30 planned detection rules have passed initial functional validation.

## Overview

SENTINEL-X is a defensive, hands-on Splunk Enterprise project for developing and evaluating behavior-based detections mapped to MITRE ATT&CK. The aim is to build reproducible SPL searches, measure detection performance, identify gaps and tune the rules against increasingly realistic synthetic telemetry.

This is a **laboratory project, not a production SOC deployment**. No real credentials, customer records, production logs, malware execution or live attacks are included.

## Lab architecture

~~~mermaid
flowchart LR
    A[1,000 synthetic events] --> B[Versioned CSV lookups]
    B --> C[SPL detection rules]
    C --> D[Predicted alerts]
    B --> E[Independent rule-specific labels]
    D --> F[Confusion matrices and metrics]
    E --> F
    F --> G[Regression tests and tuning]
    G --> H[Planned SOC dashboard]
~~~

## Dataset

- 1,000 synthetic events: 600 normal and 400 labeled attack-associated events in the original dataset.
- 15 attack scenarios plus normal activity; Windows authentication, endpoint, DNS and network telemetry.
- Event IDs, timestamps, source/destination IPs, usernames, process metadata and network fields.
- Unique event IDs and timestamps, 49m 57s simulated duration, and field completeness were checked in Splunk.
- Versioned lookups preserve the baseline: V2.2.0, V2.2.1 (brute force), V2.2.2 (password spraying), V2.2.3 (account compromise).

Scenario coverage planned: brute force, password spraying, account compromise, suspicious PowerShell, credential dumping, scheduled task, registry persistence, log clearing, security tool tampering, suspicious RDP, network discovery, DNS tunneling, C2 beaconing, data exfiltration, recovery inhibition. These are scenario labels, not 15 verified detections.

## Detection catalog — validated checkpoint

| Rule | Detection | ATT&CK mapping | Lab detection logic | Status |
|---|---|---|---|---|
| SX001 | Potential brute force | T1110.001 | Repeated 4625 events per source IP and user within a rolling window | Initial validation passed |
| SX002 | Potential password spraying | T1110.003 | Distinct failed-login usernames per source IP within a rolling window | Initial validation passed |
| SX003 | Potential account compromise | T1078 | 4624 success after repeated 4625 failures for the same source IP and user | Initial validation passed |
| SX004–SX030 | Planned endpoint and network detections | TBD | Pending | Not validated |

## Measured functional results

These results were recorded from the Splunk Enterprise lab on 29 December 2026. Each row evaluates 1,000 events on the indicated dataset version.

| Rule | Dataset | TP | TN | FP | FN | Accuracy | Precision | Recall | F1 | FPR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SX001 | V2.2.2 | 46 | 950 | 0 | 4 | 99.60% | 100% | 92% | 95.83% | 0% |
| SX002 | V2.2.2 | 41 | 950 | 0 | 9 | 99.10% | 100% | 82% | 90.11% | 0% |
| SX003 | V2.2.3 | 5 | 995 | 0 | 0 | 100% | 100% | 100% | 100% | 0% |

SX001 and SX002 were jointly regression-tested on V2.2.2. SX003 was then tested on V2.2.3. **Unified regression testing of all three rules on V2.2.3 (TEST 07) is the next pending step.**

### Interpretation and limitations

- Results are event-level functional checks on engineered synthetic examples, not estimates of real-world accuracy. The dataset was tuned with knowledge of the rules.
- SX003's five positive labels refer to the five subsequent successful authentication events, not all preceding failures. T1078 is a potential signal, not proof of account compromise.
- Cross-scenario overlaps (e.g. SX001 detecting repeated failures in account-compromise sequences) require rule-specific labeling before interpreting metrics as false positives.
- Additional benign controls, blind/holdout data and incident-level alert evaluation remain necessary. No claims of independent validation or production deployment are made.

## Reproduce the lab

See [the SPL lab notebook](lab/authentication-validation.md) for the generator, version upgrades, detection logic and validation procedure. The searches operate only on synthetic data and CSV lookups. Run them in Splunk Search & Reporting with suitable lookup permissions; use an isolated lab app.

## Roadmap

- [x] Generate and validate the synthetic dataset
- [x] Initial functional checks: SX001, SX002, SX003
- [ ] TEST 07: unified regression testing and rule-specific ground truth review
- [ ] SX004: suspicious PowerShell; remaining rules SX005–SX030
- [ ] Advanced detection modules and independent test dataset
- [ ] SOC dashboard, false-positive tuning and final documentation

## References

- [MITRE ATT&CK](https://attack.mitre.org/)
- [Splunk Search Reference](https://docs.splunk.com/Documentation/Splunk/latest/SearchReference/WhatsInThisManual)

---
Defensive security research and professional portfolio development. Synthetic laboratory results only.
