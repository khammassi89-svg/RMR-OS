import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Kindi","Al-Battani")
t=re.sub(r'LBL = \{.*\}','LBL = {"harran": ("حرّان", ""), "raqqa": ("الرقّة", ""), "antakya": ("أنطاكية", ""), "baghdad": ("بغداد", ""), "jiss": ("قصر الجصّ", ""), "nurnberg": ("نورمبرغ", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"harran", "antakya", "jiss", "nurnberg"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("birds", 0.05)], "s03": [("crickets", 0.05)], "s04": [("birds", 0.04)], "s05": [("wind_light", 0.04)], "s06": [("birds", 0.04)], "s07": [("crickets", 0.04)],
 "s08": [("crickets", 0.04)], "s09": [("wind_light", 0.05)], "s10": [("birds", 0.04)], "s11": [("wind_light", 0.05)], "s12": [("crickets", 0.04)], "s13": [("wind_light", 0.05)],
 "TITLE": [("crickets", 0.12)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الكندي</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي عدّ الحروف</div>','<div class="ti-name">البتّانيّ</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي قاس السنة</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s04', 'أشرف', 'وزيادة', '«إن من أشرف العلوم منزلةً… علمَ صناعة النجوم، لما في ذلك من… معرفة مدّة السنين والشهور والمواقيت»', 'البتّانيّ · الزيج الصابئ'),
    ('s08', 'أنه', 27.0, '«قد يجوز أن يُستدرك عليه في أرصاده على طول الزمان، كما استدرك هو على إبرخس»', 'البتّانيّ عن بطليموس · الزيج الصابئ'),
    ('s12', 'لا', 'وعلى', '«لا أعلم أحدًا في الإسلام بلغ مبلغه في تصحيح أرصاد الكواكب، وامتحان حركاتها»', 'صاعد الأندلسيّ · طبقات الأمم'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s03', 'أربعٍ', 0, '٢٦٤–٣٠٦هـ', 'سنوات الرصد في الرقّة'),
    ('s06', 'ثلاثٌ', 0, '٢٣° ٣٥′', 'ميل فلك الشمس'),
    ('s07', 'وخمس', 0, '٣٦٥ يومًا', '٥ ساعات و٤٦ دقيقة و٢٤ ثانية'),
    ('s12', 'ألفٍ', 0, '١٥٣٧م', 'طُبع الزيج باللاتينية'),
]
""")
sub('_pin("s13", "@بل")','_pin("s13", "@ولم#1")')
sub('<div class="cl-txt">الكندي</div><div class="ti-name">لم ييأس، بل بدأ يعدّ</div>','<div class="cl-txt">البتّانيّ</div><div class="ti-name">أقلّ من ثلاث دقائق</div>')
i=t.index('["عيون الأنباء في');j=t.index(']',i)+1
t=t[:i]+'["الزيج الصابئ، للبتّانيّ", "الفهرست، لابن النديم", "طبقات الأمم، لصاعد الأندلسيّ"]'+t[j:]
sub('الكندي · فيلسوف العرب','البتّانيّ · فلكيّ الرقّة')
sub('artifacts/kindi.ar.srt','artifacts/battani.ar.srt')
open('build.py','w').write(t)
