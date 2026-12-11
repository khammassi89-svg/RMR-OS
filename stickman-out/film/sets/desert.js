// ===== SET: desert at dusk. Dunes in layers, low sun, sand floor on GY, a sandstone rock and a small mound. =====
const DGY=930,ROCKX=2630,MOUND=[1230,DGY-150];
function desertSky(x,t){let g=x.createLinearGradient(0,-400,0,760);g.addColorStop(0,'#3F3480');g.addColorStop(.4,'#7A56A0');g.addColorStop(.68,'#C96BB0');g.addColorStop(.86,'#FF8F7A');g.addColorStop(1,'#FFC66E');x.fillStyle=g;x.fillRect(-1500,-1500,W+3000,3000);
 x.fillStyle='rgba(52,40,92,.45)';for(const c of [[200,90,700,50],[1200,40,820,60],[1900,170,560,40],[700,230,520,30]]){x.beginPath();x.ellipse(c[0]+Math.sin(t*.05+c[0])*20,c[1],c[2],c[3],0,0,7);x.fill()}
 g=x.createRadialGradient(1380,700,10,1380,700,900);g.addColorStop(0,'rgba(255,236,180,.9)');g.addColorStop(.25,'rgba(255,190,120,.4)');g.addColorStop(1,'rgba(255,160,120,0)');x.fillStyle=g;x.fillRect(-1500,-1500,W+3000,3000);
 x.fillStyle='#FFE2A8';x.beginPath();x.arc(1380,712,88,Math.PI,0);x.fill()}
function duneBand(x,base,amp,seed,col,x0=-2200,x1=4600){const r=rng(seed),ph=[r()*6,r()*6,r()*6];x.fillStyle=col;x.beginPath();x.moveTo(x0,base+600);
 for(let px=x0;px<=x1;px+=30){const y=base-amp*(.55*Math.sin(px/520+ph[0])+.3*Math.sin(px/230+ph[1])+.15*Math.sin(px/97+ph[2]));x.lineTo(px,y)}x.lineTo(x1,base+600);x.closePath();x.fill()}
function desertFar(x){duneBand(x,712,26,4,'#B4628A');duneBand(x,730,18,6,'#A55580');
 // flat mesa far away
 x.fillStyle='#8E4C78';x.beginPath();x.moveTo(-600,716);x.lineTo(-520,640);x.lineTo(-160,630);x.lineTo(-90,716);x.closePath();x.fill()}
function desertMid(x){duneBand(x,790,44,11,'#C9706E');
 let g=x.createLinearGradient(0,740,0,820);g.addColorStop(0,'rgba(255,190,130,.35)');g.addColorStop(1,'rgba(255,190,130,0)');x.fillStyle=g;x.fillRect(-2200,740,6800,80);
 duneBand(x,818,30,17,'#D77D6C')}
function desertGround(x){let g=x.createLinearGradient(0,800,0,1500);g.addColorStop(0,'#E8A070');g.addColorStop(.18,'#DB8C68');g.addColorStop(.5,'#B4675E');g.addColorStop(1,'#6E3A56');x.fillStyle=g;x.fillRect(-2400,815,7400,1400);
 // wind ripples: thin long strokes, world fixed
 x.strokeStyle='rgba(120,50,70,.22)';x.lineWidth=3;const r=rng(23);for(let i=0;i<60;i++){const px=-2200+r()*6600,py=860+r()*520,l=120+r()*260;x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+l/2,py-8,px+l,py+2);x.stroke()}
 x.strokeStyle='rgba(255,215,160,.22)';for(let i=0;i<40;i++){const px=-2200+r()*6600,py=850+r()*400,l=80+r()*200;x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+l/2,py-6,px+l,py);x.stroke()}
 // dry shrubs
 for(const s of [[-700,900,1],[420,890,.8],[1720,905,.9],[3350,895,1.1],[-1500,920,.9]])shrub(x,s[0],s[1],s[2])}
function shrub(x,sx,sy,k){x.strokeStyle='#5A2F4A';x.lineCap='round';x.lineWidth=5*k;const r=rng(sx|0);for(let i=0;i<9;i++){const a=-Math.PI/2+(r()-.5)*2.2,l=(40+r()*50)*k;x.beginPath();x.moveTo(sx,sy);x.quadraticCurveTo(sx+Math.cos(a)*l*.4,sy+Math.sin(a)*l*.6,sx+Math.cos(a)*l,sy+Math.sin(a)*l);x.stroke()}
 x.fillStyle='rgba(60,20,50,.25)';x.beginPath();x.ellipse(sx,sy+4,60*k,8*k,0,0,7);x.fill()}
