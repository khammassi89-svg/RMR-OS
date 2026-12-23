import re
s=open('/home/user/OpenMontage/projects/muadh-doc/build.py').read()
def rep(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
def block(start,end,new):
    global s
    i=s.index(start); j=s.index(end,i)+len(end); s=s[:i]+new+s[j:]
M=lambda p,f,z,cue=None:'("m", [("%s", %s, %s)], 4%s)'%(p,'"%s"'%f if f else None,z,', "%s"'%cue if cue else '')
V=lambda n,cue=None:'("v", "%s", 5%s)'%(n,', "%s"'%cue if cue else '')
block('LBL = {','}\nRIGHT','LBL = {"makkah": ("مكة", ""), "thawr": ("جبل ثور", ""), "sahil": ("طريق الساحل", ""), "suraqa": ("سراقة", ""), "quba": ("قباء", ""), "madinah": ("المدينة", ""), "yathrib": ("يثرب", "")}\nRIGHT')
block('RIGHT = {','}\n','RIGHT = {"sahil", "suraqa"}\n'); block('LABEL_ABOVE = {','}\n','LABEL_ABOVE = {"makkah", "madinah", "yathrib"}\n')
P={
"s01":[V("p354975"),V("mg_makkah","@ببيتٍ"),V("mg_quba","@مدينةٌ"),M("thawr","makkah",2.4,"@غارٌ"),M("madinah",None,1.3,"@هذه")],
"TITLE":['("v", "p222168", 1)'],
"s02":['("dive", 3.5)',M("makkah",None,1.8,"@يدعو"),M("yathrib",None,1.5,"@يثرب"),V("p2145","@فأذن"),M("makkah",None,2.4,"@وبقي")],
"s03":[M("makkah",None,1.9),V("mg_makkah","@فاجتمع"),V("p174891","@احبسوه،"),M("makkah",None,2.6,"@يأخذوا"),M("makkah",None,1.4,"@وعن")],
"s03q":[V("p307130"),V("p283533"),V("p88498")],
"s04":[M("makkah",None,1.7),V("p176670","@حرّ"),V("p222163","@فإني"),V("p234934","@الصحابةَ")],
"s05":[M("makkah",None,2.2),V("mg_sufra","@تربط"),M("makkah",None,1.6,"@واستأجرا"),M("thawr","makkah",2.8,"@غار")],
"s06":[V("mg_door"),V("mg_bed","@فأمر"),M("makkah",None,2.4,"@يردّ"),V("mg_door","@وخرج")],
"s07":[M("makkah",None,2.2),V("p110724","@والله"),M("makkah",None,1.4,"@مضى"),M("thawr","makkah",2.8,"@الجنوب،")],
"s08":[V("p176666"),V("mg_cave","@غارٌ"),M("thawr",None,2.6,"@يأتيهما"),V("p116411","@بالغنم"),V("p86524","@وتمحو")],
"s09":[M("thawr",None,2.3),V("mg_cave","@لو"),V("p85371","@فقال"),M("thawr",None,2.2,"@ثم")],
"s10":[M("thawr",None,2.4),M("thawr",None,1.6,"@ولم"),M("sahil","thawr",1.8,"@نزل"),M("suraqa","sahil",1.5,"@صعد"),V("p388064","@مرةً"),V("p74456","@أيامٌ")],
"s11":[M("suraqa",None,1.6),V("mg_coast","@ركبًا"),V("p310247","@غاصت"),M("suraqa",None,2.4,"@فعرف")],
"s12":[M("suraqa",None,1.8),V("p217115","@ولم"),M("suraqa",None,1.5,"@فكُتب"),V("mg_coast","@خرج")],
"s13":[M("madinah",None,2.6),V("hf_harra","@الحرّة،"),V("p160630","@ينتظرونه"),M("madinah",None,2.4,"@وفي#1"),V("hf_harra","@يا")],
"s14":[M("quba","suraqa",1.2),V("mg_quba","@وأسّس"),M("madinah","quba",2.8,"@ركب"),V("p122448","@وقال")],
"s15":[M("madinah",None,2.2),M("madinah",None,2.8,"@فيقول"),V("mg_build","@حتى"),V("mg_sufra","@التمر،"),M("madinah",None,1.6,"@فقال:")],
"s16":[M("madinah",None,2.6),V("mg_build","@جدرانه"),M("madinah",None,2.0,"@وكان"),V("p216060","@اللهم"),M("madinah",None,1.4,"@وحول")],
"s17":[M("madinah",None,1.8),V("p178807","@ما"),V("p140918","@ففي")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
block('AMB_SEC = {','\n}\n','''AMB_SEC = {
 "s01": [("wind_light", 0.08)], "TITLE": [("wind_light", 0.20)],
 "s02": [("wind_light", 0.07)], "s03": [("crickets", 0.06)], "s04": [("wind_light", 0.06)], "s05": [("palms", 0.05)],
 "s06": [("crickets", 0.07)], "s07": [("wind_light", 0.07)], "s08": [("crickets", 0.05)], "s09": [("wind_light", 0.06)],
 "s10": [("wind_light", 0.08)], "s11": [("wind_light", 0.08)], "s12": [("wind_light", 0.06)], "s13": [("palms", 0.06)],
 "s14": [("birds", 0.06)], "s15": [("birds", 0.05)], "s16": [("birds", 0.05)], "s17": [("wind_light", 0.07)],
 "CREDITS": [("wind_light", 0.19)],
}
''')
rep('معاذ بن جبل</div><div class="ti-rule">','الهجرة النبوية</div><div class="ti-rule">'); rep('<div class="ti-sub">إمام العلماء','<div class="ti-sub">الطريق إلى المدينة')
block('QUOTES = [\n','\n]\n','''QUOTES = [
    ("s04", "فإني", None, "«فإني قد أُذن لي في الخروج»", "النبي ﷺ لأبي بكر · صحيح البخاري"),
    ("s07", "والله", "ثم", "«والله إنك لخير أرض الله، وأحب أرض الله إلى الله، ولولا أني أُخرجت منك ما خرجت»", "النبي ﷺ · سنن الترمذي"),
    ("s09", "ما", "ثم", "«ما ظنك يا أبا بكر باثنين الله ثالثهما»", "النبي ﷺ · صحيح البخاري ومسلم"),
    ("s13", "يا", None, "«يا معشر العرب، هذا جدّكم الذي تنتظرون»", "صحيح البخاري"),
    ("s14", "فما", None, "«فما رأيت أهل المدينة فرحوا بشيءٍ فرحهم برسول الله ﷺ»", "البراء بن عازب · صحيح البخاري"),
    ("s16", "اللهم", "وحول", "«اللهم إن الأجر أجر الآخرة، فارحم الأنصار والمهاجرة»", "النبي ﷺ · صحيح البخاري"),
    ("s17", "ما", "ففي", "«ما عدّوا من مبعث النبي ﷺ ولا من وفاته، ما عدّوا إلا من مقدمه المدينة»", "سهل بن سعد · صحيح البخاري"),
]
''')
block('KINETIC = [\n','\n]\n','''KINETIC = [
    ("s02", "ثلاث", 0, "١٣", "سنة من الدعوة في مكة"),
    ("s08", "ثلاث", 0, "٣", "ليالٍ في غار ثور"),
    ("s11", "مئةً", 0, "١٠٠", "من الإبل"),
    ("s17", "فاختاروا", 0, "١هـ", "بداية التاريخ الهجري"),
]
''')
rep('"@فالعمر"','"@ففي"')
rep('رضي الله عنه · أعلم الأمة بالحلال والحرام','الطريق الذي بدأ منه تاريخ أمة'); rep('<div class="ti-name">معاذ بن جبل</div></div></div>','<div class="ti-name">الهجرة النبوية</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["صحيح البخاري", "صحيح مسلم", "سنن الترمذي", "السيرة النبوية، لابن هشام", "الطبقات الكبرى، لابن سعد", "جوامع السيرة، لابن حزم", "البداية والنهاية، لابن كثير"])',s)
rep('معاذ بن جبل · إمام العلماء','الهجرة النبوية · الطريق إلى المدينة'); s=s.replace('muadh','hijra').replace('والمعارك ممثلة بأشكال هندسية على الخرائط','والأحداث تُروى بالأماكن والخرائط')
rep('CREDITS_LEN = 38.0','CREDITS_LEN = 31.0')
open('build.py','w').write(s)
