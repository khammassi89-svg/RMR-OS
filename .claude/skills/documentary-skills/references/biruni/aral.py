"""Esri region plate for the 11th century: the Aral Sea refilled to its historic outline, modern reservoirs painted out."""
from PIL import Image,ImageDraw,ImageFilter
from make_map import world_px
import numpy as np,cv2
A=[(58.25,43.75),(58.2,44.3),(58.35,44.9),(58.3,45.3),(58.6,45.6),(58.55,45.9),(58.95,46.1),(59.1,46.4),(59.6,46.45),(59.9,46.2),(60.25,46.05),(60.4,46.35),(60.75,46.7),(61.3,46.8),(61.75,46.7),(61.5,46.35),(61.1,46.2),(61.35,45.95),(61.0,45.6),(61.05,45.2),(61.35,44.95),(60.95,44.5),(60.6,44.2),(60.2,43.85),(59.7,43.7),(59.3,43.55),(58.8,43.65)]
c=world_px(59.0,37.6,5.75);P=[((lambda q:((q[0]-c[0]+960)*4,(q[1]-c[1]+540)*4))(world_px(*p,5.75))) for p in A]
a=np.array(Image.open('raw/region_modern.jpg').convert('RGB'))
m=Image.new('L',(7680,4320));ImageDraw.Draw(m).polygon(P,fill=255);m=m.filter(ImageFilter.GaussianBlur(22)).point(lambda v:255 if v>127 else 0).resize((1920,1080),Image.LANCZOS)
k=np.array(m)[...,None]/255
d=cv2.distanceTransform((k[...,0]>.5).astype('uint8'),cv2.DIST_L2,5)[...,None].clip(0,22)/22
sea=np.array([62,120,118])*(1-d)+np.array([28,92,116])*d+cv2.GaussianBlur(np.random.default_rng(1).normal(0,14,a.shape[:2]),(0,0),4)[...,None]
a=(a*(1-k)+sea*k).clip(0,255).astype('uint8')
def clone(x0,y0,x1,y1,dx,dy):   # copy the ground at (dx,dy) over a modern lake
    global a
    w=np.zeros(a.shape[:2],np.float32);w[y0:y1,x0:x1]=1;w=cv2.GaussianBlur(w,(0,0),4)[...,None];a=(a*(1-w)+np.roll(a,(-dy,-dx),(0,1))*w).astype('uint8')
clone(340,682,376,732,-52,6)      # Tharthar
clone(1218,360,1298,402,0,-50)    # Aydar and Chardara
clone(150,570,186,632,-50,10)     # Assad
clone(884,304,916,344,-50,0) if 0 else None   # Sarygamysh is an old lake: kept
Image.fromarray(a).save('hf/assets/map/region.jpg',quality=94);Image.fromarray(a[0:900,100:1500]).save('/tmp/m.jpg',quality=90)
