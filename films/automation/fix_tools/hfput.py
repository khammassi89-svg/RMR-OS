"""hfput.py media_id file [...] : PUT files to the Higgsfield upload_url found in this session's log (never printed)"""
import re,sys,subprocess
t=open('/root/.claude/projects/-home-user-RMR-OS/f1c161c9-febf-52e2-a35d-f0ce51015025.jsonl').read()
from concurrent.futures import ThreadPoolExecutor as T
def f(p):
    i,x=p; u=re.search(r'upload_url\\*":\\*"(https://upload\.higgsfield\.ai/[^"\\]*'+i+r'[^"\\]*)',t)[1].replace('\\u0026','&')
    r=subprocess.run(['curl','-sS','-o','/dev/null','-w','%{http_code}','-X','PUT','-H','Content-Type: video/mp4','-H','If-None-Match: *','-T',x,u],capture_output=True,text=True); return i,x.split('/')[-1],r.stdout,r.stderr[-200:]
a=sys.argv[1:]
with T(2) as e: print(*e.map(f,zip(a[::2],a[1::2])),sep='\n')
