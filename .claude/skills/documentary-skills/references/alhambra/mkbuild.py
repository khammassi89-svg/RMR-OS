import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'Damascus and the Umayyad Mosque'","'Granada and the Alhambra'")
t=re.sub(r'LBL = \{.*\}','LBL = {"gharnata": ("غرناطة", ""), "arjuna": ("أرجونة", ""), "wadiash": ("وادي آش", ""), "fas": ("فاس", ""), "qurtuba": ("قرطبة", ""), "ishbiliya": ("إشبيلية", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"arjuna", "fas", "wadiash"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("fountain", 0.05)], "s02": [("wind_light", 0.05)], "s03": [("water", 0.06)], "s04": [("birds", 0.05)], "s05": [("crickets", 0.05)], "s06": [("wind_light", 0.05)], "s07": [("crickets", 0.06)],
 "s08": [("sea", 0.06)], "s09": [("fountain", 0.06)], "s10": [("birds", 0.05)], "s11": [("wind_light", 0.05)], "s12": [("crickets", 0.04)], "s13": [("wind_light", 0.06)], "s14": [("fountain", 0.06)],
 "TITLE": [("birds", 0.16)], "CREDITS": [("fountain", 0.13)],
}
''')
sub('<div class="ti-name">دمشق</div><div class="ti-rule"></div><div class="ti-sub">حكاية الجامع الأموي</div>','<div class="ti-name">الحمراء</div><div class="ti-rule"></div><div class="ti-sub">جدرانٌ تتكلّم</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s08', 'نشأ', 'ثلاثة', '«نشأ ضئيلًا كالشهاب يتوقّد»', 'في وصف ابن زمرك · نفح الطيب للمقّري'),
    ('s09', 'تشابه', 'ومن', '«تشابه جارٍ للعيون بجامدٍ ۞ فلم ندرِ أيًّا منهما كان جاريا»', 'ابن زمرك · منقوش على حوض الأسود'),
    ('s10', 'أنا', 'القاعة', '«أنا الروض قد أصبحتُ بالحسن حاليا ۞ تأمّل جمالي تستفد شرح حاليا»', 'ابن زمرك · منقوش في قاعة الأختين'),
    ('s11', 'بعدنا', None, '«بعدنا وإن جاورتنا البيوت ۞ وجئنا بوعظٍ ونحن صموت»', 'لسان الدين بن الخطيب يرثي نفسه'),
    ('s12', 'وعند', None, '«وعند الله تجتمع الخصوم»', 'المقّري · نفح الطيب'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s02', 'خمسٍ', 0, '٦٣٥هـ', 'ابن الأحمر في غرناطة'),
    ('s04', 'عشرة', 0, '١٠٬٠٠٠ نقش', 'على جدران الحمراء'),
    ('s05', 'ثمانية', 0, '٨٠١٧ قطعة', 'في سقفٍ واحد'),
    ('s06', 'خمسٍ', 0, '٧٥٥هـ', 'عيد الفطر'),
    ('s10', 'ستًّا', 0, '٦٦ قصيدة', 'في ٦٦ عيدًا'),
    ('s11', 'ستٍّ', 0, '٧٧٦هـ', 'سجن فاس'),
]
''')
sub('_pin("s14", "@وتعال")','_pin("s14", "@ولا#1")')
sub('<div class="cl-txt">دمشق</div><div class="ti-name">حكاية الجامع الأموي</div>','<div class="cl-txt">الحمراء</div><div class="ti-name">ولا غالب إلا الله</div>')
i=t.index('["البداية والنهاية، لابن كثير"');j=t.index(']',i)+1
t=t[:i]+'["الإحاطة في أخبار غرناطة، لابن الخطيب", "نفح الطيب، للمقّري", "البيان المغرب، لابن عذاري", "ديوان نقوش الحمراء (المجلس الأعلى للأبحاث، غرناطة)"]'+t[j:]
sub('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ محمد عبادة (CC BY)');sub('youtube.com/@Alluhaydan','youtube.com/@mohoobada')
sub('<div class="cr-name">دمشق · حكاية الجامع الأموي</div>','<div class="cr-name">غرناطة · قصر الحمراء</div>')
sub('artifacts/umayyad.ar.srt','artifacts/alhambra.ar.srt')
sub('gap: 6px; direction: rtl; pointer-events: none; }}','gap: 6px; direction: rtl; pointer-events: none; }}\n      .kin::before {{ content: ""; position: absolute; left: 50%; top: 50%; width: 900px; height: 400px; margin: -200px 0 0 -450px; z-index: -1; background: radial-gradient(closest-side, rgba(10,6,2,.94), rgba(10,6,2,.8) 60%, rgba(10,6,2,0)); }}')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('دمشق|umayyad|الأموي|اللحيدان|Alluhaydan|SLPix|Umayyad',l)])
