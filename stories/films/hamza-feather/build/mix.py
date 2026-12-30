import subprocess,numpy as np
from edl import *; from seg import start
SR=48000; t,T=start(); N=int(T*SR)
def end(i):
    k=[e[0] for e in E]; j=k.index(i); return t[k[j+1]] if j+1<len(k) else T
def load(f,af="anull"):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af",af,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
db=lambda x:10**(x/20)
def rms(x):
    m=np.abs(x).max(1); g=x[m>db(-42)]; return np.sqrt((g**2).mean()) if len(g) else 1e-3
def put(bus,x,at,g=1):
    a=int(at*SR); 
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a); bus[a:a+n]+=x[:n]*g
VO=np.zeros((N,2),np.float32); FX=VO.copy(); BED=VO.copy()
NAR="highpass=f=60,equalizer=f=140:t=q:w=1:g=2,aecho=0.9:0.25:47|83|131|197:0.22|0.17|0.12|0.08,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160"
CHR="highpass=f=80,aecho=0.9:0.2:31|67:0.14|0.08,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=140"
who={"02","05","08","09","15","22"}; mask=np.zeros(N,np.float32)
for k,(s,o) in V.items():
    x=load(f"voice/t/{k}.wav",(CHR if k in who else NAR)+",apad=pad_dur=0.6"); x*=db({"15":-15,"05":-18,"08":-18}.get(k,-17))/rms(x)
    a=t[s]+o; put(VO,x,a); mask[int((a-.15)*SR):int((a+len(x)/SR-.4)*SR)]=1
def bed(name,a,b,g,off=0,fi=1.0,fo=1.0,lp=None):
    A,B=t[a],end(b); x=load(f"sfx/{name}.mp3",f"lowpass=f={lp}" if lp else "anull"); x=x[int(off*SR):]
    n=int((B-A)*SR); f=int(1.5*SR)
    while len(x)<n:
        y=x.copy(); r=np.linspace(0,1,f)[:,None]; x=np.r_[x[:-f],x[-f:]*np.sqrt(1-r)+y[:f]*np.sqrt(r),y[f:]]
    x=x[:n]*db(g)/rms(x[:n]); q=np.ones(n)
    i,j=int(fi*SR),int(fo*SR); q[:i]*=np.linspace(0,1,i); q[-j:]*=np.linspace(1,0,j); put(BED,x*q[:,None].astype(np.float32),A)
def hit(name,s,o,g,ss=0,d=None,lp=None,fo=.4):
    x=load(f"sfx/{name}.mp3",f"lowpass=f={lp}" if lp else "anull"); x=x[int(ss*SR):int((ss+d)*SR) if d else None]
    x=x*db(g)/max(np.abs(x).max(),1e-4); j=min(int(fo*SR),len(x)); x[-j:]*=np.linspace(1,0,j)[:,None].astype(np.float32); i=int(.01*SR); x[:i]*=np.linspace(0,1,i)[:,None]; put(FX,x,t[s]+o)
