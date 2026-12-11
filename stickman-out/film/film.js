// THE WOLF'S SUPPER. A man crossing the desert at dusk runs from a wolf, drops his bag,
// and the wolf takes the bag to her cubs instead of chasing him.
const GYD=DGY,HS=.66;
// ---- hero: walk in, stop, run to the rock, later step away from it ----
const W1=makeWalk({pts:[[200,GYD],[760,GYD]],t0:.3,t1:5.4,steps:8,s:HS});
const RUN=makeWalk({pts:[[760,GYD],[2560,GYD]],t0:11,t1:15.9,steps:12,s:HS,r:.08});
const W2=makeWalk({pts:[[2560,GYD],[2420,GYD]],t0:25.4,t1:27,steps:2,s:HS});
const walkOf=t=>t<11?W1:t<24?RUN:W2;
function hero(t){const w=walkOf(t),q=w.at(t),face=t<16?1:-1,running=t>11&&t<15.9;
 const p={x:q.c[0],y:standY(q.c[1],q.s),s:q.s,face,breath:t*(t>10.5&&t<24?6:2.2),blink:blinkAt(t,[1.6,4.2,7.4,12.5,17.2,20.4,23.1,26.2,28.6]),time:t,
  bend:running?.16*ease(seg(t,11,11.5))*(1-ease(seg(t,15.4,15.9))):(t>16&&t<25.5?kf(t,[[16,.04],[17,.1],[22.5,.1],[23.5,.04]]):0),
  look:kf(t,[[0,.3],[5.6,.3],[6.1,-.85],[11,-.85],[11.2,.4],[15.9,.4],[16,.75],[30,.75]]),
  lookY:kf(t,[[0,.4],[5.5,.4],[6,0],[30,0]]),
  brow:kf(t,[[0,.2],[5.8,.2],[6.2,.9],[16,1],[21.5,1],[22.3,.7],[26.5,.5],[27.6,.2]]),
  sad:kf(t,[[0,.35],[5.8,.35],[6.2,.8],[21.5,.8],[22.3,.55],[26.5,.4],[27.6,.1]]),
  wide:kf(t,[[0,0],[6,0],[6.3,1],[21.6,1],[22.4,.4],[26,0]]),
  open:kf(t,[[0,0],[8.7,0],[9.2,.55],[10.6,.55],[11,.3],[15.9,.3],[16.3,.45],[21.4,.45],[22,0]]),
  mouth:kf(t,[[0,.25],[5.8,.25],[6.2,.12],[22,.12],[22.4,.2],[26.6,.2],[27.6,.85],[30,.85]]),tilt:kf(t,[[0,0],[22,0],[22.4,-.1],[26,-.1],[26.6,0]])};
 return walkPose(p,q)}
