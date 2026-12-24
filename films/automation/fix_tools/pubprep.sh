# pubprep.sh slug h|v : sample frames, upload to Drive, print texts
s=$1; cd /home/user/OpenMontage/projects/$s-doc; y=; w=480; [ $2 = v ] && { y=_tiktok; w=216; }
rm -f /tmp/pp_*.jpg; python3 - $s $2 <<'P'
import json,sys,subprocess
s,v=sys.argv[1:3]; G=json.load(open(f'/home/user/fix/{s}.segs.json')); t=0; T=[]
for k,a,b in G:
    d=round(b*30)/30-round(a*30)/30
    if k=='new':
        n=max(1,min(4,int(d//7))); T+= [t+d*(i+.5)/n for i in range(n)]
    t+=d
f=f'/home/user/OpenMontage/projects/{s}-doc/renders/{s}{"_tiktok" if v=="v" else ""}.mp4'
for i,x in enumerate(T[:24]): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{x:.2f}','-i',f,'-frames:v','1','-vf',f'scale={216 if v=="v" else 400}:-2',f'/tmp/pp_{i:02d}.jpg'])
P
n=$(ls /tmp/pp_*.jpg | wc -l); c=4; [ $2 = v ] && c=9; ffmpeg -v error -y -pattern_type glob -i '/tmp/pp_*.jpg' -vf "tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 /home/user/fix/pp_$s$y.jpg
O=renders/$s$y.mp4; if [ $(stat -c %s $O) -gt 480000000 ]; then D=renders/$s${y}_dl.mp4; [ $D -nt $O ] || ffmpeg -nostdin -v error -y -i $O -c:v libx264 -preset veryfast -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart $D; O=$D; ls -la $O; fi
python3 /home/user/fix/hfput.py $(python3 -c "import json;print(json.load(open(\"/home/user/fix/hfids.json\"))[\"$s$y\"])") $O
[ $2 = h ] && [ "$3" != q ] && { stat -c 'srt %s' artifacts/$s.ar.srt; python3 -c "
import json
d=json.load(open('artifacts/publish/publish.json')); y=d['youtube_video']; print(y['title']); print(json.dumps(y['tags'],ensure_ascii=False)); print(y['description']); print('=====FB',d['facebook'].get('title')); print(d['facebook']['description'])"; }
