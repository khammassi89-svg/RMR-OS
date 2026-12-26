import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
sub("'al-Quds through the ages'","'Damascus and the Umayyad Mosque'")
sub('GAP = 0.5','GAP = 0.4');sub('CREDITS_LEN = 34.0','CREDITS_LEN = 33.0')
t=re.sub(r'LBL = \{.*\}','LBL = {"dimashq": ("دمشق", ""), "madinah": ("المدينة المنورة", ""), "makkah": ("مكة المكرمة", ""), "gharnata": ("غرناطة", ""), "samarqand": ("سمرقند", ""), "istanbul": ("القسطنطينية", "")}',t,1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"dimashq", "istanbul", "samarqand", "gharnata"}',t,1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("doves", 0.06)], "s02": [("water", 0.05)], "s03": [("wind_light", 0.05)], "s04": [("birds", 0.05)], "s05": [("birds", 0.05)], "s06": [("doves", 0.05)], "s07": [("wind_light", 0.05)],
 "s08": [("doves", 0.05)], "s09": [("wind_light", 0.07)], "s10": [("crickets", 0.05)], "s11": [("water", 0.05)], "s12": [("crickets", 0.05)], "s13": [("wind_light", 0.06)], "s14": [("birds", 0.05)],
 "TITLE": [("wind_light", 0.18)], "CREDITS": [("water", 0.15)],
}
''')
sub('if sid == "s13":','if sid == "s14":')
sub('<div class="ti-name">القدس</div><div class="ti-rule"></div><div class="ti-sub">عبر العصور</div>','<div class="ti-name">دمشق</div><div class="ti-rule"></div><div class="ti-sub">حكاية الجامع الأموي</div>')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ('s02', 'إن', None, '«إن كانت الجنة في الأرض، فدمشق لا شكّ فيها»', 'نقله ابن جبير · رحلة ابن جبير'),
    ('s04', 'إنكم', 'فأحببت', '«إنكم تفخرون على الناس بأربع: بهوائكم، ومائكم، وفاكهتكم، وحمّاماتكم»', 'الوليد بن عبد الملك · البداية والنهاية لابن كثير'),
    ('s06', 'أما', 'فختموا', '«أما إذا فعلتم ذلك فهو صدقةٌ لله، يكون في سقف هذا المسجد»', 'صاحبة الرصاص · البداية والنهاية لابن كثير'),
    ('s08', 'كنت', 'وبلغ', '«ما كنت أظن أن يبني المسلمون مثل هذا البناء»', 'رسول ملك الروم · البداية والنهاية لابن كثير'),
    ('s11', 'تتخيّله', None, '«بتدبيرٍ عجيب تتخيّله الأوهام سحرًا»', 'ابن جبير في وصف الساعة · رحلة ابن جبير'),
    ('s14', 'فكان', 'احترقت', '«فكان هذا الوقف جبرًا للقلوب»', 'ابن بطوطة · تحفة النظّار'),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ('s09', 'إحدى', 0, '٤٦١هـ', 'الحريق الأول'),
    ('s10', 'ثمانين', 0, '٨٠ مجلدًا', 'تاريخ دمشق لابن عساكر'),
    ('s13', 'ألفٍ', 0, '١٨٩٣م', 'حريق الجامع'),
]
''')
sub('win("s13")','win("s14")');sub('_pin("s13", "@ويدير")','_pin("s14", "@وتعال")')
sub('<div class="cl-txt">القدس</div><div class="ti-name">عبر العصور</div>','<div class="cl-txt">دمشق</div><div class="ti-name">حكاية الجامع الأموي</div>')
i=t.index('["تاريخ الرسل والملوك، للطبري"');j=t.index(']',i)+1
t=t[:i]+'["البداية والنهاية، لابن كثير", "تاريخ دمشق، لابن عساكر", "رحلة ابن جبير", "تحفة النظّار، لابن بطوطة", "أبحاث تاريخ الفلك عن ابن الشاطر"]'+t[j:]
sub('تلاوة الشيخ محمد عبادة (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)');sub('youtube.com/@mohoobada','youtube.com/@Alluhaydan')
sub('<div class="cr-name">القدس عبر العصور</div>','<div class="cr-name">دمشق · حكاية الجامع الأموي</div>')
sub('artifacts/quds.ar.srt','artifacts/umayyad.ar.srt')
open('build.py','w').write(t)
print([l[:140] for l in t.split('\n') if re.search('القدس|quds|عبادة|mohoobada',l)])
