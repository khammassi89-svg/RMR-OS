import sys,cv2,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
n=sys.argv[1]
L=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'),num_faces=1))
c=cv2.VideoCapture(n+'.mp4');P=[]
X,Y,W,H=300,20,480,480  # head area
while True:
    ok,f=c.read()
    if not ok:break
    g=cv2.resize(f[Y:Y+H,X:X+W],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(g,cv2.COLOR_BGR2RGB)))
    P.append([[p.x*W+X,p.y*H+Y,p.z*W] for p in r.face_landmarks[0]] if r.face_landmarks else P[-1])
P=np.array(P);np.save(n+'.npy',P)
eye=np.linalg.norm(P[:,33,:2]-P[:,263,:2],axis=1)
op=np.linalg.norm(P[:,13,:2]-P[:,14,:2],axis=1)/eye;wd=np.linalg.norm(P[:,61,:2]-P[:,291,:2],axis=1)/eye
print(n,len(P),'eye',eye.mean().round(1),'open',np.percentile(op,[0,25,50,75,100]).round(3),'width',np.percentile(wd,[0,25,50,75,100]).round(3),'nose x',P[:,1,0].min().round(),P[:,1,0].max().round(),'y',P[:,1,1].min().round(),P[:,1,1].max().round())
