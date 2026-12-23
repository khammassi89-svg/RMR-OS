from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
R=('assets/plate_ai.png',(60.3,28.4,6.4));S=('assets/plate_s.png',(69.6,27.35,7.6))
crop(*R,64.95,26.07,6.9,1920,1080,'tac_daybul.jpg');crop(*R,69.25,28.4,6.4+VZ,1080,1920,'tac_daybul_v.jpg')
for n in('jisr','dahir'): crop(*S,68.6,26.35,8.1,1920,1080,f'tac_{n}.jpg');crop(*S,68.6,27.35,7.6+VZ,1080,1920,f'tac_{n}_v.jpg')
