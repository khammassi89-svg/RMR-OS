# fq.sh <slug> <file stem>: loudness, length and 8 frames of a finished render's upload copy
cd /home/user/OpenMontage/projects/$1-doc; f=renders/up_$2.mp4; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); echo "$2 $D"
ffmpeg -hide_banner -nostats -i $f -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:"
rm -rf fqf; mkdir fqf; for i in 1 2 3 4 5 6 7 8; do ffmpeg -v error -y -ss $(python3 -c "print($D*($i-.6)/8)") -i $f -frames:v 1 -vf scale=-2:360 fqf/$i.png; done
python3 -c "
from PIL import Image
I=[Image.open(f'fqf/{i}.png') for i in range(1,9)];w=I[0].width;c=4 if w>400 else 8
S=Image.new('RGB',(w*c,360*(8//c)))
for i,m in enumerate(I):S.paste(m,(i%c*w,i//c*360))
S.save('fq.jpg')"
