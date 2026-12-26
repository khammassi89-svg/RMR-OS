import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'Timbuktu, city of manuscripts'","'Ibn Sina (Avicenna)'")
t=re.sub(r'LBL = \{.*\}','LBL = {"bukhara": ("بخارى", ""), "kurkanj": ("كُركانج", ""), "nasa": ("نسا", ""), "tus": ("طوس", ""), "jurjan": ("جرجان", ""), "hamadhan": ("همذان", ""), "isfahan": ("أصفهان", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"kurkanj", "bukhara", "hamadhan", "isfahan", "nasa"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("crickets", 0.05)], "s02": [("birds", 0.05)], "s03": [("crickets", 0.05)], "s04": [("birds", 0.05)], "s05": [("wind_light", 0.05)], "s06": [("wind_light", 0.06)], "s07": [("wind_light", 0.05)],
 "s08": [("crickets", 0.05)], "s09": [("birds", 0.05)], "s10": [("wind_light", 0.05)], "s11": [("wind_light", 0.06)], "s13": [("wind_light", 0.05)], "s14": [("wind_light", 0.05), ("sea", 0.03)], "s15": [("birds", 0.05)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.13)],
}
''')
sub('<div class="ti-name">تمبكتو</div><div class="ti-rule"></div><div class="ti-sub">المدينة التي خبّأت كتبها</div>','<div class="ti-name">ابن سينا</div><div class="ti-rule"></div><div class="ti-sub">مكتبةٌ في رأس رجل</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s03', 'تردّدتُ', 'ثم#1', '«تردّدتُ إلى الجامع، وصلّيتُ، وابتهلتُ إلى مبدع الكلّ، حتى فتح لي المنغلق»', 'ابن سينا · عيون الأنباء لابن أبي أصيبعة'),
    ('s04', 'هذا', 'ثم', '«هذا كتابٌ لا سبيل إلى فهمه»', 'ابن سينا · عيون الأنباء'),
    ('s05', 'فتفرّد', None, '«فتفرّد أبو علي بما حصّله من علومها»', 'ابن خلّكان · وفيات الأعيان'),
    ('s06', 'لمّا', 'وفي', 'لمّا عظُمتُ فليس مصرٌ واسعي<br>لمّا غلا ثمني عدِمتُ المشتري', 'شعر ابن سينا · عيون الأنباء'),
    ('s10', 'دخولي', None, 'دخولي باليقين كما تراه<br>وكلّ الشكّ في أمر الخروج', 'شعر ابن سينا · عيون الأنباء'),
    ('s13', 'المدبّر', 'ويروي', '«المدبّر الذي كان يدبّر بدني قد عجز عن التدبير، والآن فلا تنفع المعالجة»', 'ابن سينا · عيون الأنباء'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s03', 'ست', 0, '١٦ سنة', 'والأطباء يقرؤون عليه'),
    ('s04', 'أربعين', 0, '٤٠ مرة', 'قرأ الكتاب ولم يفهمه'),
    ('s05', 'ثماني', 0, '١٨ سنة', 'وقد قرأ الخزانة'),
    ('s06', 'خمسًا', 0, '٢٥ سنة', 'لزم الجوزجاني أستاذه'),
    ('s11', 'أربعة', 0, '٤ أشهر', 'في قلعة فردجان'),
    ('s14', 'ثمانٍ', 0, '٤٢٨هـ', 'وفاته بهمذان'),
    ('s14', 'ألفٍ', 0, '١٥٩٣م', 'القانون بالعربية في روما'),
]
''')
sub('_pin("s14", "@تحفظ")','_pin("s15", "@يقول")')
sub('<div class="cl-txt">تمبكتو</div><div class="ti-name">حارسة المتاع</div>','<div class="cl-txt">ابن سينا</div><div class="ti-name">ختمةٌ كل ثلاثة أيام</div>')
i=t.index('["تاريخ السودان، لعبد');j=t.index(']',i)+1
t=t[:i]+'["عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة", "وفيات الأعيان، لابن خلّكان", "القانون في الطب، لابن سينا", "تهافت الفلاسفة، للغزالي"]'+t[j:]
sub('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ محمد عبادة (CC BY)');sub('youtube.com/@Alluhaydan','youtube.com/@mohoobada')
sub('<div class="cr-name">تمبكتو · مدينة المخطوطات</div>','<div class="cr-name">ابن سينا · الشيخ الرئيس</div>')
sub('artifacts/timbuktu.ar.srt','artifacts/ibnsina.ar.srt')
sub('CREDITS_LEN = 31.0','CREDITS_LEN = 26.0')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('تمبكتو|timbuktu|تنبكتو|اللحيدان \\(|Alluhaydan|السعدي',l)])
sub('if sid == "s14":','if sid == "s15":');sub('cvo = win("s14")','cvo = win("s15")')
sub('<div class="q-txt">{esc(txt)}</div>','<div class="q-txt">{esc(txt).replace("&lt;br&gt;", "<br>")}</div>')
open('build.py','w').write(t)
sub('{v["text"]} \\uFD3F','{v["text"]}\\u00a0\\uFD3F');open('build.py','w').write(t)
