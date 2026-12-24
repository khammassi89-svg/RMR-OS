from PIL import Image
import make_map as m, shutil
def crop(src,base,lon,lat,z,w,h,out,bw=1920,bh=1080):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(bw/2+cx-ox)*W/bw;y=(bh/2+cy-oy)*H/bh;hw=w/2/k*W/bw;hh=h/2/k*H/bh
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=-1 and b[1]>=-1 and b[2]<=W+1 and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
A='assets/hf_images/m_siege.png';AV='assets/hf_images/m_siege_v.png';B=(28.985,41.03,12.9);BV=(28.98,41.035,12.35)
shutil.copy('raw/region_t.jpg','hf/assets/map/region.jpg');shutil.copy('raw/region.jpg','hf/assets/map/region.esri.jpg')
crop(A,B,28.985,41.03,12.9,1920,1080,'tac_hisar.jpg')
crop(AV,BV,28.98,41.035,12.35,1080,1920,'tac_hisar_v.jpg',1080,1920)
for n in('hisn','silsila','barr','fath'):
    crop(A,B,28.965,41.022,13.4,1920,1080,f'tac_{n}.jpg'); crop(AV,BV,28.958,41.03,12.85,1080,1920,f'tac_{n}_v.jpg',1080,1920)
