import re
s=open('../hudaybiyyah-doc/build.py').read()
def rep(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
def block(start,end,new):
    global s
    i=s.index(start); j=s.index(end,i)+len(end); s=s[:i]+new+s[j:]
M=lambda p,f,z,cue=None:'("m", [("%s", %s, %s)], 4%s)'%(p,'"%s"'%f if f else None,z,', "%s"'%cue if cue else '')
V=lambda n,cue=None:'("v", "%s", 5%s)'%(n,', "%s"'%cue if cue else '')
X=lambda n,cue=None:'("tac", "%s", 5%s)'%(n,', "%s"'%cue if cue else '')
P={
"s01":[V("p78847"),V("f3384951","@واليوم"),M("makkah",None,2.4,"@واجتمع"),V("ai_alley","@وهم"),V("p176669","@فماذا")],
"TITLE":['("v", "p220131", 1)'],
"s02":['("dive", 3.5)',M("hud",None,1.9,"@عُقد"),X("watir","@فدخلت")],
"s03":[M("madinah","makkah",1.6),V("p84577","@فوعده"),V("p203681","@وأحسّت"),M("makkah","madinah",1.5,"@فلم"),V("f3384963","@وتجهّز")],
"s04":[X("march")],
"s05":[M("makkah",None,2.0),V("ai_fires","@فإذا"),V("p257593","@فقال"),M("makkah",None,1.6,"@ثم"),V("p65934","@وأُعلن"),V("ai_arms","@ومن"),V("ai_alley","@ومن#1")],
"s06":[X("pass"),V("p328725","@فلما"),V("p344380","@هذا")],
"s07":[X("entry"),V("p7262","@ودخل#1"),M("makkah",None,2.6,"@ويرجّع")],
"s08":[M("makkah",None,2.2),M("makkah",None,2.9,"@فجعل")],
"s08q":[V("p102377"),V("p32290"),V("p24216")],
"s09":[V("ai_key"),M("makkah",None,2.4,"@فدخل"),V("p16138","@وبلالٌ#1"),M("makkah",None,2.8,"@فدخل#1")],
"s10":[M("makkah",None,1.9),V("p138588","@ويروي"),V("p334716","@قال#2"),V("ai_arms","@سنواتٌ")],
"s11":[V("ai_key"),V("p199105","@هاك"),V("p208333","@وأجارت"),M("makkah",None,1.8,"@فصار")],
"s12":[M("madinah","makkah",1.6),V("p198488","@هاجرتُ"),M("madinah",None,2.2,"@فأقبلوا")],
}
P["s13"]=[M("makkah",None,2.4),V("p61277X","@إن")]
P["s13"]=[M("makkah",None,2.4),V("p1154","@إن"),M("makkah",None,1.7,"@وأقام"),M("madinah","makkah",1.6,"@ثم#1")]
P["s14"]=[M("makkah","madinah",1.5),V("p328725b","@وكان"),V("p126910","@ومن")]
P["s14"]=[M("makkah","madinah",1.5),V("p61277","@وكان"),V("p126910","@ومن")]
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s08q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s08=("wind_light",.05),s09=("birds",.05),s11=("birds",.05),s12=("birds",.05),s13=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('صلح الحديبية</div><div class="ti-rule">','فتح مكة</div><div class="ti-rule">'); rep('<div class="ti-sub">نصرٌ بلا قتال','<div class="ti-sub">يوم العفو')
B="صحيح البخاري"
Q=[("s05","من#1",None,"«من دخل دار أبي سفيان فهو آمن، ومن ألقى السلاح فهو آمن، ومن أغلق بابه فهو آمن»","النبي ﷺ · صحيح مسلم"),
("s06","هذا",None,"«هذا يومٌ يعظّم الله فيه الكعبة، ويومٌ تُكسى فيه الكعبة»","النبي ﷺ · "+B),
("s10","اذهبوا","سنواتٌ","«اذهبوا فأنتم الطلقاء»","رواه ابن إسحاق · سيرة ابن هشام"),
("s11","هاك","وأجارت","«هاك مفتاحك يا عثمان، اليوم يوم برٍّ ووفاء»","سيرة ابن هشام"),
("s12","هاجرتُ","فأقبلوا","«هاجرتُ إلى الله وإليكم، والمحيا محياكم، والممات مماتكم»","النبي ﷺ للأنصار · صحيح مسلم"),
("s13","إن","وأقام","«إن الله حرّم مكة يوم خلق السماوات والأرض، فهي حرامٌ بحرام الله إلى يوم القيامة»","النبي ﷺ · "+B)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s01","عشرة",0,"١٠٬٠٠٠","عادوا معه إلى مكة"),("s08","ثلاثمئةٍ",0,"٣٦٠","نصبًا حول البيت"),("s13","تسعة",0,"١٩ يومًا","أقامها في مكة")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('ذو القعدة، السنة السادسة للهجرة','رمضان، السنة الثامنة للهجرة'); rep('<div class="ti-name">صلح الحديبية</div></div></div>','<div class="ti-name">فتح مكة</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["صحيح البخاري", "صحيح مسلم", "السيرة النبوية، لابن هشام", "البداية والنهاية، لابن كثير"])',s)
rep('صلح الحديبية · نصر بلا قتال','فتح مكة · يوم العفو'); s=s.replace('win("s16")','win("s14")').replace('_pin("s16", "@ثم")','_pin("s14", "@ومن")').replace('hudaybiyyah','fath-makkah')
rep('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ ناصر القطامي (CC BY)'); rep('youtube.com/@Alluhaydan','youtube.com/@Alqtami')
open('build.py','w').write(s)
