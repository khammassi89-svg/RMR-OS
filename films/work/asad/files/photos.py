"""Contact sheet of Pixabay photos. photos.py out.jpg "query" ... ; logs id,user,url in artifacts/ph_seen.tsv"""
import sys,subprocess,json,os,urllib.parse,io
from PIL import Image,ImageDraw
C=[];ids=set()
for q in sys.argv[2:]:
    u='https://pixabay.com/api/?'+urllib.parse.urlencode(dict(key=os.environ['PIXABAY_API_KEY'],q=q,per_page=40,image_type='photo',orientation='horizontal',min_width=1900,safesearch='true'))
    n=0
    for h in json.loads(subprocess.run(['curl','-s','--fail','--retry','6',u],capture_output=True,text=True).stdout or '{"hits":[]}')['hits']:
        if h['id'] in ids or h.get('isAiGenerated') or 'ai generated' in h['tags']: continue
        ids.add(h['id']);C.append((q,h));n+=1
        if n>=6: break
S=Image.new('RGB',(6*300,(len(C)+5)//6*184));f=open('artifacts/ph_seen.tsv','a')
for k,(q,h) in enumerate(C):
    b=subprocess.run(['curl','-s','--fail','--retry','6','--retry-max-time','40',h['previewURL'].replace('_150.','_340.')],capture_output=True).stdout
    try:S.paste(Image.open(io.BytesIO(b)).convert('RGB').resize((300,170)),(k%6*300,k//6*184+14))
    except Exception:pass
    ImageDraw.Draw(S).text((k%6*300+3,k//6*184+1),f"{h['id']} {q[:26]}",fill='yellow');f.write(f"{h['id']}\t{h['user']}\t{h['largeImageURL']}\t{h['pageURL']}\n")
S.save(sys.argv[1],quality=82);print(len(C))
