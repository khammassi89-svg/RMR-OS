import subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
L=json.load(open('artifacts/lens.json'));N=[n for n in L if n.startswith('p') and not n.startswith('ph_')]
def f(a):
    n,x,t=a;subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',f'hf/assets/video/{n}.mp4','-frames:v','1','-vf','scale=640:-2',f'/tmp/fr/g_{n}_{x}.jpg'])
with ThreadPoolExecutor(4) as e:list(e.map(f,[(n,x,t) for n in N for x,t in(('a',.1),('b',L[n]-.1))]))
K=[(n,x) for n in N for x in 'ab']
for q in range(0,len(K),24):
    S=Image.new('RGB',(4*480,6*270))
    for k,(n,x) in enumerate(K[q:q+24]):
        S.paste(Image.open(f'/tmp/fr/g_{n}_{x}.jpg').resize((480,270)),(k%4*480,k//4*270));ImageDraw.Draw(S).text((k%4*480+5,k//4*270+3),n+x,fill='yellow',font_size=20)
    S.save(f'/tmp/sh/g{q//24}.jpg',quality=80)
print(len(K))
