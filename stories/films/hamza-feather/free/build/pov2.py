# free first-person shot: python3 pov2.py shotid ...   (one still, its depth map, no paid model)
import cv2,numpy as np,subprocess,sys,zlib
from math import sin,cos,pi
from tl import T
cv2.setNumThreads(1); W,H,F=1920,1080,24
S={e[0]:e for e in T}; ss=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); nx,ny=xx/W,yy/H
up=lambda a,k=cv2.INTER_LANCZOS4: cv2.resize(a,(W,H),interpolation=k)
vg=np.clip(1.12-.5*(((xx-960)/1100)**2+((yy-540)/760)**2),.3,1)[...,None]; dustc=np.array([78,140,196],np.float32)
def run(sid,still=None):
    _,_,src,sec,p=S[sid]; rng=np.random.default_rng(zlib.crc32(sid.encode())); N=round(sec*F)
    im=up(cv2.imread(src+".png")).astype(np.float32); im+= .45*(im-cv2.GaussianBlur(im,(0,0),2.2)); im=np.clip(im,0,255); d=cv2.GaussianBlur(up(cv2.imread(f"d_{src}.png",0),cv2.INTER_CUBIC).astype(np.float32)/255,(0,0),7)
    if p.get("flat"): d=cv2.GaussianBlur(d,(0,0),70)*.5+.2
    layer=p.get("layer")
    if layer:
        m=cv2.imread(f"m_{src}.png",0); k,l,st,ce=cv2.connectedComponentsWithStats((m>0).astype(np.uint8))
        for c in range(1,k):
            x,y,ww,hh,ar=st[c]
            if y+hh<700 or ar<6000 or (src=="p2" and (x<40 or x>850)): m[l==c]=0
        small=cv2.resize(cv2.imread(src+".png"),(640,360)); big=cv2.resize(cv2.dilate(m,np.ones((19,19),np.uint8)),(640,360),interpolation=cv2.INTER_NEAREST)
        b=up(cv2.inpaint(small,big,7,cv2.INPAINT_TELEA),cv2.INTER_CUBIC).astype(np.float32); a0=up(cv2.GaussianBlur(cv2.dilate(m,np.ones((13,13),np.uint8)),(9,9),0),cv2.INTER_CUBIC).astype(np.float32)[...,None]/255
        bg=im*(1-a0)+b*a0; al=cv2.GaussianBlur(up(cv2.erode(m,np.ones((3,3),np.uint8)),cv2.INTER_CUBIC),(5,5),0).astype(np.float32)/255
        d=cv2.GaussianBlur(cv2.inpaint(cv2.resize((d*255).astype(np.uint8),(640,360)),big,7,cv2.INPAINT_TELEA),(0,0),4); d=up(d,cv2.INTER_CUBIC).astype(np.float32)/255
    else: bg=im
    def noise():
        o=np.zeros((H//2,W),np.float32)
        for s,g in((5,1),(10,.6),(20,.35),(40,.2),(90,.1)): o+=g*cv2.resize(rng.random((s,s*3)).astype(np.float32),(W,H//2),interpolation=cv2.INTER_CUBIC)
        return cv2.resize((o-o.min())/(o.max()-o.min()),(W*2,H))
    n1,n2=noise(),noise()
    def dust(t,amt):
        a=int(t*130)%W; b=int(W-1-(t*80)%W); return np.clip((n1[:,a:a+W]*.55+n2[:,b:b+W]*.45-(.72-amt*.72))*2.6,0,1)[...,None]
    win=[(q,np.exp(-.5*(((nx-q["c"][0])/q["r"][0]*1.6)**2+((ny-q["c"][1])/q["r"][1]*1.6)**2))) for q in p.get("w",[])]
    glow=[(q,np.exp(-.5*(((nx-q["c"][0])/q["r"]*1.6)**2+((ny-q["c"][1])*H/W/q["r"]*1.6)**2))[...,None]) for q in p.get("g",[])]
    if "mouth" in p:
        r=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"../hamza/voice/t/{p['mouth']}.wav","-ac","1","-ar","24000","-f","f32le","-"],capture_output=True).stdout,np.float32); e=np.sqrt(np.array([(r[i:i+1000]**2).mean() for i in range(0,len(r),1000)])); e=np.clip(e/np.percentile(e,92),0,1)**.7
        env=np.zeros(N+9); k=int(p["mo"]*F); env[k:k+len(e)]=e[:len(env)-k]; env=np.convolve(env,[.25,.5,.25],"same")
        # jaw: everything below the lip line moves down, strongest at the chin
        LX=np.array([440,462,500,530,556,600])*1.5; LY=np.array([292,302,327,337,338,338])*1.5
    P=rng.random((80,4)); z0,z1=p.get("z",(1.04,1.15)); cx,cy=[a*b for a,b in zip(p.get("c",(.5,.5)),(W,H))]; pw=p.get("walk"); dz=p.get("dizzy",0); sh=p.get("shake",0); br0=p.get("bright",1.2)
    fl=np.interp(np.arange(N),np.arange(0,N+3,3),rng.normal(0,1,len(np.arange(0,N+3,3))))
    enc=None if still is not None else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p","-threads","1",f"v/{sid}.mp4"],stdin=subprocess.PIPE)
    for q in (range(N) if still is None else [int(N*still)]):
        t=q/F; u=q/max(N-1,1); hx=9*sin(t*1.3)+4*sin(t*3.1+1); hy=8*sin(t*2.1)+3*sin(t*4.7); roll=.35*sin(t*1.1); g=0
        if pw: g=2*pi*t/pw*(1 if pw>1.2 else 1); hx+=13*sin(g/2); hy+=12*sin(g); roll+=.7*sin(g/2)
        if dz: roll+=dz*2.6*sin(t*.9); hx+=dz*22*sin(t*.7)
        if sh: a=sh*(7+5*sin(t*2)); hx+=a*sin(t*41+1); hy+=a*sin(t*53)
        e=u if pw else .5*u+.5*ss(u); z=z0+(z1-z0)*e; r=roll*pi/180; X0=xx-960;Y0=yy-540
        xr=X0*cos(r)+Y0*sin(r)+960; yr=-X0*sin(r)+Y0*cos(r)+540; zz=1.03+(z-1)*(.55+.55*d); par=.35+1.0*d
        X=(xr-cx)/zz+cx-hx*par; Y=(yr-cy)/zz+cy-hy*par
        for k,wn in win:
            ax,ay=k["a"]; f=2*pi*k["f"]*t+k["ph"]
            if k["k"]=="fire": X+=wn*ax*(np.sin(yy/23+t*11)+.6*np.sin(yy/11+t*17)); Y+=wn*(6+4*sin(t*9))*np.sin(yy/40+t*13)
            else: X-=wn*ax*sin(f*.9+.5); Y-=wn*ay*sin(f)
        if p.get("heat"): hz=np.clip((ny-.42)/.15,0,1)*np.clip((1.05-ny)/.5,0,1); X+=hz*3.2*np.sin(yy/9+t*5)*np.sin(xx/70+t*1.7); Y+=hz*2.2*np.sin(xx/31-t*4)
        if "mouth" in p:
            s=Y-np.interp(X,LX,LY).astype(np.float32); D0=16*env[q]*np.exp(-.5*((X-766)/40)**2); DD=D0*np.clip((170-s)/110,0,1); gap=np.clip(s/1.5,0,1)*np.clip((DD-s)/2.5,0,1)*(s>0); Y-=np.where(s>0,np.minimum(DD,s),0)
        R=cv2.remap(bg,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        if "mouth" in p: R=R*(1-gap[...,None])+np.array([16,12,30],np.float32)*gap[...,None]
        if layer:
            by=10+8*sin(t*2.1-.6)+p.get("rise",0)*(1-ss(t/2.2)); bx=6*sin(t*1.2); ro=.7*sin(t*1.4); sc=1.06+.02*u
            if pw: bx+=-10*sin(g/2); by+=12*sin(g+.8); ro-=1.0*sin(g/2)
            if sh: bx+=sh*6*sin(t*37)
            M=cv2.getRotationMatrix2D((960,1080),ro,sc); M[0,2]+=bx; M[1,2]+=by
            A=cv2.warpAffine(al,M,(W,H))[...,None]; I=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
            for k,wn in win:
                if k["k"]=="fire":
                    ax=k["a"][0]; I=cv2.remap(np.dstack([I,A[...,0]*255]),xx+wn*ax*(np.sin(yy/23+t*11)+.6*np.sin(yy/11+t*17)),yy+wn*5*np.sin(yy/40+t*13),cv2.INTER_LINEAR); A=I[...,3:]/255; I=I[...,:3]
            R=R*(1-A)+I*A
        for k,wn in glow: R*=1+wn*k["a"]*(fl[q]+.5*sin(t*9))
        amt=p.get("dust",.08)+(.95*(1-ss(t/4)) if p.get("clear") else 0)
        D=dust(t*(2 if sh>.5 else 1),amt); R=R*(1-D*.7)+dustc*(.75+.35*n1[:,:W,None])*D*.7*(.45 if br0>1.4 else 1)
        em=p.get("embers")
        for px,py,ps,pv in P:
            if em: x=(px*.3+.36)*W+30*sin(t*2+ps*9); y=(1-((t*(.1+.2*pv)+py)%1))*H*.95; c=(60,150,255)
            else: x=(px*W+t*(40+150*pv)*(2.4 if sh>.5 else 1))%W; y=(py*H+22*sin(t*2+ps*9)-t*20*ps)%H; c=(120,185,235)
            if ps>.25: cv2.circle(R,(int(x),int(y)),1+int(2.3*ps),c,-1,cv2.LINE_AA)
        if dz: o=int(dz*16*sin(t*1.7)); R=.62*R+.38*np.roll(R,o,1)
        R=R*vg*br0*(1-p.get("dark",0)*ss(u*1.2))
        lid=0
        for b in p.get("blink",()): lid=max(lid,1-abs(t-b)/.12)
        if "lidin" in p: lid=max(lid,1-ss(t/p["lidin"]))
        if "lidout" in p: lid=max(lid,ss((t-(sec-p["lidout"]-.15))/p["lidout"]))
        if lid>0: R*=np.clip(((1-lid)*900*np.sqrt(np.clip(1-((xx-960)/1500)**2,0,1))-np.abs(yy-540))/70,0,1)[...,None]
        o=np.clip(R,0,255).astype(np.uint8)
        if enc: enc.stdin.write(o.tobytes())
        else: return o
    enc.stdin.close(); enc.wait(); print(sid,N)
if __name__=="__main__":
    if sys.argv[1]=="still":
        for s in sys.argv[3:]: cv2.imwrite(f"f/{s}.jpg",cv2.resize(run(s,float(sys.argv[2])),(640,360)))
    else:
        for s in sys.argv[1:]: run(s)
