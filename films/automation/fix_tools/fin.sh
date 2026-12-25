# fin.sh <slug> <h|v>: audio -0.2 dB (video copied), QA of the changed part, frames sheet
s=$1; o=$([ $2 = v ] && echo _tiktok); D=/home/user/OpenMontage/projects/$s-doc; F=$D/renders/$s$o.up.mp4; P=/home/user/OpenMontage/.venv/bin/python
ffmpeg -v error -y -i $D/renders/$s$o.mp4 -c:v copy -af volume=-0.2dB -c:a aac -b:a 256k -movflags +faststart $F
(ffmpeg -nostats -i $F -vn -af loudnorm=print_format=json -f null - 2>&1 | grep -E 'input_(i|tp)' | tr -d '\n'; ffprobe -v error -show_entries format=duration,size -of csv=p=0 $F) &
$P - $s $o <<'Q'
import json,subprocess,sys,numpy as np
s=sys.argv[1]; F=f'/home/user/OpenMontage/projects/{s}-doc/renders/{s}{"_tiktok" if len(sys.argv)>2 else ""}.up.mp4'
f=json.load(open(f'/home/user/fix/{s}.fin.json')); q=[x for x in f['shots'] if x['key'].endswith('q')]; a,b,c,T=q[0]['start'],q[-1]['end'],f['cred'],f['total']
def rms(t,d):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-t',str(d),'-i',F,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
    return round(float(20*np.log10(np.sqrt((x**2).mean())+1e-6)),1)
print('rms before q',rms(a-.35,.3),'first .3s of q',rms(a,.3),'q end',rms(b-.3,.3),'cred before/after seam',rms(c-1,1.4),rms(c+1,1.4),'end',rms(T-3,2))
ts=[a+.2,a+3,(a+b)/2,b-1,b+.2,c+2,c+22,c+29]; v=len(sys.argv)>2
for i,t in enumerate(ts): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',F,'-frames:v','1','-vf','scale=240:-2' if v else 'scale=480:-2',f'/tmp/f{i}.png'])
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/f%d.png','-vf','tile=8x1' if v else 'tile=4x2','-frames:v','1',f'/home/user/fix/r_{s}{"_v" if v else ""}.jpg'])
Q
wait
