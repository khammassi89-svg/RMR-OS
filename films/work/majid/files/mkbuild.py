import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Idrisi","Al-Kindi").replace('"s14"','"s13"')
t=re.sub(r'LBL = \{.*\}','LBL = {"kufa": ("الكوفة", ""), "baghdad": ("بغداد", ""), "dimashq": ("دمشق", ""), "istanbul": ("إسطنبول", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"baghdad", "istanbul"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("crickets", 0.05)], "s02": [("birds", 0.05)], "s03": [("birds", 0.04)], "s04": [("wind_light", 0.04)], "s05": [("crickets", 0.04)], "s06": [("crickets", 0.04)], "s07": [("sea", 0.05)], "s08": [("birds", 0.04)],
 "s09": [("wind_light", 0.05)], "s10": [("wind_light", 0.05)], "s11": [("birds", 0.05)], "s12": [("crickets", 0.05)], "s13": [("birds", 0.04)],
 "TITLE": [("wind_light", 0.12)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>','<div class="ti-name">الكندي</div><div class="ti-rule"></div><div class="ti-sub">الرجل الذي عدّ الحروف</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s04', 'وينبغي', 'كان', '«وينبغي لنا ألّا نستحيي من استحسان الحقّ، واقتناء الحقّ من أين أتى»', 'الكندي · كتاب الفلسفة الأولى'),
    ('s11', 'ولكنّ', 'حتى', '«ولكنّ الحقّ أولى ما اتُّبع»', 'سند بن علي · عيون الأنباء'),
    ('s12', 'العاقل', 'والجاهل', '«العاقل يظنّ أن فوق علمه علمًا، فهو أبدًا يتواضع لتلك الزيادة»', 'الكندي · عيون الأنباء'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s03', 'مئتين', 0, '+٢٠٠', 'كتابٍ ورسالة'),
    ('s12', 'ستٍّ', 0, '٢٥٦هـ', 'وفاته في بغداد'),
]
""")
sub('_pin("s13", "@وبقيت")','_pin("s13", "@بل")')
sub('<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>','<div class="cl-txt">الكندي</div><div class="ti-name">لم ييأس، بل بدأ يعدّ</div>')
i=t.index('["نزهة المشتاق في اختراق');j=t.index(']',i)+1
t=t[:i]+'["عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة", "رسالة الكندي في استخراج المعمّى", "كتاب الكندي إلى المعتصم بالله في الفلسفة الأولى"]'+t[j:]
sub('الإدريسي · خريطة العالم','الكندي · فيلسوف العرب')
sub('artifacts/idrisi.ar.srt','artifacts/kindi.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('إدريسي|idrisi|رجار|صقلية',l) and 'PLAN' not in l])
