"""Sequential Pixabay download (CDN: ~15 files then 429, honours Retry-After). usage: dlq.py id ... ; writes artifacts/pixabay.tsv"""
import sys,os,subprocess
R={f[1]:f for f in (l.rstrip('\n').split('\t') for l in open('artifacts/seen.tsv'))}
T='artifacts/pixabay.tsv'
if not os.path.exists(T):open(T,'w').write('name\tid\tuser\ttags\turl\n')
old={l.split('\t')[1] for l in open(T)}
for i in sys.argv[1:]:
    o=f'assets/pixabay/{i}.mp4'
    if not os.path.exists(o):
        r=subprocess.run(['curl','-s','--fail','--retry','12','--retry-max-time','300','-o',o+'.t',R[i][5]]);r.returncode==0 and os.rename(o+'.t',o)
    print(i,os.path.exists(o),flush=True)
    if i not in old:open(T,'a').write(f'p{i}\t{i}\t{R[i][2]}\t{R[i][3]}\thttps://pixabay.com/videos/id-{i}/\n')
