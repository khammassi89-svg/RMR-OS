"""tts_one.py <group>: voice a group's sections one request each and join them as raw/tts/group<N>.wav, for tts_batch.py to cut (when the whole-group request hangs)"""
import json,sys,subprocess,soundfile as sf,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
S=[s for s in json.load(open('artifacts/script.json')) if s.get('kind')!='quran'];gi=int(sys.argv[1]);G=S[gi*3:gi*3+3]
C="import sys;sys.path.insert(0,'/home/user/OpenMontage');import tools.google_credentials as gc;_g=gc.get_genai_client;gc.get_genai_client=lambda http_options=None,**k:_g(http_options=http_options or {'api_version':'v1beta'},**k);from tools.audio.gemini_tts import GeminiTTS;r=GeminiTTS().execute({'text':sys.argv[1],'voice_id':'en-us-arlo','style':'Narration','model_id':sys.argv[3],'output_path':sys.argv[2]});print(r.success,str(getattr(r,'error',''))[:300])"
def one(s):
    o=os.path.abspath(f"raw/tts/{s['id']}.wav")
    for k in range(3):
        if os.path.exists(o):break
        r=subprocess.run(['timeout','55',sys.executable,'-c',C,s['text'],o,os.getenv('TTS_MODEL','gemini-3.8-flash-tts')],cwd='/home/user/OpenMontage',capture_output=True,text=True);print(s['id'],k,r.returncode,(r.stdout+r.stderr)[-200:],flush=True)
    return o
A=[sf.read(o) for o in ThreadPoolExecutor(3).map(one,G)]
gap=np.zeros((int(.7*A[0][1]),)+A[0][0].shape[1:]);sf.write(f'raw/tts/group{gi}.wav',np.concatenate([x for a,_ in A for x in (a,gap)]),A[0][1]);print('joined',gi)
