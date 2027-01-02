"""Graded clips, first and last used second, 600 px a frame -> sheets"""
import json,subprocess,io,sys
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
L=json.load(open('artifacts/lens.json'));N=sys.argv[1:] or [n for n in L if n[0]=='p' and n[1]!='h']
A=[(n,t) for n in N for t in(.1,L[n]-.2)]
def fr(a):return Image.open(io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-ss',str(a[1]),'-i',f'hf/assets/video/{a[0]}.mp4','-frames:v','1','-vf','scale=600:-1','-f','image2pipe','-c:v','mjpeg','-q:v','3','-'])))
with ThreadPoolExecutor(3) as ex:F=list(ex.map(fr,A))
k=0
for s in range(0,len(F),18):
    S=Image.new('RGB',(1800,6*338))
    for j,f in enumerate(F[s:s+18]):S.paste(f,(j%3*600,j//3*338)) if 0 else S.paste(f,(j%3*600,j//3*338));ImageDraw.Draw(S).text((j%3*600+4,j//3*338+3),A[s+j][0],fill='yellow')
    S.save(f'/tmp/gl{k}.jpg',quality=88);k+=1
print(len(A),k)