// ---- bag: on the hip, falls at DROP, lies on the sand, wolf picks it up, drops it by the cubs ----
const DROP=14.6,HBAG=(p)=>[p.x-p.face*70*p.s,p.y+(TH-30)*p.s+Math.sin((p.time||0)*16)*(p.walk?6:0)];
const BAGS=HBAG(hero(DROP)),BAGL=[BAGS[0]+110,GYD-8];
// ---- wolf: trots in, stares and howls, gallops after him, stops at the bag, carries it to the cubs ----
const WSTOP=BAGL[0]-252,WHOME=1440;
function wolfX(t){if(t<6.3)return lerp(-1400,-350,ramp(t,4,6.3));if(t<18)return lerp(-350,WSTOP,ramp(t,10.6,18,.12));if(t<22.2)return WSTOP;return lerp(WSTOP,WHOME,ramp(t,22.2,27))}
function wolfDist(t){const a=Math.min(t,6.3),b=clamp(t,6.3,18),c=Math.max(t,22.2);return Math.abs(lerp(-1400,-350,ramp(a,4,6.3))+1400)+Math.abs(lerp(-350,WSTOP,ramp(b,10.6,18,.12))+350)+Math.abs(lerp(WSTOP,WHOME,ramp(c,22.2,27))-WSTOP)}
function wolf(t){const X=wolfX(t),v=(wolfX(t+.05)-wolfX(t-.05))/.1,gait=Math.abs(v)<20?0:t>10&&t<18.2?2:1,stride=gait==2?150:95;
 return {X,Y:GYD,s:1,face:t<22.1?1:-1,ph:wolfDist(t)/stride*Math.PI,gait,t,
  head:kf(t,[[0,.25],[6.3,.25],[6.6,0],[8.2,0],[8.6,.35],[10.6,.35],[11,.15],[17.6,.15],[18.4,.55],[19.2,.85],[20.2,.85],[20.5,1],[20.9,1],[21.4,.1],[22,.1],[22.4,.25],[27.2,.25],[27.6,.75],[28.1,.75],[28.6,.2]]),
  howl:kf(t,[[0,0],[6.8,0],[7.2,1],[8,1],[8.4,0]]),mouth:kf(t,[[0,0],[6.9,0],[7.2,.9],[8,.9],[8.3,.15],[10.6,.15],[11,.6],[17.8,.6],[18.2,0],[20.3,0],[20.5,.7],[20.8,.2],[27.5,.2],[27.7,.7],[28,0]]),
  tail:kf(t,[[0,0],[22,0],[23,.2],[27,.3],[28,.8]]),eyeH:kf(t,[[0,4],[6.4,4],[6.6,2.8],[21,2.8],[21.5,4.5]])}}
function bagAt(t,wo){if(t<DROP){const p=hero(t);return {p:HBAG(p),a:0,held:'hero'}}
 if(t<20.7){const u=seg(t,DROP,DROP+.45),b=Math.abs(Math.sin(seg(t,DROP+.45,DROP+.75)*Math.PI))*14*(t<DROP+.75?1:0);return {p:[lerp(BAGS[0],BAGL[0],u),lerp(BAGS[1],BAGL[1],u*u)-Math.sin(u*Math.PI)*40-b],a:u*1.6+(t>DROP+.45?-0.05:0)*0,held:null,land:u}}
 if(t<27.7){const tip=wolfTip(wo);return {p:[tip[0],tip[1]+46],a:Math.sin(t*7)*.12,held:'wolf'}}
 const u=seg(t,27.7,28.05);return {p:[lerp(wolfTip(wolf(27.7))[0],WHOME-250,u),lerp(wolfTip(wolf(27.7))[1]+46,GYD-8,u)],a:u*1.4,held:null}}
function drawBag(x,b,s){x.save();x.translate(b.p[0],b.p[1]);x.rotate(b.held=='hero'?0:b.land!==undefined?Math.min(1.57,b.land*1.57):b.a);x.scale(s,s);
 x.fillStyle='#8A4E2E';x.beginPath();x.roundRect(-46,-34,92,70,14);x.fill();x.fillStyle='#6E3B22';x.beginPath();x.roundRect(-46,-34,92,30,[14,14,6,6]);x.fill();x.fillStyle='#E8C27A';x.fillRect(-6,-10,12,14);
 x.strokeStyle='#5A2E1C';x.lineWidth=7;x.beginPath();x.moveTo(-30,-32);x.quadraticCurveTo(0,-62,30,-32);x.stroke();x.restore()}
// ---- cubs ----
function pups(t){const up=ease(seg(t,25.3,26.1)),hop=t>26.6?Math.abs(Math.sin((t-26.6)*6))*14*(1-seg(t,29,30)):0;
 return [[MOUND[0]-70,0],[MOUND[0]+60,.7]].map(([px,o])=>({X:px,Y:lerp(DGY+30,MOUND[1]+6,up)-Math.abs(Math.sin((t-26.6)*6+o))*(t>26.6?14:0),s:.5,face:1,gait:0,t:t+o,head:.1,tail:.6+.4*Math.sin(t*8+o),mouth:t>26.8?.3+.3*Math.sin(t*5+o):0,C:PUP}))}

