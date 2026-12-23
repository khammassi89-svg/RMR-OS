"""Clean text of a Firecrawl job blob: python fc.py blob.json [skip-harakat]"""
import json,re,sys
d=json.load(open(sys.argv[1]))
seen=set()
def w(o):
    if isinstance(o,dict):
        m=o.get('markdown')
        if isinstance(m,str):
            u=(o.get('metadata')or{}).get('sourceURL','')
            if u not in seen:
                seen.add(u);m=re.sub(r'\[نسخ الفقرة[^)]*\)|\]\([^)]*\)|[\u064b-\u0652]','',m);print('##',u,(o.get('metadata')or{}).get('title','')[:40]);print(re.sub(r'\n+','\n',m)[:9000])
        for v in o.values(): w(v)
    elif isinstance(o,list):
        for v in o: w(v)
    elif isinstance(o,str) and o[:1] in '{[' and 'markdown' in o:
        try:w(json.loads(o))
        except Exception:pass
w(d)
