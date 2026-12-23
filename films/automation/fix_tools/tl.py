"""tl.py <project> <outname> : run build.py with missing clips taken as 10 s; save timeline JSON (vids, windows, audio starts)."""
import sys,os,json,re
p,name=sys.argv[1:3]; os.chdir(p); sys.path.insert(0,p); f=os.path.join(p,'build.py'); s=open(f).read()
s=s.replace("def dur(p):","def dur(p):\n    if not os.path.exists(p): return 30.0",1)
g={'__file__':f,'__name__':'__main__'}
import io,contextlib
os.makedirs("hf/compositions",exist_ok=True); b=io.StringIO()
with contextlib.redirect_stdout(b): exec(compile(s,f,'exec'),g)
out=b.getvalue(); print('\n'.join(l for l in out.splitlines() if 'WARN' in l or 'quran guard: rec' in l)[-900:])
json.dump(dict(vids=g['vid_els'],shots=[{k:v for k,v in x.items()} for x in g['shots']],windows=g['windows'],cred=g['CRED_START'],total=g['TOTAL'],xf=g['XF']),open(f'/home/user/fix/{name}.json','w'),default=float)
print(name,'total',g['TOTAL'],'cred',g['CRED_START'],'shots',len(g['shots']))
