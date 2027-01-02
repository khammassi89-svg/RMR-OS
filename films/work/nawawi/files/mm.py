import re
t=open('make_map.py').read();t=re.sub(r'PLACES = \{.*?\n\}','PLACES = '+repr({"nawa":(36.04,32.89),"dimashq":(36.3,33.51),"quds":(35.23,31.78),"khalil":(35.1,31.53)}),t,flags=re.S);t=re.sub(r'C = \(.*?\)','C = (36.3,32.5,7.6)',t,count=1);open('make_map.py','w').write(t)
c='36.3,32.5,7.6'.split(',');z=float(c[2]);d=open('make_dive.py').read();d=re.sub(r'C = \(.*?\); Z0, Z1 = .*',f'C = ({c[0]},{c[1]}); Z0, Z1 = 3.0, {z}',d);d=re.sub(r'levels = .*',f'levels = {[3.0]+[x for x in(4.3,5.2,6.1,7.0) if x<z-.2]+[z]}',d);open('make_dive.py','w').write(d)
