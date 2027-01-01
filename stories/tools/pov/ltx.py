import json,sys,subprocess,os,urllib.request as R
H="https://lightricks-ltx-video-distilled.hf.space"; U=H+"/gradio_api"
def go(prompt,out,img=None,dur=2,w=704,h=512,seed=42):
    f=None
    if img:
        p=json.loads(subprocess.check_output(["curl","-s","-m","40","--form",f"files=@{img}",U+"/upload"]))[0]
        f={"path":p,"meta":{"_type":"gradio.FileData"}}
    ep="image_to_video" if img else "text_to_video"
    b={"data":[prompt,"worst quality, inconsistent motion, blurry, jittery, distorted, text, watermark",f,None,h,w,ep.replace("_","-"),dur,9,seed,False,1,True]}
    r=R.urlopen(R.Request(f"{U}/call/{ep}",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=40); i=json.load(r)["event_id"]
    s=subprocess.run(["curl","-sN","-m","100",f"{U}/call/{ep}/{i}"],capture_output=True,text=True).stdout
    if "event: complete" not in s: return s[-500:]
    d=json.loads(s.split("event: complete\ndata: ")[1].split("\n")[0]); subprocess.run(["curl","-s","-m","60","-o",out,d[0]["video"]["url"]]); return out,os.path.getsize(out)
if __name__=="__main__": print(go("First-person view through the eyes of a soldier on a desert battlefield, his own hands holding a round leather shield, a huge wall of golden dust rolls toward him, painted animation style, visible brush strokes, teal and orange light","t1.mp4"))
