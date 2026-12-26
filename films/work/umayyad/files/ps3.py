"""Contact sheet of Pixabay clips not yet used on the channel (run in the project folder).
Usage: python pixabay_sheet.py out.jpg <clips per query> "query 1" "query 2" ...
Skips the ledger, AI-tagged and people/road/city clips; logs every candidate and its URL in artifacts/seen3.tsv."""
import json,os,subprocess,sys,csv,urllib.parse,concurrent.futures as cf
from PIL import Image,ImageDraw
used={l.split('\t')[3] for l in open('/home/user/RMR-OS/films/automation/footage_used.tsv')}
used|={l.rstrip('\n').split('\t')[1] for l in open('artifacts/seen3.tsv')} if os.path.exists('artifacts/seen3.tsv') else set()
def q1(q):
    u="https://pixabay.com/api/videos/?"+urllib.parse.urlencode({"key":os.environ["PIXABAY_API_KEY"],"q":q,"per_page":60,"safesearch":"true"})
    try: return json.loads(subprocess.run(["curl","-s","--fail",u],capture_output=True,text=True).stdout)["hits"]
    except Exception as e: print("fail",q); return []
out,n,qs=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
os.makedirs("/tmp/th3",exist_ok=True)
C=[];ids=set()
for q in qs:
    k=0
    for h in q1(q):
        i=str(h["id"]);t=h["tags"].lower()
        if i in used or i in ids or h.get("isAiGenerated") or any(b in t for b in("ai generated","animation","3d","render","car,","city","road","woman","man,","people","boat","skyscraper")) or h["duration"]<8 or h["user"] in("Historic_Frames","doktorkleinmusic","RuneSnow"): continue
        ids.add(i);C.append((q,h));k+=1
        if k>=n: break
def th(c):
    h=c[1];p=f"/tmp/th3/{h['id']}.jpg"
    if not os.path.exists(p): subprocess.run(["curl","-s","--fail","--retry","2","--retry-delay","50","-o",p,h["videos"]["small"]["thumbnail"]])
    return p
with cf.ThreadPoolExecutor(1) as ex: P=list(ex.map(th,C))
W=300;H=169;S=Image.new("RGB",(6*W,(len(C)+5)//6*(H+14)));d=ImageDraw.Draw(S)
db=open('artifacts/seen3.tsv','a')
for k,((q,h),p) in enumerate(zip(C,P)):
    x,y=k%6*W,k//6*(H+14)
    try:S.paste(Image.open(p).convert("RGB").resize((W,H)),(x,y+14))
    except Exception:pass
    d.text((x+3,y+1),f"{h['id']} {h['duration']}s {q[:22]}",fill="yellow")
    v=h["videos"];b=v.get("large",{}).get("url") or v["medium"]["url"]
    db.write("\t".join(map(str,(q,h["id"],h["user"],h["tags"],h["duration"],b)))+"\n")
S.save(out,quality=80);print(len(C))
