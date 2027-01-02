"""dips.py <video id> <t0> <t1> : 50 ms energy minima (dB) of projects/qsrc/<id>.mp3 between two times: where a recitation pauses"""
import sys,subprocess,numpy as np
i,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',f'/home/user/OpenMontage/projects/qsrc/{i}.mp3','-t',str(b-a),'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
n=800;d=20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1))+1e-6);m=np.median(d)
print(i,'median',round(m,1),' '.join(f'{a+k*.05:.2f}:{v:.0f}' for k,v in enumerate(d) if v<m-10))
