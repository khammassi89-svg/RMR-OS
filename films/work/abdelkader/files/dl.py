import subprocess,os,sys
U={}
for l in open('artifacts/seen.tsv'):
    f=l.rstrip('\n').split('\t');U[f[1]]=f
for i in sys.argv[1:]:
    p=f'assets/pixabay/{i}.mp4'
    if os.path.exists(p) and os.path.getsize(p)>50000: continue
    r=subprocess.run(['curl','-s','--fail','--retry','4','--retry-delay','30','-o',p,U[i][5]]);print(i,r.returncode,os.path.getsize(p)//1000 if os.path.exists(p) else 0,flush=True)
print('DL DONE')
