"""qget.py : download every recitation MP3 whose signed Firecrawl link is in this session's transcripts into projects/qsrc/<video id>.mp3"""
import glob,re,subprocess,os
from concurrent.futures import ThreadPoolExecutor
R='/root/.claude/projects/-home-user-RMR-OS/';t=''.join(open(f,errors='ignore').read() for f in glob.glob(R+'*.jsonl')+glob.glob(R+'*/tool-results/*Firecrawl*')).replace('\\u0026','&')
L=dict(re.findall(r'firecrawl-av-content/youtube-([\w-]{11})\.mp3(\?[^"\\ ]+)',t))
def g(i):
    o=f'/home/user/OpenMontage/projects/qsrc/{i}.mp3'
    if not os.path.exists(o):subprocess.run(['curl','-sf','-m','100','-o',o,f'https://storage.googleapis.com/firecrawl-av-content/youtube-{i}.mp3'+L[i]])
    return i,os.path.exists(o) and os.path.getsize(o)>>20
print(list(ThreadPoolExecutor(4).map(g,L)))
