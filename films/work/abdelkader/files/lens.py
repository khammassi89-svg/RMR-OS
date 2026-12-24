"""Shot lengths from the PLAN before the clips exist -> artifacts/lens.json"""
import json,re
s=open('build.py').read();s=s[:s.index('# credits background must cover')]
s=s.replace('srcdur = dur(os.path.join(HF, s["file"]))','srcdur = 99')
g={'__file__':'/home/user/OpenMontage/projects/abdelkader-doc/build.py'};exec(s,g)
L={}
for v in g['vid_els']:
    n=v['file'].split('/')[-1][:-4];L[n]=round(max(L.get(n,0),v['en']-v['st']),2)
json.dump(L,open('artifacts/lens.json','w'));print('total',g['TOTAL'],'shots',len(g['shots']));print({k:x for k,x in L.items() if x>8 or x<2.8})
for sh in g['shots']:
    if sh['kind'] in('map','tac','dive'): print(sh['kind'],sh['key'],sh.get('stops') or sh.get('scene'),round(sh['end']-sh['start'],1))
