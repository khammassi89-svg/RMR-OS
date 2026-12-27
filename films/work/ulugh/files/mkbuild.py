import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Kindi","Ulugh Beg")
t=re.sub(r'LBL = \{.*\}','LBL = {"samarqand": ("سمرقند", ""), "sultaniyya": ("السلطانية", ""), "istanbul": ("إسطنبول", ""), "makka": ("مكّة", ""), "oxford": ("أكسفورد", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"samarqand", "istanbul", "makka", "sultaniyya"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("wind_light", 0.05)], "s03": [("birds", 0.05)], "s04": [("birds", 0.04)], "s05": [("wind_light", 0.04)], "s06": [("wind_light", 0.05)], "s07": [("wind_light", 0.03)],
 "s08": [("crickets", 0.05)], "s09": [("birds", 0.04)], "s10": [("wind_light", 0.05)], "s11": [("wind_light", 0.05)], "s12": [("sea", 0.05)], "s13": [("wind_light", 0.05)],
 "TITLE": [("wind_light", 0.12)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الكندي</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي عدّ الحروف</div>','<div class="ti-name">أولغ بيك</div><div class="ti-rule"></div><div class="ti-sub">السلطان الذي عدّ النجوم</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s04', 'يحفظ', 'ثم', 'يحفظ أكثر القرآن، ويقرأ كلّ يومٍ جزأين أمام الحفّاظ فلا يخطئ', 'من رسالة غياث الدين الكاشيّ إلى أبيه (بالمعنى)'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'السادسة', 0, '١٦ سنة', 'حاكم سمرقند'),
    ('s06', 'أربعين', 0, '~ ٤٠ مترًا', 'نصف قطر القوس'),
    ('s08', 'ألفٌ', 0, '١٠١٨', 'نجمًا في الفهرس'),
    ('s09', 'وستّ', 0, '٣٦٥ يومًا و٦ ساعات', '١٠ دقائق و٨ ثوانٍ'),
    ('s13', 'وتسعمئةٍ', 0, '١٩٠٨م', 'القوس يظهر من جديد'),
]
""")
sub('_pin("s13", "@بل")','_pin("s13", "@وبقي")')
sub('<div class="cl-txt">الكندي</div><div class="ti-name">لم ييأس، بل بدأ يعدّ</div>','<div class="cl-txt">أولغ بيك</div><div class="ti-name">ضاع الملك، وبقي القوس</div>')
i=t.index('["عيون الأنباء في');j=t.index(']',i)+1
t=t[:i]+'["الزيج السلطانيّ، لأولغ بيك", "رسالة غياث الدين الكاشيّ إلى أبيه", "Dictionary of Scientific Biography: Ulugh Beg"]'+t[j:]
sub('الكندي · فيلسوف العرب','أولغ بيك · مرصد سمرقند')
sub('artifacts/kindi.ar.srt','artifacts/ulugh.ar.srt')
open('build.py','w').write(t)
