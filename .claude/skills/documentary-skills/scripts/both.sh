# both.sh <slug>: wait for the vertical files, print their checks and make both.jpg
P=/home/user/OpenMontage/projects/$1-doc; i=0; while [ $i -lt 400 ]; do [ -s $P/drive_short.log ] && break; sleep 15; i=$((i+1)); done; sleep 4; cat $P/{fq_tall.log,sq.log,drive_tiktok.log,drive_short.log}; cd $P; ../../.venv/bin/python -c "
from PIL import Image
a=Image.open('fq_tall.jpg').convert('RGB');b=Image.open('shf.jpg').convert('RGB');w=1616;a=a.resize((w,int(a.height*w/a.width)));b=b.resize((w,int(b.height*w/b.width)));S=Image.new('RGB',(w,a.height+b.height));S.paste(a,(0,0));S.paste(b,(0,a.height));S.save('both.jpg')"; date
