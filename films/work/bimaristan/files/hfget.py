"""hfget.py <project dir> job_id=path ... : download finished Higgsfield images (result URLs read from this session's transcripts)"""
import re,glob,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
t=''.join(open(f,errors='ignore').read() for f in glob.glob('/root/.claude/projects/-home-user-RMR-OS/*.jsonl'))
def g(a):
    i,p=a.split('=');u=re.findall(r'https://d8j0ntlcm91z4\.cloudfront\.net/[\w/]+_'+i+r'\.png',t)
    return p,subprocess.run(['curl','-sf','-m','60','-o',f'{sys.argv[1]}/{p}',u[-1]]).returncode if u else 'no url'
print(list(ThreadPoolExecutor(6).map(g,sys.argv[2:])))
