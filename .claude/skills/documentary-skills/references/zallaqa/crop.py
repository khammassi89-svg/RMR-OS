from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
import shutil
shutil.copy('raw/p_region.jpg','hf/assets/map/region.jpg');shutil.copy('raw/region.jpg','hf/assets/map/region.esri.jpg');shutil.copy('raw/p_ubur.jpg','hf/assets/map/tac_ubur.jpg')
crop('assets/hf_images/m_region.png',(-5.5,36.0,7.0),-6.0,37.4,8.3+VZ-.35,1080,1920,'tac_ubur_v.jpg')
