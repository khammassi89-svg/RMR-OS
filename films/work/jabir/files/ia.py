import json,subprocess,sys,time,base64
t=json.load(open('artifacts/script.json'));sid,mode=sys.argv[1:3];x=next(s['text'] for s in t if s['id']==sid)
if mode=='nodia':
    import re;x=re.sub('[ً-ْ]','',x)
b={"model":"gemini-3.8-flash-tts","input":[{"type":"user_input","content":[{"type":"text","text":x,"annotations":[{"type":"speech_metadata","style":"Narration"}]}]}],"response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":"en-us-arlo"}]}}
a=time.time();r=subprocess.run(['curl','-s','-m','50','-w','\n%{http_code} %{time_starttransfer}','-H','x-goog-api-key: proxy-injected','-H','Content-Type: application/json','-d',json.dumps(b),'https://generativelanguage.googleapis.com/v1beta/interactions'],capture_output=True,text=True)
o=r.stdout;print(sid,mode,round(time.time()-a),len(o),o[-160:] if len(o)>3000 else o[:600],r.returncode)
if len(o)>3000:open(f'raw/ia_{sid}_{mode}.json','w').write(o.rsplit('\n',1)[0])
