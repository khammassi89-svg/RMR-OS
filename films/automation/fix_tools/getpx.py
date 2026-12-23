"""getpx.py <project> id... : download pixabay clips by id (curl)."""
import sys,os,json,subprocess,concurrent.futures as cf
p,ids=sys.argv[1],sys.argv[2:]; K=os.environ['PIXABAY_API_KEY']; os.makedirs(p+'/assets/pixabay',exist_ok=True)
def g(i):
    o=f'{p}/assets/pixabay/{i}.mp4'
    if os.path.exists(o) and os.path.getsize(o)>50000: return i,'have'
    r=subprocess.run(['curl','-sS','--fail',f'https://pixabay.com/api/videos/?key={K}&id={i}'],capture_output=True,text=True)
    try: h=json.loads(r.stdout)['hits'][0]
    except Exception: return i,'API FAIL'
    v=h['videos']; u=next((v[k]['url'] for k in('large','medium','small') if v.get(k,{}).get('url') and v[k].get('width',0)<=2600),None) or v['medium']['url']
    return i,subprocess.run(['curl','-sSL','--fail','-o',o,u]).returncode
with cf.ThreadPoolExecutor(5) as ex: R=list(ex.map(g,ids))
print(len(R),'clips; problems:',[r for r in R if r[1] not in('have',0)])
