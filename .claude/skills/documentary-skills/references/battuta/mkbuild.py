import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Idrisi","Ibn Battuta")
t=re.sub(r'LBL = \{.*\}','LBL = {"tanja": ("طنجة", ""), "tunis": ("تونس", ""), "iskandariyya": ("الإسكندرية", ""), "dimashq": ("دمشق", ""), "makka": ("مكة", ""), "baghdad": ("بغداد", ""), "shiraz": ("شيراز", ""), "adan": ("عدن", "اليمن"), "kilwa": ("كلوة", "ساحل إفريقية"), "saray": ("السرا", ""), "dihli": ("دهلي", ""), "multan": ("ملتان", "السند"), "khanbaliq": ("خان بالق", "الصين"), "qaliqut": ("قالقوط", ""), "mahal": ("المالديف", ""), "sarandib": ("سرنديب", ""), "qanjanfu": ("قنجنفو", "الصين"), "sijilmasa": ("سجلماسة", ""), "gharnata": ("غرناطة", "الأندلس"), "mali": ("مالي", ""), "zaytun": ("الزيتون", ""), "fas": ("فاس", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"dimashq", "multan", "kilwa", "mahal", "sarandib", "gharnata", "qaliqut", "mali", "adan"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("birds", 0.04)], "s02": [("sea", 0.05)], "s03": [("sea", 0.05)], "s04": [("birds", 0.04)], "s05": [("wind_light", 0.06)], "s06": [("birds", 0.04)], "s07": [("birds", 0.05)],
 "s08": [("crickets", 0.06)], "s09": [("sea", 0.08)], "s10": [("sea", 0.06)], "s11": [("wind_light", 0.04)], "s12": [("wind_light", 0.07)], "s13": [("crickets", 0.04)], "s14": [("sea", 0.05)],
 "TITLE": [("sea", 0.16)], "CREDITS": [("sea", 0.13)],
}
""")
sub('<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>','<div class="ti-name">ابن بطوطة</div><div class="ti-rule"></div><div class="ti-sub">خرج للحج فرأى الدنيا</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s02', 'وفارقت', None, '«وفارقت وطني مفارقة الطيور للوكور»', 'رحلة ابن بطوطة'),
    ('s04', 'أراك', 'ثم', '«أراك تحبّ السياحة والجولان في البلاد»', 'برهان الدين الأعرج · رحلة ابن بطوطة'),
    ('s06', 'وهذا', 'ونال', '«وهذا الملك أحبّ الناس في إسداء العطايا وإراقة الدماء»', 'رحلة ابن بطوطة'),
    ('s07', 'إنما', 'وخرج', '«إنما بعثت إليك لتتوجّه عنّي رسولًا إلى ملك الصين، فإني أعلم حبّك في الأسفار والجولان»', 'السلطان محمد بن تغلق · رحلة ابن بطوطة'),
    ('s10', 'فيا', None, '«فيا شدّ ما تباعدا»', 'رحلة ابن بطوطة'),
    ('s13', 'إياك', None, '«إياك أن تستنكر مثل هذا من أحوال الدول، بما أنك لم تره»', 'الوزير فارس بن ودرار · مقدمة ابن خلدون'),
    ('s14', 'بلغت', 'خرج', '«بلغت بحمد الله مرادي في الدنيا، وهو السياحة في الأرض، وبلغت من ذلك ما لم يبلغه غيري فيما أعلمه»', 'رحلة ابن بطوطة'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'اثنتين', 0, '٢٢ سنة', 'عمره يوم خرج من طنجة'),
    ('s05', 'ثلاث', 0, '٣ فروات', 'في سهول الشمال'),
    ('s11', 'ألفان', 0, '٢٤٠٠', 'في اليوم الواحد بدمشق'),
    ('s13', 'ستٍّ', 0, '٧٥٦هـ', 'تمام الكتاب'),
]
""")
sub('_pin("s14", "@وبقيت")','_pin("s14", "@من#1")')
sub('<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>','<div class="cl-txt">ابن بطوطة</div><div class="ti-name">من طنجة إلى الصين</div>')
i=t.index('["نزهة المشتاق في اختراق');j=t.index(']',i)+1
t=t[:i]+'["تحفة النظار في غرائب الأمصار وعجائب الأسفار (رحلة ابن بطوطة)", "مقدمة ابن خلدون"]'+t[j:]
sub('الإدريسي · خريطة العالم','ابن بطوطة · أمير الرحالة')
sub('artifacts/idrisi.ar.srt','artifacts/battuta.ar.srt')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('إدريسي|idrisi|رجار|صقلية',l) and 'PLAN' not in l])
