import csv
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import validate_v24 as v
import replay_v24 as replay


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.rows = v.read_rows(v.REFERENCE)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file = Path(self.temp.name) / 'test_only.csv'
        with v.REFERENCE.open(newline='') as f:
            reader = csv.DictReader(f)
            self.fields = reader.fieldnames
            self.raw = list(reader)

    def write(self, rows):
        # Distinct formatting; these are test fixtures, never runtime evidence.
        with self.file.open('w', newline='') as f:
            out = csv.DictWriter(f, fieldnames=self.fields, quoting=csv.QUOTE_ALL)
            out.writeheader(); out.writerows(rows)

    def run_validator(self, path):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return v.main([str(path)])

    def test_reference_audit(self):
        self.assertEqual(len(self.rows), 630)
        self.assertEqual(v.audit(self.rows), [])

    def test_offline_replay(self):
        rows = replay.replay()
        self.assertEqual(len(rows), 625)
        self.assertEqual(v.compare(self.rows, rows), [])

    def test_reference_cannot_be_runtime_input(self):
        self.assertNotEqual(self.run_validator(v.REFERENCE), 0)

    def test_equivalent_export_format(self):
        self.write(list(reversed(self.raw)))
        self.assertEqual(self.run_validator(self.file), 0)

    def test_missing_row(self):
        self.write(self.raw[:-1])
        self.assertNotEqual(self.run_validator(self.file), 0)

    def test_duplicate_row(self):
        self.write(self.raw + [self.raw[-1]])
        self.assertNotEqual(self.run_validator(self.file), 0)

    def test_bad_metric(self):
        self.raw[0]['F1_Score'] = '99.99'
        self.write(self.raw)
        self.assertNotEqual(self.run_validator(self.file), 0)

    def test_inconsistent_matrix(self):
        self.raw[0]['TP'] = '999'
        self.write(self.raw)
        self.assertNotEqual(self.run_validator(self.file), 0)

    def test_unexpected_status(self):
        self.raw[0]['status'] = 'DATA_ERROR'
        self.write(self.raw)
        self.assertNotEqual(self.run_validator(self.file), 0)

    def test_valid_matrix_but_oracle_disagreement(self):
        r=self.raw[0]
        # Shift one TP to FN, recomputing metrics to make arithmetic valid.
        tp,tn,fp,fn=45,935,15,5
        for k,n in zip(('TP','TN','FP','FN'),(tp,tn,fp,fn)):r[k]=str(n)
        for k,n in zip(v.METRICS,(v.percent(tp+tn,1000),v.percent(tp,tp+fp),v.percent(tp,tp+fn),v.percent(2*tp,2*tp+fp+fn),v.percent(fp,fp+tn))):r[k]=str(n)
        self.write(self.raw)
        self.assertEqual(v.audit(v.read_rows(self.file)),[])
        self.assertNotEqual(self.run_validator(self.file), 0)


if __name__ == '__main__':
    unittest.main()
