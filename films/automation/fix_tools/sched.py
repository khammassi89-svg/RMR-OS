"""sched.py slug key=value... : update scheduled.json of a re-cut film (project + references) keeping the replaced ids"""
import json,sys,os
s=sys.argv[1]; R=f'/home/user/RMR-OS/.claude/skills/documentary-skills/references/{s}/scheduled.json'; d=json.load(open(R))
d.setdefault('replaced',{})
for kv in sys.argv[2:]:
    k,v=kv.split('=',1); a,b=k.split('.') if '.' in k else (k,None)
    if b:
        x=d.setdefault(a,{}); 
        if b in x and b in('job_id','request_id','post_url') and x[b]!=v and x[b]: d['replaced'].setdefault(a,{})[b]=x[b]
        x[b]=json.loads(v) if v in('null','true','false') else v
    else: d[a]=json.loads(v) if v in('null','true','false') else v
json.dump(d,open(R,'w'),ensure_ascii=False,indent=1); p=f'/home/user/OpenMontage/projects/{s}-doc/artifacts/'
json.dump(d,open(p+'scheduled.json','w'),ensure_ascii=False,indent=1)
for a,b in(('publish/publish.json','publish.json'),('youtube_description.txt','youtube_description.txt'),('script.json','script.json'),('pixabay.tsv','pixabay.tsv')):
    if os.path.exists(p+a): open(os.path.dirname(R)+'/'+b,'w').write(open(p+a).read())
import shutil,glob
shutil.copy(f'/home/user/OpenMontage/projects/{s}-doc/build.py',os.path.dirname(R)+'/build.py')
for q in glob.glob(p+'quran/s*q.json'): shutil.copy(q,os.path.dirname(R))
print(s,'saved')
