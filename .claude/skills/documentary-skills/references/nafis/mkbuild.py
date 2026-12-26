import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Biruni","Ibn al-Nafis")
t=re.sub(r'LBL = \{.*\}','LBL = {"dimashq": ("دمشق", ""), "qahira": ("القاهرة", ""), "berlin": ("برلين", ""), "freiburg": ("فرايبورغ", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"dimashq", "berlin", "freiburg"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("birds", 0.05)], "s03": [("water", 0.05)], "s04": [("water", 0.06)], "s05": [("crickets", 0.06)], "s06": [("birds", 0.05)], "s07": [("wind_light", 0.05)],
 "s08": [("crickets", 0.05)], "s09": [("water", 0.06)], "s10": [("birds", 0.05)], "s11": [("wind_light", 0.05)], "s12": [("wind_light", 0.05)], "s13": [("wind_light", 0.05)], "s14": [("birds", 0.05)],
 "TITLE": [("crickets", 0.16)], "CREDITS": [("wind_light", 0.14)],
}
""")
sub('<div class="ti-name">البيروني</div><div class="ti-rule"></div><div class="ti-sub">الذي قاس الأرض من قمة جبل</div>','<div class="ti-name">ابن النفيس</div><div class="ti-rule"></div><div class="ti-sub">الذي عرف طريق الدم</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s03', 'فقالوا', 'وتناول', '«ويكتب مثل السيل إذا انحدر»', 'مسالك الأبصار للعمري · عن معجم الأطباء لأحمد عيسى'),
    ('s05', 'أما', None, '«أمّا نحن فعندنا مسائل ونُكتٌ وقواعد، وأمّا أنت فعندك خزائن علوم»', 'القاضي ابن واصل · معجم الأطباء لأحمد عيسى'),
    ('s08', 'والتشريح', None, '«والتشريح يكذّب ما قالوه»', 'ابن النفيس · شرح تشريح القانون'),
    ('s11', 'لو', 'ومن', '«لو لم أعلم أن تصانيفي تبقى بعدي عشرة آلاف سنة ما وضعتها»', 'يُروى عنه · معجم الأطباء لأحمد عيسى'),
    ('s12', 'لا', 'ومات', '«لا ألقى الله تعالى وفي باطني شيءٌ من الخمر»', 'ابن النفيس · مسالك الأبصار للعمري'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s01', 'وأربعٍ', 0, '١٩٢٤م', 'مخطوطٌ في مكتبة برلين'),
    ('s02', 'سبعٍ', 0, '٦٠٧هـ', 'نحو مولده، قرب دمشق'),
    ('s12', 'وثمانين', 0, '٦٨٧هـ', 'وفاته في القاهرة'),
]
""")
sub('_pin("s14", "@وبقي")','_pin("s14", "@لأنه")')
sub('<div class="cl-txt">البيروني</div><div class="ti-name">إلى آخر نفَسٍ يسأل</div>','<div class="cl-txt">ابن النفيس</div><div class="ti-name">ردّ قولًا عمره ألف سنة</div>')
i=t.index('["معجم الأدباء، لياقوت');j=t.index(']',i)+1
t=t[:i]+'["شرح تشريح القانون، لابن النفيس", "مسالك الأبصار، لابن فضل الله العمري", "معجم الأطباء، لأحمد عيسى", "طبقات الشافعية، للسبكي"]'+t[j:]
sub('البيروني · العالم الموسوعي','ابن النفيس · الدورة الدموية الصغرى')
sub('artifacts/biruni.ar.srt','artifacts/nafis.ar.srt')
sub('"بمعالجةٍ لونية، وبحر آرال كما كان قديمًا"','"مُحسَّنة بالذكاء الاصطناعي"')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('البيروني|biruni|Biruni|كاث|s11q',l) and 'PLAN' not in l])
