# mid.sh <slug> : mid frame (4 s in) of every downloaded clip at 600 px, 15 a sheet -> mid0.jpg, mid1.jpg
cd /home/user/OpenMontage/projects/$1-doc; rm -rf midf; mkdir midf
ls assets/pixabay/*.mp4 | xargs -P4 -I{} sh -c 'ffmpeg -v error -y -ss 4 -i {} -frames:v 1 -vf scale=600:-2 midf/$(basename {} .mp4).jpg'
python3 -c "
import glob
from PIL import Image,ImageDraw
F=sorted(glob.glob('midf/*.jpg'))
for s in range(0,len(F),15):
    S=Image.new('RGB',(1800,338*((len(F[s:s+15])+2)//3)))
    for k,f in enumerate(F[s:s+15]):
        S.paste(Image.open(f).resize((600,338)),(k%3*600,k//3*338));ImageDraw.Draw(S).text((k%3*600+6,k//3*338+4),f[5:-4],fill='yellow',stroke_width=2,stroke_fill='black')
    S.save(f'mid{s//15}.jpg',quality=82)
print(len(F))"
