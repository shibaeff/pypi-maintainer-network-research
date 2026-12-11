#!/usr/bin/env python3
"""Offline consumption of parent's public-safe native evidence; never writes native_pypi/."""
from fetch_evidence import *
def main():
 es=json.loads((ROOT/'evidence.json').read_text());updates={}
 for e in es:
  n=json.loads((ROOT/'native_pypi'/(e['package']+'.json')).read_text())
  owners=[x for x in n['registry_links'] if x['heading']=='Owner' and x['href'].startswith('/org/')]
  assert n['status']==200 and n['ownership_sections_present'] and owners,e['package']
  e['registered_pypi_organization_owner']=[{'url':'https://pypi.org'+x['href'],'label':x['label']} for x in owners]
  e['organization_backing']='verified_registered_pypi_org';e['operational_evidence_status']='resolved_registered_pypi_organization_owner'
  e['sources'].append({'url':n['source_url'],'retrieval_timestamp':n['retrieved_at'],'http_status':n['status'],'raw_sha256':n['source_sha256'],'source_type':'official_pypi_project_owner_sidebar_native_chrome_parent_collection','quotes':['Owner: '+x['label']+' ('+x['href']+')' for x in owners],'quote_note':'Structured sidebar text and href from parent native browser extraction, not inferred person roster.'})
  updates[e['package']]={'proposed_operational_group':'organized','basis':'registered_PyPI_organization_owner','organization_urls':[x['url'] for x in e['registered_pypi_organization_owner']],'corporate_backing':e['corporate_backing'],'corporate_entity':e['corporate_entity'],'registry_account_count':None,'historical_snapshot_update':False,'source_url':n['source_url'],'retrieved_at':n['retrieved_at']}
 assert len(updates)==67
 dump(ROOT/'evidence.json',es);dump(ROOT/'organization_proposed_updates.json',updates);dump(ROOT/'operational_remaining_unresolved.json',[])
 fields=sorted(set(k for e in es for k in e))
 with (ROOT/'evidence.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for e in es:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in e.items()})
 report=ROOT/'REPORT.md';previous=report.read_text();header='''# Final operational organization evidence — superseding status\n\n**67/67 packages have explicit registered PyPI organization Owner sidebar links**, verified offline against the parent's `native_pypi/{package}.json` records (HTTP 200, ownership section present, Owner `/org/` link). No native files were modified. Under the parent\u2019s explicit policy **organized = registered PyPI organization OR corporate backing OR >10 maintainers**, all 67 have sufficient organization evidence; **0 operationally unresolved**. See `organization_proposed_updates.json` and each package's `official_pypi_project_owner_sidebar_native_chrome_parent_collection` source in `evidence.json`.\n\n**An organization is not necessarily a corporation.** Pallets, Trio, attrs, PSF and other community organizations must not be recoded as companies merely because PyPI gives them organization accounts. Corporate backing is separately established here for 26 NVIDIA packages. The other 41 lack an accepted corporate decision in this primary collection, but are not operationally unlabelled under the registered-organization policy.\n\n**Temporal augmentation, not historical reconstruction:** all retrieved evidence is current December 9, 2026 evidence, while the graph snapshot is November 19, 2026. Proposed mappings explicitly do not overwrite historical account counts. No number of individual registry accounts, project maintainers, or repository permission holders follows from an organization Owner link.\n\nThe earlier corporate-only report below is retained as a provenance record. Its 41 unresolved items mean unresolved *under the narrower corporate/person-roster test*, not unresolved under the final registered-organization policy. `proposed_updates.json` remains the conservative 26-package corporate subset; `organization_proposed_updates.json` is the final 67-package operational mapping.\n\n---\n\n'''
 report.write_text(header+previous)
 print(json.dumps({'verified_native_org_owners':len(updates),'corporate_positive':sum(e['corporate_backing']=='positive' for e in es),'operational_remaining':0}))
if __name__=='__main__':main()
