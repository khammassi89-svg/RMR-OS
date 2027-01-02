# grids.sh <slug> <result url>...: download 2x2 grids as raw/g1.png.. (numbering continues) and make grids.jpg with every half-size grid
cd /home/user/OpenMontage/projects/$1-doc; shift; n=$(ls raw/g[0-9]*.png 2>/dev/null | wc -l)
for u in "$@"; do n=$((n+1)); curl -sf -m 90 -o raw/g$n.png "$u" & done; wait
python3 -c "
import glob
from PIL import Image,ImageDraw
F=sorted(glob.glob('raw/g[0-9]*.png'),key=lambda p:int(p[5:-4]))[-$#:];S=Image.new('RGB',(1840,((len(F)+1)//2)*514))
for k,f in enumerate(F):S.paste(Image.open(f).convert('RGB').resize((920,514)),(k%2*920,k//2*514));ImageDraw.Draw(S).text((k%2*920+6,k//2*514+4),f,fill='yellow')
S.save('grids.jpg',quality=88)"
