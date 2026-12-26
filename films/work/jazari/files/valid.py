import json,os,subprocess
for n,l in json.load(open('artifacts/lens.json')).items():
    f=f'hf/assets/video/{n}.mp4';r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip()
    if not r or float(r)<l: print('BAD',n,r,l);os.path.exists(f) and os.remove(f)
