#!/usr/bin/env python3
"""Supplement official vendor sources; does not infer publisher from package prefix."""
from fetch_evidence import *
URLS=[
'https://docs.nvidia.com/cuda/cuda-installation-guide-linux/index.html',
'https://docs.nvidia.com/deeplearning/cudnn/installation/latest/python.html',
'https://docs.nvidia.com/deeplearning/nccl/install-guide/index.html',
'https://docs.nvidia.com/cuda/cuda-installation-guide-microsoft-windows/index.html',
'https://developer.nvidia.com/cuda-toolkit',
'https://palletsprojects.com/people/',
'https://artifex.com/products/pymupdf/',
'https://posthog.com/docs/libraries/python',
'https://pydantic.dev/logfire',
]
def main():
    entries=json.loads((ROOT/'evidence.json').read_text());manifest=json.loads((ROOT/'manifest.json').read_text())
    (ROOT/'vendor').mkdir(exist_ok=True)
    vendor=[]
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for url,(src,text) in zip(URLS,pool.map(fetch,URLS)):
            manifest.append(src)
            # Extract visible-ish text for auditable short exact substrings; no full page dump.
            text=re.sub(r'<script\b[^>]*>.*?</script>','',text,flags=re.S|re.I)
            text=re.sub(r'<style\b[^>]*>.*?</style>','',text,flags=re.S|re.I)
            import html
            plain=html.unescape(re.sub('<[^>]+>',' ',text));plain=re.sub(r'\s+',' ',plain)
            snippets=[]
            for m in re.finditer(r'nvidia-[a-z0-9-]+|cuda-toolkit|PyMuPDF|Artifex|PostHog|Pydantic',plain,re.I):
                snippets.append(safe(plain[max(0,m.start()-130):m.end()+180]))
            v=dict(src,source_type='official_vendor_documentation',quotes=list(dict.fromkeys(snippets))[:100])
            vendor.append((v,plain));dump(ROOT/'vendor'/(hashlib.sha256(url.encode()).hexdigest()[:12]+'.json'),v)
    # Fetch selected metadata again to collect declared NVIDIA publisher names and exact toolkit table.
    candidates=[e for e in entries if e['package'].startswith('nvidia-') or e['package']=='cuda-toolkit']
    def meta(e):
        src,t=fetch(e['sources'][0]['url']);i=json.loads(t)['info'];return e,src,i
    toolkit_description=''
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for e,src,i in pool.map(meta,candidates):
            manifest.append(src);desc=safe(i.get('description',''))
            subset=json.loads((ROOT/'pypi'/(e['package']+'.json')).read_text());subset['declared_author_name']=safe(i.get('author'));subset['publisher_metadata_note']='Self-declared author name, not verified registry owner or maintainer roster.'
            dump(ROOT/'pypi'/(e['package']+'.json'),subset)
            e['declared_publisher_name']=safe(i.get('author'))
            e['sources'].append(dict(src,source_type='official_pypi_declared_publisher_metadata',quotes=['author: '+safe(i.get('author'))]))
            if e['package']=='cuda-toolkit': toolkit_description=desc
    toolkit=next(e for e in entries if e['package']=='cuda-toolkit')
    for e in candidates:
        name=e['package'];support=[]
        for v,text in vendor:
            if v.get('http_status')==200 and 'nvidia.com/' in v['url'] and re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',text,re.I):
                support.append(v)
        # Official vendor product docs plus registry publisher declaration and toolkit package table.
        tablelines=[x for x in toolkit_description.splitlines() if re.search(r'(?<![a-z0-9-])'+re.escape(name)+r'(?![a-z0-9-])',x,re.I)]
        publisher=e.get('declared_publisher_name','')
        is_nvidia=bool(re.search(r'\bNVIDIA\b',publisher,re.I))
        official_product=next((v for v,t in vendor if v.get('http_status')==200 and v['url']=='https://developer.nvidia.com/cuda-toolkit'),None)
        if tablelines:
            e['sources'].append(dict(toolkit['sources'][0],source_type='official_pypi_cuda_toolkit_package_table',quotes=[safe(x)[:1000] for x in tablelines[:4]]))
        if is_nvidia and (support or (tablelines and official_product)):
            e['sources'].extend(support or [official_product]);e.update(corporate_backing='positive',corporate_entity='NVIDIA',evidence_status='resolved_corporate_backing')
            e['corporate_basis']='NVIDIA declared publisher metadata + exact package reference in official vendor docs or NVIDIA CUDA toolkit package table + official NVIDIA product page; not package prefix.'
        else:
            e['uncertainty'].append('NVIDIA package name alone is insufficient; exact package-to-vendor bridge not established.' )
    # Do not misinterpret organization-valued PEP621 declarations as people counts.
    for e in entries:
        if e['declared_project_maintainer_count'] is not None:
            e['declared_maintainer_entry_count']=e.pop('declared_project_maintainer_count')
            e['declared_project_maintainer_count']=None
            e['count_type']='PEP621_maintainer_entries_NOT_person_count';e['evidence_status']='declaration_available_not_person_roster' if e['corporate_backing']!='positive' else e['evidence_status']
            e['uncertainty'].append('PEP621 names can identify organizations; declaration entry count is not accepted as exact people/account count. Parent separately investigates explicit rosters.')
    dump(ROOT/'evidence.json',entries);dump(ROOT/'manifest.json',manifest)
    dump(ROOT/'vendor_sources.json',[v for v,t in vendor])
    print(json.dumps({'nvidia_candidates':len(candidates),'corporate_positive':sum(e['corporate_backing']=='positive' for e in entries),'still_unresolved_nvidia':[(e['package'],e.get('declared_publisher_name')) for e in candidates if e['corporate_backing']!='positive'],'vendor_status':[(v['url'],v.get('http_status')) for v,t in vendor]},indent=2))
if __name__=='__main__':main()
