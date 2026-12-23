import glob,re,sys
from PIL import Image,ImageDraw
pre,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
F=[f for d in 'abcd' for f in glob.glob(f'/tmp/{pre}_{d}/frame-*.png')]
F.sort(key=lambda f:float(re.search(r'at-([\d.]+)s',f)[1]))
im=Image.open(F[0]);h=round(w*im.height/im.width)
S=Image.new('RGB',(cols*w,(len(F)+cols-1)//cols*h));d=ImageDraw.Draw(S)
for i,f in enumerate(F):
    x,y=i%cols*w,i//cols*h;S.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y));d.text((x+4,y+2),re.search(r'at-([\d.]+)s',f)[1],fill='cyan')
S.save(out,quality=85);print(len(F),S.size)
