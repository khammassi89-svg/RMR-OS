"""CC check and mp3 of a YouTube recitation from a Firecrawl job export: python job_audio.py export.json <video id>"""
import json,re,sys,subprocess
def f(o):
    if isinstance(o,dict):
        if 'rawHtml' in o: return o
        o=list(o.values())
    if isinstance(o,list):
        for v in o:
            r=f(v)
            if r: return r
    if isinstance(o,str) and o[:1] in '{[' and 'rawHtml' in o: return f(json.loads(o))
r=f(json.load(open(sys.argv[1])));h=r['rawHtml'];vid=sys.argv[2]
print('CC:',set(re.findall(r'Creative Commons[^"<\\]{0,60}',h)),'| owner',re.findall(r'"ownerProfileUrl":"([^"]+)"',h)[:1],re.findall(r'"lengthSeconds":"(\d+)"',h)[:1])
subprocess.run(['curl','-sSL','--fail','-o',f'artifacts/quran/src_{vid}.mp3',r['audio']],check=True)
