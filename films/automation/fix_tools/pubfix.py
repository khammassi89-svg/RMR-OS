"""pubfix.py <slug>: publish.json/description of a re-cut film: new reciter, verse, source link, shifted chapter times, new clips."""
import json,re,sys,os
s=sys.argv[1]; P=f'/home/user/OpenMontage/projects/{s}-doc/'; F=json.load(open(f'/home/user/fix/{s}.fin.json')); O=json.load(open(f'/home/user/fix/{s}.old.json'))
import glob
q=sorted(glob.glob(P+'artifacts/quran/s*q.json')); q=json.load(open(q[0])); oldq=glob.glob(P+'artifacts/quran/s*q.old.json'); oq=json.load(open(oldq[0])) if oldq else q
ow={w[0]:w[1] for w in O['windows']}; fw={w[0]:(w[1],w[2]) for w in F['windows']}
def sh(m):
    t=int(m[1])*60+int(m[2])
    keys=[w for w in O['windows'] if w[1]-1.5<=t+.99]; k=keys[-1][0] if keys else None
    n=max(0,t+round(fw[k][0]-ow[k])) if k in fw else t
    return f'{n//60}:{n%60:02d}'+m[3]
f=P+'artifacts/publish/publish.json'; g=f+'.old'
if not os.path.exists(g): open(g,'w').write(open(f).read())
d=json.load(open(g)); names=[(oq['reciter_ar'],q['reciter_ar']),(oq['channel_url'],q['channel_url']),(oq['channel_url'].split('/')[-1],q['channel_url'].split('/')[-1]),(oq['source_audio'],q['source_audio']),(oq['reference'],q['reference'])]
def fix(t):
    for a,b in names: t=t.replace(a,b)
    return t
for k,b in d.items():
    if not isinstance(b,dict): continue
    for kk in('description','caption','title'):
        if kk in b: b[kk]=fix(b[kk])
v=d['youtube_video']; v['description']='\n'.join(re.sub(r'^(\d+):(\d\d)(\s)',sh,l) for l in v['description'].split('\n'))
v['description']=re.sub(r'^(\d+:\d\d) تلاوة: .*$',lambda m:m[1]+' تلاوة: '+q['reference'].replace(':',''),v['description'],flags=re.M)
# clip list follows the build
rows={r[1]:r for r in (l.rstrip('\n').split('\t') for l in open(P+'artifacts/pixabay.tsv')) if len(r)>4}
used=[]
for x in F['vids']:
    m=re.match(r'p(\d+)',os.path.basename(x['file']))
    if m and m[1] not in used: used.append(m[1])
L=v['description'].split('\n'); i=[n for n,l in enumerate(L) if 'Pixabay Content License' in l and 'فيديو' in l]
if i:
    i=i[0]; j=i+1
    while j<len(L) and L[j].startswith('-'): j+=1
    if '--clips' in sys.argv: L[i+1:j]=[f'- {rows[u][2]} — {rows[u][4]}' for u in sorted(used,key=int) if u in rows]
v['description']='\n'.join(L); assert len(v['description'])<5000,len(v['description'])
json.dump(d,open(f,'w'),ensure_ascii=False,indent=1); open(P+'artifacts/youtube_description.txt','w').write(v['description'])
print(s,len(v['description'])); print('\n'.join(l for l in v['description'].split('\n') if re.match(r'^\d+:',l) or 'تلاو' in l or 'youtube.com' in l)); print('TT',d['tiktok'].get('caption')); print('left old:',json.dumps(d,ensure_ascii=False).count(oq['reciter_ar']) if oq['reciter_ar']!=q['reciter_ar'] else '-')
