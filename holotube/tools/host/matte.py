import sys,cv2,numpy as np,onnxruntime as o
n=sys.argv[1];so=o.SessionOptions();so.intra_op_num_threads=2;s=o.InferenceSession('rvm.onnx',so);r=[np.zeros((1,1,1,1),np.float32)]*4;c=cv2.VideoCapture(n+'.mp4')
w=cv2.VideoWriter('matte_'+n+'.mkv',cv2.VideoWriter_fourcc(*'FFV1'),24,(1080,1920),False);F=[]
def step(f):
    global r
    x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255
    _,p,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)});return (p[0,0]*255).astype(np.uint8)
k=0
while True:
    ok,f=c.read()
    if not ok:break
    if k==0:
        for _ in range(4):step(f)
    w.write(step(f));k+=1
w.release();print(n,k)
