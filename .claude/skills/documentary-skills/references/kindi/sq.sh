# sq.sh <slug> t1 t2 ...: build the Short if missing, then loudness, length and a frame strip
cd /home/user/OpenMontage/projects/$1-doc; s=$1; shift
/home/user/OpenMontage/.venv/bin/python make_short.py short.json > short.log 2>&1; echo "exit $?" > short.done
ffprobe -v error -show_entries format=duration,size -of csv renders/$s-short.mp4 > sq.log
ffmpeg -hide_banner -nostats -i renders/$s-short.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:" >> sq.log
rm -rf shf; mkdir shf; for t in $@; do ffmpeg -v error -y -ss $t -i renders/$s-short.mp4 -frames:v 1 -vf scale=250:-1 shf/$t.png; done
python3 -c "
import sys
from PIL import Image
T=sys.argv[1:];S=Image.new('RGB',(2000,445*((len(T)+7)//8)))
for i,t in enumerate(T):S.paste(Image.open(f'shf/{t}.png'),(i%8*250,i//8*445))
S.save('shf.jpg')" $@; echo OK >> sq.log
