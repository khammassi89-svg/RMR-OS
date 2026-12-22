import subprocess,sys,glob,os,concurrent.futures as cf
from PIL import Image,ImageDraw
fs=sorted(glob.glob('assets/pixabay/*.mp4'))+sorted(glob.glob('assets/freepik/*.mp4'))
def fr(f):
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    o=[]
    for k,t in enumerate((.5,min(d*.45,6),min(d-1,12))):
        p=f'/tmp/th/fr_{os.path.basename(f)}_{k}.jpg';subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=300:169:force_original_aspect_ratio=increase,crop=300:169',p]);o.append(p)
    return f,d,o
with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(fr,fs))
W=300;H=169;S=Image.new('RGB',(6*W,(len(R)+1)//2*(H+13)));dr=ImageDraw.Draw(S)
for i,(f,d,o) in enumerate(R):
    for k,p in enumerate(o):
        x=(i%2*3+k)*W;y=i//2*(H+13);S.paste(Image.open(p),(x,y+13))
    dr.text((i%2*900+3,y),os.path.basename(f)+f' {d:.0f}s',fill='yellow')
S.save('/tmp/s4.jpg',quality=80)
