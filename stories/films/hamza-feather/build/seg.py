import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from edl import *
FPS=24
def n(e): return round((e[3]-e[2])*e[4]*FPS)
def start():
    t={};k=0
    for e in E: t[e[0]]=k/FPS; k+=n(e)
    return t,k/FPS
def go(e):
    i,src,a,b,sl,fi,fo=e; N=n(e); D=N/FPS; out=f"seg/{i}.mp4"
    if src=="black": inp=["-f","lavfi","-i",f"color=c=0x07090b:s=1920x1080:r=24:d={D+1}"]; vf=[]
    else:
        inp=["-ss",str(a),"-i",src]; vf=[f"setpts={sl}*(PTS-STARTPTS)","fps=24"]
        if src.startswith("vid"):
            x,y,w=CROP.get(i,(0.012,0.012,.976))
            vf+=["hqdn3d=1.2:1.2:3:3","crop=864:486:0:5",f"crop=iw*{w}:ih*{w}:iw*{x}:ih*{y}","scale=1920:1080:flags=lanczos","unsharp=7:7:0.55:5:5:0.0","cas=0.35"]
        vf+=["eq=contrast=1.03:saturation=0.94"]
    vf+=["setsar=1","format=yuv420p"]
    if fi: vf.append(f"fade=t=in:st=0:d={fi}")
    if fo: vf.append(f"fade=t=out:st={D-fo}:d={fo}")
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-vf",",".join(vf),"-frames:v",str(N),"-an","-c:v","libx264","-preset","veryfast","-crf","14","-threads","2",out],check=True,stdin=subprocess.DEVNULL)
    f=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",out]).split(b",")[0])
    if f!=N: print("SHORT",i,f,N)
if __name__=="__main__":
    import os; os.makedirs("seg",exist_ok=True)
    only=set(sys.argv[1:]); L=[e for e in E if not only or e[0] in only]
    with ThreadPoolExecutor(4) as p: list(p.map(go,L))
    t,T=start(); print("total",T)
    from tts import dur
    prev=0
    for k,(s,o) in V.items():
        a=t[s]+o; d=dur(f"voice/t/{k}.wav"); print(k,round(a,1),round(a+d,1),"gap",round(a-prev,2)); prev=a+d
