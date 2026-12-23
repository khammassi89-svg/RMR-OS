"""python big.py out_prefix id... : 2 frames per source clip at 640 px, 12 clips per sheet"""
import subprocess,sys,os,concurrent.futures as cf
from PIL import Image,ImageDraw
pre,ids=sys.argv[1],sys.argv[2:]
def f(i):
    p=f'assets/pixabay/{i}.mp4';d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout);o=[]
    for k,t in enumerate((1,max(0.5,min(d-2.5,10)))):
        q=f'/tmp/th/b_{i}_{k}.jpg';subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',p,'-frames:v','1','-q:v','3','-vf','scale=640:360:force_original_aspect_ratio=increase,crop=640:360',q]);o.append(q)
    return i,o
with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(f,ids))
for s in range(0,len(R),12):
    S=Image.new('RGB',(1280*2//2*2//1,360*6)) if 0 else Image.new('RGB',(2560,2160));d=ImageDraw.Draw(S)
    for n,(i,o) in enumerate(R[s:s+12]):
        for k,q in enumerate(o):
            x,y=(n%2*2+k)*640,n//2*360;S.paste(Image.open(q),(x,y));d.text((x+5,y+3),i,fill='yellow',font_size=22)
    S.resize((2000,1688)).save(f'{pre}{s//12}.jpg',quality=85)
