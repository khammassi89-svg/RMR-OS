"""mapset.py <slug> : put a film's PLACES and centre/zoom (film.MAP) into make_map.py and make_dive.py, then build the Esri plate and the dive"""
import re,sys,os,subprocess
s=sys.argv[1];os.chdir(f'/home/user/OpenMontage/projects/{s}-doc');sys.path.insert(0,'.');import film as F
lo,la,z=F.MAP
t=open('../hikma-doc/make_map.py').read();t=re.sub(r'^PLACES = .*$',lambda m:f'PLACES = {F.PLACES!r}',t,flags=re.M);t=re.sub(r'C = \([^)]*\)',f'C = ({lo},{la},{z})',t);open('make_map.py','w').write(t)
t=open('../hikma-doc/make_dive.py').read();t=re.sub(r'C = \([^)]*\); Z0, Z1 = .*',f'C = ({lo},{la}); Z0, Z1 = 3.0, {z}',t);L=[3.0]+[x for x in (3.9,4.3,5.2) if x<z-.1]+[z];t=re.sub(r'levels = .*',f'levels = {L}',t);open('make_dive.py','w').write(t)
P='/home/user/OpenMontage/.venv/bin/python';os.makedirs('hf/assets/map',exist_ok=True)
for x in('make_map.py','make_dive.py'):subprocess.run([P,x],check=True,stdout=subprocess.DEVNULL)
print(s,'map ok')
