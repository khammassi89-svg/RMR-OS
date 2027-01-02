import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from tl import T
def go(e):
    i,k,src,sec,p=e; N=round(sec*24); D=N/24
    if k=="blk": inp=["-f","lavfi","-i",f"color=c=0x07090b:s=1920x1080:r=24:d={D+1}"]
    else: inp=["-i",{"i1":"old/v2.mp4","i4":"old/v3.mp4"}.get(i,f"v/{i}.mp4")]
    vf=["fps=24"]+(["eq=contrast=1.03:saturation=0.94"] if k=="par" else [])+["setsar=1","format=yuv420p"]
    if p.get("fi"): vf.append(f"fade=t=in:st=0:d={p['fi']}")
    if p.get("fo"): vf.append(f"fade=t=out:st={D-p['fo']}:d={p['fo']}")
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-vf",",".join(vf),"-frames:v",str(N),"-an","-c:v","libx264","-preset","veryfast","-crf","14","-threads","1",f"seg/{i}.mp4"],check=True,stdin=subprocess.DEVNULL)
    n=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",f"seg/{i}.mp4"]).split(b",")[0])
    if n!=N: print("SHORT",i,n,N)
o=set(sys.argv[1:])
with ThreadPoolExecutor(4) as p: list(p.map(go,[e for e in T if not o or e[0] in o]))
open("list.txt","w").write("".join(f"file 'seg/{e[0]}.mp4'\n" for e in T))
subprocess.run("ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy vis.mp4",shell=True,check=True); print("asm ok")
