# plates: the square AI plate gives the 16:9 and 9:16 crops; the city plans use a procedural clay texture
from PIL import Image
import make_map as m, tactics
def crop(src,base,lon,lat,z,w,h,out,bw=1920,bh=1920):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(bw/2+cx-ox)*W/bw;y=(bh/2+cy-oy)*H/bh;hw=w/2/k*W/bw;hh=h/2/k*H/bh
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=-1 and b[1]>=-1 and b[2]<=W+1 and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
clay=Image.open('raw/clay.jpg').convert('RGB')
r,g,b=clay.split();clay=Image.merge('RGB',(r.point(lambda v:min(255,int(v*1.02))),g.point(lambda v:int(v*.93)),b.point(lambda v:int(v*.86))))
for n,s in tactics.SCENES.items():
    if s['zoom']==13:
        clay.save(f'hf/assets/map/tac_{n}.jpg',quality=93);clay.rotate(90,expand=True).save(f'hf/assets/map/tac_{n}_v.jpg',quality=93)
    else:
        a=('hf/assets/map/sq_andalus_4k.png',m.SQ[0][1:]);crop(*a,*s['center'],s['zoom'],1920,1080,f'tac_{n}.jpg');crop(*a,*s['vcenter'],s['vzoom'],1080,1920,f'tac_{n}_v.jpg')
