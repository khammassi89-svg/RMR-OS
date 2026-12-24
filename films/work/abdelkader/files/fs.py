import subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import glob,os
def d(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def f(a):
    i,t,o=a; subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',f'assets/pixabay/{i}.mp4','-frames:v','1','-vf','scale=640:360:force_original_aspect_ratio=increase,crop=640:360',o])
ids=sorted((os.path.basename(p)[:-4] for p in glob.glob('assets/pixabay/*.mp4')),key=int)
J=[]
for i in ids:
    D=d(f'assets/pixabay/{i}.mp4'); s=1 if D>12 else 0
    J+=[(i,s+.2,f'/tmp/fr/{i}_a.jpg'),(i,min(s+9.5,D-.4),f'/tmp/fr/{i}_b.jpg')]
os.makedirs('/tmp/fr',exist_ok=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(f,J))
for n in range(0,len(ids),9):
    S=Image.new('RGB',(1920,6*360))
    for k,i in enumerate(ids[n:n+9]):
        for m,x in enumerate('ab'):
            c=(k*2+m); p=f'/tmp/fr/{i}_{x}.jpg'
            if os.path.exists(p): S.paste(Image.open(p),(c%3*640,c//3*360))
            ImageDraw.Draw(S).text((c%3*640+8,c//3*360+6),i+x,fill='yellow',font_size=26)
    S.save(f'/tmp/sh/f{n//9}.jpg',quality=80)
print(len(ids))