const CUT=[0,120,195,255,330,420,480,570,660,720,900];
const camF=(x,z,f,b)=>({x,y:GYD-(f*H-H/2)/z,z,b});
FILM={dur:30,cuts:CUT,fadeIn:.8,fadeOut:1.2,
 cam(s,u,t){const e=ease(u),hx=hero(t).x;return [
  camF(lerp(760,900,e),lerp(.6,.63,e),.78,[1,.5,0,2]),                       // 1 wide: the desert, the walker
  camF(lerp(560,700,e),1.25,.86,[3,1.5,0,4]),                                // 2 medium: walking, stops, looks back
  camF(lerp(-330,-300,e),lerp(1.45,1.6,e),.84,[5,3,0,6]),                     // 3 the wolf on the sand, howls
  {x:762,y:lerp(530,524,u),z:lerp(2.5,2.85,e),b:[14,10,0,10]},               // 4 close: fear
  camF(lerp(900,1650,u),.55,.8,[1,.4,0,2]),                                   // 5 wide chase
  camF(lerp(2060,2140,e),2.1,.95,[10,7,0,8]),                                 // 6 insert: the bag falls
  camF(lerp(2220,2300,e),.95,.85,[3,1.5,0,4]),                                // 7 at the rock, wolf arrives
  camF(lerp(BAGL[0]-280,BAGL[0]-250,e),lerp(2.1,2.2,e),.92,[10,6,0,8]),       // 8 close: wolf takes the bag
  {x:2575,y:lerp(530,524,u),z:lerp(2.45,2.6,e),b:[14,10,0,10]},              // 9 close: puzzled
  camF(lerp(2080,1960,e),lerp(.6,.64,e),.8,[1,.5,0,2])][s]},                  // 10 wide: the cubs
 warm(t){return .2+.6*ease(seg(t,24,29))},
 draw(t,cam,s){const wo=wolf(t),hp_=hero(t),bg=bagAt(t,wo);
  let x=layer('sky',cam,.2);desertSky(x,t);
  x=layer('far',cam,.4);desertFar(x);
  x=layer('mid',cam,.7);desertMid(x);
  x=layer('gnd',cam);desertGround(x);x.save();clipAboveMound(x);for(const p of pups(t))wolfActor(x,p);x.restore();mound(x);drawRock(x);
  x=layer('act',cam);
  softShadow(x,wo.X+wo.face*10,GYD+4,170,12);wolfActor(x,wo);
  softShadow(x,hp_.x,GYD+4,90,10);
  const hp=actor(x,'hero',HERO,hp_,cam,'rgba(255,200,150,1)',1);
  if(bg.held=='hero'){x.strokeStyle='#5A2E1C';x.lineWidth=9*HS;x.lineCap='round';x.beginPath();x.moveTo(hp.x+hp.face*58*HS,hp.y+28*HS);x.lineTo(bg.p[0],bg.p[1]-30*HS);x.stroke()}
  if(!bg.held)softShadow(x,bg.p[0],GYD+2,44,5);
  drawBag(x,bg,bg.held=='hero'?HS:.85);
  if(bg.held=='wolf'){contact('mouth-bag',wolfTip(wo),[bg.p[0],bg.p[1]-46])}
  x=layer('fg',cam,1.4);sandLip(x);
  comp([['sky',cam.b[0]*1.3],['far',cam.b[0]],['mid',cam.b[1]],['gnd',cam.b[1]*.4],['act',cam.b[2]],['fg',cam.b[3]]])},
 plants(){return {walk:W1.plants(),run:RUN.plants(),walk2:W2.plants()}}};
// sound events on the picture's clock
say(6.85,'howl');say(10.7,'growl');say(DROP,'bagoff');say(DROP+.45,'bagland');say(20.45,'grab');say(27.75,'bagland');say(26.7,'yip');say(27.2,'yip2');
// wolf paw falls: one event each half stride while moving
{let pn=null;for(let f=0;f<900;f++){const t=f/30,w=wolf(t),i=Math.floor(w.ph/Math.PI*2);if(w.gait&&pn!==null&&i!==pn)say(t,'paw',{g:w.gait,x:w.X});pn=i}}
