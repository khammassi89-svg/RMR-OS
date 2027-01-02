EN='The numerals and zero'
M={'hind':'[("hind", None, 2.0), ("baghdad", "hind", 2.0)]','dimashq':'[("baghdad", None, 2.4), ("dimashq", "baghdad", 2.4)]','gharb':'[("qurtuba", "baghdad", 1.9), ("fas", "qurtuba", 1.9)]','bijaya':'[("bijaya", None, 2.1), ("biza", "bijaya", 2.1)]'}
P={
"s01":"t:rumi ai_hasa@وكان ai_diwan@ليعرف p74704@ثم ai_halqa@وعلامةٌ ai_turab@فمن",
"TITLE":"p175490",
"s02":"dive p334302@هناك ai_lawh@وجعلوا ai_hind@ووضع ai_dayr@وقبله ai_dayr2@اسمه ai_lawh2@بتسع#1",
"s03":"p72300 m:hind@رجلًا ai_mizan@لم p188454@النجوم ai_qasr@فأمر ai_maktaba@وتولّى ai_qasr2@ومن",
"s04":"ai_waraq ai_waraq2@يشرح ai_maktaba2@ضاع ai_halqa_b@إذا p102959@تلك p397239@والصفر ai_fas@بيتٌ",
"s05":"t:alf p315063@لم t:khana@الصفر",
"s06":"ai_turab2 ai_turab_b@يكتبون m:dimashq@وفي ai_maktaba_b@كتب ai_waraq_b@نترك ai_waraq2_b@وفي#1",
"s07":"ai_diwan2 ai_dirham@والقاضي ai_mizan2@ولم p305614@كتب p213026@وفوق",
"s07q":"p265111/12 p119884/12",
"s08":"t:wajhan ai_turab2_b@سمّوها ai_fas2@فالأرقام ai_maktaba2_b@أختان m:gharb@افترقتا",
"s09":"ai_bijaya ai_diwan_b@كان p200898@فاستدعى ai_bijaya2@واسم ai_hasa2@كتب m:bijaya@ثم",
"s10":"ai_biza ai_waraq3@وبدأه ai_hasa2_b@وبها t:kalima@وكتب",
"s11":"ai_biza2 ai_hasa_b@ظلّ ai_mizan_b@وخاف ai_matbaa@ثم ai_matbaa2@فانتصرت p62316@واليوم",
"s12":"ai_hind2 ai_qasr3@وبغداد ai_bijaya_b@والمغرب ai_lawh3@وكان ai_dayr_b@لم ai_waraq3_b@ثم",
"s13":"ai_mizan3 ai_halqa2@فيها ai_maktaba3@وشرحها ai_bijaya2_b@وتعلّمها ai_halqa3@ولولاها",
}
f=(.0,.0,1);g=(.05,.05,.9)
G={n:(n,f) for n in 'hind qasr lawh dayr bijaya biza fas'.split()}|{n:(n,g) for n in 'hasa turab halqa maktaba dirham matbaa mizan'.split()}
G|={'waraq':('waraq',(.06,.25,.68)),'waraq2':('waraq',(.12,.2,.5)),'waraq3':('waraq',(.3,.35,.5)),'diwan':('diwan',(.02,.3,.68)),'diwan2':('diwan',(.3,.4,.6)),'hasa2':('hasa',(.3,.3,.55)),'turab2':('turab',(.15,.15,.55)),'turab3':('turab',(.35,.2,.55)),'halqa2':('halqa',(.25,.25,.5)),'halqa3':('halqa',(.4,.35,.36)),'hind2':('hind',(.3,.35,.62)),'qasr2':('qasr',(.25,.1,.55)),'qasr3':('qasr',(.0,.3,.6)),'lawh2':('lawh',(.25,.2,.5)),'lawh3':('lawh',(.45,.25,.5)),'dayr2':('dayr',(.15,.45,.55)),'bijaya2':('bijaya',(.0,.35,.6)),'biza2':('biza',(.3,.05,.6)),'fas2':('fas',(.15,.3,.6)),'maktaba2':('maktaba',(.5,.1,.47)),'maktaba3':('maktaba',(.05,.15,.55)),'matbaa2':('matbaa',(.15,.15,.55)),'mizan2':('mizan',(.1,.1,.5)),'mizan3':('mizan',(.42,.15,.53))}
CLIPS={'62316':(1,(.0,.1,.62)),'265111':(1,None,14),'119884':(1,None,14),'74704':(1,None),'188454':(1,None),'305614':(1,None)}
FOCUS={'p188454':.37,'p102959':.4,'p74704':.3,'p305614':.5,'p334302':.4,'p72300':.55,'ai_hasa':.5,'ai_hasa_b':.5,'ai_hind':.65,'ai_halqa':.48,'ai_halqa_b':.48,'ai_halqa2':.5,'ai_mizan':.3,'ai_mizan_b':.35,'ai_lawh':.5,'ai_lawh_b':.5,'ai_bijaya':.45,'ai_bijaya_b':.45,'ai_biza':.3,'ai_matbaa':.35,'ai_dayr':.5,'ai_dayr_b':.5,'ai_fas':.3}
LBL={"hind":"الهند","baghdad":"بغداد","dimashq":"دمشق","qurtuba":"قرطبة","fas":"فاس","bijaya":"بجاية","biza":"بيزا"};ABOVE=["baghdad","biza","qurtuba"]
AMB={"s01":("wind_light",.03),"s02":("birds",.05),"s03":("wind_light",.04),"s04":("crickets",.04),"s05":("wind_light",.03),"s06":("birds",.03),"s07":("birds",.04),"s08":("wind_light",.04),"s09":("sea",.05),"s10":("wind_light",.03),"s11":("birds",.03),"s12":("sea",.04),"s13":("wind_light",.03),"TITLE":("wind_light",.08),"CREDITS":("birds",.12)}
TI=('الأرقام والصفر','علامةٌ معناها لا شيء')
QUOTES=[('s02','ووضع','وقبله','«ووضع التسعة الأحرف الهندية، التي يخرج منها جميع الحساب»','تاريخ اليعقوبي'),('s04','إذا','تلك','«إذا لم يبقَ شيء، فضع دائرة، لئلا تخلو الخانة»','الخوارزمي · حساب الهند (من الترجمة اللاتينية)'),('s10','الأشكال','وكتب','«الأشكال التسعة للهند هي هذه»','ليوناردو البيزي (فيبوناتشي) · كتاب الحساب ١٢٠٢م')]
KIN=[('s03','ستٍّ',0,'١٥٦هـ','كتابٌ من الهند في بغداد')]
END=('نعدّ','الصفر','علامةٌ معناها لا شيء')
REFS=["تاريخ اليعقوبي","Dixit Algorizmi (الخوارزمي، الترجمة اللاتينية)","الفصول في الحساب الهندي، للإقليدسي","Liber Abaci، لليوناردو البيزي"]
HEAD='الأرقام والصفر · رحلة علامة'
RECITER=('محمد اللحيدان','Alluhaydan')
MAP=(36,31.5,4.62)
PLACES={'hind':(75.8,23.2),'baghdad':(44.4,33.31),'dimashq':(36.3,33.51),'qurtuba':(-4.78,37.88),'fas':(-5.0,34.03),'bijaya':(5.08,36.75),'biza':(10.4,43.72)}
