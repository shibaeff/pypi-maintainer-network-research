#!/usr/bin/env python3
from fetch_evidence import *
import html
EXTRA=['https://developer.nvidia.com/cuda-toolkit','https://developer.nvidia.com/cusparselt','https://developer.nvidia.com/nccl','https://docs.nvidia.com/cuda/archive/12.9.1/cuda-installation-guide-linux/index.html','https://docs.nvidia.com/deeplearning/cudnn/installation/latest/linux.html','https://docs.nvidia.com/deeplearning/nccl/install-guide/docs/installing-nccl.html','https://docs.nvidia.com/cusparselt/getting_started.html','https://docs.nvidia.com/nvshmem/api/using.html']
def main():
    es=json.loads((ROOT/'evidence.json').read_text());manifest=json.loads((ROOT/'manifest.json').read_text());vs=json.loads((ROOT/'vendor_sources.json').read_text())
    import sys
    urls=[] if '--offline' in sys.argv else EXTRA
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for url,(src,text) in zip(urls,pool.map(fetch,urls)):
            manifest.append(src);text=re.sub(r'<script\b[^>]*>.*?</script>','',text,flags=re.S|re.I);plain=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',text)))
            matches=list(re.finditer(r'nvidia-[a-z0-9-]+|pip install|NCCL|cuSPARSELt',plain,re.I))
            v=dict(src,source_type='official_vendor_documentation',quotes=list(dict.fromkeys(safe(plain[max(0,m.start()-140):m.end()+220]) for m in matches))[:100]);vs.append(v)
            dump(ROOT/'vendor'/(hashlib.sha256(url.encode()).hexdigest()[:12]+'.json'),v)
    toolkit=next(e for e in es if e['package']=='cuda-toolkit')
    for e in es:
        name=e['package']
        hits=[v for v in vs if v.get('http_status')==200 and 'nvidia.com/' in v['url'] and any(re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',q,re.I) for q in v['quotes'])]
        # Sphinx syntax highlighting introduces spaces around hyphens; match tokens while retaining the original quote.
        hits += [v for v in vs if v.get('http_status')==200 and 'nvidia.com/' in v['url'] and any(re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',re.sub(r'\s*-\s*','-',q)) for q in v['quotes']) and v not in hits]
        publisher=e.get('declared_publisher_name','')
        product_url='https://developer.nvidia.com/nccl' if name in ['nvidia-nccl-cu12','nvidia-nccl-cu13'] else 'https://developer.nvidia.com/cusparselt' if name=='nvidia-cusparselt-cu13' else None
        if product_url and re.search(r'NVIDIA',publisher,re.I):
            hits += [v for v in vs if v['url']==product_url and v.get('http_status')==200 and v.get('quotes')]
        # A documentation page explicitly naming a pip package establishes vendor product backing without author metadata.
        if hits and (name.startswith('nvidia-') or name=='cuda-toolkit'):
            for v in hits:
                selected=[q for q in v['quotes'] if re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',q,re.I)]
                e['sources'].append(dict(v,quotes=selected[:4] or v['quotes'][:3]))
            e.update(corporate_backing='positive',corporate_entity='NVIDIA',evidence_status='resolved_corporate_backing',corporate_basis='Exact package named by official NVIDIA installation documentation (pip package section where applicable), cross-checked against live PyPI JSON. Corporate backing, not registry ownership.')
        # Remove candidate sponsor profile pseudo-repositories; no count decisions based on them.
        e['repository_candidates']=[r for r in e['repository_candidates'] if not r.startswith('sponsors/')]
        if name=='poetry-core':
            e['uncertainty'].append('Initial repository candidate was parent poetry repository, not poetry-core; its declarations are not accepted for this package.')
            e['declared_project_maintainer_count']=None;e['count_type']=None;e['count_source']=None;e.pop('declared_maintainer_entry_count',None)
        if e['corporate_backing']=='positive' and not any(s.get('source_type')=='official_vendor_documentation' and s.get('quotes') for s in e['sources']):
            e.update(corporate_backing='not_established',corporate_entity=None,evidence_status='unresolved')
            e['uncertainty'].append('Vendor page fetched successfully but no retained product quote; proposal withheld conservatively.')
        e['registry_repository_difference']='Registry accounts unknown; repository metadata declarations and governance roles are different populations, not substitutes.'
    updates={e['package']:{'corporate_backing':True,'corporate_entity':e['corporate_entity'],'proposed_operational_group':'organized','basis':'positive_corporate_backing','source_urls':sorted(set(s['url'] for s in e['sources'] if s.get('source_type')=='official_vendor_documentation')),'as_of':e['capture_timestamp'],'historical_snapshot_update':False} for e in es if e['corporate_backing']=='positive'}
    dump(ROOT/'evidence.json',es);dump(ROOT/'manifest.json',manifest);dump(ROOT/'vendor_sources.json',vs);dump(ROOT/'proposed_updates.json',updates)
    fields=['package','in_core','snapshot_date','capture_timestamp','evidence_status','corporate_backing','corporate_entity','registry_account_count','declared_project_maintainer_count','declared_maintainer_entry_count','count_type','count_source','repository_candidates','registry_repository_difference','uncertainty','sources']
    with (ROOT/'evidence.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for e in es:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in e.items() if k in fields})
    unresolved=[e['package'] for e in es if e['package'] not in updates];dump(ROOT/'remaining_unresolved.json',unresolved)
    sources={s['url']:s for e in es for s in e['sources'] if e['package'] in updates}
    ordered=sorted(sources);ids={u:i+1 for i,u in enumerate(ordered)}
    report=['# Public maintainer and corporate evidence','',f'Captured {min(e["capture_timestamp"] for e in es)} through {now()}. Snapshot: **2026-11-19**. Current evidence is temporally mismatched; no historical labels are overwritten.','',f'## Verified coverage\n\n- {len(es)}/67 target packages; {sum(e["sources"][0].get("http_status")==200 for e in es)}/67 PyPI JSON HTTP 200.\n- {len(updates)} positive corporate-backing proposals; {len(unresolved)} unresolved operational classifications.\n- Zero verified registry account rosters; every registry count remains null, never zero.\n- Zero accepted exact individual-maintainer counts in this primary artifact. Parent supplement investigates explicit rosters.','', '## Definitions and restrictions','', 'PyPI declared `maintainer` and `author` strings do not enumerate registry roles. PEP621 `maintainers` entries may name organizations (e.g. Pallets), so their entry counts must not become people counts. Repository permission holders are unavailable. Contributors, authors, repository owner, and sponsorship links are not treated as maintainer rosters.','', 'PyPI HTML client challenge and empty XMLRPC results are known blocked/inconclusive paths reported by the parent, not zero-role observations. No CAPTCHA bypass was attempted.','', 'The first pass fetched metadata from 34 first repository candidates; some candidate links were sponsorship profiles, and poetry-core initially pointed to poetry. These do not support proposed count updates. No declaration-derived count is proposed.','', '## Deterministic proposed corporate updates','']
    for name in sorted(updates):
        e=next(e for e in es if e['package']==name);urls=[s['url'] for s in e['sources'] if s.get('source_type')=='official_vendor_documentation'];cit=''.join(f'[{ids[u]}]' for u in sorted(set(urls)))
        report.append(f'- **{name}** → organized (NVIDIA corporate backing; registry count unchanged).{cit}')
    report+=['','## Remaining unresolved','',', '.join(unresolved),'','## Reproduction and integrity','', '`python fetch_evidence.py && python corporate_supplement.py && python finalize_evidence.py && python test_evidence.py`','', '`manifest.json` records actual network-response SHA-256 hashes, retrieval timestamps, HTTP status and lengths. Original response bodies are deliberately not retained because they contain unnecessary contact fields/free text. `pypi/`, `repo/`, and `vendor/` retain minimal redacted structured excerpts; hashes identify original responses, not excerpt files. HEAD/default-branch and latest registry endpoints are time-sensitive, not historical pinned versions. Up to four network workers; read-only HTTPS only.','', '## Sources','']
    for u in ordered:
        s=sources[u];report.append(f'[{ids[u]}] {u} — retrieved {s["retrieval_timestamp"]}; source type {s["source_type"]}.')
        for q in s.get('quotes',[])[:3]:report.append('> '+q.replace('\n',' ')[:1100])
    (ROOT/'REPORT.md').write_text('\n'.join(report)+'\n')
    print(json.dumps({'proposed':len(updates),'remaining':len(unresolved),'unresolved':unresolved,'extra_status':[(v['url'],v.get('http_status')) for v in vs[-len(EXTRA):]]},indent=2))
if __name__=='__main__':main()
