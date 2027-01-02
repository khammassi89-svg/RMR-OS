"""sched.py <slug> <key> <job_id> <request_id> <time> : record one scheduled post in artifacts/publish/scheduled.json; adds the Drive ids found in drive_*.log"""
import sys,json,os
s,k,j,r,t=sys.argv[1:];D=f'/home/user/OpenMontage/projects/{s}-doc/';f=D+'artifacts/publish/scheduled.json';d=json.load(open(f)) if os.path.exists(f) else {}
d[k]={'job_id':j,'request_id':r,'scheduled':t};d.setdefault('drive',{})
if k=='youtube_short':d[k]['link_pending']=True
for x in('film','tiktok','short'):
    try:d['drive'][x]=json.load(open(D+f'drive_{x}.log'))['id']
    except Exception:pass
json.dump(d,open(f,'w'),indent=1);print(list(d))
