h=open("../hamza/film.ass",encoding="utf-8-sig").read().split("[Events]")[0]
o=h+"[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
def d(a,b,s,x,y,t,e=""): 
    global o; f=lambda q:f"0:00:{q:05.2f}"; o+=f"Dialogue: 1,{f(a)},{f(b)},{s},,0,0,0,,{{\\pos({x},{y})\\fad(350,300){e}}}{t}\n"
def c(a,b,ar,en): d(a,b,"AR",960,985,"\u202b"+ar+"\u202c"); d(a,b,"EN",960,1034,en)
c(1.3,3.9,"هاتان عيناك الآن","These are your eyes now"); c(4.1,6.4,"أنت أمية بن خلف، في الطريق إلى بدر","You are Umayya ibn Khalaf, on the road to Badr")
c(7.2,9.8,"شيء يقترب داخل الغبار","Something is coming inside the dust")
c(15.6,19.7,"لم تر وجهًا. رأيت ريشة نعامة","You saw no face. You saw an ostrich feather")
c(21,24.9,"والآن أنت الأسير","Now you are the captive")
d(27.5,31.6,"BIG",960,440,"\u202bصاحب الريشة\u202c"); d(28,31.6,"SUB",960,620,"\u202bبعينيه\u202c"); d(28,31.6,"SUBE",960,710,"FIRST-PERSON TEST, 0 CREDITS")
open("pov.ass","w",encoding="utf-8-sig").write(o)
