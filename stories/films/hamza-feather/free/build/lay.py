import cv2,numpy as np,onnxruntime as ort,sys
so=ort.SessionOptions(); so.intra_op_num_threads=1
s=ort.InferenceSession("../pov/depth.onnx",so); n=s.get_inputs()[0].name
for i in sys.argv[1:]:
    im=cv2.imread(f"{i}.png"); h,w=im.shape[:2]
    x=cv2.resize(im,(924,518),interpolation=cv2.INTER_CUBIC)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    d=s.run(None,{n:x})[0].squeeze(); d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC); d=(d-d.min())/(d.max()-d.min())
    base=np.percentile(d,22,axis=1); base=cv2.GaussianBlur(base.reshape(-1,1).astype(np.float32),(1,61),0); r=d-base
    m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); m[r>.14]=cv2.GC_PR_FGD; m[r>.26]=cv2.GC_FGD; m[r<.05]=cv2.GC_BGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8); k,l,st,_=cv2.connectedComponentsWithStats(f)
    for c in range(1,k):
        if st[c,4]<6000: f[l==c]=0
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); cv2.imwrite(f"m_{i}.png",f*255); cv2.imwrite(f"d_{i}.png",(d*255).astype(np.uint8))
