import sys;sys.path[:0]=['..','.']
from scn import *
# the travelling pharmacy goes round the villages that have no doctor
V=[(-330,90),(-190,-90),(-20,60),(150,-110),(300,70)];e={};a=[]
for i,(x,y) in enumerate(V):
    e[f'v{i}z']=('zone',box(x,y,42),'n');a.append((round(.02*i,3),'show',f'v{i}z'))
e['l0']=lab('قرى السواد',0,200);a.append((.05,'show','l0'));N=len(V)
for i,(x,y) in enumerate(V):
    c=f'@ومعهم+{.9*i:.1f}'
    if i:
        u,w=V[i-1];e[f'r{i}']=('zone',ray(u+(x-u)*.3,w+(y-w)*.3,u+(x-u)*.7,w+(y-w)*.7,8),'a');a.append((c,'show',f'r{i}'))
    e[f'd{i}']=('zone',box(x,y,42),'a');a.append((f'@ومعهم+{.9*i+.4:.1f}','show',f'd{i}'))
S['qura']=dict(clay,title='خزانة دواءٍ على الطريق',year='أطبّاء يتنقّلون بين القرى',legend=[('n','قريةٌ بلا طبيب'),('a','وصلها الطبيب والدواء')],els=e,acts=a)
# plan of Qalawun's hospital: a court with water, halls around it
e={'c':('zone',rect(-120,-80,120,80),'n'),'p':('zone',circ(0,0,30),'b'),'lc':lab('الفناء',0,58)};a=[(0.0,'show','c'),(.01,'show','p'),(.02,'show','lc')]
for k,(r,t,q,lx,ly) in enumerate([((-120,-210,120,-95),'العيون','@العيون',0,-152),((-330,-80,-135,80),'الجرحى','@للجرحى',-232,0),((135,-80,330,80),'النساء','@للنساء',232,0),((-120,95,120,210),'الحمّى','@الحمّى',0,152)]):
    e[f'h{k}']=('zone',rect(*r),'acga'[k]);e[f'n{k}']=lab(t,lx,ly);a+=[(q,'show',f'h{k}'),(q,'show',f'n{k}')]
S['aqsam']=dict(clay,title='لكلّ مرضٍ مكان',year='بيمارستان قلاوون في القاهرة · رسمٌ توضيحيّ',legend=[('b','الماء الجاري')],els=e,acts=a)
finish(S)
