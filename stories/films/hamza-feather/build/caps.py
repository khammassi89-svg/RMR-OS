import subprocess,re,json
C={
"01":[("يوم بدر، سأل سيدٌ من سادات قريش","On the day of Badr, a lord of Quraysh asked"),("سؤالًا عن مقاتلٍ واحد","a question about a single fighter")],
"02":[("مَن الرجلُ منكم","Who is the man among you"),("المُعلَمُ بريشةِ نعامةٍ في صدره؟","marked with an ostrich feather on his chest?")],
"03":[("ولكي نعرف كيف وصل إلى هذا السؤال","To know how he came to that question"),("نعود إلى مكة","we return to Mecca")],
"04":[("كان أمية بن خلف صديقًا لسعد بن معاذ","Umayya ibn Khalaf was a friend of Sa'd ibn Mu'adh"),("من أهل المدينة","of the people of Medina"),("وفي مكة، قال له سعد إنه سمع من رسول الله ﷺ","In Mecca, Sa'd told him he had heard from the Messenger of God ﷺ"),("خبرًا يخصّه","news that concerned him")],
"05":[("بمكة؟","In Mecca?")],
"06":[("قال سعد: لا أدري","Sa'd said: I do not know"),("ففزع أمية فزعًا شديدًا","Umayya was struck with terror"),("وأقسم ألا يخرج من مكة","and swore he would never leave Mecca")],
"07":[("ثم جاء يوم بدر، ودعا أبو جهل الناس إلى الخروج","Then came Badr, and Abu Jahl called the people to march"),("كره أمية أن يخرج","Umayya did not want to go"),("فأتاه أبو جهل من باب الكبرياء","so Abu Jahl came to him through his pride")],
"08":[("إنك متى ما يراك الناس قد تخلّفت","When the people see that you stayed behind"),("وأنت سيد أهل الوادي","you, the lord of this valley"),("تخلّفوا معك","they will stay behind with you")],
"09":[("أما إذ غلبتني","Since you have overcome me"),("فوالله لأشترينّ أجودَ بعيرٍ بمكة","by God, I will buy the finest camel in Mecca")],
"10":[("ذكّرته زوجته بما قاله سعد","His wife reminded him of what Sa'd had said"),("فقال إنه لن يسير معهم إلا قريبًا","He said he would go with them only a short way"),("وفي كل منزلٍ ينزله، كان يعقل بعيره","At every stop, he kept his camel tied close")],
"11":[("أراد أن يعود","He wanted to turn back"),("لكن الطريق كان يأخذه","but the road kept taking him"),("منزلًا بعد منزل، إلى بدر","stop after stop, to Badr")],
"12":[("المشركون ألف","The idolaters: a thousand"),("والمسلمون ثلاثمائة وبضعة عشر","The Muslims: three hundred and some")],
"13":[("العدد كله في صف أمية","All the numbers were on Umayya's side"),("ومع ذلك، سيخرج من هذا اليوم","Yet he would leave this day"),("وهو يسأل عن رجلٍ واحد","asking about one man")],
"14":[("يذكر أهل السِّيَر أن أول من تقدّم","The biographers say the first to step forward"),("رجلٌ شرس من بني مخزوم","was a fierce man of Banu Makhzum")],
"15":[("أعاهد الله، لأشربنّ من حوضهم","I swear to God, I will drink from their basin"),("أو لأهدمنّه، أو لأموتنّ دونه!","or destroy it, or die before it!")],
"16":[("فخرج إليه حمزة بن عبد المطلب","Hamza ibn Abd al-Muttalib went out to him"),("ولم يشرب الأسود من الحوض","Al-Aswad never drank from the basin")],
"17":[("تقدّم ثلاثة من سادات قريش وطلبوا المبارزة","Three lords of Quraysh came forward and called for a duel"),("عتبة، وأخوه شيبة، وابنه الوليد","Utba, his brother Shayba, and his son al-Walid"),("فخرج إليهم حمزة وعلي وعبيدة بن الحارث","Out to them went Hamza, Ali and Ubayda ibn al-Harith")],
"18":[("وقف شيبة أمام حمزة","Shayba stood before Hamza"),("وكلمة ابن إسحاق في وصف ما حدث قصيرة","Ibn Ishaq's words for what happened are short"),("لم يُمهله","He gave him no respite")],
"19":[("ثم التحم الجيشان","Then the two armies met")],
"20":[("من فوق، ترى صفوف قريش تنفتح","From above, you see the ranks of Quraysh open"),("ومن داخلها، لا يرى الجنود إلا غبارًا، وسيفًا","From within, the soldiers see only dust, and a sword"),("وعلامةً واحدة لا ينسونها: ريشة نعامة","and one mark they will not forget: an ostrich feather")],
"21":[("انهزمت قريش، ووقع أمية في الأسر عند عبد الرحمن بن عوف","Quraysh was defeated. Umayya was captured by Abd al-Rahman ibn Awf"),("وهناك سأل سؤاله","There he asked his question"),("فقال له: ذاك حمزة بن عبد المطلب","He was told: That is Hamza ibn Abd al-Muttalib")],
"22":[("ذاك الذي فعل بنا الأفاعيل","He is the one who did those things to us")],
"23":[("ثم رآه بلال، الذي كان أمية يعذّبه في رمضاء مكة","Then Bilal saw him, whom Umayya used to torture on the burning sand of Mecca"),("فلم ينجُ أمية ذلك اليوم","Umayya did not survive that day")],
"24":[("خرج أمية وهو يخطط للعودة","Umayya set out planning to return"),("وبقي من كلامه وصفٌ لحمزة، قاله خصمه","What remains of his words is a description of Hamza, spoken by his enemy")],
}
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def times(i):
    f=f"voice/t/{i}.wav"; D=dur(f); P=C[i]
    e=subprocess.run(["ffmpeg","-v","info","-i",f,"-af","silencedetect=-34dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
    s=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",e)]; n=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",e)]
    sil=[(a,b) for a,b in zip(s,n) if a>.3 and b<D-.2]
    L=[len(a) for a,_ in P]; T=sum(L); out=[];st=0.;acc=0
    for k,(a,b) in enumerate(P):
        acc+=L[k]
        if k==len(P)-1: out.append((st,D)); break
        g=D*acc/T
        c=[x for x in sil if x[0]>st+.4 and abs(x[1]-g)<2.6]
        if c:
            x=max(c,key=lambda x:(x[1]-x[0])*1.6-abs((x[0]+x[1])/2-g)*.35)
            out.append((st,x[0]+.1)); st=x[1]-.05
        else: out.append((st,g)); st=g
    return out,D
if __name__=="__main__":
    for i in C: o,D=times(i); print(i,round(D,2),[(round(a,2),round(b,2)) for a,b in o])
