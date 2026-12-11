#!/usr/bin/env python3
"""Public read-only evidence collection; <=4 simultaneous HTTP requests. Python 3.11+."""
import concurrent.futures as cf
import csv, datetime, hashlib, json, re, time, urllib.request, urllib.error
from pathlib import Path
import tomllib
ROOT=Path(__file__).resolve().parent
INPUT=ROOT.parent/'sanitized_graph.json'
EMAIL=re.compile(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')
def safe(s): return EMAIL.sub('[contact redacted]',s or '')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(p,x): p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def fetch(url):
    time.sleep(.12)
    rec={'url':url,'retrieval_timestamp':now()}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'PublicMaintainerEvidenceResearch/1.0','Accept':'application/json, text/plain, text/html'})
        with urllib.request.urlopen(req,timeout=18) as r:
            b=r.read(4000000);rec.update(http_status=r.status,final_url=r.url,raw_sha256=hashlib.sha256(b).hexdigest(),raw_bytes=len(b))
        return rec,b.decode('utf-8','replace')
    except Exception as e:
        rec.update(http_status=getattr(e,'code',None),error=str(e));return rec,''
def repo_candidates(info):
    urls=list((info.get('project_urls') or {}).values())+[info.get('home_page') or '']
    out=[]
    for u in urls:
        m=re.search(r'https?://github.com/([^/\s]+)/([^/#?\s]+)',u)
        if m:
            r='/'.join(m.groups()).removesuffix('.git')
            if r not in out:out.append(r)
    return out

def main():
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/'pypi').mkdir(exist_ok=True);(ROOT/'repo').mkdir(exist_ok=True)
    nodes=[n for n in json.loads(INPUT.read_text())['nodes'] if n['n_accounts']==0 and not(n['owner_type']=='company' and n['owner_mapped'])]
    assert len(nodes)==67
    manifest=[]; entries=[]
    def one(n):
        name=n['package'];url=f'https://pypi.org/pypi/{name}/json';src,text=fetch(url)
        info=json.loads(text).get('info',{}) if text else {}
        desc=safe(info.get('description',''))
        # Retain small evidence excerpts, not whole free-text descriptions.
        lines=[x.strip() for x in desc.splitlines() if x.strip()]
        selected=[x[:900] for x in lines if re.search(r'NVIDIA|maintain|support|Artifex|Pydantic|MaxMind|PostHog|Berri',x,re.I)][:8]
        subset={'name':info.get('name'),'version':info.get('version'),'summary':safe(info.get('summary')),'project_urls':{k:safe(v) for k,v in (info.get('project_urls') or {}).items()},'home_page':safe(info.get('home_page')),'description_snippets':selected or lines[:2],'declared_maintainer_name':safe(info.get('maintainer')),'source':src}
        dump(ROOT/'pypi'/f'{name}.json',subset)
        e={'package':name,'in_core':n.get('in_core'),'snapshot_date':'2026-11-19','capture_timestamp':src['retrieval_timestamp'],'temporal_mismatch':True,'original_n_accounts':0,'registry_account_count':None,'registry_status':'unavailable_not_zero','repository_permission_holder_count':None,'declared_project_maintainer_count':None,'count_type':None,'count_source':None,'corporate_backing':'not_established','corporate_entity':None,'evidence_status':'unresolved','repository_candidates':repo_candidates(info),'sources':[dict(src,source_type='official_pypi_json',quotes=selected or lines[:2])],'uncertainty':['PyPI JSON maintainer metadata is not registry account roster.','Current evidence does not reconstruct 2026-11-19.','Repository permissions unavailable; authors/contributors/owner not counted.']}
        return e,src
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for e,s in pool.map(one,nodes):entries.append(e);manifest.append(s)
    dump(ROOT/'evidence.json',entries);dump(ROOT/'manifest.json',manifest)
    repos=sorted(set(r for e in entries for r in e['repository_candidates'][:1]))
    tasks=[(r,f) for r in repos for f in ['pyproject.toml','MAINTAINERS.md','GOVERNANCE.md']]
    def repofetch(task):
        r,f=task;src,text=fetch(f'https://raw.githubusercontent.com/{r}/HEAD/{f}')
        result={'repository':r,'path':f,'source':src,'explicit_project_maintainers':None,'snippets':[]}
        if text:
            if f=='pyproject.toml':
                try:
                    obj=tomllib.loads(text);project=obj.get('project',{});v=project.get('maintainers')
                    if isinstance(v,list) and v:
                        # Name-only declaration; emails never retained and authors never substituted.
                        result['explicit_project_maintainers']=[safe(x.get('name') or '[unnamed declared maintainer]') for x in v]
                        result['snippets']=['[project].maintainers = '+json.dumps(result['explicit_project_maintainers'])]
                except Exception as ex:result['parse_error']=str(ex)
            else:
                ls=text.splitlines(); ix=[i for i,x in enumerate(ls) if re.search(r'maintain|active|core team',x,re.I)]
                result['snippets']=[safe('\n'.join(ls[max(0,i-1):i+5]))[:1500] for i in ix[:8]]
            dump(ROOT/'repo'/(r.replace('/','__')+'__'+f+'.json'),result)
        return result
    reporesults=[]
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(repofetch,tasks):reporesults.append(result);manifest.append(result['source'])
    for e in entries:
        for r in reporesults:
            if r['repository'] in e['repository_candidates'][:1] and r['source'].get('http_status')==200:
                e['sources'].append(dict(r['source'],source_type='official_repository_'+r['path'],quotes=r['snippets']))
                names=r['explicit_project_maintainers']
                if names:
                    e.update(declared_project_maintainer_count=len(names),count_type='declared_project_maintainers_PEP621_not_registry_accounts',count_source=r['source']['url'],evidence_status='resolved_declared_project_metric')
    dump(ROOT/'evidence.json',entries);dump(ROOT/'manifest.json',manifest)
    print(json.dumps({'packages':len(entries),'pypi_success':sum(x['sources'][0].get('http_status')==200 for x in entries),'repos':len(repos),'repo_sources_success':sum(r['source'].get('http_status')==200 for r in reporesults),'explicit_counts':[(e['package'],e['declared_project_maintainer_count']) for e in entries if e['declared_project_maintainer_count'] is not None]},indent=2))
if __name__=='__main__':main()
