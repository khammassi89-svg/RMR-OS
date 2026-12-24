import glob,os,subprocess
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor as T
F=sorted(f for f in glob.glob('hf/assets/video/p*.mp4'))
def g(a):
    f,k,t=a;o=f'raw/g_{os.path.basename(f)[:-4]}_{k}.jpg';subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=960:540',o])
with T(4) as x:list(x.map(g,[(f,k,t) for f in F for k,t in((0,.3),(1,8.5))]))
for p in range(0,len(F),6):
    S=Image.new('RGB',(1920,540*len(F[p:p+6])));d=ImageDraw.Draw(S)
    for r,f in enumerate(F[p:p+6]):
        n=os.path.basename(f)[:-4]
        for k in(0,1):
            try:S.paste(Image.open(f'raw/g_{n}_{k}.jpg'),(k*960,r*540))
            except Exception:print('miss',n)
        d.text((5,r*540+5),n,fill='yellow')
    S.save(f'raw/G{p//6}.jpg',quality=80)
print(len(F))
