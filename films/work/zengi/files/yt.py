"""Official-channel hits in a CC-filtered YouTube search blob: python yt.py blob.json"""
import json,re,sys
h=json.load(open(sys.argv[1]))['rawHtml']
for p in h.split('"videoRenderer":{"videoId":"')[1:]:
    v=p[:11];t=re.search(r'"title":\{"runs":\[\{"text":"([^"]+)',p);l=re.search(r'"lengthText":.*?"simpleText":"([\d:]+)',p);c=re.search(r'"canonicalBaseUrl":"/(@[^"]+)',p)
    if c and c[1] in('@islam_sobhi','@Alluhaydan','@Alqtami'): print(v,l and l[1],c[1],t and t[1])
