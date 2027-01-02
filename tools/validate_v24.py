#!/usr/bin/env python3
"""Validate SENTINEL-X V2.4 CSV exports against the frozen offline oracle.

No network, Splunk credentials or dependencies. `--reference-only` checks the
oracle itself and is never evidence of a Splunk execution.
"""
import argparse
import csv
import hashlib
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'lab/v2.4/SENTINEL-X_V2.4_Expected_Reference.csv'
KEYS = ('rule_id', 'scope', 'strategy')
COUNTS = ('total_units', 'expected_units', 'raw_records', 'eligible_units', 'TP', 'TN', 'FP', 'FN', 'cross_rule_FP', 'integrity_errors', 'oracle_mismatches')
METRICS = ('Accuracy', 'Precision', 'Recall', 'F1_Score', 'FPR')
FIELDS = KEYS + ('unit',) + COUNTS + METRICS + ('status',)
STRATEGIES = ('BASELINE', 'V23_CANDIDATE', 'V24_TUNED', 'V24_SCOPED', 'HIGH_ONLY')
SCOPES = {'INTEGRATED_ALL': 475, 'INTEGRATED_CHALLENGE': 275, 'SUITE_ALL': 19, 'SUITE_CHALLENGE': 11, 'SUITE_DEVELOPMENT': 8}
EXPECTED_KEYS = {(f'SX{i:03}', 'LEGACY_1000', 'REGRESSION') for i in range(1, 6)} | {(f'SX{i:03}', s, t) for i in range(6, 31) for s in SCOPES for t in STRATEGIES}
RAW_SCOPE_COUNTS = {'INTEGRATED_ALL': 4486, 'INTEGRATED_CHALLENGE': 2487, 'LEGACY_1000': 1000}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def percent(n, d):
    return (Decimal(100) * n / d).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) if d else None


def number(value, metric=False):
    if value == '':
        return None
    n = Decimal(value)
    if not n.is_finite() or n < 0 or (not metric and n != n.to_integral_value()):
        raise ValueError(f'invalid numeric value {value!r}')
    return n if metric else int(n)


def read_rows(path):
    rows = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or set(header) != set(FIELDS):
            raise ValueError(f'wrong CSV columns: missing={sorted(set(FIELDS)-set(header))}, extra={sorted(set(header)-set(FIELDS))}')
        for line, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'bad column count on line {line}')
            key = tuple(row[k] for k in KEYS)
            if key in rows:
                raise ValueError(f'duplicate key {key} on line {line}')
            for k in COUNTS + METRICS:
                row[k] = number(row[k].strip(), k in METRICS)
            rows[key] = row
    return rows


def audit(rows):
    errors = []
    missing, extra = EXPECTED_KEYS - rows.keys(), rows.keys() - EXPECTED_KEYS
    if missing:
        errors.append(f'missing keys ({len(missing)}): {sorted(missing)[:10]}')
    if extra:
        errors.append(f'unexpected keys ({len(extra)}): {sorted(extra)[:10]}')
    for key in sorted(rows.keys() & EXPECTED_KEYS):
        r = rows[key]
        _, scope, _ = key
        legacy = scope == 'LEGACY_1000'
        def check(ok, text):
            if not ok:
                errors.append(f"{'/'.join(key)}: {text}")
        required = [k for k in COUNTS if not (legacy and k == 'eligible_units')]
        if any(r[k] is None for k in required):
            check(False, 'missing integer field'); continue
        total = r['total_units']
        tp, tn, fp, fn = (r[k] for k in ('TP', 'TN', 'FP', 'FN'))
        check(total == r['expected_units'] == (1000 if legacy else SCOPES[scope]), 'wrong evaluation unit count')
        check(r['unit'] == ('event' if legacy else 'episode'), 'wrong evaluation unit type')
        check(tp + tn + fp + fn == total, 'confusion matrix does not sum to total')
        check(r['cross_rule_FP'] <= fp, 'cross-rule false positives exceed FP')
        if legacy:
            check(r['eligible_units'] is None, 'legacy eligible_units must be blank')
        else:
            check(r['eligible_units'] <= total, 'eligible_units exceeds total')
            check(tp + fp <= r['eligible_units'], 'alerts exceed eligibility')
        check(r['raw_records'] >= total, 'raw record count below unit count')
        if scope in RAW_SCOPE_COUNTS:
            check(r['raw_records'] == RAW_SCOPE_COUNTS[scope], 'wrong raw record count')
        check(r['integrity_errors'] == 0 and r['oracle_mismatches'] == 0, 'nonzero integrity or oracle errors')
        check(r['status'] == ('STABLE' if legacy else 'PASS'), 'status is not STABLE/PASS')
        expected = (percent(tp+tn,total),percent(tp,tp+fp),percent(tp,tp+fn),percent(2*tp,2*tp+fp+fn),percent(fp,fp+tn))
        for k, n in zip(METRICS, expected):
            check(r[k] == n, f'{k}: got {r[k]}, recomputed {n}')
    return errors


def compare(expected, actual):
    return [f"{'/'.join(key)} {field}: expected {expected[key][field]!r}, got {actual[key][field]!r}" for key in sorted(expected.keys() & actual.keys()) for field in FIELDS if expected[key][field] != actual[key][field]]


def show_summary(rows):
    print('Integrated episode scope only; V2.2.6 legacy event metrics excluded.')
    for strategy in STRATEGIES:
        subset = [r for (rid,scope,s),r in rows.items() if scope == 'INTEGRATED_ALL' and s == strategy]
        tp,tn,fp,fn,cross = [sum(r[k] for r in subset) for k in ('TP','TN','FP','FN','cross_rule_FP')]
        print(f'{strategy:15} TP={tp:3} FP={fp:3} FN={fn:3} F1={percent(2*tp,2*tp+fp+fn)}% cross-rule FP={cross}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('actual', nargs='?', type=Path, help='Full Statistics CSV exported from Splunk')
    parser.add_argument('--reference-only', action='store_true', help='Offline oracle QA (not runtime validation)')
    args = parser.parse_args(argv)
    if bool(args.actual) == bool(args.reference_only):
        parser.error('specify either an actual export or --reference-only')
    try:
        expected = read_rows(REFERENCE)
        if errors := audit(expected):
            raise ValueError('invalid frozen reference: ' + '; '.join(errors[:20]))
        print(f'Reference: {len(expected)} unique keys; SHA-256={digest(REFERENCE)}')
        if args.reference_only:
            print('PASS: offline reference arithmetic and schema only; no Splunk execution.')
            show_summary(expected)
            return 0
        if digest(args.actual) == digest(REFERENCE):
            raise ValueError('input is the frozen expected reference, not a separately supplied runtime export')
        actual = read_rows(args.actual)
        errors = audit(actual) + compare(expected, actual)
        print(f'Supplied CSV: {len(actual)} unique keys; SHA-256={digest(args.actual)}')
        if errors:
            print(f'FAIL: {len(errors)} mismatches/errors', file=sys.stderr)
            for error in errors[:40]:
                print(error, file=sys.stderr)
            if len(errors) > 40:
                print(f'... {len(errors)-40} more', file=sys.stderr)
            return 1
        print('PASS: all 630 exported rows agree with the frozen reference and recomputed metrics.')
        print('This verifies consistency, not independent proof of the CSV source or production performance.')
        show_summary(actual)
        return 0
    except (OSError, ValueError, InvalidOperation, csv.Error) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
