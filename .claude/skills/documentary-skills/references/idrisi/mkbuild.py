import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Ibn al-Nafis","Al-Idrisi")
t=re.sub(r'LBL = \{.*\}','LBL = {"sabta": ("سبتة", ""), "balarm": ("بلرم", "صقلية"), "barshiluna": ("برشلونة", ""), "tarabulus": ("طرابلس", ""), "mahdiyya": ("المهدية", ""), "qurtuba": ("قرطبة", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"qurtuba", "barshiluna", "balarm"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("sea", 0.05)], "s02": [("sea", 0.06)], "s03": [("sea", 0.07)], "s04": [("wind_light", 0.05)], "s05": [("birds", 0.05)], "s06": [("crickets", 0.05)], "s07": [("wind_light", 0.06)],
 "s08": [("birds", 0.05)], "s09": [("wind_light", 0.04)], "s10": [("wind_light", 0.05)], "s11": [("birds", 0.04)], "s12": [("birds", 0.05)], "s13": [("wind_light", 0.06)], "s14": [("sea", 0.06)],
 "TITLE": [("sea", 0.16)], "CREDITS": [("sea", 0.13)],
}
""")
sub('<div class="ti-name">ابن النفيس</div><div class="ti-rule"></div><div class="ti-sub">الذي عرف طريق الدم</div>','<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s03', 'ولا', 'وأحبّ', '«ولا يعلم أحدٌ ما خلف هذا البحر المظلم»', 'الإدريسي · نزهة المشتاق'),
    ('s03', 'دعني', 'أي', '«دعني أجُل ما بدت لي<br>سفينةٌ أو مطيّة»', 'شعر الإدريسي · الوافي بالوفيات للصفدي'),
    ('s04', 'أنت', 'فأجابه', '«أنت من بيت الخلافة، ومتى كنت بين المسلمين عمل ملوكهم على قتلك، ومتى كنت عندي أمنت على نفسك»', 'رُجار · الوافي بالوفيات للصفدي'),
    ('s07', 'أريد', 'فاختار', '«أريد تحقيق أخبار البلاد بالمعاينة، لا بما يُنقل من الكتب»', 'رُجار · الوافي بالوفيات للصفدي'),
    ('s14', 'ليت', 'رسم', '«ليت شعري أين قبري<br>ضاع في الغربة عمري»', 'شعر الإدريسي · الوافي بالوفيات للصفدي'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'ثلاثٍ', 0, '٤٩٣هـ', 'نحو مولده في سبتة'),
    ('s06', 'خمس', 0, '١٥ سنة', 'من السؤال والبحث'),
    ('s09', 'أربعمئة', 0, '٤٠٠ رطل', 'وزن قرص الفضة'),
    ('s12', 'ثمانٍ', 0, '٥٤٨هـ', 'تمام نزهة المشتاق'),
]
""")
sub('_pin("s14", "@لأنه")','_pin("s14", "@وبقيت")')
sub('<div class="cl-txt">ابن النفيس</div><div class="ti-name">ردّ قولًا عمره ألف سنة</div>','<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>')
i=t.index('["شرح تشريح القانون');j=t.index(']',i)+1
t=t[:i]+'["نزهة المشتاق في اختراق الآفاق، للإدريسي", "الوافي بالوفيات، للصفدي"]'+t[j:]
sub('ابن النفيس · الدورة الدموية الصغرى','الإدريسي · خريطة العالم')
sub('artifacts/nafis.ar.srt','artifacts/idrisi.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('النفيس|nafis|Nafis|دمشق',l) and 'PLAN' not in l])
