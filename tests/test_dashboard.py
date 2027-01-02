"""Offline checks only. Test fixtures never constitute Splunk runtime evidence."""
import csv
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import prepare_dashboard_data as prep
import validate_v24 as v


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name);self.output=self.folder/prep.LOOKUP_NAME
        with v.REFERENCE.open(newline='') as f:
            reader=csv.DictReader(f);self.fields=reader.fieldnames;self.rows=list(reader)

    def fixture(self,rows):
        path=self.folder/'TEST_ONLY_REFORMATTED_REFERENCE.csv'
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=self.fields,quoting=csv.QUOTE_ALL);writer.writeheader();writer.writerows(rows)
        return path

    def test_reference_rejected(self):
        with self.assertRaises(ValueError):prep.prepare(v.REFERENCE,self.output)
        self.assertFalse(self.output.exists())

    def test_incomplete_or_duplicate_blocked(self):
        for rows in (self.rows[:-1],self.rows+[self.rows[-1]]):
            with self.assertRaises(ValueError):prep.prepare(self.fixture(rows),self.output)
            self.assertFalse(self.output.exists())

    def test_mismatch_blocked(self):
        self.rows[0]['FP']='777'
        with self.assertRaises(ValueError):prep.prepare(self.fixture(self.rows),self.output)
        self.assertFalse(self.output.exists())

    def test_valid_test_only_fixture_enriched(self):
        # A reordered/reformatted fixture tests schema plumbing, not provenance.
        source=self.fixture(list(reversed(self.rows)))
        hash_=prep.prepare(source,self.output,checked_at='TEST_ONLY')
        with self.output.open(newline='') as f:
            reader=csv.DictReader(f);rows=list(reader)
            self.assertEqual(reader.fieldnames,prep.BASE_FIELDS+prep.EXTRA_FIELDS)
        self.assertEqual(len(rows),630)
        self.assertEqual(len({(r['rule_id'],r['scope'],r['strategy']) for r in rows}),630)
        self.assertEqual({r['evidence_sha256'] for r in rows},{hash_})
        self.assertEqual({r['validation_state'] for r in rows},{prep.VALIDATION})
        self.assertEqual({r['reference_sha256'] for r in rows},{v.digest(v.REFERENCE)})
        self.assertTrue(all(r['detection_name'] and r['attack_association'] for r in rows))
        self.assertEqual({r['rule_id'] for r in rows},set(prep.MAPPING))
        self.assertNotEqual(hash_,v.digest(v.REFERENCE))
        with self.assertRaises(FileExistsError):prep.prepare(source,self.output)

    def test_xml_source_and_gate(self):
        xml=ROOT/'dashboard/sentinel_x_soc_validation.xml'
        root=ET.parse(xml).getroot()
        base=root.find('./search[@id="validated_evidence"]/query').text
        self.assertEqual(root.tag,'form')
        self.assertIn('| inputlookup '+prep.LOOKUP_NAME,base)
        self.assertIn(v.digest(v.REFERENCE),base)
        self.assertIn('evidence_keys=630',base)
        self.assertIn('valid_rows=630',base)
        self.assertIn('evidence_rules=30',base)
        self.assertIn('evidence_hashes=1',base)
        self.assertIn('evidence_sha256!=reference_sha256',base)
        self.assertTrue(base.splitlines()[-1].startswith('| table '))
        # Every numerical post-process must use the validated-only gate.
        searches=root.findall('.//search[@base="validated_evidence"]')
        self.assertEqual(len(searches),21)
        self.assertIn('Gate',searches[0].findtext('query'))
        for search in searches[1:]:
            self.assertIn('| where evidence_ok=1',search.findtext('query'))
        self.assertEqual({e.attrib['token'] for e in root.findall('.//input')},{'scope','strategy','rule'})
        self.assertEqual(len(root.findall('row')),11)
        self.assertEqual(len(root.findall('.//chart')),9)
        self.assertNotIn('outputlookup',xml.read_text())
        self.assertNotIn('Expected_Reference.csv',base)
        for search in searches[-2:]:
            self.assertIn('scope="LEGACY_1000"',search.findtext('query'))
            self.assertNotIn('$scope',search.findtext('query'))


if __name__=='__main__':unittest.main()
