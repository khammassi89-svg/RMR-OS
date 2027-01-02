"""fct.py : every saved Firecrawl answer -> /tmp/src/<last url part>.txt (plain text, no links or vowel marks); prints new files. `fct.py grep FILE N word...` shows N characters around each word"""
import glob,json,re,sys,os,urllib.parse as u
D='/tmp/src/';os.makedirs(D,exist_ok=True)
strip=lambda t:re.sub('[ً-ْٰـ]','',t)
if sys.argv[1:2]==['grep']:
    t=open(D+sys.argv[2]).read();n=int(sys.argv[3])
    for w in sys.argv[4:]:
        for m in list(re.finditer(strip(w),t))[:3]:print(f'[{w} @{m.start()}]',t[max(0,m.start()-n):m.end()+n].replace('\n',' '),'\n')
    sys.exit()
for f in glob.glob('/root/.claude/projects/-home-user-RMR-OS/*/tool-results/mcp-Firecrawl-blob-*.json'):
    o=D+'.'+os.path.basename(f)
    if os.path.exists(o):continue
    open(o,'w');d=json.load(open(f))
    if 'markdown' in d:n=u.unquote(d['metadata'].get('sourceURL',d['metadata']['url'])).rstrip('/').split('/');n='_'.join(n[-2:]);t=d['markdown']
    elif 'web' in d.get('data',{}):n='search_'+os.path.basename(f)[-12:-5];t='\n\n'.join(x['url']+'\n'+(x.get('title')or'')+'\n'+(x.get('description')or'') for x in d['data']['web'])
    else:print('?',f,list(d));continue
    t=strip(re.sub(r'\]\((?:[^()]|\([^)]*\))*\)','',t).replace('[','').replace('\\','') if n[:7]!='search_' else t);n=re.sub(r'[^\w.-]','_',n)[:80]+'.txt';open(D+n,'w').write(t);print(n,len(t))
