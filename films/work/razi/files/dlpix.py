"""Download the chosen Pixabay clips from artifacts/seen.tsv and write artifacts/pixabay.tsv. usage: dlpix.py id ..."""
import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
R={}
for l in open('artifacts/seen.tsv'):
    f=l.rstrip('\n').split('\t');R[f[1]]=f
def g(i):
    o=f'assets/pixabay/{i}.mp4'
    if not os.path.exists(o): subprocess.run(['curl','-s','--fail','--retry','12','--retry-max-time','300','-o',o,R[i][5]])
    return i,os.path.exists(o) and os.path.getsize(o)//1000000
with ThreadPoolExecutor(2) as ex: print(list(ex.map(g,sys.argv[1:])))
old={l.split('\t')[1] for l in open('artifacts/pixabay.tsv')} if os.path.exists('artifacts/pixabay.tsv') else set()
with open('artifacts/pixabay.tsv','a') as f:
    if not old:f.write('name\tid\tuser\ttags\turl\n')
    for i in sys.argv[1:]:
        if i not in old:f.write(f'p{i}\t{i}\t{R[i][2]}\t{R[i][3]}\thttps://pixabay.com/videos/id-{i}/\n')
