# plates: each square AI plate gives the 16:9 and the 9:16 crop of its scene
from PIL import Image
import make_map as m
def crop(src,base,lon,lat,z,w,h,out,bw=1920,bh=1920):
    im=Image.open(src).convert('RGB');W,H=im.size;blon,blat,bz=base;k=2**(z-bz)
    cx,cy=m.world_px(lon,lat,bz);ox,oy=m.world_px(blon,blat,bz)
    x=(bw/2+cx-ox)*W/bw;y=(bh/2+cy-oy)*H/bh;hw=w/2/k*W/bw;hh=h/2/k*H/bh
    b=[round(v) for v in (x-hw,y-hh,x+hw,y+hh)];assert b[0]>=-1 and b[1]>=-1 and b[2]<=W+1 and b[3]<=H+1,(out,b,W,H)
    im.crop(b).resize((w,h),Image.LANCZOS).save('hf/assets/map/'+out,quality=94)
if __name__=='__main__':
    import tactics
    B={"rihla":("rihla",27.0,31.0,5.1),"iraq":("rihla",27.0,31.0,5.1),"misr":("rihla",27.0,31.0,5.1),"mazar":("mazar",12.68,37.68,10.7),"siraqusa":("siraqusa",15.20,37.09,11.0),"siqilliya":("siqilliya",14.0,37.45,8.0)}
    for n,b in B.items():
        s=tactics.SCENES[n];src=f'hf/assets/map/sq_{b[0]}_4k.png';b=b[1:]
        crop(src,b,*s['center'],s['zoom'],1920,1080,f'tac_{n}.jpg');crop(src,b,*s['vcenter'],s['vzoom'],1080,1920,f'tac_{n}_v.jpg')