bed("wind_canyon","t0","u3",-33,fi=2.5); bed("flag","u1","u3",-42); bed("wind_dark","tt","tt",-30,20)
hit("unsheathe","a1",4.6,-15); hit("unsheathe","tt",.5,-17); hit("thunder","tt",.3,-16)
bed("wind_canyon","b1","b5",-39,10); bed("market","b1","b5",-40,lp=2600,fo=.8)
bed("wind_canyon","m1","m4",-37,20); hit("steps_sand","m1",0,-20,0,2.6); hit("steps_sand","m3",.1,-20,5,3.2); hit("shield_hit","m4",.75,-22,0,.8,lp=500); hit("leather","m4",1.4,-26,3,3)
bed("market","d1","d4",-31,20); bed("leather","d1","d4",-38); hit("clash","d2",.4,-27,0,1); hit("steps_sand","d3",0,-22,8,3)
bed("market","j1","j4",-40,45,lp=2200); bed("wind_canyon","j1","j4",-42)
bed("wind_dark","e1","e3",-34,40); bed("leather","e1","e3",-40,8); hit("steps_sand","e1",0,-27,2,10,lp=1800)
bed("campfire","n1","n4",-32,5); bed("wind_dark","n1","n4",-38,60); hit("rope","n3",.2,-17); hit("rope","n3",2.2,-22,2,1.2)
bed("wind_strong","f1","g4",-33,5); hit("horse_pass","f2",0,-29,2,8,lp=900); bed("flag","g1","g4",-39,20); bed("leather","g1","g4",-40)
bed("wind_canyon","s1","h3",-34,5,fi=.3); hit("steps_sand","s1",0,-13,3,1.9); hit("leather","s1",0,-20,1,2); hit("steps_sand","s4",0,-13,10,1.8); hit("charge","s4",.2,-24,0,3,lp=1500)
hit("unsheathe","h1",.2,-13); hit("clash","h1",2.6,-13,7,1.4); hit("water","h1",3.0,-15,0,2.6); hit("shield_drop","h3",.1,-13,0,2.4)
bed("wind_canyon","i1","i5",-34,25); hit("steps_sand","i1",0,-19,4,9.5); hit("leather","i1",0,-25,6,10); hit("unsheathe","i5",.3,-14); hit("unsheathe","i5",1.7,-16); hit("unsheathe","i5",3.0,-15)
bed("wind_canyon","q1","q5",-36,2); bed("wind_strong","q2","q3",-29,30,fi=1.2,fo=2.5); hit("shield_hit","q3",.02,-7,1,1); hit("wood_snap","q3",.05,-9); hit("clash","q3",0,-11,2,1.2); hit("thunder","q3",.1,-12); hit("shield_drop","q4",.1,-13,3,2.4)
bed("wind_strong","w1","k4",-26,60,fi=.5,fo=.25); bed("battle","w1","k4",-31,8,fi=2,fo=.2); hit("charge","w1",.2,-14,0,8); hit("thunder","w1",2.2,-10); hit("thunder","w2",0,-10,0,4)
hit("horse_pass","w3",-.6,-8,3,3.2); hit("shield_hit","k1",.3,-12,1,1); hit("wood_snap","k2",.35,-6); hit("clash","k2",.3,-13,4,1); hit("charge","k4",0,-13,1,3.6,fo=.8)
bed("wind_dark","k5","k5",-31,80,fi=.15); hit("unsheathe","k5",2.4,-20)
bed("wind_canyon","r0","j9",-37,8); bed("flag","r0","r1",-37,5); hit("steps_sand","r1",0,-21,1,4.2); hit("rope","r2",.4,-20); hit("rope","z3",.8,-18,0,3); hit("thunder","z3",.5,-17)
bed("wind_dark","l1","l1",-35,100,fo=3.5)
# duck beds under speech
e=np.convolve(mask,np.ones(int(.25*SR))/int(.25*SR),"same") if False else None
c=np.cumsum(np.r_[0,mask]); w=int(.3*SR); i=np.arange(N); sm=(c[np.minimum(i+w//2,N)]-c[np.maximum(i-w//2,0)])/w
BED*=(1-(1-db(-4))*sm)[:,None].astype(np.float32); FX*=(1-(1-db(-3))*sm)[:,None].astype(np.float32)
M=VO+BED*db(3)+FX
# complete silence on the hadith card and from the verse on
for a,b in ((t["ha"],end("ha")),(t["l2"],T)): M[int(a*SR):int(b*SR)]=0
M=np.tanh(M*.98)
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le","mix_raw.wav"],input=M.astype(np.float32).tobytes(),check=True)
VO.astype(np.float32).tofile("vo.f32")
subprocess.run(["ffmpeg","-v","info","-i","mix_raw.wav","-af","ebur128=peak=true","-f","null","-"],stderr=open("loud.txt","w"))
print("\n".join(open("loud.txt").read().splitlines()[-14:]))
