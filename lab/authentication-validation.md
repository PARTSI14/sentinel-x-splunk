# SENTINEL-X V2.2.3 — Authentication validation notebook

Checkpoint: 29 December 2026. Run each fenced SPL block separately, in order, in Splunk Enterprise Search & Reporting. Use an isolated lab app with lookup write permissions. The generator and version upgrades create fictitious log records only; they do not execute any actual attacks. Each outputlookup replaces any existing lookup of the same name, so preserve existing files if needed. No real production data is required.

## 1. Baseline generator — TEST 03B

~~~spl
| makeresults count=1000
| streamstats count AS event_number
| eval scenario=case(
    event_number<=600,"NORMAL",
    event_number<=650,"BRUTE_FORCE",
    event_number<=700,"PASSWORD_SPRAY",
    event_number<=740,"ACCOUNT_COMPROMISE",
    event_number<=780,"POWERSHELL",
    event_number<=800,"CREDENTIAL_DUMPING",
    event_number<=820,"SCHEDULED_TASK",
    event_number<=840,"REGISTRY_PERSISTENCE",
    event_number<=860,"LOG_CLEARING",
    event_number<=880,"TOOL_TAMPERING",
    event_number<=900,"RDP",
    event_number<=920,"NETWORK_DISCOVERY",
    event_number<=940,"DNS_TUNNELING",
    event_number<=960,"C2_BEACONING",
    event_number<=980,"DATA_EXFILTRATION",
    event_number<=1000,"RECOVERY_INHIBITION")
| eval ground_truth=if(scenario="NORMAL",0,1)
| eval _time=now()-3600+(event_number*3)
| eval src_ip="10.10.1.".tostring(10+(event_number%100))
| eval dest_ip="10.10.2.".tostring(10+(event_number%50))
| eval user="user_".tostring(event_number%50)
| eval host="WORKSTATION-".tostring(event_number%30)
| eval EventCode=case(
    scenario="BRUTE_FORCE",4625,
    scenario="PASSWORD_SPRAY",4625,
    scenario="ACCOUNT_COMPROMISE",4624,
    scenario="POWERSHELL",4104,
    scenario="CREDENTIAL_DUMPING",10,
    scenario="SCHEDULED_TASK",4698,
    scenario="REGISTRY_PERSISTENCE",13,
    scenario="LOG_CLEARING",1102,
    scenario="TOOL_TAMPERING",5007,
    scenario="RDP",4624,
    scenario="RECOVERY_INHIBITION",4688,
    scenario="NORMAL" AND event_number%10=0,4625,
    scenario="NORMAL" AND event_number%7=0,4104,
    scenario="NORMAL",4624,
    true(),0)
| eval action=case(EventCode=4625,"failure",EventCode=4624,"success",true(),"observed")
| eval process_name=case(
    scenario="POWERSHELL","powershell.exe",
    scenario="CREDENTIAL_DUMPING","unknown.exe",
    scenario="SCHEDULED_TASK","schtasks.exe",
    scenario="REGISTRY_PERSISTENCE","reg.exe",
    scenario="LOG_CLEARING","wevtutil.exe",
    scenario="RECOVERY_INHIBITION","vssadmin.exe",
    scenario="NORMAL" AND EventCode=4104,"powershell.exe",
    true(),"system")
| eval command_line=case(
    scenario="POWERSHELL","powershell.exe [synthetic encoded script]",
    scenario="CREDENTIAL_DUMPING","[synthetic sensitive process access]",
    scenario="SCHEDULED_TASK","[synthetic task creation]",
    scenario="REGISTRY_PERSISTENCE","[synthetic registry modification]",
    scenario="LOG_CLEARING","[synthetic log clearing]",
    scenario="RECOVERY_INHIBITION","[synthetic recovery modification]",
    EventCode=4104,"Get-Date",true(),"N/A")
| eval dest_port=case(scenario="RDP",3389,
    scenario="DNS_TUNNELING",53,scenario="C2_BEACONING",443,
    scenario="DATA_EXFILTRATION",443,
    scenario="NETWORK_DISCOVERY",20+(event_number%100),true(),443)
| eval bytes_out=case(scenario="DATA_EXFILTRATION",50000000+(event_number*1000),
    scenario="C2_BEACONING",512,scenario="DNS_TUNNELING",1500,
    scenario="NORMAL" AND event_number%25=0,60000000,
    true(),1000+(event_number*10))
| eval dns_query=case(scenario="DNS_TUNNELING","a8f7e6d5c4b3a2f1e9d8c7b6a5f4e3d2c1b0a9f8e7d6.lab.invalid",
    scenario="C2_BEACONING","heartbeat.lab.invalid",true(),"service.example.com")
