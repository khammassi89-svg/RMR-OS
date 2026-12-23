import json,re,sys,subprocess
d=json.load(open(sys.argv[1]));h=d['rawHtml'];vid=sys.argv[2]
i=h.find('ytInitialPlayerResponse')
print('CC:',set(re.findall(r'Creative Commons[^"<\\]{0,60}',h)),'| owner',re.findall(r'"ownerProfileUrl":"([^"]+)"',h)[:1],re.findall(r'"lengthSeconds":"(\d+)"',h)[:1])
subprocess.run(['curl','-sSL','--fail','-o',f'artifacts/quran/src_{vid}.mp3',d['audio']],check=True)
