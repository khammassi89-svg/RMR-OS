"""plan.py <slug>: rebuild the timeline with the new PLAN, list changed ranges, grade new clips, match neighbours, write segs."""
import sys,os,json,re,subprocess
os.chdir("/home/user/fix"); s=sys.argv[1]; P=f'/home/user/OpenMontage/projects/{s}-doc'; Q={'ibn-awf':['s08q'],'hijra':['s03q'],'badr':['s09','s09q'],'qutayba':['s09','s09q'],'zengi':['s08','s08q'],'ain-jalut':['s07','s07q']}.get(s,[])
N=json.load(open('new.json')).get(s,{}); C=json.load(open('crops.json')); os.makedirs(P+'/hf/assets/video',exist_ok=True)
if '--grade' in sys.argv:
    ids=[v for v in N.values() if v.isdigit()]+(['205455'] if s=='qutayba' else [])
    for i in ids:
        o=f'{P}/hf/assets/video/p{i}.mp4'; src=f'pool/assets/pixabay/{i}.mp4'
        if os.path.exists(o): continue
        ss,c=C.get(i,(1,None)); L=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
        d=22 if i in('222008','205455') else 13
        if L<ss+11: ss=0
        d=min(d,L-ss-.05); g="eq=saturation=0.88:contrast=1.04,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,vignette=PI/5"
        cr=f"crop=iw*{c[2]}:iw*{c[2]}*9/16:iw*{c[0]}:min(ih*{c[1]}\\,ih-iw*{c[2]}*9/16)," if c else ''
        subprocess.run(['ffmpeg','-y','-nostdin','-v','error','-ss',str(ss),'-i',src,'-t',f'{d:.2f}','-an','-vf',f'fps=30,{cr}scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{g}','-threads','2','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',o+'.tmp.mp4'],check=True); os.replace(o+'.tmp.mp4',o)
    print(s,'graded',len(ids)); sys.exit()
r=subprocess.run(['python','tl.py',P,s+'.fin'],capture_output=True,text=True); print(r.stdout[-700:],r.stderr[-300:])
F=json.load(open(s+'.fin.json')); O=json.load(open(s+'.old.json')); f,o=F['shots'],O['shots']
off={} # shot index new->old by key order
def okey(k): 
    key=f[k]['key']; n=[i for i,x in enumerate(f) if x['key']==key].index(k); m=[i for i,x in enumerate(o) if x['key']==key]; return m[n] if n<len(m) else None
ch=[k for k,x in enumerate(f) if x['key'] in Q or x['key'] not in Q and str(okey(k)) in N]
R=[]
for k in ch:
    a=f[k]['start']-.55; b=f[k]['end']+(.05 if k+1<len(f) and f[k+1]['kind']=='v' else .65)
    if R and a-R[-1][1]<1.5: R[-1][1]=b
    else: R.append([a,b])
nb=set()
for k in ch:
    for j in(k-1,k,k+1):
        if 0<=j<len(f) and f[j]['kind']=='v' and not (os.path.basename(f[j]['file'])[1:-4] in set(N.values())|{"205455"}) and okey(j) is not None: nb.add(okey(j))
R=[[max(0,a),min(b,F['cred']+.5)] for a,b in R]
cred=bool(Q) or s=='dakhil' or True   # new clip names change the credits list in every film
segs=[];t=0;T=F['total']; mp=[(w[0],w[1],w[2]) for w in F['windows']]; mo={w[0]:w[1] for w in O['windows']}
def old(t):
    if t>=F['cred']-1e-3: return t-F['cred']+O['cred']
    for key,a,b in mp:
        if a-1e-6<=t<b: return t-a+mo[key]
R.append([F['cred']+.7,T])
for a,b in R:
    if a>t+.02: segs.append(['old',old(t),old(t)+a-t])
    segs.append(['new',a,b]); t=b
# old pieces must not cross a length change: every change lies inside a 'new' piece
json.dump(segs,open(s+'.segs.json','w')); print(s,'neighbours',sorted(nb),'\nsegs',[[t,round(a,2),round(b,2)] for t,a,b in segs],'new secs',round(sum(b-a for t,a,b in segs if t=='new'),1),'total',round(sum(b-a for t,a,b in segs),2),T)
json.dump(sorted(nb),open(s+'.nb.json','w'))
