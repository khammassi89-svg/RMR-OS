"""mgdl.py <outdir> id=name ... : save finished Magnific images of this session (URLs read from the session transcripts)"""
import sys,re,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
t=''.join(open(f,errors='ignore').read() for f in glob.glob('/root/.claude/projects/-home-user-RMR-OS/**/*.jsonl',recursive=True)).replace('\\','')
def g(a):
    i,n=a.split('=');u=re.findall(r'"identifier":"'+i+r'","status":"completed","results":\{"url":"([^"]+)"',t)[-1].replace('u0026','&')
    return n,subprocess.run(['curl','-sf','-m','60','-o',f'{sys.argv[1]}/mg_{n}.png',u]).returncode
print(list(ThreadPoolExecutor(6).map(g,sys.argv[2:])))
