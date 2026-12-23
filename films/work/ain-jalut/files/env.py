import numpy as np,subprocess,sys
f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
print(' '.join(f"{a+k/10:.1f}:{20*np.log10(np.sqrt(np.mean(x[k*800:(k+1)*800]**2))+1e-6):.0f}" for k in range(len(x)//800)))
