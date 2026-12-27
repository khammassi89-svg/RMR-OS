import re
t=open('ref/build.py').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:80]
    t=t.replace(a,b,n)
def block(start,end,new):
    global t
    i=t.index(start);j=t.index(end,i)+len(end);t=t[:i]+new+t[j:]
t=t.replace("Al-Idrisi","Ibn Firnas").replace('"s14"','"s13"')
t=re.sub(r'LBL = \{.*\}','LBL = {"qurtuba": ("قرطبة", ""), "baghdad": ("بغداد", ""), "misr": ("مصر", ""), "qayrawan": ("القيروان", ""), "malmsbury": ("إنجلترا", "")}',t,count=1)
t=re.sub(r'LABEL_ABOVE = \{.*\}','LABEL_ABOVE = {"qurtuba"}',t,count=1)
block('PLAN = {','\n}\n',open('plan.txt').read())
block('AMB_SEC = {','\n}\n',"""AMB_SEC = {
 "s01": [("wind_light", 0.05)], "s02": [("birds", 0.05)], "s03": [("birds", 0.04)], "s04": [("wind_light", 0.04)], "s05": [("crickets", 0.04)], "s06": [("crickets", 0.05)], "s07": [("birds", 0.05)],
 "s08": [("wind_light", 0.06)], "s09": [("wind_light", 0.05)], "s10": [("birds", 0.04)], "s11": [("wind_light", 0.05)], "s12": [("birds", 0.05)], "s13": [("crickets", 0.05)],
 "TITLE": [("wind_light", 0.12)], "CREDITS": [("birds", 0.12)],
}
""")
sub('<div class="ti-name">الإدريسي</div><div class="ti-rule"></div><div class="ti-sub">الذي رسم العالم على الفضة</div>','<div class="ti-name">عباس بن فرناس</div><div class="ti-rule"></div><div class="ti-sub">رجلٌ طار، ثم عاش</div>')
block('QUOTES = [\n','\n]\n',"""QUOTES = [
    ('s03', 'له', 'وقال', '«له شخصٌ إنسيّ، وفطنةُ جنّي»', 'نقله الصفدي في وصف ابن فرناس'),
    ('s08', 'واحتال', 'تخيّل', '«واحتال في تطيير جثمانه، وكسا نفسه الريش، ومدّ له جناحين، وطار في الجوّ مسافةً بعيدة»', 'المقّري · نفح الطيب'),
    ('s12', 'يطمّ', 'أي', '«يطمّ على العنقاء في طيرانها، إذا ما كسا جثمانه ريش قشعمِ»', 'مؤمن بن سعيد'),
]
""")
block('KINETIC = [\n','\n]\n',"""KINETIC = [
    ('s02', 'ثلاثةً', 0, '٣ أمراء', 'الحكم وعبد الرحمن ومحمد'),
    ('s12', 'أربعٍ', 0, '٢٧٤هـ', 'وفاته في قرطبة'),
]
""")
sub('_pin("s13", "@وبقيت")','_pin("s13", "@إنه")')
sub('<div class="cl-txt">الإدريسي</div><div class="ti-name">ضاعت الفضة وبقيت الخريطة</div>','<div class="cl-txt">عباس بن فرناس</div><div class="ti-name">من أوائل من جرّبوا</div>')
i=t.index('["نزهة المشتاق في اختراق');j=t.index(']',i)+1
t=t[:i]+'["نفح الطيب من غصن الأندلس الرطيب، للمقّري", "الوافي بالوفيات، للصفدي"]'+t[j:]
sub('الإدريسي · خريطة العالم','عباس بن فرناس · حلم الطيران')
sub('artifacts/idrisi.ar.srt','artifacts/firnas.ar.srt')
sub('محمد اللحيدان (CC BY)','محمد عبادة (CC BY)');sub('youtube.com/@Alluhaydan','youtube.com/@mohoobada')
open('build.py','w').write(t)
print([l[:160] for l in t.split('\n') if re.search('إدريسي|idrisi|رجار|صقلية',l) and 'PLAN' not in l])
