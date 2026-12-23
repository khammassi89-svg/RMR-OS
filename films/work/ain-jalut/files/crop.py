from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
R=('assets/hf_images/m_region.png',(36.5,33.0,7.0))
import shutil
crop(*R,33.4,31.92,8.19,1080,1920,'tac_masir_v.jpg')
shutil.copy('raw/p_march.jpg','hf/assets/map/tac_masir.jpg');shutil.copy('raw/p_region.jpg','hf/assets/map/region.jpg');shutil.copy('raw/region.jpg','hf/assets/map/region.esri.jpg')
# the AI restyle drew a walled mound at Bisan: cover it with the slope beside it
import numpy as np
a=np.asarray(Image.open('assets/hf_images/m_battle.png').convert('RGB').resize((2752,1548))).astype(float);y,x=np.mgrid[:1548,:2752];k=2752/1920
w=np.clip((1.25-np.hypot((x-1118*k)/(120*k),(y-655*k)/(110*k)))/.35,0,1)[...,None];b=np.roll(a,(int(190*k),int(-40*k)),(0,1));Image.fromarray((a*(1-w)+b*w).astype('uint8')).save('raw/p_battle_fix.png')
B=('raw/p_battle_fix.png',(35.42,32.53,11.4))
for n in('talia','jalut','hamla','bisan'):
    crop(*B,35.42,32.53,12.1,1920,1080,f'tac_{n}.jpg');shutil.copy('raw/p_battle_v.jpg',f'hf/assets/map/tac_{n}_v.jpg')
