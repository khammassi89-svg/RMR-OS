from edl import E
from seg import start
t,T=start()
def end(i):
    k=[e[0] for e in E]; j=k.index(i); return t[k[j+1]] if j+1<len(k) else T