// clip to the sky side of the mound's crest, so cubs behind it stay hidden
function clipAboveMound(x){x.beginPath();x.moveTo(-3000,DGY-30);x.lineTo(820,DGY-30);x.bezierCurveTo(1000,DGY-60,1090,MOUND[1],MOUND[0],MOUND[1]);x.bezierCurveTo(1370,MOUND[1],1460,DGY-60,1640,DGY-30);x.lineTo(5000,DGY-30);x.lineTo(5000,-3000);x.lineTo(-3000,-3000);x.closePath();x.clip()}
// the mound the cubs hide behind. Drawn after the cubs, before the action.
function mound(x){let g=x.createLinearGradient(0,MOUND[1],0,DGY);g.addColorStop(0,'#E9A274');g.addColorStop(1,'#D58866');x.fillStyle=g;x.beginPath();x.moveTo(820,DGY-30);
 x.bezierCurveTo(1000,DGY-60,1090,MOUND[1],MOUND[0],MOUND[1]);x.bezierCurveTo(1370,MOUND[1],1460,DGY-60,1640,DGY-30);x.lineTo(1640,DGY-26);x.lineTo(820,DGY-26);x.closePath();x.fill();
 x.strokeStyle='rgba(255,226,170,.55)';x.lineWidth=5;x.beginPath();x.moveTo(1010,DGY-75);x.bezierCurveTo(1090,MOUND[1]+6,1160,MOUND[1],MOUND[0],MOUND[1]);x.stroke();
 shrub(x,1470,DGY-44,.6)}
function drawRock(x){let g=x.createLinearGradient(ROCKX,0,ROCKX+520,0);g.addColorStop(0,'#C8735E');g.addColorStop(.5,'#A85A58');g.addColorStop(1,'#7E4252');x.fillStyle=g;x.beginPath();x.moveTo(ROCKX-10,DGY+16);x.lineTo(ROCKX,DGY-260);x.quadraticCurveTo(ROCKX+20,DGY-430,ROCKX+190,DGY-470);x.lineTo(ROCKX+380,DGY-450);x.quadraticCurveTo(ROCKX+520,DGY-360,ROCKX+540,DGY-120);x.lineTo(ROCKX+560,DGY+16);x.closePath();x.fill();
 x.strokeStyle='rgba(255,210,160,.5)';x.lineWidth=6;x.beginPath();x.moveTo(ROCKX+4,DGY-250);x.quadraticCurveTo(ROCKX+24,DGY-420,ROCKX+190,DGY-466);x.stroke();
 x.strokeStyle='rgba(80,30,60,.35)';x.lineWidth=4;for(const l of [[60,-330,330,-310],[40,-200,420,-180],[90,-90,500,-70]]){x.beginPath();x.moveTo(ROCKX+l[0],DGY+l[1]);x.lineTo(ROCKX+l[2],DGY+l[3]);x.stroke()}
 x.fillStyle='rgba(60,20,50,.3)';x.beginPath();x.ellipse(ROCKX+260,DGY+14,330,18,0,0,7);x.fill()}
// near-ground sand lip for depth in close shots (parallax 1.4)
function sandLip(x){x.fillStyle='#5E3050';x.beginPath();x.moveTo(-3000,1260);for(let px=-3000;px<=5600;px+=60)x.lineTo(px,1230-30*Math.sin(px/300)-14*Math.sin(px/90));x.lineTo(5600,1800);x.lineTo(-3000,1800);x.closePath();x.fill()}

// ===== WOLF. Side view, flat shapes. o: X,Y(floor),s,face,ph(leg phase),gait(0 stand,1 trot,2 gallop),head(0 up..1 down),howl,mouth,tail,t,C(colours)
const WOLF={body:'#4D4663',far:'#3A3450',belly:'#9A90AE',dark:'#2A2438',eye:'#FFC66E'};
const PUP={body:'#6A6080',far:'#514868',belly:'#B9AECB',dark:'#2E2840',eye:'#FFC66E'};
function wolfGeo(o){const hd=o.head||0,hw=o.howl||0,g=o.gait||0,bob=g?Math.abs(Math.sin(o.ph||0))*(g>1.5?12:5):0;
 const hc=[lerp(150,190,hd),lerp(-215,-70,hd)-hw*25-bob],rot=lerp(0,.95,hd)-hw*.85;return {hc,rot,bob}}
