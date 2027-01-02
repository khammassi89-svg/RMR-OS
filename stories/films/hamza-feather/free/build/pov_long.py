import cv2,numpy as np,subprocess,sys
from math import sin,cos,pi
W,H,F=1920,1080,24; i=int(sys.argv[1]); DUR={1:6.5,2:9.0,3:10.0,4:7.0}[i]; N=int(DUR*F)
up=lambda a,inter=cv2.INTER_LANCZOS4: cv2.resize(a,(W,H),interpolation=inter)
im=up(cv2.imread(f"i{i}.png")).astype(np.float32); bg=up(cv2.imread(f"b{i}.png")).astype(np.float32); d=up(cv2.imread(f"d{i}.png",0),cv2.INTER_CUBIC).astype(np.float32)/255
f=cv2.imread(f"m{i}.png",0); k,l,st,_=cv2.connectedComponentsWithStats((f>0).astype(np.uint8))
for c in range(1,k):
    if st[c,4]<9000 and not(i==2): f[l==c]=0
f=cv2.erode(f,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(up(f,cv2.INTER_CUBIC),(5,5),0).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
L=[]  # fg parts
if i==2: L=[a*(xx<960),a*(xx>=960)]
elif i==3: L=[a*(yy>=574),a*(yy<574)]
else: L=[a]
rng=np.random.default_rng(i)
def noise():
    o=np.zeros((H,W*2),np.float32)
    for s,g in((5,1),(10,.6),(20,.35),(40,.2),(90,.1)): o+=g*cv2.resize(rng.random((s,s*3)).astype(np.float32),(W*2,H),interpolation=cv2.INTER_CUBIC)
    return (o-o.min())/(o.max()-o.min())
n1,n2=noise(),noise(); dustc=np.array([78,140,196],np.float32)
def dust(t,amt):
    x1=int(t*150)%W; x2=int(W-1-(t*90)%W); m=n1[:,x1:x1+W]*.55+n2[:,x2:x2+W]*.45; return np.clip((m-(.72-amt*.72))*2.6,0,1)
P=rng.random((70,4)); enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p","-threads","1",f"v{i}.mp4"],stdin=subprocess.PIPE)
ss=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0),1))
vg=np.clip(1.12-.55*(((xx-960)/1100)**2+((yy-540)/760)**2),0.25,1)[...,None]
def part(alpha,dx,dy,rot,sc,cx,cy):
    M=cv2.getRotationMatrix2D((cx,cy),rot,sc); M[0,2]+=dx; M[1,2]+=dy
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(alpha,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
for q in range(N):
    t=q/F; u=t/DUR
    # head motion: slow drift + breathing + step
    hx=9*sin(t*1.3)+4*sin(t*3.1+1); hy=8*sin(t*2.1)+3*sin(t*4.7); roll=.35*sin(t*1.1); z=1.06; sh=0
    if i==1: g=2*pi*t/1.55; hx+=16*sin(g/2); hy+=15*sin(g); roll+=.9*sin(g/2); z=1.07+.07*u
    if i==2: z=1.06+.03*u; hy+=-26*ss((t-5.0)/2); sh=max(0,(t-5.2)/3.6)*13
    if i==3: hy+=26*(1-ss(t/2)); roll+=3*(1-ss(t/2.2)); z=1.10-.03*u
    if i==4: hy+=-70*(1-ss((t-.4)/2.4)); z=1.10+.04*u
    hx+=sh*sin(t*41+1)*.7; hy+=sh*sin(t*53)
    par=.35+1.1*d; X=(xx-960)/(1+(z-1)*(.6+d))+960-hx*par; Y=(yy-540)/(1+(z-1)*(.6+d))+540-hy*par
    if i==2:
        gr=1+.34*ss(t/8.5)+.0*t; cl=np.clip((590-yy)/120,0,1); X=X*(1-cl)+cl*((X-250)/gr+250); Y=Y*(1-cl)+cl*((Y-560)/gr+560)
        X+=cl*7*np.sin(yy/47+t*2.2)*np.sin(xx/90-t*1.7); Y+=cl*8*np.sin(xx/61-t*2.6)
    R=cv2.remap(bg,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    amt={1:.16,2:.10+.95*ss((t-4.8)/3.6),3:.22+.8*(1-ss(t/1.9)),4:-.05}[i]; D=dust(t*({2:2.6}.get(i,1)),amt)[...,None]
    back=.75; R=R*(1-D*back)+dustc*(.75+.35*n1[:,:W,None])*D*back
    br=sin(t*2.1-.6)
    for j,al in enumerate(L):
        if i==1: g=2*pi*t/1.55; p=part(al,-10*sin(g/2)+5*sin(t*2),12*sin(g+.8)+10,-1.1*sin(g/2),1.06,960,1080)
        elif i==2 and j==0: r=ss((t-4.8)/1.2); p=part(al,10*sin(t*1.7)+sh*sin(t*47),14+8*br+10*r+sh*sin(t*39),3*r+.8*sin(t*1.4),1.05+.42*r,120,1080)
        elif i==2: r=ss((t-5.1)/1.1); p=part(al,-8*sin(t*1.9)+sh*sin(t*44+2),14+9*br+30*r,-.9*sin(t*1.2)-7*r,1.05,1700,1080)
        elif i==3 and j==0: p=part(al,2.5*sin(t*23)+6*sin(t*1.5),14+7*br+2*sin(t*29),.8*sin(t*1.3),1.06,960,1080)
        elif i==3: p=part(al,95*sin(t*1.25),-120+150*u+16*sin(t*2.5),13*sin(t*1.25+.7),1.0+.05*u,960,430)
        else: p=part(al,3*sin(t*19)*(t>3)+7*sin(t*1.2),60*(1-ss(t/2.4))+12+8*br,.7*sin(t*1.5),1.06,960,1080)
        A=p[1][...,None]; R=R*(1-A)+p[0]*A
    if i in(2,3): D2=dust(t*3+5,max(0,amt-.42))[...,None]; R=R*(1-.92*D2)+dustc*(.8+.3*n2[:,:W,None])*D2*.92
    for px,py,ps,pv in P:
        X0=(px*W+t*(60+260*pv)*(2.4 if i==2 else 1))%W; Y0=(py*H+22*sin(t*2+ps*9)-t*20*ps)%H; cv2.circle(R,(int(X0),int(Y0)),1+int(2.6*ps),(120,185,235),-1,cv2.LINE_AA)
    R=R*vg*{4:1.35,2:1.25}.get(i,1.2)
    # eyelids
    lid=0
    if i==1: lid=1-ss(t/1.1) if t<1.1 else (max(0,1-abs(t-4.1)/.11))
    if i==3: lid=1-ss((t-.2)/.9) if t<1.1 else max(0,1-abs(t-1.5)/.13)
    if i==4: lid=max(max(0,1-abs(t-2.9)/.12),ss((t-5.5)/1.2))
    if lid>0:
        e=(1-lid)*900; c=((xx-960)/1500)**2; edge=e*np.sqrt(np.clip(1-c,0,1)); R*=np.clip((edge-np.abs(yy-540))/70+.0,0,1)[...,None]
    enc.stdin.write(np.clip(R,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
