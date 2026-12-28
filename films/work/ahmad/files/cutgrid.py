"""cutgrid.py <project-doc> grid:name,name,name,name ... : split 2x2 grids raw/gN.png (TL TR BL BR) into assets/hf_images/mg_<name>.png ('-' skips)"""
import sys
from PIL import Image
p=sys.argv[1]
for a in sys.argv[2:]:
    g,n=a.split(':');im=Image.open(f'{p}/raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2
    for k,x in enumerate(n.split(',')):
        if x!='-':im.crop((k%2*W+14,k//2*H+12,k%2*W+W-14,k//2*H+H-12)).save(f'{p}/assets/hf_images/mg_{x}.png')
