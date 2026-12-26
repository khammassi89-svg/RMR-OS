"""python recite_check.py clip src.mp3 [thr] : where the clip's verse part lies in the source, and the source words around both cuts"""
import numpy as np,subprocess,sys
from faster_whisper import WhisperModel
r=lambda c,t:np.frombuffer(subprocess.run(c.split(),capture_output=True).stdout,t).astype(np.float64)/32768
clip,src=sys.argv[1:3];SR=4000
c=r(f"ffmpeg -v error -i {clip} -ac 1 -ar {SR} -f s16le -",np.int16);s=r(f"ffmpeg -v error -i {src} -ac 1 -ar {SR} -f s16le -",np.int16)
e=[20*np.log10(np.sqrt(np.mean(c[k*400:(k+1)*400]**2))+1e-6) for k in range(len(c)//400)]
z=[-1]+[k for k,v in enumerate(e) if v<-60]+[len(e)]; a,b=max(zip(z,z[1:]),key=lambda x:x[1]-x[0]);a,b=a/10+.1,b/10
n=1<<int(np.ceil(np.log2(len(s)+SR*2)));S=np.fft.rfft(s,n);cs=np.cumsum(np.r_[0,s*s]);O=[]
for q in(.3,.5,.7):
    t=a+(b-a)*q-.7;k=c[int(t*SR):int((t+1.4)*SR)];x=np.fft.irfft(S*np.conj(np.fft.rfft(k,n)),n)[:len(s)-len(k)]
    x=np.abs(x)/np.sqrt((cs[len(k):len(k)+len(x)]-cs[:len(x)]+1e-3)*np.sum(k*k));i=int(np.argmax(x));O.append((round(i/SR-t,2),round(float(x[i]),2)))
o=O[1][0];print(clip,f"content {a:.1f}-{b:.1f}  source {a+o:.2f}-{b+o:.2f}",O)
m=WhisperModel('small',compute_type='int8',cpu_threads=4)
for name,t0,t1 in(("START",a+o-6,a+o+7),("END",b+o-8,b+o+7)):
    t0=max(0,t0);subprocess.run(f"ffmpeg -v error -y -ss {t0} -t {t1-t0} -i {src} -ac 1 -ar 16000 /tmp/rc.wav".split())
    print(' ',name,' '.join(f"{w.word.strip()}:{t0+w.start:.1f}-{t0+w.end:.1f}" for g in m.transcribe('/tmp/rc.wav',language='ar',word_timestamps=True)[0] for w in g.words))
