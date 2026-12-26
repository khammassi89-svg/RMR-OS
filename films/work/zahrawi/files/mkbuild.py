import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Ibn al-Haytham (Alhazen)","Al-Zahrawi (Albucasis)")
t=re.sub(r'LBL = \{.*\}','LBL = {"qurtuba": ("قرطبة", ""), "tulaytula": ("طليطلة", ""), "munbilyih": ("مونبلييه", ""), "salirnu": ("ساليرنو", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"tulaytula", "munbilyih", "salirnu", "qurtuba"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("water", 0.06)], "s03": [("birds", 0.05)], "s04": [("crickets", 0.05)], "s05": [("wind_light", 0.05)], "s06": [("birds", 0.05)], "s07": [("wind_light", 0.05)],
 "s08": [("birds", 0.05)], "s09": [("wind_light", 0.05)], "s10": [("water", 0.05)], "s11": [("wind_light", 0.06)], "s12": [("water", 0.05)], "s13": [("birds", 0.05)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.13)],
}
""")
sub('<div class="ti-name">ابن الهيثم</div><div class="ti-rule"></div><div class="ti-sub">الضوء الذي دخل من الباب</div>','<div class="ti-name">الزهراوي</div><div class="ti-rule"></div><div class="ti-sub">الطبيب الذي رسم آلاته</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s04', 'الأطباء', 'والسبب', '«الأطباء بالاسم كثير، وبالفعل قليل، ولا سيّما في صناعة اليد»', 'أبقراط · نقله الزهراوي في المقالة الثلاثين'),
    ('s04', 'يكن', None, '«من لم يكن عالمًا بما ذكرنا من التشريح، لم يخلُ أن يقع في خطأٍ يقتل الناس به»', 'الزهراوي · المقالة الثلاثون من التصريف'),
    ('s06', 'فخذوا', 'وحذّرهم', '«فخذوا لأنفسكم بالحزم والحياطة، ولمرضاكم بالرفق والتثبّت»', 'الزهراوي · المقالة الثلاثون من التصريف'),
    ('s06', 'وليكن', None, '«وليكن حذركم أشدّ من رغبتكم وحرصكم»', 'الزهراوي · مقدّمة الباب الثاني'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'خمسٍ', 0, '٣٢٥هـ', 'بدء بناء الزهراء'),
    ('s03', 'ثلاثون', 0, '٣٠ مقالة', 'في كتابٍ واحد'),
    ('s11', 'الأربعمئة', 0, 'بعد ٤٠٠هـ', 'وفاة الزهراوي'),
    ('s12', 'ألفٍ', 0, '١٤٩٧م', 'طبعة البندقية'),
]
""")
sub('_pin("s13", "@ومن")','_pin("s13", "@واستعملوا")')
sub('<div class="cl-txt">ابن الهيثم</div><div class="ti-name">ومن الله نستمدّ المعونة</div>','<div class="cl-txt">الزهراوي</div><div class="ti-name">الرفق والتثبّت</div>')
i=t.index('["عيون الأنباء في');j=t.index(']',i)+1
t=t[:i]+'["التصريف لمن عجز عن التأليف، المقالة الثلاثون في العمل باليد، لأبي القاسم الزهراوي", "عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة", "جذوة المقتبس، للحميدي", "رسالة في فضل الأندلس، لابن حزم"]'+t[j:]
sub('ابن الهيثم · أبو البصريات','الزهراوي · أبو الجراحة')
sub('artifacts/haytham.ar.srt','artifacts/zahrawi.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('هيثم|haytham|Haytham|البصريات|القفطي',l)])
