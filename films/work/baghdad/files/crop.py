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
    G=("gharb",10.0,31.0,5.4);F=("fazzan",15.0,25.4,6.5);Q=("qayrawan",10.3,35.6,8.6);T=("tahuda",5.75,35.05,9.8)
    B={"sirt":F,"fazzan":F,"kawar":F,"mawdi":Q,"gharb":G,"sus":G,"tubna":T,"tahuda":T,"saff":T}
    import shutil,os
    os.path.exists('hf/assets/map/region.esri.jpg') or shutil.copy('hf/assets/map/region.jpg','hf/assets/map/region.esri.jpg')
    crop('hf/assets/map/sq_gharb_4k.png',G[1:],10.0,31.5,5.45,1920,1080,'region.jpg')
    for n,b in B.items():
        s=tactics.SCENES[n];src=f'hf/assets/map/sq_{b[0]}_4k.png';b=b[1:]
        crop(src,b,*s['center'],s['zoom'],1920,1080,f'tac_{n}.jpg');crop(src,b,*s['vcenter'],s['vzoom'],1080,1920,f'tac_{n}_v.jpg')
