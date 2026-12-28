"""PUT files to the presigned URLs of the last Higgsfield media_upload call (this session's transcript keeps the structured result).
usage: hfput.py path ...  in the order of the call's files ('-' skips one); prints media_id http_code path"""
import sys,glob,os,json,subprocess
from concurrent.futures import ThreadPoolExecutor
U=None
for l in open(max(glob.glob('/root/.claude/projects/-home-user-RMR-OS/*.jsonl'),key=os.path.getmtime)):
    if '"mcpMeta"' in l and 'upload.higgsfield.ai' in l: U=json.loads(l)['mcpMeta']['structuredContent']['uploads']
def put(a):
    p,u=a
    if p!='-': return u['media_id'],subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-X','PUT','-H','Content-Type: '+u['content_type'],'-H','If-None-Match: *','--data-binary','@'+p,u['upload_url']],capture_output=True,text=True).stdout,p
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(put,zip(sys.argv[1:],U)): r and print(*r)
