"""PUT files to the presigned URLs of this session's latest Higgsfield media_upload result: python hfput.py file... (same order as requested)"""
import glob,json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
t=max(glob.glob('/root/.claude/projects/-home-user-RMR-OS/*.jsonl'),key=os.path.getmtime)
last=None
for l in open(t):
    if '"uploads' in l or 'upload_url' in l:
        m=re.findall(r'upload_url\\*":\s*\\*"(https://upload\.higgsfield\.ai/[^"\\]+)',l)
        if m:last=list(dict.fromkeys(m))
assert last and len(last)==len(sys.argv)-1,(last and len(last))
def p(a):
    f,u=a;ct={'jpg':'image/jpeg','png':'image/png','mp4':'video/mp4'}[f.rsplit('.',1)[1]]
    c=subprocess.run(['curl','-sS','-o','/dev/null','-w','%{http_code}','-X','PUT','-H','Content-Type: '+ct,'-H','If-None-Match: *','--data-binary','@'+f,u],capture_output=True,text=True)
    return f,re.search(r'/([0-9a-f-]{36})\.',u)[1],c.stdout,c.stderr[:200]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(p,zip(sys.argv[1:],last)):print(*r)
