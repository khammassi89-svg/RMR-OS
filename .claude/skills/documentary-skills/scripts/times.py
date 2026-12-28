import io,contextlib,json
s=open('build.py').read().split('# overlap: each footage')[0].replace('__file__',"'build.py'")
with contextlib.redirect_stdout(io.StringIO()):exec(s)
T=[]
for x in shots:
    d=x['end']-x['start'];T.append(round(x['start']+d*(.85 if x['kind'] in('tac','m','map') else .5),1))
json.dump(T,open('times.json','w'));print(len(T),TOTAL)
