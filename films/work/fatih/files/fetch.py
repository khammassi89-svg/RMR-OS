import subprocess,csv,os
from concurrent.futures import ThreadPoolExecutor as T
ids="228691 58474 50986 217491 217516 278374 140113".split()
db={l.split('\t')[1]:l.rstrip('\n').split('\t') for l in open('artifacts/seen.tsv')}
def g(i):
    o=f'assets/pixabay/{i}.mp4'
    if not os.path.exists(o): subprocess.run(['curl','-sS','--fail','-L','-m','100','-o',o,db[i][5]])
    d=int(db[i][4])
    for k,t in enumerate((0.5,d*.5,d-1.5)): subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',o,'-frames:v','1','-vf','scale=640:360:force_original_aspect_ratio=increase,crop=640:360',f'raw/f_{i}_{k}.jpg'])
if __name__=='__main__':
    with T(6) as ex:list(ex.map(g,ids))
    from PIL import Image,ImageDraw
    for p in range(0,len(ids),7):
        S=Image.new('RGB',(1920,360*len(ids[p:p+7])));d=ImageDraw.Draw(S)
        for r,i in enumerate(ids[p:p+7]):
            for k in range(3):
                try:S.paste(Image.open(f'raw/f_{i}_{k}.jpg'),(k*640,r*360))
                except Exception as e:print(i,e)
            d.text((5,r*360+5),i,fill='yellow')
        S.save(f'raw/d{p//7}.jpg',quality=82)
