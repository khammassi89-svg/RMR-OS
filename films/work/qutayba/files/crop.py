from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
R=('assets/plate_ai.png',(64.6,39.4,7.0))
crop(*R,64.2,38.9,7.5,1920,1080,'tac_bukhara.jpg');crop(*R,64.0,39.4,7.0+VZ,1080,1920,'tac_bukhara_v.jpg')
crop(*R,67.3,40.2,7.5,1920,1080,'tac_samarqand.jpg');crop(*R,67.5,39.4,7.0+VZ,1080,1920,'tac_samarqand_v.jpg')
