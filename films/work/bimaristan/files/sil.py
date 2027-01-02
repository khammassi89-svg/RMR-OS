import soundfile as sf,numpy as np,json
def sil(p,th=-42,mn=.12):
    a,r=sf.read(p);a=a.mean(1) if a.ndim>1 else a;h=int(r*.01);n=len(a)//h
    db=20*np.log10(np.sqrt((a[:n*h].reshape(n,h)**2).mean(1))+1e-9);q=db<th;S=[];i=0
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]:j+=1
            if (j-i)*.01>=mn:S.append((i*.01,j*.01))
            i=j
        else:i+=1
    return S,n*.01
if __name__=='__main__':
    tot={.4:0,.5:0,.6:0}
    for s in json.load(open('artifacts/script.json')):
        if s.get('kind'):continue
        S,d=sil(f"hf/assets/audio/{s['id']}.wav")
        for m in tot:tot[m]+=sum(max(0,b-a-m) for a,b in S)
        L=[round(b-a,2) for a,b in S if b-a>.3];print(s['id'],round(d,1),L,'head',S[0][:2] if S[0][0]<.05 else 0,'tail',round(d-S[-1][0],2) if S[-1][1]>d-.05 else 0)
    print(tot)
