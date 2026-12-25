"""seams.py <slug> [_tiktok] : QA of a spliced render: duration, frame jump at every joint vs the neighbours, loudness, magenta stub check."""
import json,subprocess,sys,numpy as np
s=sys.argv[1]; v=len(sys.argv)>2; f=f'/home/user/OpenMontage/projects/{s}-doc/renders/{s}{"_tiktok" if v else ""}.mp4'
S=json.load(open(f'/home/user/fix/{s}_v.segs.json')); T=sum(round(b*30)/30-round(a*30)/30 for _,a,b in S)
d=[float(x) for x in subprocess.run(['ffprobe','-v','error','-show_entries','stream=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.split()]
print(s,'v' if v else 'h','dur',d,'want',round(T,2))
t=0;out=[]
def fr(t0,n):
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,t0):.3f}','-i',f,'-frames:v',str(n),'-vf','scale=96:54','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,54,96,3).astype(float)
for (_,a,b) in S[:-1]:
    t+=round(b*30)/30-round(a*30)/30; x=fr(t-5/30,10); D=np.abs(np.diff(x,axis=0)).mean((1,2,3)); out.append((round(t,2),round(float(D[3:6].max()),1),round(float(np.median(D)),1)))
print('joints (t, max jump, usual):',out)
m=0
x=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=1,scale=16:9','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout; x=np.frombuffer(x,np.uint8).reshape(-1,9,16,3).astype(int); mg=(np.minimum(x[...,0],x[...,2])-x[...,1]>45).mean((1,2)); print('stub frames:',[i for i,k in enumerate(mg) if k>.25])
l=subprocess.run(['ffmpeg','-nostats','-i',f,'-vn','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(l[l.rindex('{'):]); print('I',j['input_i'],'TP',j['input_tp'])
