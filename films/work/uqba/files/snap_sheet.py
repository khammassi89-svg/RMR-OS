import glob,re,sys
from PIL import Image,ImageDraw
d,out,w,h,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);n=int(sys.argv[6])
f=[x for x in glob.glob(d+'/*.png')];f.sort(key=lambda x:float(re.findall(r'([\d.]+)s\.png',x)[0]))
for p in range(0,len(f),n):
    g=f[p:p+n];S=Image.new('RGB',(cols*w,(len(g)+cols-1)//cols*h))
    for k,x in enumerate(g):
        S.paste(Image.open(x).convert('RGB').resize((w,h)),(k%cols*w,k//cols*h));ImageDraw.Draw(S).text((k%cols*w+4,k//cols*h+4),re.findall(r'([\d.]+)s\.png',x)[0],fill='lime')
    S.save(f'{out}{p//n}.jpg',quality=85)
