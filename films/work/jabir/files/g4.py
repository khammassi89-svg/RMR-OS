import json,subprocess,time,sys
S=[s for s in json.load(open('artifacts/script.json')) if s.get('kind')!='quran'];gi=int(sys.argv[1]);t="\n\n".join(s['text'] for s in S[gi*3:gi*3+3])
b={"contents":[{"parts":[{"text":t}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Kore"}}}}}
a=time.time();r=subprocess.run(['curl','-s','-m','100','-w','\n%{http_code}','-H','x-goog-api-key: proxy-injected','-H','Content-Type: application/json','-d',json.dumps(b),'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent'],capture_output=True,text=True).stdout
print(gi,round(time.time()-a),len(r),r[-900:] if len(r)<5000 else r[-650:])
