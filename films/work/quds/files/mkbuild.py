import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'Samarkand and Bukhara'","'al-Quds through the ages'")
t=re.sub(r'LBL = \{.*\}','LBL = {"quds": ("القدس", ""), "madinah": ("المدينة المنورة", ""), "makkah": ("مكة المكرمة", ""), "dimashq": ("دمشق", ""), "halab": ("حلب", ""), "baghdad": ("بغداد", ""), "istanbul": ("إسطنبول", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"halab", "baghdad", "dimashq", "istanbul"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("doves", 0.06)], "s02": [("wind_light", 0.05)], "s03": [("wind_light", 0.05)], "s04": [("birds", 0.05)], "s05": [("doves", 0.05)], "s06": [("birds", 0.05)], "s07": [("wind_light", 0.05)],
 "s08": [("wind_light", 0.07)], "s09": [("crickets", 0.05)], "s10": [("doves", 0.05)], "s11": [("water", 0.05)], "s12": [("wind_light", 0.07)], "s13": [("birds", 0.05)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.15)],
}
''')
sub('if sid == "s14":','if sid == "s13":')
sub('<div class="ti-name">سمرقند وبخارى</div><div class="ti-rule"></div><div class="ti-sub">لؤلؤتا طريق الحرير</div>','<div class="ti-name">القدس</div><div class="ti-rule"></div><div class="ti-sub">عبر العصور</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s03', 'لا', 'ودخل', '«لا تُسكن كنائسهم ولا تُهدم»', 'عهد عمر بن الخطاب لأهل إيلياء · تاريخ الطبري'),
    ('s04', 'إنا', 'فأمر', '«إنا لو استطعنا لزدنا في عمارة هذا المسجد من حليّ نسائنا»', 'رجاء بن حيوة ويزيد بن سلام · البداية والنهاية لابن كثير'),
    ('s06', 'بيت', 'هكذا', '«بيت المقدس طشت ذهبٍ مليء عقارب»', 'مثلٌ قديم نقله المقدسي · أحسن التقاسيم'),
    ('s07', 'أدخل', 'عالمٌ', '«أدخل كل يوم الصخرة، وأغلق بابها على نفسي»', 'أبو حامد الغزالي · المنقذ من الضلال'),
    ('s08', 'ولبث', 'وسكت', '«ولبث الفرنج في البلدة أسبوعًا يقتلون فيه المسلمين»', 'ابن الأثير · الكامل في التاريخ'),
    ('s09', 'والله', None, '«والله إنه كان أكبر غرضي في المبيت بالقدس، أن أسمع أذان المسلمين وتسبيحهم في الليل»', 'الإمبراطور فردريك الثاني · مفرّج الكروب لابن واصل'),
    ('s10', 'هي', 'ولم', '«فهي بناءٌ مستجدّ، على بناءٍ قديم»', 'مجير الدين الحنبلي · الأنس الجليل'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s10', 'خمس', 0, '٦٤٢هـ', 'عودة القدس'),
    ('s11', 'أربعة', 0, '٤ كيلومترات', 'طول السور'),
    ('s12', 'مئةٍ', 0, '+١٣٠ بيتًا', 'هُدمت في أيام'),
]
''')
sub('win("s14")','win("s13")');sub('_pin("s14", "@وبينهما")','_pin("s13", "@ويدير")')
sub('<div class="cl-txt">سمرقند وبخارى</div><div class="ti-name">لؤلؤتا طريق الحرير</div>','<div class="cl-txt">القدس</div><div class="ti-name">عبر العصور</div>')
i=t.index('["معجم البلدان، لياقوت الحموي"');j=t.index(']',i)+1
t=t[:i]+'["تاريخ الرسل والملوك، للطبري", "البداية والنهاية، لابن كثير", "أحسن التقاسيم في معرفة الأقاليم، للمقدسي", "المنقذ من الضلال، للغزالي", "الكامل في التاريخ، لابن الأثير", "مفرّج الكروب في أخبار بني أيوب، لابن واصل", "الأنس الجليل بتاريخ القدس والخليل، لمجير الدين الحنبلي"]'+t[j:]
sub('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ محمد عبادة (CC BY)');sub('youtube.com/@Alluhaydan','youtube.com/@mohoobada')
sub('<div class="cr-name">سمرقند وبخارى · لؤلؤتا طريق الحرير</div>','<div class="cr-name">القدس عبر العصور</div>')
sub('artifacts/samarkand.ar.srt','artifacts/quds.ar.srt')
open('build.py','w').write(t)
print([l[:140] for l in t.split('\n') if re.search('سمرقند|بخارى|amarkand|اللحيدان|haydan',l)])
