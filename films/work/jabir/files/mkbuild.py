import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Kindi","Jabir")
t=re.sub(r'LBL = \{.*\}','LBL = {"kufa": ("الكوفة", ""), "baghdad": ("بغداد", ""), "khurasan": ("خراسان", ""), "tulaytula": ("طليطلة", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"baghdad", "khurasan", "tulaytula"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("wind_light", 0.05)], "s03": [("birds", 0.04)], "s04": [("crickets", 0.04)], "s05": [("birds", 0.04)], "s06": [("wind_light", 0.04)], "s07": [("wind_light", 0.05)],
 "s08": [("crickets", 0.05)], "s09": [("wind_light", 0.05)], "s10": [("birds", 0.04)], "s11": [("sea", 0.05)], "s12": [("crickets", 0.04)], "s13": [("wind_light", 0.05)],
 "TITLE": [("wind_light", 0.12)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الكندي</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي عدّ الحروف</div>','<div class="ti-name">جابر بن حيّان</div><div class="ti-rule"></div><div class="ti-sub">الكيميائيّ الذي اختلفوا في وجوده</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s03', 'رجلًا', 29.6, '«إن رجلًا فاضلًا يجلس ويتعب، فيصنّف كتابًا يحتوي على ألفي ورقة… ضربٌ من الجهل»', 'ابن النديم · الفهرست'),
    ('s04', 'نذكر', 'فما', '«ما رأيناه فقط، دون ما سمعناه أو قيل لنا أو قرأناه، بعد أن امتحنّاه وجرّبناه»', 'جابر بن حيّان · كتاب الخواصّ'),
    ('s10', 'كان', 'والدَّرِب', '«من كان دَرِبًا كان عالمًا حقًّا، ومن لم يكن دَرِبًا لم يكن عالمًا»', 'من الكتب المنسوبة إلى جابر'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s03', 'مئتي', 0, '~ ٣٧٧هـ', 'ابن النديم يكتب الفهرست'),
    ('s11', 'القرن', 0, 'القرن ١٢م', 'كتاب السبعين باللاتينية'),
]
""")
sub('_pin("s13", "@بل")','_pin("s13", "@امتحنّاه")')
sub('<div class="cl-txt">الكندي</div><div class="ti-name">لم ييأس، بل بدأ يعدّ</div>','<div class="cl-txt">جابر بن حيّان</div><div class="ti-name">امتحنّاه وجرّبناه</div>')
i=t.index('["عيون الأنباء في');j=t.index(']',i)+1
t=t[:i]+'["الفهرست، لابن النديم", "كتاب الخواصّ الكبير، المنسوب إلى جابر بن حيّان", "كتاب السبعين، المنسوب إلى جابر بن حيّان"]'+t[j:]
sub('الكندي · فيلسوف العرب','جابر بن حيّان · الكيمياء')
sub('artifacts/kindi.ar.srt','artifacts/jabir.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('كندي|kindi|شيفر',l) and 'PLAN' not in l])
