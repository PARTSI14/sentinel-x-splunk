# SENTINEL-X V2.4 — Detection catalog

The 30 IDs retain the validated V2.3 numbering. ATT&CK technique pages were checked on 2027-01-02. The links describe **behavioral hypotheses**, not confirmed technique execution. Most V2.4 observations use simulated source/action metadata, not real product telemetry or full ATT&CK analytics. Thresholds are lab fixtures, not production recommendations.

| ID | Detection hypothesis | ATT&CK association | Evidence needed / limitation |
|---|---|---|---|
| SX001 | Repeated failed authentication | [T1110.001](https://attack.mitre.org/techniques/T1110/001/) | Failed Windows logons by source and user; benign password errors overlap. |
| SX002 | Password spraying | [T1110.003](https://attack.mitre.org/techniques/T1110/003/) | Distinct failed-logon users by source; shared source IPs can be benign. |
| SX003 | Potential misuse of valid account | [T1078](https://attack.mitre.org/techniques/T1078/) | Success after failures; account compromise requires corroboration. |
| SX004 | Suspicious PowerShell | [T1059.001](https://attack.mitre.org/techniques/T1059/001/) | Encoded-argument or unusual parent marker; inspect command and signer. |
| SX005 | Suspicious LSASS access | [T1003.001](https://attack.mitre.org/techniques/T1003/001/) | Simulated process-access telemetry; access alone does not establish dumping. |
| SX006 | Scheduled Task Persistence | [T1053.005](https://attack.mitre.org/techniques/T1053/005/) | Task creation and unusual path/change context. |
| SX007 | Registry Autostart Persistence | [T1547.001](https://attack.mitre.org/techniques/T1547/001/) | Actual Run/Startup location and value data needed. |
| SX008 | Windows Security Log Clearing | [T1685.005](https://attack.mitre.org/techniques/T1685/005/) | Simulated log-cleared action; obtain Windows log evidence. |
| SX009 | Security Tool Tampering | [T1685](https://attack.mitre.org/techniques/T1685/) | Protection state change; verify tool, actor and approval. |
| SX010 | Suspicious Remote Desktop | [T1021.001](https://attack.mitre.org/techniques/T1021/001/) | RDP session and atypical source; synthetic documentation IP is only a lab marker. |
| SX011 | Network Service Discovery | [T1046](https://attack.mitre.org/techniques/T1046/) | Destination/port fan-out; service probing is not established by distinct counts alone. |
| SX012 | Suspicious DNS Tunneling Indicator | [T1071.004](https://attack.mitre.org/techniques/T1071/004/) | First-label length/diversity; verify DNS payload or C2 context. |
| SX013 | Potential C2 Beaconing | [T1071](https://attack.mitre.org/techniques/T1071/) (conditional) | Periodicity and novelty; an application-layer protocol and command channel must be established. |
| SX014 | Potential Data Exfiltration | [T1041](https://attack.mitre.org/techniques/T1041/) (conditional) | Outbound volume and destination trust; T1041 specifically requires an existing C2 channel. |
| SX015 | Recovery Inhibition | [T1490](https://attack.mitre.org/techniques/T1490/) | Recovery status change; verify whether the actor inhibited restoration. |
| SX016 | Obfuscated Execution Indicator | [T1027](https://attack.mitre.org/techniques/T1027/) | Encoded-script indicator; verify the content and its obfuscation. |
| SX017 | Suspicious Office Child Process | [T1204](https://attack.mitre.org/techniques/T1204/) (conditional) | Office-child indicator alone is insufficient to establish user execution. |
| SX018 | Suspicious HTML Application Execution | [T1218.005](https://attack.mitre.org/techniques/T1218/005/) (conditional) | Confirm actual `mshta.exe` execution and source of content. |
| SX019 | Windows Service Persistence | [T1543.003](https://attack.mitre.org/techniques/T1543/003/) | Service creation with atypical path; verify service metadata. |
| SX020 | Credential Store Access | [T1003](https://attack.mitre.org/techniques/T1003/) / [T1555](https://attack.mitre.org/techniques/T1555/) (conditional) | OS dumping versus password-store access depends on the store and operation. Generic sensitive-store access cannot distinguish them. |
| SX021 | System Information Discovery | [T1082](https://attack.mitre.org/techniques/T1082/) | Simulated system info query volume; inspect actual queries. |
| SX022 | Account Identity Discovery | [T1033](https://attack.mitre.org/techniques/T1033/) | Identity queries; establish system owner/user discovery. |
| SX023 | Account Enumeration | [T1087](https://attack.mitre.org/techniques/T1087/) | Distinct account identifiers; account enumeration can be administrative. |
| SX024 | Network Configuration Discovery | [T1016](https://attack.mitre.org/techniques/T1016/) | Simulated configuration query volume. |
| SX025 | Network Connection Discovery | [T1049](https://attack.mitre.org/techniques/T1049/) | Simulated connection-information query volume. |
| SX026 | Remote Service Execution | [T1569.002](https://attack.mitre.org/techniques/T1569/002/) | Remote service start; establish actual execution. |
| SX027 | Archive Collected Data | [T1560.001](https://attack.mitre.org/techniques/T1560/001/) (conditional) | Archive size/sensitivity; verify utility and collection context. |
| SX028 | Long DNS Query Indicator | [T1071.004](https://attack.mitre.org/techniques/T1071/004/) (conditional) | Length/digit count do not prove DNS communication with C2. |
| SX029 | Mass File Rename / Encryption Indicator | [T1486](https://attack.mitre.org/techniques/T1486/) (conditional) | Rename count/new extension alone does not prove encryption. |
| SX030 | Linux Permission Modification | [T1222.002](https://attack.mitre.org/techniques/T1222/002/) | Broad permission changes; verify actual file permissions and actor. |

## Version compatibility

- SX008's V2.3 historical mapping **T1070.001** is retained in the archived report but updated to **T1685.005** in this catalog.
- SX009's historical **T1562.001** is updated to **T1685**. See the [ATT&CK 18.1 → 19.0 change log](https://attack.mitre.org/docs/changelogs/v18.1-v19.0/changelog-detailed.html).
- SX020's historical association is now conditional on the credential source; no detection logic or test labels were changed.
- Neither the SPL rule IDs nor the frozen oracle are changed by these documentation corrections.
