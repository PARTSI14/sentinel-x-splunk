#!/usr/bin/env python3
"""Prepare the private lookup used by the SENTINEL-X SOC lab validation dashboard.

Input must be the operator-supplied complete Splunk V2.4 Statistics export.
This program verifies the CSV against the frozen oracle and records its SHA-256;
it does not prove that the provided file originated in Splunk. Never pass an
expected/reference CSV as runtime evidence. No network or Splunk credentials.
"""
import argparse
import csv
import sys
from datetime import datetime, timezone
from decimal import InvalidOperation
from pathlib import Path

from validate_v24 import REFERENCE, audit, compare, digest, read_rows

LOOKUP_NAME = 'sentinel_x_v24_actual_results.csv'
ORIGIN = 'OPERATOR_SUPPLIED_SPLUNK_CSV'
VALIDATION = 'ORACLE_MATCH'
MAPPING = {
 'SX001': ('Repeated failed authentication','T1110.001','Authentication'),
 'SX002': ('Password spraying','T1110.003','Authentication'),
 'SX003': ('Potential misuse of valid account','T1078','Authentication'),
 'SX004': ('Suspicious PowerShell','T1059.001','Endpoint'),
 'SX005': ('Suspicious LSASS access','T1003.001','Endpoint'),
 'SX006': ('Scheduled Task Persistence','T1053.005','Endpoint'),
 'SX007': ('Registry Autostart Persistence','T1547.001','Endpoint'),
 'SX008': ('Windows Security Log Clearing','T1685.005','Endpoint'),
 'SX009': ('Security Tool Tampering','T1685','Endpoint'),
 'SX010': ('Suspicious Remote Desktop','T1021.001','Authentication'),
 'SX011': ('Network Service Discovery','T1046','Network'),
 'SX012': ('Suspicious DNS Tunneling Indicator','T1071.004','DNS'),
 'SX013': ('Potential C2 Beaconing','T1071 (conditional)','Network'),
 'SX014': ('Potential Data Exfiltration','T1041 (conditional)','Network'),
 'SX015': ('Recovery Inhibition','T1490','Endpoint'),
 'SX016': ('Obfuscated Execution Indicator','T1027','Endpoint'),
 'SX017': ('Suspicious Office Child Process','T1204 (conditional)','Endpoint'),
 'SX018': ('Suspicious HTML Application Execution','T1218.005 (conditional)','Endpoint'),
 'SX019': ('Windows Service Persistence','T1543.003','Endpoint'),
 'SX020': ('Credential Store Access','T1003 / T1555 (conditional)','Endpoint'),
 'SX021': ('System Information Discovery','T1082','Endpoint'),
 'SX022': ('Account Identity Discovery','T1033','Endpoint'),
 'SX023': ('Account Enumeration','T1087','Endpoint'),
 'SX024': ('Network Configuration Discovery','T1016','Endpoint'),
 'SX025': ('Network Connection Discovery','T1049','Endpoint'),
 'SX026': ('Remote Service Execution','T1569.002','Endpoint'),
 'SX027': ('Archive Collected Data','T1560.001 (conditional)','Endpoint'),
 'SX028': ('Long DNS Query Indicator','T1071.004 (conditional)','DNS'),
 'SX029': ('Mass File Rename / Encryption Indicator','T1486 (conditional)','Endpoint'),
 'SX030': ('Linux Permission Modification','T1222.002','Endpoint'),
}
BASE_FIELDS = ['rule_id','scope','strategy','unit','total_units','expected_units','raw_records','eligible_units','TP','TN','FP','FN','cross_rule_FP','Accuracy','Precision','Recall','F1_Score','FPR','integrity_errors','oracle_mismatches','status']
EXTRA_FIELDS = ['detection_name','attack_association','telemetry_family','evidence_origin','validation_state','evidence_sha256','reference_sha256','validated_at_utc']


def prepare(source, destination, checked_at=None):
    source=Path(source);destination=Path(destination)
    if destination.name != LOOKUP_NAME:
        raise ValueError(f'output must be named {LOOKUP_NAME}')
    if destination.exists():
        raise FileExistsError(f'{destination} already exists. Preserve the existing lookup and choose a new output directory.')
    source_hash=digest(source); reference_hash=digest(REFERENCE)
    if source_hash==reference_hash:
        raise ValueError('input is the frozen expected reference, not a separately supplied runtime export')
    expected=read_rows(REFERENCE);actual=read_rows(source)
    errors=audit(expected)+audit(actual)+compare(expected,actual)
    if errors: raise ValueError(f'CSV validation failed ({len(errors)} errors): '+ '; '.join(errors[:8]))
    if digest(source)!=source_hash or digest(REFERENCE)!=reference_hash:
        raise ValueError('input or frozen reference changed during validation')
    stamp=checked_at or datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
    # Exclusive creation prevents accidental replacement of existing evidence.
    # Source content was fully validated before opening the destination file.
    with destination.open('x',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=BASE_FIELDS+EXTRA_FIELDS)
        writer.writeheader()
        for key,row in sorted(actual.items()):
            detection,technique,telemetry=MAPPING[key[0]]
            writer.writerow({**row,'detection_name':detection,'attack_association':technique,'telemetry_family':telemetry,
               'evidence_origin':ORIGIN,'validation_state':VALIDATION,'evidence_sha256':source_hash,
               'reference_sha256':reference_hash,'validated_at_utc':stamp})
    return source_hash


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('actual',type=Path,help='CSV exported from Splunk, not the offline expected file')
    parser.add_argument('--output',type=Path,default=Path(LOOKUP_NAME),help='new output path with required lookup filename')
    args=parser.parse_args(argv)
    try:
        source_hash=prepare(args.actual,args.output)
    except (OSError,ValueError,InvalidOperation,csv.Error) as exc:
        print(f'BLOCKED: {exc}',file=sys.stderr);return 1
    print(f'PASS: 630 rows validated; created {args.output}')
    print(f'Operator-supplied CSV SHA-256: {source_hash}')
    print('Upload only this generated lookup to the isolated Splunk lab app. This check is not independent proof of source provenance.')
    return 0


if __name__=='__main__': sys.exit(main())
