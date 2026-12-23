from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
R=('assets/plate_ai.png',(41.0,38.0,6.0)); S=('assets/plate_van.png',(43.0,38.8,8.0))
crop(*R,39.5,38.6,6.25,1920,1080,'tac_masir.jpg');crop(*R,41.0,38.0,6.0+VZ,1080,1920,'tac_masir_v.jpg')
for n in ('khilat','yawm'): crop(*S,42.7,39.1,8.8,1920,1080,f'tac_{n}.jpg');crop(*S,42.7,38.8,8.0+VZ,1080,1920,f'tac_{n}_v.jpg')
