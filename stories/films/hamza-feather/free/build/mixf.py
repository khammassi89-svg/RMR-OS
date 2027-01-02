import subprocess,numpy as np
from tl import T as E,V,start,DUR
SR=48000; t,T=start(); N=int(T*SR); H="../hamza/"; K=[e[0] for e in E]; fin=dict(t); end=lambda i:t[i]+DUR[i]
db=lambda x:10**(x/20)
def load(f,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",H+f,"-af",af,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def rms(x): m=np.abs(x).max(1); g=x[m>db(-42)]; return np.sqrt((g**2).mean()) if len(g) else 1e-3
def put(b,x,at): a=int(at*SR); n=min(len(x),N-a); b[a:a+n]+=x[:n]
VO=np.zeros((N,2),np.float32); FX=VO.copy(); BED=VO.copy(); mask=np.zeros(N,np.float32)
NAR="highpass=f=60,equalizer=f=140:t=q:w=1:g=2,aecho=0.9:0.25:47|83|131|197:0.22|0.17|0.12|0.08,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160"
CHR="highpass=f=80,aecho=0.9:0.2:31|67:0.14|0.08,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=140"
for s,o,k,a,b,_ in V:
    full=load(f"voice/t/{k}.wav"); full=full[int(a*SR):int(b*SR) if b else None]; r=int(.03*SR); full[:r]*=np.linspace(0,1,r)[:,None]; full[-r:]*=np.linspace(1,0,r)[:,None]
    p=subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af",(CHR if k in("02","05","08","09","15","22") else NAR)+",apad=pad_dur=0.6","-f","f32le","-"],input=full.tobytes(),capture_output=True,check=True).stdout
    x=np.frombuffer(p,np.float32).reshape(-1,2).copy(); x*=db({"15":-15,"05":-18,"08":-18}.get(k,-17))/rms(x); put(VO,x,t[s]+o); mask[int((t[s]+o-.15)*SR):int((t[s]+o+len(x)/SR-.4)*SR)]=1
def bed(n,a,b,g,off=0,fi=1.,fo=1.,lp=None):
    A,B=t[a],end(b); x=load(f"sfx/{n}.mp3",f"lowpass=f={lp}" if lp else "anull")[int(off*SR):]; m=int((B-A)*SR); f=int(1.5*SR)
    y=x.copy()
    while len(x)<m: r=np.linspace(0,1,f)[:,None]; x=np.r_[x[:-f],x[-f:]*np.sqrt(1-r)+y[:f]*np.sqrt(r),y[f:]]
    x=x[:m]*db(g)/rms(x[:m]); q=np.ones(m); i,j=int(fi*SR),int(fo*SR); q[:i]*=np.linspace(0,1,i); q[-j:]*=np.linspace(1,0,j); put(BED,x*q[:,None].astype(np.float32),A)
def hit(n,s,o,g,ss=0,d=None,lp=None,fo=.4,fi=.01):
    x=load(f"sfx/{n}.mp3",f"lowpass=f={lp}" if lp else "anull")[int(ss*SR):int((ss+d)*SR) if d else None]; x=x*db(g)/max(np.abs(x).max(),1e-4); j=min(int(fo*SR),len(x)); i=int(fi*SR); x[-j:]*=np.linspace(1,0,j)[:,None].astype(np.float32); x[:i]*=np.linspace(0,1,i)[:,None].astype(np.float32); put(FX,x,t[s]+o)
bed("wind_canyon","t0","a2",-33,fi=2.5); hit("unsheathe","a1",6.4,-16); hit("rope","a2",.8,-18); hit("leather","a2",.3,-26,2,5)
bed("wind_dark","tt","tt",-30,20); hit("unsheathe","tt",.5,-17); hit("thunder","tt",.3,-16)
bed("wind_canyon","b1","b5",-38,10); bed("market","b1","b3",-38,lp=2600,fo=2); hit("steps_sand","b2",.3,-17,0,15.8,fo=.8,fi=.3); hit("leather","b2",.5,-25,6,15,fo=.8)
bed("market","b3","b4",-31,30,lp=3200,fo=2); hit("steps_sand","b3",.3,-22,3,2); hit("leather","b4",.5,-20,3,2.5)
bed("wind_canyon","m1","m2",-35,20); hit("steps_sand","m1",.3,-17,0,3.6); hit("steps_sand","m2",0,-15,4,11,fo=1); hit("leather","m2",0,-22,1,11,fo=1)
hit("wood_snap","c1",.5,-24,0,1.2,lp=900); hit("leather","c1",1.0,-18,4,4); bed("wind_dark","c1","c3",-40,30); bed("campfire","c2","c2",-38,20,lp=5000); hit("steps_sand","c2",.2,-27,1,4,lp=2500); hit("leather","c3",3,-25,7,3)
bed("market","d1","d4",-32,20); bed("leather","d1","d3",-38); hit("clash","d2",.4,-27,0,1); hit("steps_sand","d3",0,-22,8,3); bed("wind_canyon","d4","d5",-40); hit("leather","d4",.4,-20,1,1.5)
bed("market","d5","d5",-36,45,lp=3000); hit("shield_drop","d5",7.0,-30,1,1.6); hit("steps_sand","d5",3,-25,9,4)
bed("campfire","e0","e0",-37,40,lp=5000); hit("leather","e0",.5,-15,8,7,fo=1); hit("rope","e0",8.6,-19,0,3)
bed("wind_dark","e1","e2",-32,40); hit("steps_sand","e1",0,-21,2,8.4,lp=1900,fo=.6); hit("steps_sand","e2",0,-20,5,11.8,lp=1900,fo=.8); bed("leather","e1","e2",-36,8)
bed("wind_canyon","e3","e3",-35,15); hit("rope","e3",.8,-13); hit("rope","e3",6.4,-15,1,3.6); hit("leather","e3",4,-22,3,3)
bed("campfire","e4","e4",-27,5); bed("wind_dark","e4","e4",-36,60); bed("flag","e4","e4",-42,10)
bed("wind_strong","f1","f3",-33,5); hit("horse_pass","f2",0,-29,2,8,lp=900); bed("flag","f1","f3",-39,20); bed("leather","f3","f3",-33); hit("clash","f3",12.3,-30,3,1)
bed("wind_canyon","g1","g3",-34,5,fi=.3); hit("steps_sand","g1",9.0,-15,3,10,fo=1); hit("leather","g1",9.5,-22,1,9,fo=1)
hit("unsheathe","g1",19.2,-13); hit("clash","g2",2.0,-13,7,1.4); hit("water","g2",2.5,-15,0,2.6); hit("shield_drop","g3",.1,-13,0,2.4)
bed("wind_canyon","h1","h6",-34,25); hit("steps_sand","h1",0,-16,4,7.8,fo=1); hit("leather","h1",0,-24,6,8); hit("unsheathe","h5",.3,-14); hit("unsheathe","h5",1.9,-16); hit("unsheathe","h5",4.1,-15)
hit("clash","h5",9.5,-13,2,1.3); hit("shield_hit","h6",7.1,-10,1,1); hit("shield_drop","h6",7.4,-14,3,1.2)
bed("wind_strong","i1","i3",-26,60,fi=.8,fo=.25); bed("battle","i1","i3",-30,8,fi=5,fo=.15); hit("unsheathe","i1",.6,-15); hit("thunder","i1",3.0,-11,0,6,fi=.3); hit("charge","i1",3.6,-9,0,5.3,fi=2.,fo=.1); hit("horse_pass","i2",.3,-12,2,5)
hit("charge","i3",0,-14,1,7,fo=.8); hit("clash","i3",1.2,-15,4,1); hit("shield_hit","i3",3.4,-14,1,1); hit("steps_sand","i3",0,-12,10,7); hit("clash","i3",6.1,-15,7,1.2)
hit("wood_snap","i4",0,-4); hit("shield_hit","i4",0,-6,1,.9); hit("shield_drop","i4",.8,-20,3,2); bed("wind_dark","i4","i4",-31,80,fi=2.2)
bed("wind_dark","j1","j1",-33,120); hit("steps_sand","j1",1.4,-22,8,1.5); hit("shield_drop","j1",5.2,-27,0,2,lp=2000)
bed("wind_canyon","j2","k3",-36,8); bed("flag","j2","k1",-37,5); hit("leather","j2",.8,-19,2,5); hit("shield_drop","j3",10.5,-15,1,2.2); hit("leather","j3",10.5,-18,5,2); hit("steps_sand","j3",2,-21,1,5)
hit("rope","k1",.5,-16); hit("rope","k1",7.2,-20,2,2); hit("rope","k3",5.6,-19,0,3)
bed("wind_strong","k4","k4",-32,30,fi=1.5); hit("shield_drop","k4",4.8,-14,0,1.2,lp=300); hit("rope","k4",9.2,-22,1,3); bed("wind_dark","k5","k5",-31,20,fo=2.5); hit("steps_sand","k5",0,-20,9,3.5,fo=1.5); hit("thunder","k5",3.2,-16,0,3,fo=2)
bed("wind_dark","l1","l1",-35,100,fo=3.5)
c=np.cumsum(np.r_[0,mask]); w=int(.3*SR); i=np.arange(N); sm=(c[np.minimum(i+w//2,N)]-c[np.maximum(i-w//2,0)])/w
BED*=(1-(1-db(-4))*sm)[:,None].astype(np.float32); FX*=(1-(1-db(-3))*sm)[:,None].astype(np.float32)
M=VO+BED*db(4)+FX
for a,b in ((t["ha"],end("ha")),(t["l2"],T)): M[int(a*SR):int(b*SR)+SR]=0
M=np.tanh(M*.98); subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le","mix.wav"],input=M.astype(np.float32).tobytes(),check=True)
print(subprocess.run(["ffmpeg","-v","info","-i","mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-420:])
