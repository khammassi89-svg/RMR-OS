"""Shot lengths from build.py's plan -> artifacts/lens.json (what prep.py must cut)."""
import json,os
src=open('build.py').read().split('# overlap: each footage')[0].replace('__file__',"'build.py'")
exec(src)
L={}
for s in shots:
    if s['kind']=='v':
        n=os.path.basename(s['file'])[:-4];d=s['end']-s['start']+2*XF
        if n in L:print('REPEAT',n)
        L[n]=round(max(L.get(n,0),d),2)
json.dump(L,open('artifacts/lens.json','w'));print(TOTAL,len(L),[(k,v) for k,v in L.items() if v>9])
