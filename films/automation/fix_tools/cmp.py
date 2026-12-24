import json,subprocess,os,re,sys,glob
from PIL import Image,ImageDraw
J=[]
for f in sorted(glob.glob('s1_*.log')):
    s=f[3:-4]
    for l in open(f):
        m=re.match(rf'{s} (\d+) (p\d+\w?) in=([\d.]+) corr=([-\d.]+)',l)
        if m and float(m[4])<.6: J.append((s,int(m[1]),m[2],m[4]))
W,H=400,225; S=Image.new('RGB',(4*W,((len(J)+1)//2)*(H+14))); d=ImageDraw.Draw(S)
for n,(s,i,nm,c) in enumerate(J):
    D=json.load(open(s+'.old.json')); x=D['shots'][i]; v=[v for v in D['vids'] if v['file']==x['file'] and v['key']==x['key'] and v['st']<=x['start']+.05 and v['en']>=x['end']-.05][0]; t=x['start']+(x['end']-x['start'])*.8; o=t-v['st']+v['ms']
    for k,(f,tt) in enumerate(((f'/home/user/old/{s}.mp4',t),(f'/home/user/OpenMontage/projects/{s}-doc/hf/assets/video/{nm}.mp4',o))):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{tt:.2f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H},eq=brightness=0.06','/tmp/c.jpg']); 
        try: S.paste(Image.open('/tmp/c.jpg'),((n%2*2+k)*W,n//2*(H+14)+14))
        except Exception as e: print(s,nm,e)
    d.text((n%2*2*W+3,n//2*(H+14)+1),f'{s} {i} {nm} corr {c}',fill='yellow')
S.save('cmp.jpg',quality=75); print(len(J))