function wolfTip(o){const G=wolfGeo(o),c=Math.cos(G.rot),s=Math.sin(G.rot),tx=G.hc[0]+c*84-s*6,ty=G.hc[1]+s*84+c*6;return [o.X+o.face*o.s*tx,o.Y+o.s*ty]}
function drawWolf(x,o){const C=o.C||WOLF,g=o.gait||0,ph=o.ph||0,G=wolfGeo(o),bob=G.bob,t=o.t||0;x.save();x.translate(o.X,o.Y);x.scale(o.s*o.face,o.s);
 const amp=g>1.5?.75:g>.5?.42:0,off=g>1.5?{bl:0,br:.5,fl:Math.PI,fr:Math.PI+.5}:{bl:0,br:Math.PI,fl:Math.PI,fr:0};
 const leg=(k,hx,front,col)=>{const a=Math.sin(ph+off[k])*amp,lift=g?Math.max(0,Math.cos(ph+off[k])):0,hip=[hx,-150-bob];
  const a1=front?a:a+.35,a2=front?a-lift*1.1:a-.45-lift*.5,k1=[hip[0]+Math.sin(a1)*82,hip[1]+Math.cos(a1)*82],p=[k1[0]+Math.sin(a2)*76,k1[1]+Math.cos(a2)*76];
  limb(x,hip,k1,38,26,col);limb(x,k1,p,24,18,col);x.fillStyle=col;x.beginPath();x.ellipse(p[0]+8,p[1]-2,16,8,0,0,7);x.fill()};
 // tail
 const tw=Math.sin(t*(g?9:2.2))*(g?14:8),tu=o.tail??0;x.strokeStyle=C.body;x.lineCap='round';x.lineWidth=30;x.beginPath();x.moveTo(-120,-172-bob);x.quadraticCurveTo(-190,-150-bob-tu*60,-235,-110-bob-tu*110+tw);x.stroke();x.strokeStyle=C.belly;x.lineWidth=12;x.beginPath();x.moveTo(-222,-118-bob-tu*100+tw);x.lineTo(-238,-106-bob-tu*112+tw);x.stroke();
 leg('br',-92,false,C.far);leg('fr',98,true,C.far);
 // body
 x.fillStyle=C.body;x.beginPath();x.moveTo(-135,-170-bob);x.quadraticCurveTo(-40,-205-bob,70,-195-bob);x.quadraticCurveTo(130,-190-bob,135,-140-bob);x.quadraticCurveTo(128,-108-bob,95,-108-bob);x.quadraticCurveTo(0,-96-bob,-95,-112-bob);x.quadraticCurveTo(-140,-118-bob,-135,-170-bob);x.closePath();x.fill();
 x.fillStyle=C.belly;x.beginPath();x.moveTo(-60,-110-bob);x.quadraticCurveTo(20,-98-bob,110,-112-bob);x.quadraticCurveTo(80,-124-bob,-60,-110-bob);x.fill();
 x.fillStyle=C.far;x.beginPath();x.moveTo(-110,-182-bob);x.quadraticCurveTo(0,-212-bob,70,-198-bob);x.quadraticCurveTo(0,-196-bob,-110,-176-bob);x.fill();
 leg('bl',-100,false,C.body);leg('fl',90,true,C.body);
 // neck to head
 const hc=G.hc;x.fillStyle=C.body;x.beginPath();x.moveTo(50,-196-bob);x.quadraticCurveTo(hc[0]-30,hc[1]-40,hc[0]+10,hc[1]-20);x.lineTo(hc[0]+12,hc[1]+26);x.quadraticCurveTo(120,-120-bob,110,-112-bob);x.closePath();x.fill();
 x.save();x.translate(hc[0],hc[1]);x.rotate(G.rot);
 x.fillStyle=C.far;x.beginPath();x.moveTo(-26,-20);x.lineTo(-22,-74);x.lineTo(2,-26);x.closePath();x.fill();
 x.fillStyle=C.body;x.beginPath();x.ellipse(0,0,46,36,0,0,7);x.fill();
 const mo=o.mouth||0;x.fillStyle=C.dark;x.beginPath();x.moveTo(18,14);x.lineTo(76,12+mo*8);x.lineTo(72,22+mo*26);x.lineTo(18,28);x.closePath();x.fill();
 x.fillStyle=C.body;x.beginPath();x.moveTo(18,-16);x.quadraticCurveTo(60,-12,86,-2);x.lineTo(86,10);x.quadraticCurveTo(50,16,18,22);x.closePath();x.fill();
 x.save();x.translate(20,22);x.rotate(mo*.35);x.fillStyle=C.body;x.beginPath();x.moveTo(-4,-6);x.lineTo(54,-4);x.lineTo(50,6);x.lineTo(-2,10);x.closePath();x.fill();x.restore();
 x.fillStyle=C.dark;x.beginPath();x.ellipse(86,2,9,7,0,0,7);x.fill();
 x.fillStyle=C.belly;x.beginPath();x.moveTo(-30,6);x.quadraticCurveTo(0,30,30,18);x.quadraticCurveTo(0,20,-30,6);x.fill();
 x.fillStyle=C.body;x.beginPath();x.moveTo(-14,-22);x.lineTo(-4,-80);x.lineTo(18,-24);x.closePath();x.fill();x.fillStyle=C.dark;x.beginPath();x.moveTo(-6,-28);x.lineTo(-2,-62);x.lineTo(10,-28);x.closePath();x.fill();
 x.fillStyle=C.eye;x.beginPath();x.ellipse(20,-6,8,o.eyeH??4,-.2,0,7);x.fill();x.fillStyle=C.dark;x.beginPath();x.ellipse(22,-6,3,o.eyeH?Math.min(o.eyeH,3.5):3.5,0,0,7);x.fill();
 x.restore();x.restore()}
// wolf with a warm rim light from the sun side
function wolfActor(x,o,rim='rgba(255,196,150,1)'){const R={body:rim,far:rim,belly:rim,dark:rim,eye:rim};x.save();x.translate(3,-3);drawWolf(x,Object.assign({},o,{C:R}));x.restore();drawWolf(x,o)}
