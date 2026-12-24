"""r2.py slug: new segs = the finished cut, with only the recropped shots rendered again; the finished cuts become the base in base/"""
import json,sys,os,shutil; sys.path.insert(0,'/home/user/fix'); from recrop import L
s=sys.argv[1]; P=f'/home/user/OpenMontage/projects/{s}-doc'; F=json.load(open(f'{s}.fin.json')); S=json.load(open(f'{s}.segs.json')); q=lambda t:round(t*30)/30
os.makedirs('base',exist_ok=True)
for y in('','_tiktok'):
    if not os.path.exists(f'base/{s}{y}.mp4'): shutil.move(f'{P}/renders/{s}{y}.mp4',f'base/{s}{y}.mp4')
if not os.path.exists(f'{s}.segs1.json'): shutil.copy(f'{s}.segs.json',f'{s}.segs1.json')
S=json.load(open(f'{s}.segs1.json')); end=S[-1][2]; R=[]
for sl,i,*_ in L:
    if sl!=s: continue
    v=[z for z in F['vids'] if z['file'].endswith(f'/p{i}.mp4')][0]
    for t,a,b in S:
        if t=='new' and min(b,v['en'])-max(a,v['st'])>.3: R.append([max(a,v['st']),min(b,v['en'])])
R.sort(); M=[]
for a,b in R:
    if M and a<=M[-1][1]+.4: M[-1][1]=max(b,M[-1][1])
    else: M.append([a,b])
o=[];p=0
for a,b in M:
    a,b=q(a),q(b)
    if a>p: o.append(['old',p,a])
    o.append(['new',a,b]); p=b
    for h in('hf','hf-v'):
        f=f'{P}/renders/sp_{h}_{a:.3f}-{b:.3f}.mp4'
        if os.path.exists(f): os.remove(f)
if p<end: o.append(['old',p,end])
json.dump(o,open(f'{s}.segs.json','w')); print(s,o)
