S={}
shape=[lambda x,y,r:circ(x,y,r),lambda x,y,r:box(x,y,r*.88),lambda x,y,r:[ll(x,y-r),ll(x+r,y+r*.8),ll(x-r,y+r*.8)],lambda x,y,r:[ll(x,y-r*1.1),ll(x+r*.8,y),ll(x,y+r*1.1),ll(x-r*.8,y)],lambda x,y,r:rect(x-r,y-r*.4,x+r,y+r*.4)]
# each letter replaced by a strange shape
e={};a=[]
for k,c in enumerate('الكتب'):
    x=280-140*k;e[f'q{k}']=('zone',box(x,-90,44),'b');e[f'h{k}']=lab(c,x,-90);e[f'l{k}']=('zone',ray(x,-38,x,48,7),'c');e[f's{k}']=('zone',shape[k](x,100,44),'a')
    a+=[(f'@فتبدّل+{.12*k:.2f}','show',f'q{k}'),(f'@فتبدّل+{.12*k:.2f}','show',f'h{k}'),(f'@بحرفٍ+{.2*k:.2f}','show',f'l{k}'),(f'@بحرفٍ+{.2*k+.15:.2f}','show',f's{k}')]
S['tabdil']=dict(clay,title='الكتابة المعمّاة',year='كلّ حرفٍ يصير شكلًا آخر',legend=[('b','الحرف'),('a','الشكل الذي يحلّ مكانه')],els=e,acts=a)
# how often each letter comes back (heights are only an order, not numbers)
e={};a=[]
for k,(c,h,q) in enumerate([('ا',270,'@الألف'),('ل',200,'@واللام'),('م',150,'@بعدها+.3'),('ه',130,'@بعدها+.5'),('و',122,'@بعدها+.7'),('ي',116,'@بعدها+.9'),('ن',104,'@بعدها+1.1'),('ظ',9,'@الظاء')]):
    x=315-90*k;e[f'b{k}']=('zone',rect(x-30,140-h,x+30,140),'c' if c=='ظ' else 'a' if k<2 else 'b');e[f'n{k}']=lab(c,x,176);a+=[(q,'show',f'b{k}'),(q,'show',f'n{k}')]
S['adad']=dict(clay,title='الحروف ليست سواء',year='كم مرّةً يعود كلّ حرف في كلام العرب',legend=[('a','كثير'),('b','متوسّط'),('c','نادر')],els=e,acts=a)
# order of the letters against the order of the shapes
e={};a=[]
for k in range(5):
    x=280-140*k;h=[120,92,72,56,42][k];e[f'u{k}']=('zone',rect(x-34,-60-h,x+34,-60),'b');e[f'un{k}']=lab('المهو'[k] if k!=2 else 'م',x,-30) if 0 else lab('المهو'[k],x,-30)
    e[f'v{k}']=('zone',rect(x-34,190-h,x+34,190),'a');e[f'w{k}']=('zone',shape[k](x,222,17),'a');e[f'j{k}']=('zone',ray(x,-8,x,190-h-8,7),'c')
    a+=[(f'@وعُدّ+{.25*k:.2f}','show',f'u{k}'),(f'@وعُدّ+{.25*k:.2f}','show',f'un{k}'),(f'@أشكال+{.25*k:.2f}','show',f'v{k}'),(f'@أشكال+{.25*k:.2f}','show',f'w{k}'),(['@أمام#0','@أمام#1','@وستبدأ','@وستبدأ+.25','@وستبدأ+.5'][k],'show',f'j{k}')]
S['tartib']=dict(clay,title='الأول أمام الأول',year='ترتيب الحروف وترتيب الأشكال',legend=[('b','حروف اللغة'),('a','أشكال الرسالة'),('c','المقابلة')],els=e,acts=a)
# the canal seen from the side: its head was dug lower than the rest
bed=[(330,40),(120,40),(40,-40),(-330,-40)]
e={'bed':('zone',[ll(x,y+40) for x,y in bed]+[ll(-330,150),ll(330,150)],'a'),'wat':('zone',[ll(330,30),ll(74,30),ll(120,78),ll(330,78)],'b'),
 'l1':lab('أول النهر',225,-30),'l2':lab('باقي النهر',-160,-40),'l3':lab('الماء واقف',225,115)}
a=[('@أول','show','bed'),('@أول','show','l1'),('@باقيه،','show','l2'),('@أخفض','show','wat'),('@يجري','show','l3')]
S['mizan']=dict(clay,title='خطأٌ في الحفر',year='مقطعٌ للنهر الجعفري من الجانب',legend=[('a','قاع النهر'),('b','الماء')],els=e,acts=a)
CL=list(S)
