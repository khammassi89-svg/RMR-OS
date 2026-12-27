import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Idrisi","Ibn Khaldun")
t=re.sub(r'LBL = \{.*\}','LBL = {"tunis": ("تونس", ""), "fas": ("فاس", ""), "gharnata": ("غرناطة", ""), "ishbiliya": ("إشبيلية", ""), "bijaya": ("بجاية", ""), "qala": ("قلعة ابن سلامة", ""), "qahira": ("القاهرة", ""), "iskandariyya": ("الإسكندرية", ""), "dimashq": ("دمشق", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"ishbiliya", "bijaya", "iskandariyya", "dimashq"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.06)], "s02": [("birds", 0.05)], "s03": [("wind_light", 0.05)], "s04": [("birds", 0.04)], "s05": [("birds", 0.05)], "s06": [("wind_light", 0.06)], "s07": [("crickets", 0.04)],
 "s08": [("wind_light", 0.04)], "s09": [("wind_light", 0.05)], "s10": [("sea", 0.07)], "s11": [("wind_light", 0.05)], "s12": [("crickets", 0.05)], "s13": [("birds", 0.04)], "s14": [("wind_light", 0.05)],
 "TITLE": [("wind_light", 0.16)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>','<div class="ti-name">ابن خلدون</div><div class="ti-rule"></div><div class="ti-sub">لماذا تسقط الدول؟</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s08', 'الدولة', 'تقيمها', '«الدولة لها أعمارٌ طبيعية كما للأشخاص»', 'مقدمة ابن خلدون'),
    ('s09', 'الظلم', 'فإذا', '«الظلم مؤذنٌ بخراب العمران»', 'مقدمة ابن خلدون'),
    ('s13', 'مثلي', 'ووهبها', '«مثلي لا يبيع من مثلك»', 'التعريف بابن خلدون ورحلته غربًا وشرقًا'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'اثنتين', 0, '٧٣٢هـ', 'مولده في تونس'),
    ('s03', 'سبع', 0, '١٧ سنة', 'عمره حين مات أبواه'),
    ('s06', 'أربعة', 0, '٤ أعوام', 'في قلعة ابن سلامة'),
    ('s13', 'ثمانٍ', 0, '٨٠٨هـ', 'وفاته في القاهرة'),
]
""")
sub('_pin("s14", "@وبقيت")','_pin("s14", "@ليعرفوا")')
sub('<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>','<div class="cl-txt">ابن خلدون</div><div class="ti-name">زالت الدول وبقي الكتاب</div>')
i=t.index('["نزهة المشتاق في اختراق');j=t.index(']',i)+1
t=t[:i]+'["مقدمة ابن خلدون", "التعريف بابن خلدون ورحلته غربًا وشرقًا"]'+t[j:]
sub('الإدريسي · خريطة العالم','ابن خلدون · مؤسس علم الاجتماع')
sub('artifacts/idrisi.ar.srt','artifacts/khaldun.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('إدريسي|idrisi|رجار|صقلية',l) and 'PLAN' not in l])
