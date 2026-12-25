"""Put plan.py's shot plan into build.py (footage_check.py reads the clip names there)."""
import re
t=open('build.py').read();p='PLAN = '+open('plan.py').read().strip()+'\n'
i=t.index('PLAN = ');j=t.index('# natural sound bed',i);open('build.py','w').write(t[:i]+p+'\n'+t[j:])
