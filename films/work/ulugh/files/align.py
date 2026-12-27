import json,re,difflib
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
S=json.load(open('artifacts/script.json'))
def norm(w):
    w=re.sub(r'[ً-ْٰـ]','',w); w=re.sub(r'[^\w]','',w)
    w=re.sub('[إأآا]','ا',w).replace('ة','ه').replace('ى','ي')
    return w
out={}
for s in S:
    if s.get('kind')=='quran':   # recitation: no subtitles, the verse card shows the text
        out[s['id']]=[]; continue
    segs,_=m.transcribe(f"hf/assets/audio/{s['id']}.wav",language='ar',word_timestamps=True,beam_size=5)
    ww=[(w.word.strip(),w.start,w.end) for g in segs for w in g.words]
    sw=s['text'].split()
    a=[norm(x) for x in sw]; b=[norm(x[0]) for x in ww]
    T=[None]*len(sw)
    for blk in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(blk.size): T[blk.a+k]=(ww[blk.b+k][1],ww[blk.b+k][2])
    # fuzzy fill for replaced spans
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='replace' and j2>j1:
            st,en=ww[j1][1],ww[j2-1][2]; n=i2-i1
            for k in range(n): T[i1+k]=(st+(en-st)*k/n, st+(en-st)*(k+1)/n)
    # interpolate remaining
    for i in range(len(T)):
        if T[i] is None:
            p=next((T[j][1] for j in range(i-1,-1,-1) if T[j]),0.0)
            q=next((T[j][0] for j in range(i+1,len(T)) if T[j]),p+0.4)
            T[i]=(p,q)
    matched=sum(1 for blk in sm.get_matching_blocks() for _ in range(blk.size))
    out[s['id']]=[[w,round(t[0],3),round(t[1],3)] for w,t in zip(sw,T)]
    print(s['id'],len(sw),'matched',matched)
json.dump(out,open('artifacts/word_times.json','w'),ensure_ascii=False)
