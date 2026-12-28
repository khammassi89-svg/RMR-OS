# post.sh <slug> <wide|tall>: after a render: encode the upload copy (gain set from the measured loudness), check it; tall also builds and checks the Short. Ends with <slug>-doc/post_<cut>.done
P=/home/user/OpenMontage/projects/$1-doc; cd $P; f=$1; [ $2 = tall ] && f=${1}_tiktok
r=$(ffmpeg -hide_banner -nostats -i renders/$f.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | tail -12); 
g=$(python3 -c "
import re,sys;t=sys.argv[1];i=float(re.search(r'I:\s+(-?[\d.]+)',t)[1]);p=float(re.search(r'Peak:\s+(-?[\d.]+)',t)[1]);print(round(min(-16-i,-1.4-p),1))" "$r")
bash enc.sh $f ${g}dB; bash fq.sh $1 $f > fq_$2.log 2>&1; cp fq.jpg fq_$2.jpg
[ $2 = tall ] && bash sq.sh $1 1 4 9 16 23 32 40 45 > /dev/null 2>&1; echo "gain $g" > post_$2.done
