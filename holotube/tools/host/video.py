# video.py <name> <seconds> <resolution> "<what he does>" : one clip that begins and ends on first.jpg. Costs Google credit (about $0.10 a second).
import os,json,base64,sys,urllib.request,time
name,secs,res,prompt=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
f=base64.b64encode(open('first.jpg','rb').read()).decode();im={'type':'image','data':f,'mime_type':'image/jpeg'}
body={'model':'gemini-omni-1.2-flash','input':[im,im,{'type':'text','text':prompt}],'response_format':{'type':'video','aspect_ratio':'9:16','duration':secs+'s','resolution':res}}
q=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions',json.dumps(body).encode(),{'content-type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
t=time.time()
try: r=json.load(urllib.request.urlopen(q,timeout=550))
except urllib.error.HTTPError as e: print(name,e.code,e.read()[:500]);sys.exit(1)
def find(o):
    if isinstance(o,dict):
        if 'data' in o and str(o.get('mime_type','')).startswith('video'): return o['data']
        o=o.values()
    elif not isinstance(o,list): return None
    for v in o:
        x=find(v)
        if x: return x
d=find(r);print(name,round(time.time()-t),'s',r.get('status'),r.get('usage'))
if d: open(name+'.mp4','wb').write(base64.b64decode(d))
else: print(json.dumps(r)[:800])
