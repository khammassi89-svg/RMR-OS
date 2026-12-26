import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Zahrawi (Albucasis)","Al-Razi (Rhazes)")
t=re.sub(r'LBL = \{.*\}','LBL = {"rayy": ("الريّ", ""), "baghdad": ("بغداد", ""), "bistam": ("بسطام", ""), "siqilliya": ("صقلية", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"rayy", "bistam", "siqilliya"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("birds", 0.05)], "s03": [("water", 0.05)], "s04": [("wind_light", 0.05)], "s05": [("birds", 0.05)], "s06": [("water", 0.06)], "s07": [("crickets", 0.05)],
 "s08": [("wind_light", 0.05)], "s09": [("birds", 0.05)], "s10": [("birds", 0.05)], "s11": [("wind_light", 0.05)], "s12": [("crickets", 0.05)], "s13": [("wind_light", 0.05)], "s14": [("water", 0.05)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.13)],
}
""")
sub('<div class="ti-name">الزهراوي</div><div class="ti-rule"></div><div class="ti-sub">الطبيب الذي رسم آلاته</div>','<div class="ti-name">الرازي</div><div class="ti-rule"></div><div class="ti-sub">الطبيب الإنسان</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s07', 'فإذا', 'علامةٌ', '«فإذا رأيت الحمّى الدائمة بكربٍ وقلقٍ وغمٍّ شديدٍ دائم، فاعلم أنه أخصّ العلامات بالحصبة»', 'الرازي · كتاب الحاوي في الطب'),
    ('s10', 'ينبغي', 'وقال', '«ينبغي للطبيب أن يوهم المريض أبدًا الصحّة، ويرجّيه بها، وإن كان غير واثقٍ بذلك، فمزاج الجسم تابعٌ لأخلاق النفس»', 'الرازي · عيون الأنباء لابن أبي أصيبعة'),
    ('s10', 'إن', 'وإذا', '«إن استطاع الحكيم أن يعالج بالأغذية دون الأدوية، فقد وافق السعادة»', 'الرازي · عيون الأنباء لابن أبي أصيبعة'),
    ('s13', 'قد', 'وتوفّي', '«قد نظرتُ من الدنيا حتى مللت»', 'الرازي · عيون الأنباء لابن أبي أصيبعة'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'إحدى', 0, '٢٥١هـ', 'مولده في الريّ'),
    ('s07', 'أربعة', 0, '١٤ بابًا', 'رسالة الجدري والحصبة'),
    ('s12', 'عشرين', 0, '٢٠٬٠٠٠ ورقة', 'في عامٍ واحد'),
    ('s12', 'خمس', 0, '١٥ سنة', 'في الجامع الكبير'),
    ('s14', 'ألفٍ', 0, '١٩٨٠م', 'نهاية الجدري'),
]
""")
sub('if sid == "s13"','if sid == "s14"');sub('win("s13")','win("s14")')
sub('_pin("s13", "@واستعملوا")','_pin("s14", "@ويكتب")')
sub('<div class="cl-txt">الزهراوي</div><div class="ti-name">الرفق والتثبّت</div>','<div class="cl-txt">الرازي</div><div class="ti-name">طبيب الفقراء</div>')
i=t.index('["التصريف لمن');j=t.index(']',i)+1
t=t[:i]+'["عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة", "الفهرست، لابن النديم", "الفرج بعد الشدّة، للقاضي التنوخي", "الحاوي في الطب، والسيرة الفلسفية، لأبي بكر الرازي", "رسالة في فهرست كتب الرازي، للبيروني"]'+t[j:]
sub('الزهراوي · أبو الجراحة','الرازي · الطبيب الإنسان')
sub('artifacts/zahrawi.ar.srt','artifacts/razi.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('زهراوي|zahrawi|Zahrawi|الجراحة|التصريف',l)])
