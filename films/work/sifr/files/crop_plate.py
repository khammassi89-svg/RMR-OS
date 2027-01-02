"""Cut the tac scenes' plates (16:9 and 9:16) out of one 2k AI-restyled plate instead of paying for a restyle per scene.
Copy to the project folder, set the source plates and scenes at the bottom, run after ai_map_plate.py passes. Example: film 24.
Look at every restyled plate first: the check can pass while the model invents a coast in an open-sea corner (film 24)."""
from PIL import Image
import make_map as m, math
VZ=math.log2(1920/1080)
def crop(src,base,lon,lat,z,w,h,out):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(960+cx-ox)*W/1920;y=(540+cy-oy)*H/1080;hw=w/2/k*W/1920;hh=h/2/k*H/1080
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=0 and b[1]>=-1 and b[2]<=W and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
S=('assets/strait_ai.png',(-5.6,36.15,9.9));R=('assets/plate_ai.png',(-4.9,37.75,7.25))
for n in('tarif','crossing','khadra','lakka'): crop(*S,-5.6,36.15,9.9,1920,1080,f'tac_{n}.jpg');crop(*S,-5.63,36.15,9.9+VZ,1080,1920,f'tac_{n}_v.jpg')
for n in('madad','toledo'): crop(*R,-4.9,37.75,7.25,1920,1080,f'tac_{n}.jpg');crop(*R,-4.9,37.75,7.25+VZ,1080,1920,f'tac_{n}_v.jpg')