| eval dns_length=len(dns_query)
| eval logon_type=if(scenario="RDP",10,3)
| eval telemetry_type=case(
    scenario="NETWORK_DISCOVERY","network",scenario="DNS_TUNNELING","dns",
    scenario="C2_BEACONING","network",scenario="DATA_EXFILTRATION","network",
    EventCode=4624 OR EventCode=4625,"authentication",true(),"endpoint")
| table _time event_number scenario ground_truth telemetry_type src_ip dest_ip user host EventCode action process_name command_line dest_port bytes_out dns_query dns_length logon_type
| outputlookup sentinel_x_v22_dataset.csv
~~~

Expected baseline: 1,000 records, 16 distinct scenarios including NORMAL, 600 normal and 400 attack-associated events, 100 source IPs, 50 destination IPs, 50 usernames, 30 hosts and four telemetry types. These are synthetic identifiers, not an actual topology.

### Integrity checks — TEST 03C/D

~~~spl
| inputlookup sentinel_x_v22_dataset.csv
| eval timestamp_epoch=tonumber(_time)
| stats count AS total_events dc(event_number) AS unique_events dc(scenario) AS scenarios
    count(eval(ground_truth=0)) AS normal_events count(eval(ground_truth=1)) AS attack_events
    count(timestamp_epoch) AS numeric_timestamps dc(timestamp_epoch) AS unique_timestamps
    min(timestamp_epoch) AS first_event max(timestamp_epoch) AS last_event
| eval duration_seconds=last_event-first_event
| eval integrity=if(total_events=1000 AND unique_events=1000 AND scenarios=16 AND normal_events=600 AND attack_events=400 AND numeric_timestamps=1000 AND unique_timestamps=1000 AND duration_seconds=2997,"PASS","REVIEW")
~~~

The baseline window spans 2,997 seconds; the actual start time changes on reruns. For field completeness, use fieldsummary maxvals=0; check _time separately as above.

## 2. Versioned behavioral upgrades

The baseline did not exhibit the patterns expected by the authentication rules. Retain the original to compare changes. These synthetic examples are designed to exercise the detection logic, not to constitute a blind benchmark.

### V2.2.1 — SX001 brute force example

~~~spl
| inputlookup sentinel_x_v22_dataset.csv
| eval src_ip=if(scenario="BRUTE_FORCE","10.10.99.10",src_ip)
| eval dest_ip=if(scenario="BRUTE_FORCE","10.10.2.10",dest_ip)
| eval user=if(scenario="BRUTE_FORCE","admin",user)
| eval host=if(scenario="BRUTE_FORCE","SERVER-01",host)
| outputlookup sentinel_x_v221_dataset.csv
~~~

### V2.2.2 — SX002 password spraying example

~~~spl
| inputlookup sentinel_x_v221_dataset.csv
| eval src_ip=if(scenario="PASSWORD_SPRAY","10.10.99.20",src_ip)
| eval dest_ip=if(scenario="PASSWORD_SPRAY","10.10.2.20",dest_ip)
| eval host=if(scenario="PASSWORD_SPRAY","AUTH-SERVER-01",host)
| outputlookup sentinel_x_v222_dataset.csv
~~~

### V2.2.3 — SX003 account compromise example

~~~spl
| inputlookup sentinel_x_v222_dataset.csv
| eval _time=tonumber(_time),event_number=tonumber(event_number)
| eval account_group=if(scenario="ACCOUNT_COMPROMISE",floor((event_number-701)/8)+1,null())
| eval attack_step=if(scenario="ACCOUNT_COMPROMISE",((event_number-701)%8)+1,null())
| eval src_ip=if(scenario="ACCOUNT_COMPROMISE","192.0.2.".tostring(account_group),src_ip)
| eval user=if(scenario="ACCOUNT_COMPROMISE","compromised_user_".tostring(account_group),user)
| eval dest_ip=if(scenario="ACCOUNT_COMPROMISE","10.10.2.200",dest_ip)
| eval host=if(scenario="ACCOUNT_COMPROMISE","AUTH-SERVER-01",host)
| eval EventCode=case(scenario="ACCOUNT_COMPROMISE" AND attack_step=8,4624,scenario="ACCOUNT_COMPROMISE",4625,true(),EventCode)
| eval action=case(scenario="ACCOUNT_COMPROMISE" AND attack_step=8,"success",scenario="ACCOUNT_COMPROMISE","failure",true(),action)
| eval telemetry_type=if(scenario="ACCOUNT_COMPROMISE","authentication",telemetry_type)
| eval logon_type=if(scenario="ACCOUNT_COMPROMISE",3,logon_type)
| eval ground_truth_sx003=if(scenario="ACCOUNT_COMPROMISE" AND attack_step=8,1,0)
| sort 0 + _time
| outputlookup sentinel_x_v223_dataset.csv
~~~

Five independent labeled sequences; 35 failure records and five subsequent successful authentication records. Only the five successful records are positive labels for SX003.

## 3. Unified authentication validation — TEST 07 (pending at checkpoint)

