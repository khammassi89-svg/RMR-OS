import sys;from PIL import Image,ImageDraw
F=sys.argv[3:];n=int(sys.argv[2]);w=1800//n;h=w*9//16;S=Image.new('RGB',(w*n,-(-len(F)//n)*h))
for k,f in enumerate(F):
    im=Image.open(f).convert('RGB');im.thumbnail((w,h));S.paste(im,(k%n*w,k//n*h));ImageDraw.Draw(S).text((k%n*w+4,k//n*h+2),f.split('/')[-1],fill='yellow')
S.save(sys.argv[1],quality=85)
