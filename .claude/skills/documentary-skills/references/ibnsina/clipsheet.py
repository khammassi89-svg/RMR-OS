import sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
ids=sys.argv[2:]
def f(a):
    i,t=a;p=f'/tmp/th/{i}_{t}.jpg';subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',f'assets/pixabay/{i}.mp4','-frames:v','1','-vf','scale=640:360',p]);return p
J=[(x.split(':')[0],t) for x in ids for t in ((float(x.split(':')[1]) if ':' in x else 1),(float(x.split(':')[1]) if ':' in x else 1)+6)]
with ThreadPoolExecutor(4) as e:P=list(e.map(f,J))
S=Image.new('RGB',(1920,-(-len(J)//3)*360))
for k,(j,p) in enumerate(zip(J,P)):
    if os.path.exists(p):S.paste(Image.open(p),(k%3*640,k//3*360))
    ImageDraw.Draw(S).text((k%3*640+4,k//3*360+2),f'{j}',fill='yellow')
S.save(sys.argv[1],quality=80)