The predicates use telemetry fields only, never scenario or ground-truth labels. The labels are used after prediction for scoring. The historical two-rule test (TEST 05C) used V2.2.2 and SX001/SX002 only, and the SX003 standalone test (TEST 06D) used V2.2.3. The following three-rule regression query is the next test, not yet validated in Splunk at this checkpoint.

~~~spl
| inputlookup sentinel_x_v223_dataset.csv
| eval _time=tonumber(_time)
| eval EventCode=tonumber(EventCode)
| eval failed_user=if(EventCode=4625,user,null())
| sort 0 + _time
| streamstats time_window=5m count(eval(EventCode=4625)) AS brute_attempts BY src_ip user
| streamstats time_window=5m dc(failed_user) AS spray_users BY src_ip
| eval previous_failures=coalesce(brute_attempts,0)-if(EventCode=4625,1,0)
| eval SX001=if(EventCode=4625 AND brute_attempts>=5,1,0)
| eval SX002=if(EventCode=4625 AND spray_users>=10,1,0)
| eval SX003=if(EventCode=4624 AND previous_failures>=5,1,0)
| eval rule_id=split("SX001,SX002,SX003",",")
| mvexpand rule_id
| eval predicted=case(rule_id="SX001",SX001,rule_id="SX002",SX002,rule_id="SX003",SX003)
| eval actual=case(rule_id="SX001",if(scenario="BRUTE_FORCE",1,0),rule_id="SX002",if(scenario="PASSWORD_SPRAY",1,0),rule_id="SX003",tonumber(ground_truth_sx003))
| eval TP=if(actual=1 AND predicted=1,1,0),TN=if(actual=0 AND predicted=0,1,0),FP=if(actual=0 AND predicted=1,1,0),FN=if(actual=1 AND predicted=0,1,0)
| stats count AS total_events count(actual) AS labeled_events sum(TP) AS TP sum(TN) AS TN sum(FP) AS FP sum(FN) AS FN BY rule_id
| eval Accuracy=round((TP+TN)/total_events*100,2)
| eval Precision=if(TP+FP>0,round(TP/(TP+FP)*100,2),null())
| eval Recall=if(TP+FN>0,round(TP/(TP+FN)*100,2),null())
| eval F1_Score=if(2*TP+FP+FN>0,round(2*TP/(2*TP+FP+FN)*100,2),null())
| eval FPR=if(FP+TN>0,round(FP/(FP+TN)*100,2),null())
| eval baseline_F1=case(rule_id="SX001",95.83,rule_id="SX002",90.11,rule_id="SX003",100)
| eval F1_delta=round(F1_Score-baseline_F1,2)
| eval regression_status=case(total_events!=1000 OR labeled_events!=1000,"DATA_ERROR",TP+TN+FP+FN!=total_events,"DATA_ERROR",F1_delta<0,"REGRESSION",F1_delta>0,"IMPROVED",F1_delta=0,"STABLE",true(),"REVIEW")
| table rule_id total_events TP TN FP FN Accuracy Precision Recall F1_Score FPR baseline_F1 F1_delta regression_status
| sort rule_id
~~~

A drop in SX001 F1 on V2.2.3 may reflect overlap with repeated failure events in the new account compromise scenario rather than degradation of the detector. Review event-level rule-specific ground truth; do not lower thresholds just to improve scores.

## 4. Historical measured results and bug log

| Test | Result |
|---|---|
| 04A | Baseline SX001: 0 detections; synthetic data lacked repeated failures for a single source/user within the window. |
| 04B/C | V2.2.1 SX001: 46 TP, 950 TN, 0 FP, 4 FN; F1 95.83%. |
| 05A | Baseline SX002: 0 detections; synthetic data lacked a source IP targeting multiple accounts. |
| 05B/C | V2.2.2 SX002: 41 TP, 950 TN, 0 FP, 9 FN; F1 90.11%. SX001 remained stable (F1 95.83%). |
| 06A/B | Baseline SX003: zero correlated successes; behavior gap identified. |
| 06C/D | V2.2.3 SX003: 5 TP, 995 TN, 0 FP, 0 FN; F1 100%. |
| 07 | Pending; unified regression and overlap analysis. |

- SX-BUG-001: Splunk rejected current=f with time_window. Use the rolling count and subtract the current failure when applicable.
- SX-BUG-002: mod() was unsupported in the tested SPL environment. Use the % remainder operator.

## 5. Next steps

Run TEST 07 and inspect the three confusion matrices. Review overlapping labels without rewriting history or claiming a real-world benchmark, add benign controls (including genuine successful logons after failures), and establish a separate holdout dataset. Then proceed to SX004 and downstream endpoint/network detection tests.

The combined notebook is a consolidation of the tested lab stages with a pending regression query; it has not been rerun as a fresh end-to-end installation. See the [README](../README.md) for the reporting limitations.
