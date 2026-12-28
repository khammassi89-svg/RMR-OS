"""subt.py : subtitle lines with film times from the SRT"""
import re,glob
for b in open(glob.glob('artifacts/*.ar.srt')[0]).read().strip().split('\n\n'):
    l=b.split('\n');s=lambda x:sum(float(v)*k for v,k in zip(x.replace(',','.').split(':'),(3600,60,1)));a,c=l[1].split(' --> ');print(f'{s(a):.2f} {s(c):.2f}',' '.join(l[2:]))
