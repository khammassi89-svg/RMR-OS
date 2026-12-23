from PIL import Image
import make_map as m
im=Image.open('assets/plate_ai.png').convert('RGB');W,H=im.size
def crop(lon,lat,z,w,h,out):
    k=2**(z-6.55);cx,cy=m.world_px(lon,lat,6.55);ox,oy=m.world_px(39.6,18.8,6.55);s=W/1920
    x=(960+cx-ox)*s;y=(540+cy-oy)*H/1080;hw=w/2/k*s;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];print(out,b);assert b[1]>=0 and b[3]<=H
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
for n in('voyage','envoys'): crop(39.6,17.25,7.0,1920,1080,f'tac_{n}.jpg');crop(39.6,18.2,7.5,1080,1920,f'tac_{n}_v.jpg')
