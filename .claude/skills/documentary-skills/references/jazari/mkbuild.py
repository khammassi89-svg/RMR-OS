import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Idrisi","Al-Jazari").replace('"s14"','"s13"')
t=re.sub(r'LBL = \{.*\}','LBL = {"amid": ("آمد", "ديار بكر"), "baghdad": ("بغداد", ""), "mawsil": ("الموصل", ""), "halab": ("حلب", ""), "dimashq": ("دمشق", ""), "qahira": ("القاهرة", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"amid"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("birds", 0.05)], "s02": [("wind_light", 0.05)], "s03": [("birds", 0.04)], "s04": [("crickets", 0.05)], "s05": [("birds", 0.05)], "s07": [("birds", 0.04)],
 "s08": [("crickets", 0.04)], "s09": [("birds", 0.05)], "s10": [("sea", 0.05)], "s11": [("wind_light", 0.04)], "s12": [("wind_light", 0.04)], "s13": [("crickets", 0.05)],
 "TITLE": [("birds", 0.14)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>','<div class="ti-name">الجزري</div><div class="ti-rule"></div><div class="ti-sub">آلاتٌ تتحرّك بالماء</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s03', 'وكلّ', 'فكان', '«وكلّ علمٍ صناعيّ لا يتحقّق بالعمل، فهو مردّدٌ بين الصحة والخلل»', 'الجزري · مقدمة كتابه في صناعة الحيل'),
    ('s07', 'لقد', 'وطلب', '«لقد صنعت أشكالًا عديمة المثل، وأخرجتها من القوّة إلى الفعل، فلا تُضِع ما أتعبت فيه»', 'الملك الصالح ناصر الدين · مقدمة الجزري'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'خمسًا', 0, '٢٥ سنة', 'في خدمة بني أرتق'),
    ('s05', 'تسعًا', 0, '٢٩ كرة', 'في أطول يوم من السنة'),
    ('s11', 'اثني', 0, '١٢ حرفًا', 'مفتاح الصندوق'),
]
""")
sub('_pin("s13", "@وبقيت")','_pin("s13", "@تدقّ")')
sub('<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>','<div class="cl-txt">الجزري</div><div class="ti-name">كتابٌ يعيد الآلات إلى الحياة</div>')
i=t.index('["نزهة المشتاق في اختراق');j=t.index(']',i)+1
t=t[:i]+'["الجامع بين العلم والعمل النافع في صناعة الحيل، للجزري", "ترجمة دونالد هيل ودراسته للكتاب (1974)"]'+t[j:]
sub('الإدريسي · خريطة العالم','الجزري · أبو الروبوتات')
sub('artifacts/idrisi.ar.srt','artifacts/jazari.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('إدريسي|idrisi|رجار|صقلية',l) and 'PLAN' not in l])
