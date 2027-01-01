import cv2,numpy as np,onnxruntime as ort
s=ort.InferenceSession("depth.onnx"); n=s.get_inputs()[0].name
tiles=[]
for i in range(1,5):
    im=cv2.imread(f"i{i}.png"); h,w=im.shape[:2]
    x=cv2.resize(im,(924,518),interpolation=cv2.INTER_CUBIC)[:,:,::-1]/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    d=s.run(None,{n:x})[0].squeeze(); d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC); d=(d-d.min())/(d.max()-d.min())
    base=np.percentile(d,22,axis=1); base=cv2.GaussianBlur(base.reshape(-1,1).astype(np.float32),(1,61),0)
    r=d-base
    m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); m[r>.10]=cv2.GC_PR_FGD; m[r>.22]=cv2.GC_FGD; m[r<.03]=cv2.GC_BGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8)
    k,l,st,_=cv2.connectedComponentsWithStats(f); 
    for c in range(1,k):
        if st[c,4]<2500: f[l==c]=0
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    cv2.imwrite(f"m{i}.png",f*255); cv2.imwrite(f"d{i}.png",(d*255).astype(np.uint8))
    sm=cv2.resize(im,(640,360)); big=cv2.resize(cv2.dilate(f,np.ones((17,17),np.uint8)),(640,360),interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(sm,big,9,cv2.INPAINT_TELEA); bgb=cv2.resize(bg,(w,h),interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur(cv2.dilate(f,np.ones((13,13),np.uint8)).astype(np.float32),(9,9),0)[...,None]
    out=(im*(1-a)+bgb*a).astype(np.uint8); cv2.imwrite(f"b{i}.png",out)
    c=im.copy(); c[f==0]=(0,200,0); tiles.append(np.hstack([cv2.resize(t,(560,315)) for t in(c,out,cv2.cvtColor((d*255).astype(np.uint8),8))]))
cv2.imwrite("layers.jpg",np.vstack(tiles))
