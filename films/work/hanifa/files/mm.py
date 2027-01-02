import re
t=open('make_map.py').read();t=re.sub(r'PLACES = \{.*?\n\}','PLACES = '+repr({"kufa":(44.4,32.03),"basra":(47.7,30.39),"baghdad":(44.4,33.31),"ghazza":(34.46,31.5),"dimashq":(36.3,33.51)}),t,flags=re.S);t=re.sub(r'C = \(.*?\)','C = (41.5,31.6,6.3)',t,count=1);open('make_map.py','w').write(t)
c='41.5,31.6,6.3'.split(',');z=float(c[2]);d=open('make_dive.py').read();d=re.sub(r'C = \(.*?\); Z0, Z1 = .*',f'C = ({c[0]},{c[1]}); Z0, Z1 = 3.0, {z}',d);d=re.sub(r'levels = .*',f'levels = {[3.0]+[x for x in(4.3,5.2,6.1,7.0) if x<z-.2]+[z]}',d);open('make_dive.py','w').write(d)
