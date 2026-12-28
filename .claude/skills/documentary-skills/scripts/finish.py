"""finish.py slug no title release short_date video_id recitation units playlist : bookkeeping of one scheduled film"""
import sys,re,json,shutil,os,subprocess,datetime
slug,no,title,rel,sh,vid,rec,units,pl=sys.argv[1:];R='/home/user/RMR-OS/';P=f'/home/user/OpenMontage/projects/{slug}-doc/'
L=open(R+'films/LIBRARY.md').read().split('\n')
k=max(i for i,l in enumerate(L) if re.match(rf'\| {int(no)-1} \|.*مجدول',l))
L.insert(k+1,f'| {no} | {title} | {datetime.date.today()} | `{slug}-doc/renders/` (يوتيوب + تيك توك + شورت، إنتاج الوكيل الآلي، الدفعة الأسبوعية؛ التلاوة: {rec}) · **مجدول (تلقائيًا)، بتوقيت مكة:** [يوتيوب](https://www.youtube.com/watch?v={vid}) يُعلن {rel} 18:00 · تيك توك {rel} 20:00 · فيسبوك {rel} 21:00 · الشورت {sh} 13:00 (تُضاف بقية الروابط بعد النشر) |')
j=[i for i,l in enumerate(L) if re.match(rf'\| {no} \|.*💡( ⚠️)? \|$',l)];assert len(j)==1,j
L[j[0]]=re.sub('💡( ⚠️)? \\|$','✅ |',L[j[0]])
s=next(i for i,l in enumerate(L) if l.startswith('**ملخص:**'));L[s]=re.sub(r'(\d+) منتهية(.*?)(\d+) فكرة',lambda m:f'{int(m[1])+1} منتهية{m[2]}{int(m[3])-1} فكرة',L[s])
open(R+'films/LIBRARY.md','w').write('\n'.join(L));print(L[s])
t=open(R+'films/automation/schedule.json').read();i=t.index(f'"film": {no},');j=t.index('"status": "producing"',i);assert j-i<400;t=t[:j]+'"status": "scheduled"'+t[j+21:];json.loads(t);open(R+'films/automation/schedule.json','w').write(t)
t=open(R+'films/automation/SCHEDULE.md').read();t=re.sub(rf'(\| {no}\. .*?\| )(?:planned|producing)( \|)',r'\1scheduled\2',t);open(R+'films/automation/SCHEDULE.md','w').write(t);print([l for l in t.split('\n') if f' {no}. ' in l])
p=R+'films/automation/playlists.json';d=json.load(open(p))[pl];t=open(p).read();last=d['order'][-1];assert vid not in d['order'];t=t.replace(f'"{last}"',f'"{last}", "{vid}"');json.loads(t);open(p,'w').write(t)
D=R+f'.claude/skills/documentary-skills/references/{slug}/';os.makedirs(D,exist_ok=True)
for f in f'build.py chain.sh ck.sh enc.sh lens.py make_dive.py make_map.py film.py mkbuild.py mkplan.py mkscript.py plan.txt prep.py rr.sh scenes.py sheet.py short.json sil.py snap.sh tactics.py trim.py'.split()+['artifacts/'+x for x in f'focus.json pixabay.tsv pixabay_photos.tsv pub_cfg.json script.json sfx.tsv sources.md youtube_description.txt {slug}.ar.srt publish/publish.json publish/scheduled.json'.split()]+['artifacts/quran/'+x for x in os.listdir(P+'artifacts/quran') if x.endswith('.json')]:
    os.path.exists(P+f) and shutil.copy(P+f,D+os.path.basename(f))
subprocess.run(['python3',R+'.claude/skills/documentary-skills/scripts/footage_check.py','add',no,slug,P+'artifacts/pixabay.tsv',P+'artifacts/freepik.tsv'],check=True)
subprocess.run(['python3','films/automation/budget.py','log',slug,units],cwd=R,check=True)
