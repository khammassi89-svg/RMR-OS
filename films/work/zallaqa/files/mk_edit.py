s=open('edit_build.py').read()
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
s=s.replace("../manzikert-doc/build.py","../zengi-doc/build.py")
cut('P={\n',"block('PLAN",'''P={
"s01":[V("p137828"),V("ai_shops","@فلما"),V("p89745","@من#1"),V("ai_room","@بعد"),V("p219456","@هذه")],
"TITLE":['("v", "p168768", 1)'],
"s02":['("dive", 3.5)',V("p386856","@ولما"),M("halab",None,1.7,"@وسار"),V("p361729","@والفرنج"),V("p283736","@ومدن")],
"s03":[X("dimashq")],
"s04":[V("p145447"),V("p137719","@فقال"),V("p386675","@ثم#1"),V("p107143","@إن"),V("ai_room2","@فقعدوا"),V("p168768b","@فلا")],
"s05":[X("harim")],
"s06":[V("ai_room3"),V("ai_shops2","@فشكت"),V("p366843","@فقال"),V("p9151","@وجميع")],
"s07":[V("p382582"),V("p152820","@وقد")],
"s07q":[V("p235859"),V("p152820b")],
"s08":[V("ai_hall"),V("ai_hall2","@ينصف"),V("p137719b","@ودعاه"),V("ai_hall3","@وأرسل"),V("p201253","@فظهر")],
"s09":[V("p283736b"),V("p9151b","@فقال")],
"s10":[M("dimashq","halab",1.7),V("ai_hall4","@وبنى#1"),M("mawsil",None,1.8,"@النوري"),V("p366843b","@والبيمارستانات"),V("p168768c","@والخانات"),V("p361729b","@ورفع")],
"s11":[V("ai_minbar"),V("ai_minbar2","@وقال"),M("quds",None,1.7,"@وكان"),V("ai_minbar3","@فعمله"),V("p219456b","@ومات")],
"s12":[V("p137828b"),V("p89745b","@فقال"),V("p145447b","@فقال#1"),V("ai_room4","@فمات")],
"s13":[V("ai_minbar4"),M("quds","halab",1.6,"@فتح"),V("p152820c","@وقف"),V("p9151c","@لكنه")],
}
''')
s=s.replace('k!="s08q"','k!="s07q"')
s=s.replace("rep('ألب أرسلان</div><div class=\"ti-rule\">','عماد الدين زنكي</div>","rep('عماد الدين زنكي</div><div class=\"ti-rule\">','نور الدين محمود</div>").replace('ti-sub">ملاذكرد\',\'<div class="ti-sub">استعادة الرُّها\'','ti-sub">استعادة الرُّها\',\'<div class="ti-sub">الملك العادل\'')
cut("block('LBL","N=",'''block('LBL = {','}\\n','LBL = {"mawsil": ("الموصل", ""), "halab": ("حلب", ""), "harim": ("حارم", ""), "dimashq": ("دمشق", ""), "hims": ("حمص", ""), "quds": ("القدس", "")}\\n')\n''')
cut("Q=[","block('QUOTES",'''Q=[("s04","يذكر","فقعدوا","«يذكر لهم ما لقي المسلمون من الفرنج، وما نالهم من القتل والأسر»",N),
("s06","وجميع","فيه.","«وجميع ما بيدي أنا فيه خازنٌ للمسلمين، لا أخونهم فيه»",N),
("s08","قد","فظهر","«قد جئت محاكمًا، فاسلك معي ما تسلك مع الخصوم»",N),
("s11","هذا","وكان","«هذا قد عملناه لينصب بالبيت المقدّس»",N),
("s12","سبحان#1","فمات","«بل سبحان من يعلم هل نجتمع بعد شهرٍ أم لا؟»",N)]
''')
cut('K=[',"block('KIN",'''K=[("s01","ثلاثة",0,"٣ دكاكين","ما أعطاه لزوجته")]\n''')
cut("rep('معركة ملاذكرد","s=re.sub(",'''rep('فتح الرُّها، سنة ٥٣٩ للهجرة</div>','توفّي سنة ٥٦٩ للهجرة</div>'); rep('<div class="ti-name">عماد الدين زنكي</div></div></div>','<div class="ti-name">نور الدين محمود</div></div></div>')\n''')
i=s.index("rep('ألب أرسلان · ملاذكرد'")
s=s[:i]+'''rep('عماد الدين زنكي · استعادة الرُّها','نور الدين محمود · الملك العادل'); s=s.replace('_pin("s13", "@أكمله")','_pin("s13", "@لكنه")').replace('zengi','nuraldin')
rep('تلاوة الشيخ ناصر القطامي (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)'); rep('youtube.com/@Alqtami','youtube.com/@Alluhaydan')
open('build.py','w').write(s)
'''
open('edit_build.py','w').write(s)
import json
u={}
for l in open('artifacts/seen.tsv'):
    r=l.rstrip('\n').split('\t')
    if len(r)>3: u[r[1]]=r
g=open('grade.sh').read().split('done <<L\n')[1].split('L\n}')[0]
ids=list(dict.fromkeys(x.split()[0] for x in g.strip().split('\n')))
with open('artifacts/pixabay.tsv','w') as f:
    f.write("name\tid\tuser\ttags\turl\n")
    for i in ids: r=u[i]; f.write(f"p{i}\t{i}\t{r[2]}\t{r[3]}\thttps://pixabay.com/videos/id-{i}/\n")
open('artifacts/freepik.tsv','w').write('id\tauthor\ttitle\turl\n');open('artifacts/pixabay_photos.tsv','w').write('id\tuser\ttags\turl\n');print(len(ids))
