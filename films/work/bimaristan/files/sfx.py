"""sfx.py <project dir>: fetch the five beds just licensed for this film (newest Higgsfield download links in the transcripts)"""
import re,glob,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
t=''.join(open(f,errors='ignore').read() for f in glob.glob('/root/.claude/projects/-home-user-RMR-OS/*.jsonl')).replace('\\u0026','&')
M={'01KJSFEADT6PXJCVA4F8R3TCAW':'wind_light','01KHKTNC9ZHHVV029ED5YCRHMT':'birds','01KK7EWQVWSRGP5N5FH8E0T6E5':'crickets','01KJWHEK3ECEZJ0XBF6QJZ5F82':'sea','01KJAHY4N7W4A633MNZZA2Q54E':'fx_gust'}
def g(k):
    u=re.findall(r'https://pdn\.epidemicsound\.com/audiofiles/lqmp3/'+k+r'\.mp3\?[A-Za-z0-9%&=_.\-]+',t)[-1]
    return M[k],subprocess.run(['curl','-sf','-m','60','-o',f'{sys.argv[1]}/assets/sfx/{M[k]}.mp3',u]).returncode
print(list(ThreadPoolExecutor(5).map(g,M)))
