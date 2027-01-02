"""mkfilm.py (run in a project folder that has film.py): writes plan.txt, build.py from ref/build.py, artifacts/focus.json, clips.txt and prep.py's crop tables.
film.py defines EN, M (map shots), P (plan), LBL, ABOVE, AMB, TI, QUOTES, KIN, END, REFS, HEAD, RECITER, CLIPS (in-point/crop overrides), G (still name: (image, (x,y,w)))"""
import re,json,sys
sys.path.insert(0,'.')
import film as F
slug=__import__('os').getcwd().rsplit('/',1)[1][:-4]
o=['PLAN = {'];V=[]
for k,v in F.P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        if n[:2] not in('m:','t:') and n!='dive':V.append(n)
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {F.M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
dup={v for v in V if V.count(v)>1};assert not dup,dup
base=lambda n:re.sub('_b$','',n)[3:]
miss={n for n in V if n[:3]=='ai_' and base(n) not in F.G};assert not miss,miss
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
clips=[v[1:] for v in V if v[0]=='p' and v[1].isdigit()];open('artifacts/clips.txt','w').write('\n'.join(clips))
json.dump({**{n:.5 for n in V if n[:2]=='ai'},**F.FOCUS},open('artifacts/focus.json','w'))
keep=[l for l in open('artifacts/pixabay.tsv') if l.split('\t')[1] in clips+['id']];open('artifacts/pixabay.tsv','w').writelines(keep)
assert len(keep)==len(clips)+1,(len(keep),clips)
for m in re.finditer(r'p(\d+)/(\d+)',' '.join(F.P.values())):   # long shots (verse cards) need more than the default 10 s
    if int(m[2])>=10:c=F.CLIPS.get(m[1],(1,None));F.CLIPS[m[1]]=(*c[:2],18 if len(c)<3 else c[2])
t=open('/home/user/OpenMontage/projects/jabir-doc/prep.py').read()
t=re.sub(r'^C\|=.*$',lambda m:f'C|={F.CLIPS!r}',t,count=1,flags=re.M);t=re.sub(r'^G=.*$',lambda m:f'G={F.G!r}',t,count=1,flags=re.M)
for k in('LAT','APAT'):t=re.sub(rf'^{k}=.*$',f'{k}={{}}',t,flags=re.M)
open('prep.py','w').write(t)
t=open('ref/build.py').read()
def sub(a,b):
    global t
    assert a in t,a[:80]
    t=t.replace(a,b,1)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace('Al-Kindi',F.EN)
t=re.sub(r'LBL = \{.*\}',lambda m:'LBL = '+repr({k:(v,'') for k,v in F.LBL.items()}),t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}',lambda m:'LABEL_ABOVE = '+repr(set(F.ABOVE)),t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
amb={k:[(b,v)] for k,(b,v) in F.AMB.items()}
block('AMB_SEC = {','\n}\n','AMB_SEC = '+repr(amb)[:-1]+'\n}\n')
sub('<div class="ti-name">الكندي</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي عدّ الحروف</div>',f'<div class="ti-name">{F.TI[0]}</div><div class="ti-rule"></div><div class="ti-sub">{F.TI[1]}</div>')
import soundfile as sf   # 99 as a quote's end = the end of its section
F.QUOTES=[(s,a,round(sf.info(f'hf/assets/audio/{s}.wav').duration-.25,2) if b==99 else b,*r) for s,a,b,*r in F.QUOTES]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in F.QUOTES)+']\n')
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {q!r},\n' for q in F.KIN)+']\n')
last=[k for k in F.P if k[0]=='s'][-1]
sub('_pin("s13", "@بل")',f'_pin("{last}", "@{F.END[0]}")')
sub('<div class="cl-txt">الكندي</div><div class="ti-name">لم ييأس، بل بدأ يعدّ</div>',f'<div class="cl-txt">{F.END[1]}</div><div class="ti-name">{F.END[2]}</div>')
i=t.index('["عيون الأنباء في');j=t.index(']',i)+1;t=t[:i]+json.dumps(F.REFS,ensure_ascii=False)+t[j:]
sub('الكندي · فيلسوف العرب',F.HEAD);sub('artifacts/kindi.ar.srt',f'artifacts/{slug}.ar.srt')
sub('تلاوة الشيخ محمد اللحيدان (CC BY)',f'تلاوة الشيخ {F.RECITER[0]} (CC BY)');sub('youtube.com/@Alluhaydan',f'youtube.com/@{F.RECITER[1]}')
if last!='s13':t=t.replace('"s13"',f'"{last}"')
open('build.py','w').write(t)
print(len(V),'stills+clips',len(clips),'clips')
