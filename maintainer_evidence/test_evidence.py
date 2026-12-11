#!/usr/bin/env python3
"""Offline validation of collected evidence; no personal identifiers emitted."""
import csv,hashlib,json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class EvidenceTests(unittest.TestCase):
 def setUp(self):
  self.e=json.loads((P/'evidence.json').read_text());self.u=json.loads((P/'proposed_updates.json').read_text())
 def test_exact_coverage(self):
  graph=json.loads((P.parent/'sanitized_graph.json').read_text())
  expected={n['package'] for n in graph['nodes'] if n['n_accounts']==0 and not(n['owner_type']=='company' and n['owner_mapped'])}
  self.assertEqual(len(expected),67);self.assertEqual({e['package'] for e in self.e},expected);self.assertEqual(len(self.e),67)
  self.assertEqual(len(list(csv.DictReader((P/'evidence.csv').read_text().splitlines()))),67)
 def test_final_organization_policy(self):
  u=json.loads((P/'organization_proposed_updates.json').read_text())
  self.assertEqual(len(u),67);self.assertEqual(json.loads((P/'operational_remaining_unresolved.json').read_text()),[])
  for e in self.e:
   self.assertTrue(e['registered_pypi_organization_owner']);self.assertEqual(u[e['package']]['basis'],'registered_PyPI_organization_owner')
   self.assertTrue(any(s['source_type']=='official_pypi_project_owner_sidebar_native_chrome_parent_collection' and s['http_status']==200 for s in e['sources']))
 def test_registry_unknown_and_time(self):
  for e in self.e:
   self.assertIsNone(e['registry_account_count']);self.assertIsNone(e['repository_permission_holder_count']);self.assertIsNone(e['declared_project_maintainer_count'])
   self.assertEqual(e['snapshot_date'],'2026-11-19');self.assertTrue(e['temporal_mismatch']);self.assertNotEqual(e['capture_timestamp'][:10],e['snapshot_date'])
   self.assertEqual(e['sources'][0]['http_status'],200)
 def test_update_evidence(self):
  for e in self.e:
   if e['package'] not in self.u:continue
   self.assertEqual(e['corporate_backing'],'positive');self.assertEqual(self.u[e['package']]['proposed_operational_group'],'organized')
   witnesses=[s for s in e['sources'] if s.get('source_type')=='official_vendor_documentation' and s.get('http_status')==200 and 'nvidia.com/' in s['url'] and s.get('quotes')]
   self.assertTrue(witnesses)
   name=e['package'];exact=any(re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',re.sub(r'\s*-\s*','-',q)) for s in witnesses for q in s['quotes'])
   product=bool(re.search('nvidia',e.get('declared_publisher_name',''),re.I)) and any(s['url']=='https://developer.nvidia.com/nccl' for s in witnesses)
   self.assertTrue(exact or product,name)
 def test_manifest_and_redaction(self):
  m=json.loads((P/'manifest.json').read_text())
  for s in m:
   self.assertIn('retrieval_timestamp',s)
   if s.get('http_status')==200:self.assertRegex(s['raw_sha256'],r'^[a-f0-9]{64}$');self.assertGreater(s['raw_bytes'],0)
  for d in ['pypi','repo','vendor']:
   for f in (P/d).glob('*.json'):
    self.assertIsNone(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',f.read_text()),str(f))
 def test_partition(self):
  remain=json.loads((P/'remaining_unresolved.json').read_text());self.assertFalse(set(remain)&set(self.u));self.assertEqual(len(remain)+len(self.u),67)
if __name__=='__main__':unittest.main(verbosity=2)
