import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'Granada and the Alhambra'","'Timbuktu, city of manuscripts'")
t=re.sub(r'LBL = \{.*\}','LBL = {"tinbuktu": ("تنبكتو", ""), "marrakush": ("مراكش", ""), "bamako": ("باماكو", ""), "taghaza": ("تغازى", "قرية الملح"), "qahira": ("القاهرة", ""), "fas": ("فاس", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"marrakush", "taghaza", "qahira"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("water", 0.05), ("crickets", 0.04)], "s02": [("wind_light", 0.05)], "s03": [("wind_light", 0.05)], "s04": [("wind_light", 0.05)], "s05": [("birds", 0.05)], "s06": [("birds", 0.05)], "s07": [("wind_light", 0.06)],
 "s08": [("wind_light", 0.06)], "s09": [("fountain", 0.05)], "s10": [("birds", 0.05)], "s11": [("wind_light", 0.05)], "s12": [("crickets", 0.05)], "s13": [("water", 0.06)], "s14": [("birds", 0.05), ("water", 0.04)],
 "TITLE": [("water", 0.16)], "CREDITS": [("water", 0.13)],
}
''')
sub('<div class="ti-name">الحمراء</div><div class="ti-rule"></div><div class="ti-sub">جدرانٌ تتكلّم</div>','<div class="ti-name">تمبكتو</div><div class="ti-rule"></div><div class="ti-sub">المدينة التي خبّأت كتبها</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s02', 'ما', None, '«ما دنّستها عبادة الأوثان، ولا سجد على أديمها قطّ لغير الرحمن»', 'عبد الرحمن السعدي · تاريخ السودان'),
    ('s06', 'أظنّ', 'وكان#1', '«أظنّ هذا الفقيه شرب ماء زمزم لئلا يملّ في الإقراء»', 'عن الشيخ محمد بغيع · تاريخ السودان'),
    ('s08', 'أنا', 'هذه', '«أنا أقلّ عشيرتي كتبًا، وقد نُهب لي ستّ عشرة مئة مجلد»', 'أحمد بابا التنبكتي · الاستقصا'),
    ('s09', 'إن', 'فنزل', '«إن كانت لك حاجةٌ في الكلام، فانزل إلينا، وارفع عنّا الحجاب»', 'أحمد بابا للسلطان المنصور · الاستقصا'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s04', 'اثنتي', 0, '١٢ سنة', 'والذهب رخيصٌ بمصر'),
    ('s05', 'وللمصحّح', 0, 'نصف مثقال', 'لمن يقرأ وراء الناسخ'),
    ('s07', 'وسقطت', 0, '٩٩٩هـ', 'سقوط سنغاي'),
    ('s11', 'وجلس', 0, '١٠١٦هـ', 'العودة'),
    ('s12', 'ألفين', 0, '٢٠١٢م', 'المسلحون في تنبكتو'),
    ('s13', 'أربعة', 0, '٤٢٠٣', 'مخطوطات ضاعت'),
    ('s14', 'ألفين', 0, '٢٠٢٥م', 'عودة الصناديق'),
]
''')
sub('_pin("s14", "@ولا#1")','_pin("s14", "@تحفظ")')
sub('<div class="cl-txt">الحمراء</div><div class="ti-name">ولا غالب إلا الله</div>','<div class="cl-txt">تمبكتو</div><div class="ti-name">حارسة المتاع</div>')
i=t.index('["الإحاطة في أخبار غرناطة');j=t.index(']',i)+1
t=t[:i]+'["تاريخ السودان، لعبد الرحمن السعدي", "نيل الابتهاج، لأحمد بابا التنبكتي", "مسالك الأبصار، للعمري", "رحلة ابن بطوطة", "وصف إفريقيا، للحسن الوزّان", "الاستقصا، للناصري", "صحيح البخاري", "تقرير تشارلي إنجلش عن إنقاذ المخطوطات (٢٠١٤)"]'+t[j:]
sub('تلاوة الشيخ محمد عبادة (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)');sub('youtube.com/@mohoobada','youtube.com/@Alluhaydan')
sub('<div class="cr-name">غرناطة · قصر الحمراء</div>','<div class="cr-name">تمبكتو · مدينة المخطوطات</div>')
sub('artifacts/alhambra.ar.srt','artifacts/timbuktu.ar.srt')
sub('CREDITS_LEN = 33.0','CREDITS_LEN = 31.0')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('غرناطة|alhambra|الحمراء|عبادة \\(|mohoobada|Alhambra',l)])
