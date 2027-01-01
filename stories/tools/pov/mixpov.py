import subprocess,numpy as np
SR=48000;S="../hamza/sfx/";T=[6.5,7,6.5,7,5];st=[0,6.5,13.5,20,27];TT=32;N=TT*SR;M=np.zeros((N,2),np.float32)
def ld(n,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",S+n+".mp3","-af",af,"-ac","2","-ar","48000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def put(n,at,db,ss=0,d=5,fi=.05,fo=.5,af="anull"):
    x=ld(n,af)[int(ss*SR):int((ss+d)*SR)]; x*=10**(db/20)/max(np.percentile(np.abs(x),99.7),1e-3); a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; k=int(at*SR); x=x[:N-k]; M[k:k+len(x)]+=x
put("wind_canyon",0,-22,5,6.8,1.5,.5); put("steps_sand",.6,-15,2,5.9,.5,.6); put("leather",.5,-22,2,6,.4,.6); put("rope",3,-22,0,2)
put("wind_strong",6.4,-12,10,7.2,.8,.1); put("unsheathe",6.9,-13,0,1.6); put("thunder",8.4,-10,0,5,.3,1); put("charge",9.2,-9,0,4.3,2.2,.05); put("battle",10.5,-14,8,3,1.5,.05); put("leather",9.7,-14,1,1.2)
put("wood_snap",13.42,-4,0,1); put("shield_hit",13.42,-5,1,.9); put("wind_dark",13.6,-21,40,6.6,2.5,.5); put("shield_drop",14.3,-20,3,2)
put("wind_canyon",19.8,-20,40,7.4,.6,1.6); put("rope",20.8,-12,0,2.2); put("rope",23.2,-16,2,2); put("steps_sand",21.5,-22,8,4,.8,1)
M=np.tanh(M); subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","2","-i","-","pov.wav"],input=M.tobytes(),check=True)
