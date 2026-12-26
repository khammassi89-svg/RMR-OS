import re,json
src=open('build.py').read().split('# overlap: each footage')[0].replace('__file__',"'build.py'")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(src)
T=[]
for s in shots:
    if s['kind']=='map':T+=[s['start']+.75*(s['end']-s['start'])]
    if s['kind']=='tac':T+=[s['start']+f*(s['end']-s['start']) for f in(.45,.93)]
    if s['kind']=='dive':T+=[s['end']-.6]
h=open('hf/index.html').read()
for m in re.finditer(r'<div id="(q\d+|qr\d+|kin\d+|closing|title|ch-s0[25]|ch-s12)"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"',h):
    T.append(float(m[2])+(.62*float(m[3])))
T+=[2,CRED_START+6,CRED_START+13,CRED_START+20,TOTAL-1.5]
print(','.join(str(round(x,1)) for x in sorted(T)))
