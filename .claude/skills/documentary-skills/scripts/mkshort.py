"""mkshort.py <slug> "<name>" "<hook 1>|<hook 2>" <bg still name> t0-t1 [t0-t1 ...]: short.json and hf-end/ (subscribe ending) of one film; segments are snapped to whole subtitle lines"""
import glob,json,os,re,shutil,subprocess,sys
s,name,hook,bg,*seg=sys.argv[1:];R='/home/user/OpenMontage/projects/';D=R+s+'-doc/';os.chdir(D)
t=lambda x:sum(float(v)*k for v,k in zip(x.replace(',','.').split(':'),(3600,60,1)))
L=[[t(x) for x in b.split('\n')[1].split(' --> ')] for b in open(glob.glob('artifacts/*.ar.srt')[0]).read().strip().split('\n\n')]
S=[]
for g in seg:
    a,b=map(float,g.split('-'));I=[i for i,(x,y) in enumerate(L) if x<b-.3 and y>a+.3];i,j=I[0],I[-1]
    S.append([round(max(.3,L[i][0]-.25,L[i-1][1] if i else 0),2),round(min(L[j][1]+.25,L[j+1][0]-.05 if j+1<len(L) else 1e9),2)])
n=sum(b-a for a,b in S)+6.5;print(S,f'{n:.1f} s');assert 40<n<59.5,'length'
json.dump(dict(src=f'renders/{s}_tiktok.mp4',out=f'renders/{s}-short.mp4',fonts='hf-v/assets/fonts',segments=S,hook=hook.split('|'),hook_len=3.8,title=name,subtitle='فيلم وثائقي كامل',cta=['شاهد الفيلم كاملًا على القناة','واشترك ليصلك الفيلم القادم'],end_len=6.5,end_video='renders/short_end_subscribe.mp4',taps=[2.85,3.87],hook_top=330),open('short.json','w'),ensure_ascii=False,indent=1)
T='/home/user/RMR-OS/.claude/skills/documentary-skills/templates/short_end/index.html'
os.makedirs('hf-end/assets/fonts',exist_ok=True);os.makedirs('renders',exist_ok=True)
for f in glob.glob('hf-v/assets/fonts/*'):shutil.copy(f,'hf-end/assets/fonts')
h=open(T).read();assert h.count('عمر بن الخطاب')==1;open('hf-end/index.html','w').write(h.replace('عمر بن الخطاب',name))
subprocess.run(['ffmpeg','-y','-v','error','-i',f'assets/stills/{bg}.png','-vf','scale=-2:1920,crop=1080:1920,gblur=sigma=22,eq=brightness=-0.08','hf-end/assets/bg.jpg'],check=True)
