import re
t=open('ref/build.py').read()
def sub(a,b):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,1)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'Cairo and al-Azhar'","'Samarkand and Bukhara'")
t=re.sub(r'LBL = \{.*\}','LBL = {"bukhara": ("بخارى", ""), "samarqand": ("سمرقند", ""), "baghdad": ("بغداد", ""), "sin": ("الصين", ""), "sanaa": ("صنعاء", ""), "dimashq": ("دمشق", ""), "hijaz": ("الحجاز", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"bukhara", "sin", "sanaa", "hijaz", "baghdad", "dimashq"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("wind_light", 0.06)], "s02": [("water", 0.05)], "s03": [("birds", 0.06)], "s04": [("wind_light", 0.06)], "s05": [("birds", 0.05)], "s06": [("doves", 0.05)], "s07": [("wind_light", 0.05)],
 "s08": [("crickets", 0.04)], "s09": [("wind_light", 0.08)], "s10": [("water", 0.05)], "s11": [("doves", 0.05)], "s12": [("birds", 0.05)], "s13": [("water", 0.05)], "s14": [("wind_light", 0.06)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.15)],
}
''')
sub('CREDITS_LEN = 32.0','CREDITS_LEN = 34.0');sub('if sid == "s15":','if sid == "s14":')
sub('<div class="ti-name">القاهرة والأزهر</div><div class="ti-rule"></div><div class="ti-sub">ألف عام من العلم</div>','<div class="ti-name">سمرقند وبخارى</div><div class="ti-rule"></div><div class="ti-sub">لؤلؤتا طريق الحرير</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s01', 'إني', 'كان', '«إني لا أذلّ العلم، ولا أحمله إلى أبواب السلاطين»', 'الإمام البخاري · هدي الساري لابن حجر'),
    ('s03', 'كأنها', 'وكان', '«كأنها السماء للخضرة، وقصورها الكواكب للإشراق، ونهرها المجرّة للاعتراض»', 'حضين بن المنذر · معجم البلدان لياقوت الحموي'),
    ('s04', 'بين', 'لا', '«بين هذه المدينة وبين صنعاء ألف فرسخ»', 'الأصمعي · معجم البلدان لياقوت الحموي'),
    ('s05', 'فكأن', 'وكانت', '«فكأن السماء مكبّةٌ خضراء، مكبوبةٌ على بساطٍ أخضر»', 'ياقوت الحموي · معجم البلدان'),
    ('s09', 'وكان', 'والربعات#1', '«وكان التتار يأتون بالمنابر والربعات، فيطرحونها في الخندق، يطمّونه بها»', 'ابن كثير · البداية والنهاية'),
    ('s10', 'هي', 'ثم#1', '«وهي من أكبر المدن وأحسنها وأتمّها جمالًا»', 'ابن بطوطة · تحفة النظار'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s02', 'بسبعة', 0, '٣٧ فرسخًا', 'بين بخارى وسمرقند'),
    ('s04', 'اثنا', 0, '١٢ بابًا', 'من حديد'),
    ('s08', 'سنة', 0, '٢٥٦هـ', 'وفاة الإمام البخاري'),
    ('s09', 'عشرون', 0, '٢٠ ألف مقاتل', 'في بخارى'),
    ('s13', 'تسعة', 0, '٩٠٠ عام', 'ومئذنة بخارى واقفة'),
]
''')
sub('win("s15")','win("s14")');sub('_pin("s15", "@كأنهم")','_pin("s14", "@وبينهما")')
sub('<div class="cl-txt">القاهرة والأزهر</div><div class="ti-name">ألف عام من العلم</div>','<div class="cl-txt">سمرقند وبخارى</div><div class="ti-name">لؤلؤتا طريق الحرير</div>')
i=t.index('["المواعظ والاعتبار');j=t.index(']',i)+1
t=t[:i]+'["معجم البلدان، لياقوت الحموي", "تحفة النظار في غرائب الأمصار، لابن بطوطة", "البداية والنهاية، لابن كثير", "هدي الساري مقدمة فتح الباري، لابن حجر", "سير أعلام النبلاء، للذهبي", "عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة", "عجائب المقدور في أخبار تيمور، لابن عربشاه"]'+t[j:]
t=re.sub('تلاوة الشيخ [^<"(]*\\(CC BY\\)','تلاوة الشيخ محمد اللحيدان (CC BY)',t);t=re.sub('youtube.com/@(islam_sobhi|mohoobada)','youtube.com/@Alluhaydan',t)
sub('<div class="cr-name">القاهرة والأزهر · ألف عام من العلم</div>','<div class="cr-name">سمرقند وبخارى · لؤلؤتا طريق الحرير</div>')
sub('artifacts/azhar.ar.srt','artifacts/samarkand.ar.srt')
sub('''            mtw.append(f'draw("#r{route_n}",''','''            mtw.append(f'tl.to("#r{route_n}", {{opacity:0, duration:0.4}}, {round(b + 0.6,3)});')
            mtw.append(f'draw("#r{route_n}",''')
open('build.py','w').write(t)
print([l[:140] for l in t.split('\n') if re.search('الأزهر|القاهر|azhar|مصر|Alqtami|qahira',l)])
