import subprocess,sys,os,concurrent.futures as cf
S={l.split('\t')[1]:l.rstrip('\n').split('\t') for l in open('artifacts/seen.tsv')}
ids=sys.argv[1:]
def g(i):
    p=f'assets/pixabay/{i}.mp4'
    if not os.path.exists(p): subprocess.run(['curl','-sSL','--fail','-o',p,S[i][5]])
    return i,os.path.getsize(p)//1000000 if os.path.exists(p) else None
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(g,ids)))
