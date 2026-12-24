"""recrop.py : regrade clips that showed people or modern traces (second look, 2026-12-24). slug, id, in-point, crop x,y,w, length"""
import subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
L=[('habasha','236926',0,(0,.13,1)),('tariq','161125',2,(.57,.3,.43)),('dakhil','200495',2,(0,.3,.5)),('dakhil','369259',1,(.22,.505,.49)),('qutayba','326281',1,(.1,0,.5)),('qutayba','205455',0,(.05,0,.5)),('qutayba','148182',0,(.4,.1,.6)),('qutayba','7418',0,(0,0,.65)),('zengi','22903',1,(.25,.02,.48)),('nuraldin','136748',13,None),('nuraldin','86227',5,(0,.42,.58)),('qutayba','157062',10.2,(.2,0,.6))]
g="eq=saturation=0.88:contrast=1.04,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,vignette=PI/5"
def f(a):
    s,i,ss,c=a; o=f'/home/user/OpenMontage/projects/{s}-doc/hf/assets/video/p{i}.mp4'; src=f'pool/assets/pixabay/{i}.mp4'
    d=22 if i=='205455' else 13
    cr=f"crop=iw*{c[2]}:iw*{c[2]}*9/16:iw*{c[0]}:min(ih*{c[1]}\\,ih-iw*{c[2]}*9/16)," if c else ''
    subprocess.run(['ffmpeg','-y','-nostdin','-v','error','-ss',str(ss),'-i',src,'-t',str(d),'-an','-vf',f'fps=30,{cr}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{g}','-threads','2','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',o+'.tmp.mp4'],check=True)
    if os.path.islink(o): raise SystemExit('link '+o)
    os.replace(o+'.tmp.mp4',o)
if __name__=='__main__':
    with T(3) as e: list(e.map(f,L))
