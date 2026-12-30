import json,base64,urllib.request,urllib.error,time,subprocess,sys
B="https://generativelanguage.googleapis.com/v1beta/"
def post(u,b,tries=4):
    for k in range(tries):
        r=urllib.request.Request(B+u,json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":"dummy"})
        try: return json.load(urllib.request.urlopen(r,timeout=300))
        except urllib.error.HTTPError as e:
            m=e.read().decode()[:400]; print(e.code,m,file=sys.stderr)
            if e.code in(429,500,503) and k<tries-1: time.sleep(8*(k+1)); continue
            raise
USE=[]
def tts(text,voice,style,out):
    d=post("interactions",{"model":"gemini-3.8-flash-tts","input":[{"type":"user_input","content":[{"type":"text","text":text,"annotations":[{"type":"speech_metadata","style":style}]}]}],"response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":voice}]}})
    USE.append(d.get("usage",{}))
    def walk(o):
        if isinstance(o,dict):
            if o.get("type")=="audio" and o.get("data"): return base64.b64decode(o["data"])
            o=list(o.values())
        if isinstance(o,list):
            for v in o:
                r=walk(v)
                if r: return r
    a=walk(d)
    if not a: print(json.dumps(d)[:600]); raise SystemExit
    open(out,"wb").write(a)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def listen(files,prompt,model="gemini-3.6-flash"):
    parts=[]
    for f in files: parts+= [{"text":f},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}]
    d=post(f"models/{model}:generateContent",{"contents":[{"parts":parts+[{"text":prompt}]}]})
    return d["candidates"][0]["content"]["parts"][-1]["text"]
