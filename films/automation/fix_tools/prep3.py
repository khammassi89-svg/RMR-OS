import json,os,subprocess,sys
s=sys.argv[1]; P=f'/home/user/OpenMontage/projects/{s}-doc'; os.chdir(P)
f,o=(json.load(open(f'/home/user/fix/{s}.{k}.json')) for k in('fin','old'))
for v in f['vids']:
    p='hf/'+v['file']
    if not os.path.exists(p): os.makedirs(os.path.dirname(p),exist_ok=True); os.symlink('/home/user/fix/stub.mp4',p)
q=[x for x in f['shots'] if x['key'].endswith('q')]; a,b=q[0]['start'],q[-1]['end']+.55; d=o['cred']-f['cred']; c=f['cred']+.7
json.dump([['old',0,a],['new',a,b],['old',b+d,c+d],['new',c,f['total']]],open(f'/home/user/fix/{s}.segs.json','w'))
