#!/usr/bin/env python3
"""Offline replay of the V2.4 serialized fixtures using Python, NOT SPL execution.

Rebuild observations, derive episode features, and recompute 625 episode rows.
The five legacy event rows are checked against the archived V2.3 lab export;
that is a historical comparison, not a new run of the V2.2.6 lookup.
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, pstdev
from validate_v24 import (REFERENCE, ROOT, SCOPES, STRATEGIES, audit, compare,
                          digest, percent, read_rows)

MASTER = REFERENCE.with_name('SENTINEL-X_V2.4_Master_SPL.txt')
HISTORICAL = ROOT / 'lab/v2.3/Splunk_Actual_Results.csv'
HISTORICAL_SHA = 'cd5b8fc30b5c229be8a3d04f2e2b46e42fe0b85612906a29bb1a914d54e2785d'
SIGNALS = dict(zip(range(6,31), ('task_anomaly autostart_anomaly audit_anomaly protection_anomaly rdp_anomaly recon_signal dns_tunnel_signal periodicity_signal transfer_signal recovery_anomaly script_anomaly office_child_anomaly html_app_anomaly service_install_anomaly credential_access_anomaly system_query_anomaly identity_query_anomaly enumeration_anomaly network_config_anomaly connection_query_anomaly remote_service_anomaly archive_anomaly long_dns_signal file_change_anomaly permission_anomaly').split()))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def episodes():
    text = MASTER.read_text(encoding='utf-8')
    seed = re.search(r'eval seed_payload=split\("([^"]+)",";"\)', text)
    require(seed, 'serialized seed not found')
    groups = {}
    features = []
    for suite in seed[1].split(';'):
        rule, family, action, packed = suite.split('~')
        n = int(rule[2:])
        require(n not in groups, f'duplicate suite {rule}')
        groups[n] = (family, action)
        for entry in packed.split('!'):
            tag, a,b,ver,corr,label,slot,expected_obs,expected_raw,p,s,signal = entry.split(',')
            ver,corr,label,slot,expected_obs,expected_raw,p,s = map(int,(ver,corr,label,slot,expected_obs,expected_raw,p,s))
            require(set((ver,corr,label,p,s)) <= {0,1}, f'invalid binary seed {rule}/{tag}')
            if n == 11: count = max(25,int(a),int(b))
            elif n == 12: count = max(22,int(b))
            elif n == 13: count = 10
            elif n == 14: count = 12
            elif n in (21,22,23,24,25,29): count = int(a)
            else: count = 1
            times, ips, ports, queries, accounts, sizes, transfers = [], [], [], [], [], [], []
            alphabet = 'abcdefghijklmnopqrstuvwxyz'*4
            plain = '.'.join(c*40 for c in 'abcde')
            digits = '.'.join(['a1b2c3d4e5'*4]*5)
            for i in range(count):
                offset = 1 + (15*i + (0 if a == 'regular' else (i%2)*7) if n == 13 else 3*i+i%2 if family == 'network_flow' else 2*i)
                times.append(offset)
                if family == 'network_flow':
                    ndest,nport = (int(a),int(b)) if n == 11 else (1,1)
                    ips.append(f'198.51.100.{1+i%ndest}'); ports.append(10000+i%nport)
                    total = int(a) if n == 14 else 500*count
                    transfers.append(total//count + (total%count if i == 0 else 0))
                if n == 12: queries.append(alphabet[:int(a)-3] + f'{i%int(b):03}' + '.example')
                if n == 28: queries.append((digits if b == 'high_digits' else plain)[:int(a)-8]+'.example')
                if n == 23: accounts.append(f'lab_account_{i}')
                if n == 27: sizes.append(int(a))
            require(all(0 <= t < 280 for t in times), f'window/approval overlap {rule}/{tag}')
            require(len(set(times)) == count, f'duplicate observation timestamp {rule}/{tag}')
            require(count == expected_obs and count+1+corr == expected_raw, f'raw count oracle mismatch {rule}/{tag}')
            require((corr==0 and signal=='none') or (corr==1 and signal!='none'), f'corroboration mismatch {rule}/{tag}')
            labels = [q.split('.')[0] for q in queries]
            intervals = [y-x for x,y in zip(times,times[1:])]
            cv = pstdev(intervals)/mean(intervals) if intervals else None
            features.append(dict(n=n, id=f'{rule}_{tag}', slot=slot, split='development' if tag.startswith('D') else 'challenge', family=family, action=action, a=a,b=b,verified=bool(ver),corr=bool(corr),signal=signal,label=label,expected_primary=p,expected_context=s,raw=count+1+corr,obs=count,ips=len(set(ips)),ports=len(set(ports)),transfer=sum(transfers),intervals=len(intervals),cv=cv,novelty=b if n==13 else 'known',trust=b if n==14 else 'approved',max_label=max(map(len,labels),default=0),unique_labels=len(set(labels)),max_query=max(map(len,queries),default=0),max_digits=max((sum(ch.isdigit() for ch in q) for q in queries),default=0),accounts=len(set(accounts)),archive=sum(sizes),extension='.labnew' if n==29 and b=='new' else '.txt'))
    require(set(groups)==set(range(6,31)), 'missing rule suite')
    require(len(features)==len({e['id'] for e in features})==len({e['slot'] for e in features})==475, 'duplicate/missing episode or window')
    require(sum(e['raw'] for e in features)==4486, 'raw record total discrepancy')
    require(sum(e['split']=='challenge' for e in features)==275 and sum(e['raw'] for e in features if e['split']=='challenge')==2487, 'challenge totals discrepancy')
    return groups,features


def indicators(n, g, e):
    eligible = (e['family'],e['action'])==g[n] and (n!=13 or (e['obs']>=8 and e['intervals']>=7))
    if not eligible: return False,False,False
    a,b=e['a'],e['b']
    if n in (6,7,19): primary=a.startswith('C:/Users/Lab/')
    elif n in (8,9,15,16,17,18,20,26,30): primary=a=={8:'security',9:'disabled',15:'unavailable',16:'encoded_indicator',17:'interpreter',18:'external',20:'sensitive',26:'untrusted',30:'broad'}[n]
    elif n==10: primary=a.startswith('198.51.100.')
    elif n==11: primary=e['ips']>=20
    elif n==12: primary=e['max_label']>=45
    elif n==13: primary=e['cv'] is not None and e['cv']<=.10
    elif n==14: primary=e['transfer']>=10000000
    elif n in (21,22,24,25): primary=e['obs']>=5
    elif n==23: primary=e['accounts']>=20
    elif n==27: primary=e['archive']>=5000000
    elif n==28: primary=e['max_query']>=100
    elif n==29: primary=e['obs']>=50
    else: raise ValueError(f'unknown rule {n}')
    if n in (6,7,8,9,15,19,30): context=b=='unapproved'
    elif n==10: context=b=='unusual'
    elif n==11: context=e['ports']>=10
    elif n==12: context=e['unique_labels']>=20
    elif n==13: context=e['novelty']=='new'
    elif n==14: context=e['trust']=='unapproved'
    elif n==27: context=b=='sensitive'
    elif n==28: context=e['max_digits']>=10
    elif n==29: context=e['extension']=='.labnew'
    else: context=b=='unexpected'
    return True,primary,context


def replay():
    groups, features = episodes()
    counters=defaultdict(Counter)
    for e in features:
        for n in groups:
            eligible,p,c=indicators(n,groups,e)
            if n==e['n']:
                require(eligible and p==e['expected_primary'] and c==e['expected_context'], f'primary/context oracle mismatch {e["id"]}')
            alert=p or c
            scoped_corr=e['corr'] and e['signal']==SIGNALS[n]
            tuned=eligible and ((p and c) or e['corr'] or (alert and not e['verified']))
            scoped=eligible and ((p and c) or scoped_corr or (alert and not e['verified']))
            high=scoped and ((p and c) or (scoped_corr and alert))
            actual=n==e['n'] and bool(e['label'])
            scopes=['INTEGRATED_ALL']
            if e['split']=='challenge': scopes.append('INTEGRATED_CHALLENGE')
            if n==e['n']: scopes+=['SUITE_ALL','SUITE_'+e['split'].upper()]
            for scope in scopes:
                for strategy,pred in zip(STRATEGIES,(p,alert,tuned,scoped,high)):
                    r=counters[(f'SX{n:03}',scope,strategy)]
                    r['total_units']+=1; r['raw_records']+=e['raw']; r['eligible_units']+=eligible
                    r['TP' if actual and pred else 'FN' if actual else 'FP' if pred else 'TN']+=1
                    r['cross_rule_FP']+=bool(pred and not actual and n!=e['n'])
    rows={}
    for key,c in counters.items():
        rid,scope,strategy=key
        tp,tn,fp,fn,total=(c[k] for k in ('TP','TN','FP','FN','total_units'))
        rows[key]=dict(c,rule_id=rid,scope=scope,strategy=strategy,unit='episode',expected_units=SCOPES[scope],TP=tp,TN=tn,FP=fp,FN=fn,integrity_errors=0,oracle_mismatches=0,status='PASS',Accuracy=percent(tp+tn,total),Precision=percent(tp,tp+fp),Recall=percent(tp,tp+fn),F1_Score=percent(2*tp,2*tp+fp+fn),FPR=percent(fp,fp+tn))
    require(len(rows)==625, 'incorrect episode row count')
    return rows


def main():
    try:
        expected=read_rows(REFERENCE)
        require(not audit(expected), 'reference failed structural QA')
        rows=replay()
        require(digest(HISTORICAL)==HISTORICAL_SHA, 'V2.3 evidence SHA mismatch')
        with HISTORICAL.open(encoding='utf-8-sig',newline='') as stream:
            historical=list(csv.DictReader(stream))
        require(len(historical)==230 and len({(r['rule_id'],r['scope'],r['strategy']) for r in historical})==230, 'historical row count/key mismatch')
        legacy=[r for r in historical if r['scope']=='EXISTING_1000' and r['strategy']=='REGRESSION']
        require(len(legacy)==5, 'historical regression row count mismatch')
        for r in legacy:
            key=(r['rule_id'],'LEGACY_1000','REGRESSION')
            ref=expected[key]
            require(all(int(r[f])==ref[f] for f in ('TP','TN','FP','FN','oracle_mismatches')) and r['status']==ref['status'] and int(r['total_events'])==int(r['expected_events'])==1000, f'legacy mismatch {key}')
        errors=compare({key:expected[key] for key in rows},rows)
        require(not errors, '\n'.join(errors[:20]))
        print('PASS: Python offline replay matches all 625 episode summary rows; 475 episodes / 4,486 raw records.')
        print('PASS: five legacy matrices agree with the archived V2.3 CSV (230 rows; SHA-256 verified).')
        print('V2.4 actual Splunk execution is still required. No runtime results were generated.')
        return 0
    except (OSError,ValueError,KeyError) as e:
        print(f'FAIL: {e}',file=sys.stderr); return 1

if __name__=='__main__':
    sys.exit(main())
