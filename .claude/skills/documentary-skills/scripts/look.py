"""Contact sheet: each raw clip at two times, 640 px a frame. usage: look.py out.jpg id[:start] ..."""
import sys,subprocess,io
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
def fr(a):
    i,t=a
    return Image.open(io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f'assets/pixabay/{i}.mp4','-frames:v','1','-vf','scale=640:360','-f','image2pipe','-c:v','mjpeg','-q:v','3','-'])))
A=[]
for x in sys.argv[2:]:
    i,_,s=x.partition(':');s=float(s or 1);A+=[(i,s),(i,s+5.5)]
with ThreadPoolExecutor(4) as ex:F=list(ex.map(fr,A))
S=Image.new('RGB',(4*480,(len(F)+3)//4*270))
for k,f in enumerate(F):
    S.paste(f.resize((480,270)),(k%4*480,k//4*270));ImageDraw.Draw(S).text((k%4*480+4,k//4*270+3),f'{A[k][0]} {A[k][1]}',fill='yellow')
S.save(sys.argv[1],quality=88)
