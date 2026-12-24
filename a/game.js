/* rules, controls, computer opponent and camera */
{
const SIZE={"ruth":1673372,"fdro":1123948,"lbjo":1022464,"nixo":1073388,"reag":1181772,"kenn":1184188,"arms":917436,"chis":1488172,"that":1589732,"gorb":984636,"qeii":1614456,"cast":1356908,"amin":1067260,"gadd":1535592,"ceau":1334036,"cura":1222036,"unfa":1017100,"unfb":982060,"adal":1504032,"alex":1567704,"aman":1336364,"aris":1537592,"beet":1228964,"blac":1516776,"boud":1450068,"caes":1417288,"cath":1758768,"cleo":1210980,"crom":1283708,"curi":1366336,"doug":1368012,"eliz":1734100,"frid":1451044,"gran":1343932,"ikee":863532,"jeff":1206376,"joan":1154500,"leon":1561616,"linc":1125348,"mans":1334828,"muss":1009940,"napo":1043396,"nero":1646348,"newt":1393976,"nzin":1305328,"rame":995088,"shak":1192108,"spar":1315572,"stal":1246836,"sunt":1474716,"tedd":1145580,"tesl":1116372,"tomo":1144020,"tous":1080100,"tubm":1221612,"wash":1157292,"wuze":1733476};
const $=i=>document.getElementById(i),INK='#1c0a12',R=Math.PI/180,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const rnd=(a,b)=>a+Math.random()*(b-a),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

const F=ROSTER,who=i=>F[i]||EXTRA[i-F.length],ixOf=id=>{const i=F.findIndex(d=>d.id===id);return i<0?F.length+EXTRA.findIndex(d=>d.id===id):i};
/* ---------- poses ---------- */
// lean, head, back thigh/shin, front thigh/shin, back arm, front arm
const P={idle:[8,0,-14,-40,36,-6,28,112,30,118],crouch:[20,-6,25,-75,88,-8,30,125,45,130],jump:[10,0,20,-60,82,-20,-30,40,70,120],
punch0:[-6,0,-16,-40,30,-6,60,130,-40,70],punch:[24,-8,-32,-54,46,-2,10,110,90,92],kick0:[-6,0,-6,-20,84,0,30,120,20,110],kick:[-26,12,2,-10,100,98,30,110,-20,40],
low0:[14,0,25,-75,70,-20,30,125,45,130],low:[-14,14,40,-60,82,86,-30,-10,30,110],up0:[26,-10,30,-70,80,-14,30,120,-10,40],up:[-8,-14,-18,-30,22,4,10,90,155,172],
air:[-10,6,30,-50,62,62,-40,20,50,110],block:[-6,4,-16,-40,30,-8,62,150,70,168],hit:[-24,-20,-20,-36,20,-10,-30,10,-10,50],fly:[-30,-10,20,-10,50,20,-60,-40,70,100],
down:[0,0,4,0,14,-10,-20,-10,20,30],win:[-4,-8,-12,-8,12,6,24,120,160,172],cast:[16,-4,-28,-46,42,-4,82,92,88,94],chop0:[-14,-6,-20,-36,36,-4,150,190,165,205],chop:[34,-10,-34,-54,52,-2,50,60,56,48],rush:[36,-20,-50,-80,60,-10,60,100,86,92],daze:[-6,13,-14,-30,16,-14,5,12,4,18]};

/* weapon angle and shoulder twist for the 3D bodies */
const WX={idle:[148,0],punch0:[136,-16],punch:[97,42],kick0:[150,-8],kick:[120,-20],low:[150,-14],up0:[40,-20],up:[182,30],chop0:[238,-24],chop:[60,34],cast:[100,24],rush:[93,30],win:[184,10],block:[176,6],daze:[30,0],down:[60,0],fly:[120,0],hit:[80,-14],crouch:[150,0],jump:[140,0],air:[130,-10],low0:[150,0]};
/* second beats: how a move carries through after it lands, body blows, a left jab, and more ways to celebrate */
Object.assign(P,{grab:[20,-6,-30,-50,46,-4,82,94,84,96],heave:[-16,-16,-22,-34,28,2,128,164,134,170],slam:[38,-4,-34,-56,54,0,58,70,50,44],dodge:[36,-12,30,-72,84,-16,20,116,40,124],held:[-18,-24,20,-14,46,10,-60,-30,64,96],
 punch2:[30,-4,-34,-58,50,2,24,118,66,70],jab0:[2,0,-16,-42,34,-4,10,96,34,122],jab:[18,-6,-30,-54,46,-2,90,93,34,124],jab2:[14,-4,-26,-50,42,-2,64,96,34,120],kick2:[-12,4,-2,-22,92,14,28,116,10,96],low2:[4,4,30,-70,74,24,20,110,40,120],up2:[-2,-18,-16,-30,26,2,10,96,168,190],chop2:[42,2,-36,-60,58,0,40,56,34,30],gut:[36,16,-26,-52,34,-14,46,84,40,90],stagger:[-14,-24,-34,-50,6,-28,-52,-10,44,96],
win1:[-4,-6,-10,-6,14,8,-24,48,46,58],win2:[4,2,-18,-26,24,2,20,60,88,90]});
Object.assign(WX,{punch2:[72,56],jab0:[146,10],jab:[146,-44],jab2:[146,-30],kick2:[140,-14],low2:[150,-6],up2:[204,38],chop2:[24,48],gut:[60,14],stagger:[118,-26],win1:[5,4],win2:[92,26]});
const SW={kick0:-.62,kick:.12,kick2:-.2,low0:-.5,low:.1,low2:-.3};
for(const k in P){P[k][10]=WX[k]?WX[k][0]:P[k][9]+26;P[k][11]=WX[k]?WX[k][1]:0;P[k][12]=SW[k]||0}
const SWG={side:.1,stomp:-.1,knee:-.05,snap:.1};for(const k in ANIM)ANIM[k].forEach((q,i)=>P[k+(i?i>1?'2':'':'0')]=[...q,SWG[k]&&i?SWG[k]:0]);
/* ---------- picture ---------- */
const cv=$('cv'),ov=$('ov'),X=ov.getContext('2d');let W=1,Hh=1,sc=1,vw=960,vh=540,RD=null,PO=null,FX=null,KS=null,ksId='',broken=false;const coarse=matchMedia('(pointer:coarse)').matches;
const Q=[{d:2,aa:4,hq:1},{d:coarse?1.7:2,aa:4},{d:1.35,aa:4},{d:1.1,aa:2},{d:.85,aa:0},{d:.65,aa:0}];let gq='auto';try{gq=localStorage.getItem('coc-graphics')||'auto'}catch{}let ql=gq==='high'||gq==='ultra'?0:gq==='light'?2:coarse?1:0;ENG.hi=ql===0;let MR=null;
function size(){const b=$('stage').getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);W=Math.max(2,b.width);Hh=Math.max(2,b.height);ov.width=W*d;ov.height=Hh*d;sc=Math.min(Hh/440,W/480);if(W/sc>1160)sc=W/1160;vw=W/sc;vh=Hh/sc;if(RD){ENG.hq=!!Q[ql].hq;MR?.dispose();MR=null;MIR.o.value=0;if(ENG.hq)MR=new THREE.WebGLRenderTarget(Math.max(2,W*.6|0),Math.max(2,Hh*.6|0),{type:THREE.HalfFloatType});const q=ql===0&&gq==='ultra'?Math.max(1.5,Math.min(3,devicePixelRatio||1)):Math.min(Q[ql].d,devicePixelRatio||1);RD.setPixelRatio(q);RD.setSize(W,Hh,false);PO.size(Math.round(W*q),Math.round(Hh*q),Q[ql].aa)}}
const ro=new ResizeObserver(size);ro.observe($('stage'));
function init3(){try{RD=new THREE.WebGLRenderer({canvas:cv,antialias:false,powerPreference:'high-performance'});if(!RD.capabilities.isWebGL2)throw Error('webgl2');RD.shadowMap.enabled=true;RD.shadowMap.type=THREE.PCFSoftShadowMap;RD.toneMapping=THREE.NoToneMapping;RD.info.autoReset=false;GU.det.value=detailArray();PO=new Post(RD);FX=new FX3;return true}catch(e){RD=null;return false}}
/* the statue room: every rival a player has turned to stone, kept on this device. 3 times = bronze, 5 = gold */
const GAL={i:0,m:new Map,a:0,own:{},won:-1};try{GAL.own=JSON.parse(localStorage.getItem('coc-statues'))||{}}catch{}
/* progress: wins, unlocked fighters, throws, endings seen. Saved in this browser */
const PG={w:0,un:{},th:0,ends:{},st:0,wl:{},tr:{},dy:{d:'',s:0}};try{const o=JSON.parse(localStorage.getItem('coc-progress'));if(o)Object.assign(PG,o);else{for(const k in GAL.own){PG.un[k]=1;PG.w+=GAL.own[k][0]}if(PG.w>=5)PG.un.nzin=PG.un.boud=1;if(PG.w>=10)PG.un.cath=1;if(Object.keys(GAL.own).length>=3)PG.un.jeff=1}}catch{}
const savePG=()=>{try{localStorage.setItem('coc-progress',JSON.stringify(PG))}catch{}};{const o=GAL.own,g=(a,i)=>{if(a)PG.un[i]=1};g(Object.keys(o).length>1,'aris');g(o.cleo,'rame');g(o.aris,'alex');g(Object.values(o).some(q=>q[0]>2),'mans');g(PG.w>=7,'eliz');g(o.napo,'tous');g(o.caes,'aman')}
const open_=id=>STARTERS.includes(id)||!!PG.un[id]||PG.all,fresh=[];savePG();
const OPT={snd:'all',cap:'1',vib:'1',cam:'1'};try{Object.assign(OPT,JSON.parse(localStorage.getItem('coc-options'))||{})}catch{}
function unlock(...ids){for(const id of ids)if(!open_(id)){PG.un[id]=1;fresh.push(id);toast(id);SND.play('unlock')}savePG()}
/* a statue opens the next locked fighter from the same world */
function nextIn(id){const n=WORLDS[worldOf(id)][2].find(x=>!open_(x));if(n)unlock(n)}
const opened=w=>w[2].filter(open_).length;
let tq=[],tt=0;function toast(id){tq.push(id);if(!tt)nextToast()}
function nextToast(){const id=tq.shift(),b=$('toast');if(!id){tt=0;b.hidden=true;return}const d=F.find(x=>x.id===id);b.innerHTML=`<img data-face="${id}" src="${FP(id)}" width="150" height="156" alt=""><span>New fighter<b>${d.name}</b></span>`;b.hidden=false;tt=setTimeout(nextToast,3200)}
const human=()=>['single','arcade','title','daily','adv'].includes(G.mode),climb=()=>G.mode==='arcade'||G.mode==='title',topRung=()=>G.rung>=G.ladder.length-1;
/* the daily challenge: the date picks the rival, the arena and the rule, so everyone gets the same one */
const RULES=[['noblock','No blocking'],['nospecial','No Specials and no Supers'],['half','You start every round with half your health'],['sudden','Sudden death. Both of you start with a quarter of your health'],['super','Your rival starts with a full Super bar'],['quick','Rounds last 20 seconds'],['tough','Your rival is a champion and takes less damage']];
const dayKey=(o=0)=>{const d=new Date;d.setDate(d.getDate()+o);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
function today(){let h=2166136261;for(const c of dayKey())h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;const n=k=>{h=Math.imul(h^(h>>>15),2246822507)>>>0;h=(h^(h>>>13))>>>0;return h%k};return{i:n(F.length),st:ARENAS[n(ARENAS.length)][0],r:RULES[n(RULES.length)]}}
const streak=()=>PG.dy.d===dayKey()||PG.dy.d===dayKey(-1)?PG.dy.s:0;
const CUP='<svg class="cup" viewBox="0 0 24 24" role="img" aria-label="trophy won"><path d="M6 3h12v2h3v3a4 4 0 0 1-4 4 5 5 0 0 1-4 3v2h3v4H8v-4h3v-2a5 5 0 0 1-4-3 4 4 0 0 1-4-4V5h3zm0 4H5v1a2 2 0 0 0 1 1.7zm12 0v2.7A2 2 0 0 0 19 8V7z"/></svg>';
/* short vibration on phones that allow it */
const buzz=p=>{if(OPT.vib==='1'&&coarse)try{navigator.vibrate?.(p)}catch{}};
/* captions for sounds */
let ct=0;function cc(t,n=110){if(OPT.cap!=='1'||!t||G.quiet)return;$('cc').textContent='['+t+']';ct=n}
/* what each floor is made of: footsteps, dust and sparks follow it */
const FLOOR={moon:['sand','#b8b4ac'],berl:['stone','#a8a8b0'],mali:['sand','#d8a868'],temple:['stone','#e0d8c4'],nile:['sand','#d8b078'],arena:['sand','#d2b48a'],castle:['stone','#a4a4ae'],bloom:['stone','#e8b4c8'],lab:['stone','#8fa0c8'],plain:['soil','#b08a58'],stage:['wood','#b8946a'],ship:['wood','#bcd6e6'],karst:['stone','#b8bfae'],night:['soil','#6f6a58'],snow:['snow','#f4f8ff'],hall:['stone','#d8d0c0'],court:['soil','#c07848'],moor:['soil','#98a070'],patio:['stone','#d8a47c'],museum:['stone','#cfc6b4']};
function dust(x,n=6,k=1){const f=FLOOR[G.stage]||FLOOR.nile;for(let i=0;i<n;i++)G.fx.push({x:x+rnd(-26,26)*k,y:rnd(-10,0),vx:rnd(-3.4,3.4)*k,vy:rnd(-2,-.2),l:rnd(18,34),col:f[1],r:rnd(12.1,19)*k})}
function chips(x,n=8){const f=FLOOR[G.stage]||FLOOR.nile;if(f[0]==='stone')for(let i=0;i<n;i++)G.fx.push({x,y:-6,vx:rnd(-8,8),vy:rnd(-9,-2),l:rnd(12,24),col:'#ffc060',r:rnd(2,4)});else dust(x,n,1.2)}
const BLADE=new Set(['joan','tomo','napo','blac','wash','caes','sunt','gran','linc','crom','boud','nzin','beet','jeff','rame','aris','alex','spar','doug','tous','mans','aman','wuze','eliz','adal','cura','fdro','lbjo','nixo','reag','kenn','arms','chis','ruth','that','gorb','qeii','cast','amin','gadd','ceau']);
const CAPE={mans:1,alex:1,boud:1,caes:1,shak:1,sunt:1},F3=[null,null];
const wantStage=id=>{const lk=G.mode==='adv'&&G.phase!=='select'&&G.phase!=='gallery'?G.look||'':'',key=(id==='museum'&&G.phase!=='gallery'?'museum+':id)+(lk?'~'+lk:'');if(ksId===key||!RD)return;KS?.free();KS=makeStage(RD,id,lk);ksId=key;KS.look=lk;if(key.startsWith('museum+'))for(const o of KS.sc.children)if(!o.isLight&&o!==KS.key.target&&o!==KS.rim.target&&!(o.material&&o.material.side===THREE.BackSide)){o.position.x-=150;o.position.z-=13;o.updateMatrix()}FX.attach(KS.sc);if(lk)dressStage(KS,lk);for(const m of F3)if(m)KS.sc.add(m.root)};
/* keep only the most recent fighters in memory */
const used=[];function touch(id){const i=used.indexOf(id);if(i>=0)used.splice(i,1);used.push(id);while(used.length>6){const o=used.find(x=>!F3.some(m=>m&&m.D.id===x)&&![...GAL.m.values()].some(m=>m.D.id===x)&&x!==id);if(!o)break;used.splice(used.indexOf(o),1);const p=FILES[o];delete FILES[o];p?.then(D=>{D.sk.dispose();D.cl.dispose();D.hg.dispose();D.map.dispose();D.nm.dispose()}).catch(()=>{})}}
let busy=0;
async function ready(ids){const n=++busy,need=ids.filter((x,i)=>!FILES[x]&&ids.indexOf(x)===i),tot=need.reduce((a,x)=>a+SIZE[x],0),got={};if(need.length){$('load').hidden=false;$('lb').style.width='3%'}
 const D=await Promise.all(ids.map(x=>loadFile(x,'a/',b=>{got[x]=b;$('lb').style.width=Math.min(100,3+97*Object.values(got).reduce((a,c)=>a+c,0)/tot)+'%'}).catch(e=>{delete FILES[x];throw e})));if(n!==busy)return null;letGo(ids);$('load').hidden=true;FX&&FX.S.warm(kinds(ids));return D}
function wear(D){while(F3.length>Math.max(2,D.length)){const o=F3.pop();if(o){o.root.removeFromParent();o.dispose()}}D.forEach((d,i)=>{const o=F3[i];if(o&&o.D===d){o.stone.value=o.flash.value=o.dmg.value=0;o.turn.value=1;o.root.visible=true;return}if(o){o.root.removeFromParent();o.dispose()}const m=F3[i]=new Fighter3(d,!!CAPE[d.id]);KS?.sc.add(m.root)});D.forEach(d=>touch(d.id))}
/* ---------- moves ---------- */
const M={punch:{a:'punch0',p:'punch',s:5,n:4,r:9,d:5,st:17,push:4,y:[-168,-112],w:108,rank:1},
kick:{a:'kick0',p:'kick',s:8,n:5,r:14,d:8,st:20,push:7,y:[-150,-62],w:120,rank:2},
low:{a:'low0',p:'low',s:7,n:5,r:15,d:6,st:18,push:3,y:[-40,0],w:118,rank:2,kd:1,low:1},
up:{a:'up0',p:'up',s:6,n:6,r:20,d:9,st:20,push:4,y:[-230,-60],w:86,rank:2,kd:1,vy:-13},
air:{a:'jump',p:'air',s:4,n:16,r:4,d:7,st:19,push:5,vy:-9,y:[-115,10],w:92,rank:1},
chop:{a:'chop0',p:'chop',s:15,n:5,r:20,d:15,st:24,push:9,y:[-190,0],w:140,rank:3,kd:1,vy:-9}};
/* each fighter's own copy of the poses and moves, made from their style (styles.js) plus a small difference of their own */
const KIT={};for(const d of[...ROSTER,...EXTRA]){const y=STYLES[STYLE_OF[d.id]],p=Object.create(P),m={};let h=7;for(const c of d.id)h=(h*31+c.charCodeAt(0))%9973;p.idle=[...y.idle,0].map((v,i)=>i<12&&i!==10?v+((h*(i+3)*17)%9-4)*(i<2?.4:i<6?.5:1):v);
 for(const k in M)m[k]={...M[k],...(y.m[k]||{}),id:k};m.kick.an=y.kickA||(y.kick==='low'?'snap':y.kick);m.chop.an=y.chop;KIT[d.id]={P:p,M:m,hits:y.hits,wins:y.wins,grab:y.grab||82,toss:y.toss||1};if(EXTRA.includes(d))for(const k in m)if(m[k].s<16)m[k].s+=5}Object.assign(KIT.cura.M.punch,{w:126,d:5.2});Object.assign(KIT.cura.M.chop,{d:15,w:168});
const SP={ruth:{k:'lace',vx:10.6,y:-112,w:26,h:26,d:9.8},fdro:{k:'wave',vx:8.4,y:-100,w:26,h:40,d:9},lbjo:{k:'hat',vx:10.5,y:-138,w:30,h:14,d:10},nixo:{k:'reel',vx:7.6,y:-22,w:26,h:26,d:10,low:1},reag:{k:'jelly',vx:11.4,y:-108,w:24,h:20,d:9},kenn:{k:'foot',vx:9.6,vy:-6,g:.24,y:-118,w:20,h:18,d:12,kd:1},arms:{k:'mrock',vx:6.4,vy:-4.5,g:.1,y:-116,w:22,h:22,d:12,kd:1},chis:{k:'chair',vx:9.6,y:-100,w:28,h:28,d:10.5},that:{k:'bag',vx:9.2,y:-104,w:28,h:28,d:10.5},gorb:{k:'hamm',vx:8.8,vy:-4,g:.17,y:-116,w:24,h:24,d:12,kd:1},qeii:{k:'corgi',vx:9.2,y:-24,w:34,h:26,d:10,low:1},cast:{k:'bball',vx:14.5,y:-112,w:16,h:16,d:8.6},amin:{k:'medl',vx:10.4,y:-112,w:24,h:22,d:10},gadd:{k:'gbook',vx:11,y:-110,w:22,h:22,d:9.6},ceau:{k:'paper',vx:10.4,y:-108,w:28,h:18,d:9.6},cura:{k:'shard',vx:9.5,y:-104,w:30,h:24,d:11},doug:{k:'paper',vx:9,y:-108,w:28,h:18,d:10},tous:{k:'root',vx:7,y:-22,w:36,h:26,d:11,low:1},mans:{k:'nugget',vx:8,vy:-5,g:.28,y:-112,w:19,h:19,d:12,kd:1},aman:{k:'goldarrow',vx:14.5,y:-118,w:38,h:8,d:9},wuze:{k:'mace',vx:8.6,vy:-4,g:.17,y:-116,w:24,h:24,d:12,kd:1},eliz:{k:'rose',vx:8.4,y:-108,w:24,h:24,d:10},adal:{k:'card',vx:11.5,y:-112,w:28,h:16,d:9},rame:{k:'obelisk',vx:0,y:-84,w:26,h:84,d:12,over:1,delay:20,life:30,push:4,kd:1,vy2:-9},aris:{k:'swallow',vx:12.5,y:-138,w:26,h:14,d:9},alex:{k:'slash',vx:13,y:-104,w:40,h:34,d:10},spar:{k:'cleaver',vx:9.4,vy:-3,g:.12,y:-112,w:22,h:22,d:11},nzin:{k:'axe',vx:9,y:-112,w:30,h:28,d:11},boud:{k:'spear',vx:13,y:-118,w:46,h:9,d:11},cath:{k:'medal',vx:7.4,y:-106,w:26,h:26,d:10},frid:{k:'paint',vx:8,vy:-5,g:.3,y:-112,w:24,h:20,d:11},cleo:{k:'asp',vx:7.5,y:-18,w:34,h:22,d:10,low:1},napo:{k:'ball',vx:9,vy:-6,g:.34,y:-110,w:17,h:17,d:12,kd:1},tesl:{k:'bolt',vx:17,y:-104,w:46,h:14,d:9},curi:{k:'orb',vx:4.4,y:-96,w:26,h:26,d:12},tomo:{k:'arrow',vx:14,y:-116,w:36,h:8,d:9},shak:{k:'ink',vx:8,y:-108,w:22,h:18,d:10},beet:{k:'wave',vx:6.5,y:-92,w:26,h:62,d:9},blac:{k:'keg',vx:7,vy:-9,g:.4,y:-120,w:20,h:20,d:13,kd:1},newt:{k:'apple',vx:0,vy:7,g:.3,y:-400,w:20,h:20,d:11,over:1},tubm:{k:'star',vx:10,y:-110,w:22,h:22,d:10},jeff:{k:'scroll',vx:8,y:-106,w:30,h:20,d:10},gran:{k:'ball',vx:7.5,vy:-10,g:.42,y:-120,w:18,h:18,d:12,kd:1},ikee:{k:'crate',vx:0,vy:4,g:.22,y:-400,w:22,h:24,d:12,kd:1,over:1},stal:{k:'curtain',vx:4.4,y:-104,w:16,h:100,d:11,kd:1},muss:{k:'wave',vx:6.5,y:-96,w:26,h:62,d:9},nero:{k:'note',vx:7.2,y:-104,w:24,h:26,d:10},crom:{k:'arrow',vx:12,y:-112,w:38,h:9,d:10},leon:{k:'glider',vx:7.5,y:-132,w:42,h:18,d:11}};
let world=0;
const G={phase:'select',mode:PG.adv?.runs?'arcade':'adv',B0:45,B1:1255,items:[],lvl:1,pick:[ROSTER.findIndex(d=>d.id==='cleo'),ROSTER.findIndex(d=>d.id==='caes')],slot:0,t:0,cam:0,f:[],ents:[],fx:[],shake:0,freeze:0,round:1,ladder:[],rung:0,paused:false};
const mk=(i,n)=>({turn:1,mood:'',df:1,dm:0,wait:0,d:who(i),i,n,x:n?800:500,y:0,vx:0,vy:0,f:n?-1:1,hp:100,en:40,st:'idle',t:0,pose:KIT[who(i).id].P.idle.slice(),rot:0,wins:0,combo:0,ct:0,buf:{},in:{},cd:0});
const live=()=>G.phase==='fight'||G.phase==='walk',foeOf=f=>f.n===0&&G.phase==='walk'?ADV.tgt:G.f[f.n?0:1];let ADV=null;
const inp=[{},{}];
const press=(n,b)=>{if(G.f[n]&&G.phase!=='select')G.f[n].buf[b]=9};
const set=(f,s)=>{f.st=s;f.t=0;f.seq=(f.seq||0)+1};
const free=f=>f.st==='idle'||f.st==='crouch'||f.st==='block';
const body=f=>f.st==='held'||f.st==='dodge'&&f.t<17||f.st==='down'||f.st==='up'||f.st==='statue'||f.st==='gone'?null:[f.x-25,f.y-((f.st==='crouch'||f.st==='block'&&f.low||f.mv&&f.mv.low&&f.st==='atk')?106:172),f.x+25,f.y];
/* nobody repeats a line until all of their lines have been used. must = 0: stay quiet instead of repeating */
const SAID={};let lastTalk=0;function talk(f,i,n=95,must=1){const q=f.d.q,u=SAID[f.d.id]||(SAID[f.d.id]=[]);let l=q.map((_,j)=>j).filter(j=>!u.includes(j));if(!l.length){if(!must)return;const z=u.pop();u.length=0;l=q.map((_,j)=>j).filter(j=>j!==z||q.length<2)}const k=l[Math.random()*l.length|0];u.push(k);f.quote=q[k];f.said=n;lastTalk=G.t;const o=foeOf(f);if(o)o.said=0}
/* tells practice mode and the unlocks what a player just did */
function did(f,k){if(G.mode==='practice'){if(f.n===0)learned(k);return}if(!human()||f.n)return;if(k==='throw'&&++PG.th>=3)unlock('tedd');if(k==='air'&&G.phase==='fight')unlock('newt');if(k==='combo5')unlock('beet');if(k==='throw')savePG()}
function start(f,name){const K=KIT[f.d.id];f.alt=name==='punch'?(f.alt||0)+1:0;f.mv=K.M[name];f.an_=name==='punch'?K.hits[(f.alt-1)%K.hits.length]:f.mv.an||f.mv.p;f.hit=0;set(f,'atk');SND.play('whoosh',name==='punch'?1.15:.85)}
function spark(x,y,col,n=9){for(let i=0;i<n;i++)G.fx.push({x,y,vx:rnd(-6,6),vy:rnd(-7,3),l:rnd(12,22),col,r:rnd(3,8)});G.fx.push({x,y,l:9,star:1,col})}
function hurt(o,f,h,x,y){ // o hit by f
 if(o.st==='statue'||o.st==='down'||o.st==='up'||o.inv>0)return false;
 if(G.phase==='finish'){if(o.st!=='daze')return false;if(h.sp){set(o,'statue');o.turn=0;o.f=Math.sign(f.x-o.x)||-f.f;spark(o.x,-100,'#fff6e6',34);SND.play('stone');SND.duck(2.4,.05);cc('stone cracks and hardens');buzz([60,40,120]);SND.cheer(1.4,2.4);say('Set in stone',f.d.name+' makes history');if(f.n===0||G.mode==='two')keep(o.d.id,f.d.id,o.i);if(human()&&f.n===0)nextIn(o.d.id);G.shake=16}else{set(o,'down');o.vy=-8;o.vx=f.f*6;say(f.d.name+' wins','')}G.phase='end';G.pt=0;return true}
 if(!live())return false;
 const facing=Math.sign(f.x-o.x)===o.f||h.sp;
 if(o.st==='block'&&facing&&!(h.low&&!o.low)){
  /* a block raised at the very last moment turns the attack around */
  if(o.t<=9&&(o.pb??99)>26&&!h.sup&&(!robot(o)||Math.random()<[0,.05,.16][G.lvl])){o.en=Math.min(100,o.en+14);o.bs=0;o.pb=0;o.flash=5;spark(x,y,'#fff6e6',22);ring(o.x+o.f*30,.7,[.5,1,1]);G.freeze=11;G.shake=5;if(!h.sp&&(f.st==='atk'||f.st==='dash')){set(f,'hit');f.stun=38;f.vx=o.f*5}SND.play('clang');cc('metal rings, sharp and bright');say('Counter!','',34);buzz([20,30,45]);did(o,'counter');return true}
  o.hp=Math.max(1,o.hp-h.d*.12);o.vx=-o.f*(h.push||6)*.8;f.en=Math.min(100,f.en+3);o.bs=12;spark(x,y,'#36c5c0',5);SND.play(BLADE.has(o.d.id)?'clang':'block');if(o.n===0||G.mode==='two')buzz(12);return true}
 if(o.y<0&&(o.jg=(o.jg||0)+1)>5)return false;const air=o.y<-12;
 const n=o.st==='hit'||o.st==='fly'?f.combo+1:1;f.combo=n;f.ct=70;
 const dm=h.d*f.d.pow*Math.max(.45,1-(n-1)*.13);o.hp=Math.max(G.mode==='practice'?1:0,o.hp-dm*(o.champ?.76:1)*o.df*(f.pw||1));o.rest=0;if(n===5)did(f,'combo5');if(n===3)did(f,'combo3');if(air)did(f,'air');
 f.en=Math.min(100,f.en+(h.sup?0:dm*1.5));o.en=Math.min(100,o.en+dm*.9);
 const dir=Math.sign(o.x-f.x)||f.f;o.f=-dir;o.vx=dir*(h.push||6);
 if((h.kd||n===3)&&!h.sup&&!(f.said>0)&&(G.t<lastTalk||G.t-lastTalk>600)&&Math.random()<.35)talk(f,null,95,0);
 if(h.kd||o.y<0||o.hp<=0){set(o,'fly');o.vy=h.vy||-7;o.y=Math.min(o.y,-1)}else{set(o,'hit');o.stun=h.st||20}
 {const w=Math.min(1.7,.6+h.d/11),v=o.pv||(o.pv=new Array(13).fill(0)),hi=y<-116;o.hk=!hi;if(hi){v[1]-=15*w;v[0]-=7*w;v[11]-=12*w}else{v[0]+=12*w;v[1]+=9*w;v[6]+=8*w;v[8]+=8*w}}
 spark(x,y,h.sup?'#ff7ad0':'#ffd02e',h.d>8?16:9);G.freeze=h.d>8?7:4;{const big=h.d>8;if(big||n>2)G.roar=big?46:30;const q=clamp(.6+h.d/14,.6,1.3);SND.play(f.st==='atk'&&BLADE.has(f.d.id)&&(f.mv?.p==='chop'||f.mv?.p==='up')?'blade':big||f.mv?.p==='kick'?'kick':'punch',q);if(big&&f.mv?.p==='chop')chips(o.x);if(n===4){SND.cheer(.7,1);cc(SND.HAS[G.stage]?'crowd cheers':'')}if(f.n===0||o.n===0||G.mode==='two')buzz(big?34:16)}
 o.flash=5;G.shake=h.d>8?9:4;ADV.struck(o,f,h);
 return true}
const hitbox=(a,b)=>a&&b&&a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
const robot=f=>f.n>0&&G.mode!=='two',ring=(x,k,c)=>(G.rings=G.rings||[]).push({x:x/U,a:0,k,c});
function shot(f,e){G.ents.push(Object.assign({o:f,n:f.n,f:f.f,x:f.x+f.f*60,y:-100,vx:0,vy:0,g:0,w:20,h:20,d:8,life:150,delay:0,sp:1,push:7,st:22,hs:{}},e))}
function doSpecial(f){did(f,'special');SND.play('cast');f.en-=G.phase==='finish'?0:25;const k=f.d.id;
 if(k==='sunt'){const o=foeOf(f);for(let i=0;i<16;i++)G.fx.push({x:f.x+rnd(-26,26),y:rnd(-150,0),vx:rnd(-2,2),vy:rnd(-3,0),l:26,col:'#d8e4dc',r:14});f.x=clamp(o.x+Math.sign(o.x-f.x||f.f)*74,G.B0,G.B1);f.f=Math.sign(o.x-f.x)||1;start(f,'chop');f.mv={...f.mv,sp:1,s:9,d:11,w:112};return}
 if(k==='linc'||k==='tedd'||k==='wash'){start(f,'chop');f.mv={...f.mv,sp:1};return}
 if(k==='caes'||k==='joan'){set(f,'dash');f.hit=0;f.dash={d:k==='caes'?12:10,sp:1,kd:1,push:9,vy:-8,n:22,v:12};return}
 set(f,'cast');f.fire=()=>{const s=SP[k];{const k=SND.kindOf(s.k);SND.kind(s.k);if(k!=='whoosh')cc(CAPT[k])}if(s.delay)dust(foeOf(f).x,10,1.2);shot(f,{...s,vx:s.vx*f.f,...(s.over?{x:foeOf(f).x}:{})})}}
function doSuper(f,o){f.en=0;did(f,'super');SND.play('superc');SND.duck(1.8,.08);SND.gasp();buzz([20,30,20,30,60]);const k=f.d.id,D=f.f;G.dark=CINE()?64:46;G.fz=G.freeze=CINE()?58:40;say(f.d.su,'',G.freeze+2);talk(f,null,95,0);set(f,'cast');f.inv=45;
 const far=o.x;f.fire=()=>{ring(f.x,1.5,[1,.6,.85]);superHits(f,k,far)}}
/* what a super throws. an ally's super is a little weaker */
/* which figure files a fighter's Special and Super need */
const NEEDS={ruth:'gavl lace',fdro:0,lbjo:'bull hat',nixo:'reel',reag:'sat jelly',kenn:'saturn foot',arms:'lander mrock',chis:'chair',that:'bag',gorb:'wall hamm',qeii:'corgi',cast:'missile bball',amin:'medl',gadd:'tankm gbook',ceau:'agent',cleo:0,caes:'legion',joan:'rain',beet:'note',blac:'ship',newt:'apple',tedd:'moose',tubm:'train',sunt:'rain',leon:'tank ball',wash:'boat',jeff:'book',gran:'ball',ikee:'plane ball',stal:'icicle',muss:'late',crom:'horse',nzin:'guard',boud:'chariot',cath:'bronze',tous:'libtree',mans:'camel',aman:'elephant',wuze:'stallion',eliz:'fireship',adal:'gear',rame:'chariote',aris:'swallow',alex:'phalanx',spar:'lava',frid:'flora',napo:'ball',linc:'crack',cura:'plinth',nero:'note'},kinds=ids=>ids.flatMap(i=>(NEEDS[i]||'').split(' ').filter(Boolean));
function superHits(f,k,far,z=1){const D=f.f;G.shake=12;SND.sup(k);cc(CAPT[SND.supOf(k)]);const a=(n,fn)=>{for(let i=0;i<n;i++){const e=fn(i);shot(f,{sup:1,...e,d:e.d*z,delay:(e.delay||0)+(z<1?10:0)})}};
 if(k==='cleo')a(3,i=>({k:'flood',vx:D*8,x:f.x-D*(120+i*110),y:-62,w:70,h:66,d:10,life:190}));
 if(k==='caes')a(5,i=>({k:'legion',vx:D*9,x:f.x-D*(60+i*95),y:-74,w:40,h:70,d:7,life:200,push:9}));
 if(k==='joan')a(7,i=>({k:'rain',vx:D*2,vy:13,x:far+(i-3)*46-D*50,y:-vh+20,w:12,h:40,d:7.5,delay:i*6,life:90,push:2}));
 if(k==='shak')a(3,i=>({k:'tornado',vx:D*(4.6+i*.8),x:f.x+D*(40-i*70),y:-112,w:44,h:108,d:10,life:200,push:6}));
 if(k==='beet')a(4,i=>({k:'note',vy:15,x:far,y:-vh-20,w:i>2?46:26,h:i>2?46:26,d:i>2?17:5,big:i>2,kd:i>2,delay:i*13+(i>2?8:0),life:90,push:1}));
 if(k==='blac')a(1,i=>({k:'ship',vx:D*8.5,x:f.x-D*430,y:-112,w:130,h:110,d:29,kd:1,life:210,push:11}));
 if(k==='newt')a(6,i=>({k:'apple',vy:9,g:.3,x:far+[-60,40,-20,60,0,0][i],y:-vh-20,w:i>4?60:20,h:i>4?56:20,d:i>4?15:5,big:i>4,kd:i>4,delay:i*8+(i>4?8:0),life:90,push:1}));
 if(k==='tedd')a(4,i=>({k:'moose',vx:D*10,x:f.x-D*(150+i*150),y:-76,w:78,h:62,d:9,life:210,push:6}));
 if(k==='tubm')a(1,i=>({k:'train',vx:D*10,x:f.x-D*480,y:-98,w:150,h:92,d:29,kd:1,life:210,push:12}));
 if(k==='sunt')a(9,i=>({k:'rain',vx:D*2,vy:14,x:far+(i%5-2)*48-D*46,y:-vh+20,w:12,h:40,d:6,delay:i*5,life:90,push:2}));
 if(k==='leon'){a(1,i=>({k:'tank',vx:D*5,x:f.x-D*60,y:-62,w:88,h:56,d:14,kd:1,life:260,push:9}));a(3,i=>({k:'ball',vx:D*13,x:f.x+D*50,y:-96,w:17,h:17,d:6,delay:10+i*14,life:120,push:3}))}
 if(k==='wash')a(1,i=>({k:'boat',vx:D*8.5,x:f.x-D*430,y:-96,w:140,h:92,d:29,kd:1,life:210,push:11}));
 if(k==='jeff')a(8,i=>({k:'book',vy:9,g:.28,x:far+[-60,30,-20,60,0,-40,40,0][i],y:-vh-20,w:24,h:22,d:6,delay:i*7,life:90,push:1,kd:i>6}));
 if(k==='gran')a(9,i=>({k:'ball',vx:D*2.5,vy:10,g:.22,x:far-D*60+[0,-50,50,-20,30,-60,60,10,0][i],y:-vh,w:20,h:20,d:5.5,delay:i*8,life:90,push:2,kd:i>7}));
 if(k==='ikee'){a(3,i=>({k:'plane',vx:D*11,x:f.x-D*(300+i*170),y:-330-(i%2)*46,w:1,h:1,d:0,life:200}));a(7,i=>({k:'ball',vx:D*2,vy:9,g:.24,x:far-D*50+[-60,40,-20,60,0,-40,10][i],y:-vh,w:20,h:20,d:6.5,delay:22+i*8,life:90,push:2,kd:i>5}))}
 if(k==='stal')a(9,i=>({k:'icicle',vy:11,g:.24,x:far+[-64,44,-24,64,0,-44,24,0,-10][i],y:-vh-20,w:16,h:40,d:5.6,delay:i*6,life:90,push:1,kd:i>7}));
 if(k==='muss')a(1,i=>({k:'train',m:'late',vx:D*10,x:f.x-D*480,y:-98,w:150,h:92,d:27,kd:1,delay:64,life:210,push:12}));
 if(k==='nero')a(5,i=>({k:'flame',x:far+[0,-40,40,-10,10][i],y:-90,w:36,h:90,d:6.6,delay:6+i*11,life:18,push:1}));
 if(k==='crom')a(4,i=>({k:'horse',vx:D*11,x:f.x-D*(150+i*150),y:-84,w:70,h:66,d:8.5,life:210,push:6}));
 if(k==='nzin')a(5,i=>({k:'guard',vx:D*9,x:f.x-D*(60+i*95),y:-74,w:40,h:70,d:7,life:200,push:9}));
 if(k==='boud')a(1,i=>({k:'chariot',vx:D*10,x:f.x-D*440,y:-84,w:130,h:80,d:29,kd:1,life:210,push:11}));
 if(k==='cath')a(1,i=>({k:'bronze',vx:D*9,x:f.x-D*400,y:-124,w:110,h:118,d:29,kd:1,life:210,push:11}));
 if(k==='doug')a(5,i=>({k:'wave',vx:D*8,x:f.x+D*40,y:-92,w:26,h:70,d:i>3?11:6,delay:i*9,life:150,push:3,kd:i>3}));
 if(k==='tous')a(5,i=>({k:'libtree',x:f.x+D*(110+i*88),y:-82,w:52,h:84,d:8.4,delay:i*8,life:40,push:2,kd:i>3}));
 if(k==='mans')a(4,i=>({k:'camel',vx:D*8.6,x:f.x-D*(150+i*170),y:-84,w:76,h:70,d:8.6,life:230,push:6}));
 if(k==='aman')a(1,i=>({k:'elephant',vx:D*8,x:f.x-D*430,y:-110,w:120,h:106,d:29,kd:1,life:220,push:11}));
 if(k==='wuze')a(3,i=>({k:'stallion',vx:D*11.5,x:f.x-D*(160+i*190),y:-80,w:72,h:64,d:11,life:210,push:7}));
 const pour=(kind,xs,vy,g,w,h,d,gap,push,last={})=>a(xs.length,i=>({k:kind,vy,g,x:far+xs[i],y:-vh-20,w,h,d,delay:i*gap,life:90,push,...(i===xs.length-1?{kd:1,...last}:{})}));
 if(k==='fdro')a(4,i=>({k:'flood',vx:D*9,x:f.x-D*(120+i*110),y:-62,w:70,h:66,d:8.2,life:210,push:7}));
 if(k==='lbjo')a(4,i=>({k:'bull',vx:D*10.4,x:f.x-D*(150+i*165),y:-80,w:80,h:64,d:8.8,life:220,push:7}));
 if(k==='nixo')a(5,i=>({k:'reel',big:1,vx:D*8.6,x:f.x-D*(90+i*120),y:-56,w:50,h:56,d:7.4,life:220,push:6}));
 if(k==='reag'){a(1,i=>({k:'sat',vx:D*5.4,x:far-D*330,y:-320,w:1,h:1,d:0,life:150}));a(5,i=>({k:'column',x:far+[0,-40,40,-10,10][i],y:-180,w:36,h:190,d:7,delay:14+i*11,life:12,push:1}))}
 if(k==='kenn')a(1,i=>({k:'saturn',vy:-1.2,g:-.16,x:far,y:-95,w:44,h:110,d:29,kd:1,delay:22,life:74,push:4,vy2:-15}));
 if(k==='arms')a(1,i=>({k:'lander',vy:4.6,g:.02,x:far,y:-vh-60,w:120,h:64,d:28,kd:1,delay:0,life:130,push:8}));
 if(k==='ruth')pour('gavl',[-60,40,-20,60,0,-40,0],10,.28,26,28,6,8,1,{w:64,h:60,d:12,big:1,delay:58});
 if(k==='chis')pour('chair',[-60,40,-20,60,0,-40,0],10,.28,24,26,6,8,1,{w:60,h:60,d:12,big:1,delay:58});
 if(k==='that')pour('bag',[-60,40,-20,60,-40,0],10.5,.28,26,26,6.4,8,1,{w:64,h:60,d:14,big:1,delay:52});
 if(k==='gorb')pour('wall',[-80,60,-30,90,30,0],9,.26,34,50,7,9,9,{d:12});
 if(k==='qeii')a(6,i=>({k:'corgi',vx:D*(10.5+(i%3)*.5),x:f.x-D*(110+i*88),y:-26,w:40,h:28,d:6.4,life:210,push:4,low:1}));
 if(k==='cast')pour('missile',[0,-70,60,-20,40,0],10,.24,20,40,7.6,9,3);
 if(k==='amin')pour('medl',[-64,44,-24,64,0,-44,24,0,-10],10,.25,22,34,5.6,6,1);
 if(k==='gadd')a(3,i=>({k:'tankm',vx:D*7.6,x:f.x-D*(330+i*260),y:-62,w:110,h:60,d:11,kd:i>1?1:0,life:290,push:9}));
 if(k==='ceau')a(4,i=>({k:'agent',vx:D*8.6,x:f.x-D*(60+i*105),y:-74,w:42,h:70,d:8.4,life:210,push:8}));
 if(k==='eliz')a(2,i=>({k:'fireship',vx:D*8.6,x:f.x-D*(430+i*400),y:-112,w:130,h:110,d:15,kd:i,life:280,push:9}));
 if(k==='adal')a(4,i=>({k:'gear',vx:D*8.2,x:f.x-D*(90+i*135),y:-64,w:54,h:60,d:8.6,life:220,push:6}));
 if(k==='rame')a(2,i=>({k:'chariot',m:'chariote',vx:D*10,x:f.x-D*(440+i*330),y:-84,w:130,h:80,d:15,kd:i,life:260,push:9}));
 if(k==='aris')a(8,i=>({k:'swallow',vx:D*(11+i%3),x:f.x-D*(120+i*74),y:-[128,70,104,40,132,86,116,60][i],w:28,h:20,d:5.2,life:200,push:3,kd:i>6}));
 if(k==='alex')a(4,i=>({k:'phalanx',vx:D*7.6,x:f.x-D*(80+i*120),y:-76,w:70,h:70,d:8.4,life:220,push:8}));
 if(k==='spar')a(8,i=>({k:'lava',vx:-D*1.6,vy:9,g:.24,x:far+D*30+[-60,40,-20,60,0,-40,20,0][i],y:-vh-20,w:i>6?44:22,h:i>6?44:22,d:i>6?13:5,big:i>6,delay:i*8+(i>6?8:0),life:90,push:1,kd:i>6}));
 if(k==='frid')a(6,i=>({k:'flora',x:f.x+D*(90+i*78),y:-60,w:48,h:70,d:7.4,delay:i*6,life:26,push:2,kd:i>4}));
 if(k==='tomo')a(5,i=>({k:'slash',vx:D*13,x:f.x+D*40,y:-60-i%3*42,w:44,h:30,d:7,delay:i*7,life:100,push:4}));
 if(k==='napo')a(6,i=>({k:'ball',vx:0,vy:11,g:.2,x:far+[0,-70,60,-20,40,0][i],y:-vh,w:20,h:20,d:8,delay:i*9,life:90,push:2,kd:i===5}));
 if(k==='tesl')a(5,i=>({k:'column',x:far+[0,-40,40,-10,10][i],y:-180,w:36,h:190,d:7,delay:6+i*11,life:12,push:1}));
 if(k==='linc')a(4,i=>({k:'crack',x:f.x+D*(90+i*120),y:-46,w:62,h:58,d:12,delay:i*7,life:22,push:5,kd:1,vy2:-12}));
 if(k==='cura')a(6,i=>({k:'plinth',vy:10,g:.26,x:far+[-70,60,-30,90,0,30][i],y:-vh-20,w:30,h:34,d:i>4?12:7,delay:i*8,life:90,push:9,kd:i>4}));
 if(k==='curi')a(4,i=>({k:'glow',vx:D*2.4,x:f.x+D*170,y:-95,w:120,h:100,d:9,delay:i*13,life:20,push:2}))}
/* ---------- fighter logic ---------- */
function step(f,o){
 const I=f.in,b=f.buf;if(f.n===0&&G.rule){if(G.rule==='noblock')I.b=0;if(G.rule==='nospecial'&&live())b.s=b.x=0}if(f.champ&&G.t%4===0&&f.st!=='statue')G.fx.push({x:f.x+rnd(-34,34),y:f.y+rnd(-150,-4),vx:rnd(-.3,.3),vy:rnd(-1.6,-.6),l:rnd(18,30),col:'#ffd76a',r:rnd(1.6,3.2)});f.t++;if(f.inv>0)f.inv--;if(f.ct>0&&--f.ct===0)f.combo=0;if(live())f.en=Math.min(100,f.en+.035);
 const act=live()||G.phase==='finish'&&f.st!=='daze';
 const take=k=>b[k]>0&&(b[k]=0,true);
 const near=Math.sign(o.x-f.x)||f.f;const el=I.l&&!f.il,er=I.r&&!f.ir;f.il=I.l;f.ir=I.r;if(f.dc>0)f.dc--;f.rl=(f.rl??99)+1;if(f.y===0&&f.st!=='fly'&&f.st!=='held')f.jg=0;
 if(free(f)&&act){
  f.f=near;f.low=!!I.d;
  if(f.bs>0){f.bs--;f.vx*=.85}
  else if(b.x>0&&f.en>=100&&live()){take('x');doSuper(f,o)}
  else if(b.s>0&&(f.en>=25||G.phase==='finish')){take('s');doSpecial(f)}
  else if(b.t>0&&!I.u){take('t');set(f,'grab');SND.play('whoosh',.7)}
  else if(f.st==='block'&&I.b&&(el||er)&&!(f.dc>0)&&live()){set(f,'dodge');f.dd=er?1:-1;f.inv=16;f.dc=46;SND.play('dodge');dust(f.x,4);did(f,'dodge')}
  else if(take('p'))start(f,I.d?'up':'punch');
  else if(take('k'))start(f,I.d?'low':'kick');
  else if(I.b){if(f.st!=='block'){set(f,'block');f.pb=f.rl??99}f.rl=0;f.vx=0;if(f.t===14)did(f,'block')}
  else if(I.u){set(f,'jump');f.vy=-16.5;f.vx=(I.r?1:I.l?-1:0)*5.6;f.y=-1;f.mv=0;f.used=0;f.an=0;SND.play('jump')}
  else if(I.d){if(f.st!=='crouch')set(f,'crouch');f.vx=0}
  else{if(f.st!=='idle')set(f,'idle');f.vx=((I.r?1:0)-(I.l?1:0))*(f.go||f.d.spd);if(f.vx&&f.t%19===9&&live()){const q=FLOOR[G.stage]?.[0];SND.play('step',q);if(q==='sand'||q==='snow'||q==='soil')dust(f.x-Math.sign(f.vx)*14,2,.55)}if(f.vx*f.f<0)f.vx*=.82}
 }else if(free(f)){f.vx=0;f.f=near;if(f.st!=='idle')set(f,'idle')}
 else if(f.st==='atk'){const m=f.mv;f.vx*=.8;if(m.id==='kick'&&f.t<8)f.vx=f.f*2;
  if(!f.hit&&f.t>m.s&&f.t<=m.s+m.n){const x0=f.x,x1=f.x+f.f*m.w,bx=[Math.min(x0,x1),m.y[0],Math.max(x0,x1),m.y[1]];if(hitbox(bx,body(o))&&hurt(o,f,m,o.x-f.f*14,clamp((m.y[0]+m.y[1])/2,-150,-20)+o.y*.5)){f.hit=1;if(m.id&&!m.sp)did(f,m.id)}}
  if(f.hit&&f.t>m.s+2&&act){if(b.x>0&&f.en>=100&&live()){take('x');doSuper(f,o)}else if(b.s>0&&f.en>=25&&m.rank<3){take('s');doSpecial(f)}else if(b.k>0&&m.rank<2){take('k');start(f,I.d?'low':'kick');f.vx=f.f*6}else if(b.p>0&&I.d&&m.p!=='up'&&m.rank<3){take('p');start(f,'up');f.vx=f.f*11}else if(b.p>0&&m.rank<2&&f.combo<4){take('p');start(f,'punch');f.vx=f.f*4}else if(m.p==='up'&&I.u&&!m.sp){set(f,'jump');f.vy=-17.5;f.vx=f.f*3.4;f.y=-1;f.mv=0;f.used=0;f.an=0}}
  if(f.st==='atk'&&f.t>m.s+m.n+m.r&&f.mv===m)set(f,'idle')}
 else if(f.st==='jump'){if(!f.used&&act&&(take('k')||take('p'))){f.used=1;f.hit=0;f.at=f.t}
  if(f.used&&!f.hit&&f.t-f.at>4&&f.t-f.at<22){const x1=f.x+f.f*92,bx=[Math.min(f.x,x1),f.y-115,Math.max(f.x,x1),f.y+10];if(hitbox(bx,body(o))&&hurt(o,f,M.air,o.x-f.f*14,f.y-60)){f.hit=1;did(f,'jumpk')}}
  if(f.used&&f.hit&&f.an<1&&f.t-f.at>9&&act&&(take('k')||take('p'))){f.an++;f.at=f.t;f.hit=0;f.vy=Math.min(f.vy,-5)}}
 else if(f.st==='cast'){f.vx=0;if(f.t===12&&f.fire){f.fire();f.fire=0}if(f.t>32)set(f,'idle')}
 else if(f.st==='dash'){const m=f.dash;f.vx=f.f*m.v;if(!f.hit&&f.t>4&&Math.abs(o.x-f.x)<88&&body(o)&&o.y>-110&&hurt(o,f,m,o.x,-95+o.y)){f.hit=1;f.t=o.st==='statue'?m.n+1:m.n-3}if(f.t>m.n){f.vx*=.6;set(f,'atk');f.an_='rush';f.mv={...M.punch,p:'rush',s:-1,n:0,r:13,rank:3};f.hit=1}}
 else if(f.st==='grab'){f.vx=f.t<7?f.f*3.4:0;if(f.t>4&&f.t<11&&Math.abs(o.x-f.x)<KIT[f.d.id].grab&&o.y===0&&['idle','crouch','block','atk','cast','grab'].includes(o.st)&&!(o.inv>0)&&act&&live()){const esc=o.buf.t>0||o.st==='grab'||(G.mode!=='two'&&o.n&&G.mode!=='practice'&&Math.random()<[.04,.16,.34][G.lvl]);if(esc){o.buf.t=0;for(const q of[f,o]){set(q,'idle');q.bs=14}f.vx=-f.f*9;o.vx=f.f*9;spark((f.x+o.x)/2,-110,'#fff6e6',7);SND.play('block');say('','Throw escaped',40)}else{set(f,'toss');set(o,'held');o.f=-f.f;o.buf={};SND.play('grab');buzz(20)}}if(f.st==='grab'&&f.t>26)set(f,'idle')}
 else if(f.st==='toss'){f.vx=0;f.inv=3;const t=f.t;if(o.st==='held'){if(t<13){o.x+=(f.x+f.f*50-o.x)*.4;o.y=-t*1.2}else if(t<23){const a=(t-12)/11*Math.PI;o.x=f.x+f.f*50*Math.cos(a);o.y=-16-150*Math.sin(a)}else{o.x=clamp(f.x-f.f*50,G.B0,G.B1);o.y=-14;const w=f.d.pow*12*KIT[f.d.id].toss;o.hp=Math.max(G.mode==='practice'?1:0,o.hp-w);o.rest=0;f.en=Math.min(100,f.en+16);o.en=Math.min(100,o.en+10);set(o,'fly');o.vx=-f.f*6;o.vy=3;o.jg=9;f.f=-f.f;G.shake=10;G.freeze=6;SND.play('kick',1.1);chips(o.x,7);buzz(45);did(f,'throw')}}if(t>38)set(f,'idle')}
 else if(f.st==='held'){f.vx=0;f.vy=0;if(o.st!=='toss'){set(f,'fly');f.vy=0}return void(()=>{for(const k in b)if(b[k]>0)b[k]--})()}
 else if(f.st==='dodge'){f.vx=f.dd*(f.t<15?9.6:3);if(f.t>19)set(f,'idle')}
 else if(f.st==='daze'||f.st==='win'){f.vx=0;if(o.st!=='held'&&Math.abs(o.x-f.x)>8)f.f=near}
 else if(f.st==='hit'){f.vx*=.86;if(f.t>f.stun)set(f,'idle')}
 else if(f.st==='down'){f.vx*=.85;if(f.t>24&&f.hp>0)set(f,'up')}
 else if(f.st==='up'){f.inv=14;if(f.t>26)set(f,'idle')}
 else f.vx=0;
 if(f.y<0||f.vy<0){f.vy+=G.stage==="moon"?.47:.78;f.y+=f.vy;if(f.y>=0&&f.st==='fly'&&f.vy>7&&!f.bnc){f.bnc=1;f.y=-1;f.vy=-Math.min(4.6,f.vy*.34);f.vx*=.7;G.shake=Math.max(G.shake,7);dust(f.x,7,1.1);SND.play('fall')}else if(f.y>=0){f.y=0;f.vy=0;f.bnc=0;if(f.st==='fly'){set(f,'down');G.shake=Math.max(G.shake,6);dust(f.x,9,1.25);ring(f.x,.8,[1,.9,.7]);SND.play('fall');if(G.phase==='ko')cc('body hits the ground')}else if(f.st==='jump'){set(f,'idle');dust(f.x,3,.8);SND.play('land')}}}
 f.x+=f.vx;for(const k in b)if(b[k]>0)b[k]--;
}
/* recorded movement: which clip, which frame, how much of it */
const REAL={jab:'jab',punch:'cross',hook:'hook',body:'body',haymaker:'over',palm:'reverse',palm2:'jab2',flick:'cut2',stab:'cross',thrust:'cross',bash:'hook',slash:'cut',swing:'over',sweepArm:'hookr',lunge:'oi',twoCut:'cut2',chop:'over',kick:'round',snap:'front',side:'side',stomp:'push',low:'sweep',up:'upr'},sst=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
function real(f){let c='',w=1,u=1,z=0;const T=f.t,I=MOVES.i;f.mw=f.mw||0;f.mz=f.mz||0;if(!MOVES.d)return;const s=f.st;
 if(s==='atk'){let j=f.an_||f.mv.p;if(f.mv.p==='up'||f.mv.p==='low')j=f.mv.p;c=REAL[j]||'';if(c){const m=I[c],tc=f.mv.s+2,te=f.mv.s+f.mv.n+f.mv.r,a0=Math.max(0,m[2]-tc*3);f.mf=T<=tc?a0+(m[2]-a0)*Math.pow(T/tc,1.25):m[2]+(Math.min(m[1]-1,m[2]+(te-tc)*2.4)-m[2])*(T-tc)/(te-tc);w=clamp((te+1-T)/6,0,1);const e=foeOf(f),gap=e?Math.abs(e.x-f.x)/U:9;z=clamp(gap-1.1-m[4]*8.3,-3.4,2.6)*(T<=tc?sst(0,tc,T):1-sst(tc+3,te,T))}}
 else if(s==='jump'){if(f.used&&T-f.at<26){c='fly';f.mf=clamp(12+(T-f.at)*2,0,50);w=clamp((26-T+f.at)/7,0,1)}}
 else if(s==='fly'){c=f.mc!=='slip'&&f.mc!=='rug'||T<=1?(f.vy<-6.5&&f.hp>0?'slip':'rug'):f.mc;f.mf=c==='slip'?Math.min(38+T*1.15,74):Math.min(6+T*.8,27)}
 else if(s==='down'){c=f.mc!=='slip'?'rug':'slip';f.mf=(c==='slip'?76:28)+T*1.6}
 else if(s==='up'){c='getup';f.mf=18+196*T/26;w=clamp((28-T)/6,0,1)}
 else if(s==='idle'&&Math.abs(f.vx)>.5&&G.phase!=='select'){c=Math.abs(f.vx)>5.8?'run':f.vx*f.f>0?'walk':'wback';const m=I[c];if(f.mc!==c)f.mf=0;f.mf=(f.mf+Math.abs(f.vx)/(U*8.3*m[3])*60)%m[1];u=f.go>0?1:.12}
 f.mz+=(z-f.mz)*.6;if(!c){f.mw=Math.max(0,f.mw-.2);return}f.mu=u;if(f.mc!==c||f.mw<.01){f.mc=c;if(s==='idle')f.seq=(f.seq||0)+1}f.mw=s==='fly'||s==='down'||s==='up'?w:f.mw+clamp(w-f.mw,-.34,.34)}
/* a real step: legs swing from the hip, knees bend on the way forward, arms swing the other way */
function stride(f,p,r,arms){const L=(a,b)=>a+(b-a)*r,amp=L(25,41);f.ph=((f.ph||0)+f.vx*f.f*2*Math.PI/L(176,330))%(2*Math.PI);for(const[i,j,o]of[[4,5,0],[2,3,Math.PI]]){const a=f.ph+o,th=L(4,12)+amp*Math.sin(a);p[i]=th;p[j]=th-7-L(46,88)*Math.max(0,Math.cos(a+.25))-8*r}p[12]=0;
 if(arms){p[0]=L(2,15);p[1]=-L(1,9);for(const[i,j,o]of[[8,9,Math.PI],[6,7,0]]){const a=L(3,-4)+L(24,44)*Math.sin(f.ph+o);p[i]=a;p[j]=a+L(22,84)}p[10]=48+14*Math.sin(f.ph)+40*r;p[11]=9*Math.sin(f.ph)}}
/* every joint is a spring, so moves start late, overshoot and settle; feet are planted by the 3D body */
function target(f){real(f);let lead=STYLE_OF[f.d.id]!=='fence';if(f.st==='gone'||f.st==='statue'&&f.turn>.5)return;const K=KIT[f.d.id],P=K.P,t=G.t,st=f.st,m=f.mv;let p=P.idle,s=.13,c=.72,rot=0,rs=.25,plant=1,lz=0,dip=0;const wob=(a,b)=>Math.sin(t*a+f.n*2.3+b);
 if(st==='idle'){p=P.idle.slice();const w=Math.abs(f.vx)>.5&&G.phase!=='select',d=Math.sign(f.vx*f.f)||0;const b=wob(.09,0),q=wob(.047,1),z=wob(.031,2);p[0]+=1.6*b+(w?d*7:0);p[1]+=1.2*q-(w?d*4:0);p[6]+=3*q;p[7]+=5*b+3*z;p[8]+=3*z;p[9]+=5*wob(.09,.8);p[10]+=6*wob(.07,1.4);p[11]+=3.5*q+(w?6*Math.sin(f.t/5):0);lz=.45*z+(w?d*.5:0);dip=.12+.12*b;if(w){lead=false;stride(f,p,clamp((Math.abs(f.vx)-4.6)/2.6,0,1),f.go>0);s=.5;c=.42;plant=0;dip=0}else if(f.go>0||G.tale){lead=false;p=[1.5*b,q,-8,-13,10,-3,4+2*q,18+3*b,6+2*q,22+3*b,40+4*z,3*q,0];dip=0}}
 else if(st==='drive'){/* standing in a racing cart, leaning into the reins */const w=Math.sin(G.t*.8);p=[13+3*w,-2-2*w,8,-20,-10,-30,50+3*w,86+4*w,56-3*w,92-4*w,150,0,0];s=.4;plant=0;lead=false;dip=0}
 else if(st==='ride'){/* up in the saddle, moving with the animal */const w=Math.sin(f.t*.21);p=ADV.SIT.slice();p[0]+=5*w-f.vy*.8;p[1]+=4*w;p[6]+=8*w;p[8]+=8*w;s=.5;plant=0;lead=false;dip=0}
 else if(st==='crouch'){p=P.crouch;s=.2}else if(st==='block'){p=f.low?P.crouch.slice():P.block;if(f.low)for(let i=6;i<12;i++)p[i]=P.block[i];s=.3;c=.6;lz=-.4;dip=.35}
 else if(st==='atk'){const j=f.an_||m.p,a=j==='rush'?'rush':j+'0',e=m.s+m.n;p=f.t<=m.s-2?P[a]:f.t<=e+1?P[j]:f.t<=e+7&&P[j+'2']?P[j+'2']:P.idle;const hit=f.t>m.s-2&&f.t<=e+1;s=f.t<=m.s-2?.42:hit?.58:.16;c=hit?.5:f.t<=m.s-2?.5:.68;if(m.p==='kick'||m.p==='low'){plant=f.t>e+6?1:0;lead=lead&&f.t>e+7}lz=f.t<=m.s-2?-.7:f.t<=e+5?({punch:1.5,chop:1.9,up:.7,kick:.5}[m.p]||.4):0;dip=f.t<=m.s-2?.3:hit&&m.p!=='up'?.45:.15}
 else if(st==='jump'){p=f.used&&f.t-f.at<24?P.air:P.jump;s=.3;c=.6;plant=0}
 else if(st==='cast'){p=f.t<9?P.chop0:P.cast;s=.34;c=.6;lz=f.t<9?-.8:1;dip=.3}else if(st==='dash'){p=P.rush.slice();const q=Math.sin(f.t*.75)*46;p[2]=-10-q;p[3]=-50-Math.max(0,q)*.8;p[4]=20+q;p[5]=-34+Math.min(0,q)*.6;s=.45;c=.5;plant=0}
 else if(st==='hit'){p=(f.hk?P.gut:f.t<9?P.hit:P.stagger).slice();s=.3;c=.66;lz=-1;dip=.3}
 else if(st==='fly'){p=P.fly.slice();for(let i=6;i<10;i++)p[i]+=16*Math.sin(f.t*.5+i*1.3);rot=f.vy<0?.42:.8;s=.2;plant=0}else if(st==='down'){p=P.down.slice();if(f.t<14)for(let i=2;i<10;i++)p[i]+=(14-f.t)*1.8*Math.sin(i*2+f.t*.5);rot=1;rs=.4;s=.22;c=.62;plant=0}else if(st==='up'){p=P.crouch;s=.2;plant=0}
 else if(st==='grab'){p=P.grab;s=.45;c=.5;lz=f.t<12?1.6:.3;dip=.35}else if(st==='toss'){p=f.t<13?P.grab:f.t<23?P.heave:f.t<33?P.slam:P.idle;s=.4;c=.55;lz=f.t<23?-.2:.8;dip=.4}else if(st==='held'){p=P.held.slice();for(let i=2;i<10;i++)p[i]+=14*Math.sin(f.t*.5+i*1.7);rot=clamp((f.t-10)/12,0,1)*.7;rs=.4;s=.3;plant=0}else if(st==='dodge'){p=P.dodge;s=.42;c=.55;plant=0;lz=f.dd*f.f*1.2}
 else if(st==='win'){p=P[K.wins[(G.round+f.i)%K.wins.length]].slice();p[0]+=1.5*wob(.08,0);p[9]+=5*wob(.1,1);p[10]+=6*wob(.1,0);s=.07;c=.8}else if(st==='daze'||st==='statue'){p=P.daze.slice();p[0]+=wob(.08,0)*13;p[1]+=wob(.08,1)*9;p[11]=wob(.05,0)*14;lz=wob(.06,2)*1.1;s=.09;c=.8;dip=.6}
 const v=f.pv=f.pv||new Array(13).fill(0),LG=[1,.7,1,1,1,1,.85,.8,.9,.9,.75,1.1,1];
 if(lead&&st!=='dash'&&st!=='jump'&&st!=='daze')p=[p[0],p[1],p[4],p[5],p[2],p[3],...p.slice(6)];
 for(let i=0;i<13;i++){v[i]=(v[i]+(p[i]-f.pose[i])*s*LG[i])*(i===10?Math.min(.86,c+.12):c);f.pose[i]+=v[i]}
 for(const i of[6,8])if(f.pose[i+1]<f.pose[i]){f.pose[i+1]=f.pose[i];v[i+1]=Math.max(v[i+1],v[i])}
 f.rot+=(rot-f.rot)*rs;const q=f.sp=f.sp||{lz:0,vz:0,dip:0,vd:0,pk:1,air:0};if(f.y<0)q.air=1;else if(q.air){q.air=0;q.vd+=st==='down'?0:.42;v[0]+=5;v[6]-=6;v[8]-=6}
 q.vz=(q.vz+(lz-q.lz)*.2)*.68;q.lz+=q.vz;q.vd=(q.vd+(dip-q.dip)*.18)*.7;q.dip+=q.vd;q.pk+=((plant&&f.y>=0?1:0)-q.pk)*(plant?.3:.6);
 F3[f.n]?.D.id===f.d.id&&F3[f.n].steps(f.x,f.f,f.vx,f.pose,q.pk>.08)}
/* ---------- computer opponent ---------- */
function cpu(f,o){const I=f.in,L=G.lvl,d=Math.abs(o.x-f.x),fw=o.x>f.x?'r':'l',bk=fw==='r'?'l':'r';
 if(G.phase==='finish'){I.b=I.d=I.u=I.l=I.r=0;if(o.st==='daze'&&G.pt>50){if(d>90&&['caes','joan','linc','tedd','wash'].includes(f.d.id)||d>340)I[fw]=1;else f.buf.s=5}return}
 if(f.st==='held')return;if(d<90&&o.st==='block'&&free(f)&&Math.random()<[.008,.03,.07][L]){f.buf.t=6;I.b=0;return}
 const threat=(o.st==='atk'||o.st==='dash')&&d<175&&!o.hit||o.st==='jump'&&o.used&&d<150||G.ents.some(e=>e.n!==f.n&&!e.delay&&Math.abs(e.x-f.x)<150);
 if(threat){if(!f.thr){f.thr=1;f.will=Math.random()<[.18,.5,.82][L];f.lowb=o.mv&&o.mv.low&&Math.random()<[.2,.6,.9][L]}if(f.will){I.l=I.r=I.u=0;if(f.st==='block'&&f.t>2&&!(f.dc>0)&&Math.random()<[.004,.02,.05][L])I[Math.random()<.5?fw:bk]=1;I.b=1;I.d=f.lowb?1:0;return}}else{if(f.thr){I.b=I.d=0}f.thr=0}
 if(f.st==='atk'&&f.hit&&Math.random()<[.03,.1,.22][L]){const q=f.mv?.p;if((q==='kick'||q==='punch')&&Math.random()<[.1,.3,.5][L]){I.d=1;f.buf.p=6}else if(q==='up'){I.u=1;f.buf.k=9}else f.buf[f.en>=100?'x':f.en>=25&&Math.random()<.4?'s':'k']=6}
 if(--f.cd>0)return;f.cd=rnd(...[[20,42],[10,24],[5,14]][L])|0;
 for(const k of'lrudb')I[k]=0;const r=Math.random();
 if(f.en>=100&&d<420&&r<.5){f.buf.x=8;return}
 if(d>250){if(r<.62)I[fw]=1;else if(r<.8&&f.en>=25)f.buf.s=8;else if(r<.9){I[fw]=I.u=1}else I.b=1}
 else if(d>112){if(r<.55)I[fw]=1;else if(r<.67){I[fw]=I.u=1;f.buf.k=0;f.air=1}else if(r<.8&&f.en>=25)f.buf.s=8;else if(r<.9)f.buf.k=8;else I[bk]=1}
 else{if(d<90&&r<.09)f.buf.t=8;else if(r<.34)f.buf.p=8;else if(r<.58)f.buf.k=8;else if(r<.72){I.d=1;f.buf.k=8}else if(r<.82){I.d=1;f.buf.p=8}else if(r<.9)I[bk]=1;else I.b=1}
 if(f.st==='jump'&&d<140)f.buf.k=8}
/* ---------- match flow ---------- */
let mt=0;function say(a,b='',n=80){$('msg').textContent=a;$('sub').textContent=b;mt=n}
function beginMatch(){const a=G.pick[0];G.rule='';if(G.mode==='title'){if(!G.ladder.length){G.cup=world;const ch=F.findIndex(d=>d.id===CHAMPIONS[WORLDS[world][0]]),o=F.map((_,i)=>i).filter(i=>i!==a&&i!==ch&&worldOf(F[i].id)===world).sort(()=>Math.random()-.5);G.ladder=o.slice(0,2).concat(ch);G.rung=0}G.pick[1]=G.ladder[G.rung]}if(G.mode==='daily'){const q=today();G.pick[1]=q.i;G.rule=q.r[0]}if(G.mode==='arcade'){if(!G.ladder.length){{const mix=l=>l.sort(()=>Math.random()-.5),bad=BOSSES,all=F.map((_,i)=>i).filter(i=>i!==a),boss=mix(all.filter(i=>bad.includes(F[i].id)));G.ladder=mix(all.filter(i=>!bad.includes(F[i].id)&&open_(F[i].id))).slice(0,6).concat(boss.find(i=>!open_(F[i].id))??boss[0])}G.rung=0}G.pick[1]=G.ladder[G.rung]}
 G.loading=1;GAL.won=-1;$('over').hidden=true;ready(G.pick.map(i=>F[i].id)).then(D=>{if(!D)return;G.f=[mk(a,0),mk(G.pick[1],1)];if(G.rule==='tough'||G.mode==='title'&&topRung())G.f[1].champ=1;wear(D);G.round=1;G.stage=place(1);wantStage(G.stage);shown=false;G.loading=0;last=performance.now();beginRound();show();SND.theme(G.stage);cc('music: '+MUSIC[G.stage],200);if(G.mode==='practice')drill();const n=climb()&&G.ladder[G.rung+1];if(typeof n==='number')setTimeout(()=>loadFile(F[n].id,'a/').catch(()=>delete FILES[F[n].id]),6000)}).catch(oops)}
function oops(){G.loading=0;$('load').hidden=true;say('','A fighter did not load. Check your connection and try again.',240);if(G.phase==='over')$('over').hidden=false}
function beginRound(){SND.theme(G.stage,G.round>2?1.1:1);G.slo=0;G.f.forEach((f,n)=>Object.assign(f,{jg:0,dc:0,bs:0,x:n?780:520,y:0,vx:0,vy:0,f:n?-1:1,hp:100,st:'idle',t:0,rot:0,buf:{},combo:0,ct:0,inv:0,fire:0,bs:0,in:n&&G.mode!=='two'?{}:inp[n],pw:ADV.wd(ADV.armOf(n))}));F3.forEach((o,n)=>o&&o.hold(ADV.armOf(n),ADV.wlv(ADV.armOf(n))));G.ents=[];G.fx=[];G.rings=[];G.phase='intro';G.pt=0;G.time=60*(G.rule==='quick'?20:60);if(G.rule==='half')G.f[0].hp=50;if(G.rule==='sudden')G.f[0].hp=G.f[1].hp=25;if(G.rule==='super')G.f[1].en=100;G.final=0;G.f.forEach(f=>f.said=0);say('');G.t0=G.mode==='practice'?0:G.round===1?210:0}
function endRound(w){const l=G.f[1-w.n];if(human()&&!w.n&&w.hp>=100)unlock('tomo');w.wins++;G.win=w;G.pt=0;if(w.wins>1&&l.hp<=0){G.phase='ko';G.final=1}else{G.phase='ko';G.final=w.wins>1?2:0}}
function flow(){const[a,b]=G.f;G.pt++;if(G.phase==='intro'&&G.pt===2&&G.round===1&&G.mode!=='practice'&&G.t0){const go=()=>{G.t0=0;G.pt=0};if(G.mode==='adv'?ADV.before(go):ADV.st.before(go))return}
 if(G.phase==='intro'){const z=G.t0,sk=[a,b].some(f=>f.buf.p||f.buf.k||f.buf.s);if(z&&sk&&G.pt<z){G.pt=z;a.buf={};b.buf={};a.said=b.said=0}if(z&&G.pt===12&&G.mode!=='adv')talk(a,null,98);if(z&&G.pt===112&&G.mode!=='adv')talk(b,null,98);if(G.pt===z+1)G.mode==='adv'?say(b.d.name,b.d.who,66):say(G.round>2?'Final round':'Round '+G.round,G.mode==='daily'?today().r[1]:climb()&&G.round===1?(G.mode==='title'&&topRung()?'Champion of '+WORLDS[G.cup][1]:'Fight '+(G.rung+1)+' of '+G.ladder.length):'',60);if(G.pt===z+70){say('Fight!','',40);SND.play('bell');SND.cheer(.8,1.2);cc(SND.HAS[G.stage]?'bell rings, crowd cheers':'bell rings')}if(G.pt>z+85)G.phase='fight'}
 else if(G.phase==='fight'){if(G.mode==='adv')ADV.duelTick();if(G.mode==='practice'){coach(a,b);return}G.time--;if(G.time>0&&G.time<=600&&G.time%60===0)SND.play('click');
  if(a.hp<=0||b.hp<=0){const w=a.hp>b.hp?a:b;say('K.O.','',80);G.freeze=22;G.slo=CINE()?62:46;SND.play('ko');SND.duck(2.6,.05);SND.cheer(1.5,2.6);cc(SND.HAS[G.stage]?'bell, crowd roars':'deep bell');buzz([80,50,140]);endRound(w)}
  else if(G.time<=0){const w=a.hp===b.hp?(Math.random()<.5?a:b):a.hp>b.hp?a:b;say('Time up',w.d.name+' takes the round',90);endRound(w)}}
 else if(G.phase==='ko'&&G.mode==='adv'){if(G.pt===60&&free(G.win))set(G.win,'win');if(G.pt>120)ADV.duelOver(G.win.n===0)}
 else if(G.phase==='ko'){const w=G.win,l=G.f[1-w.n];
  if(G.final===1){if(G.pt>75&&l.st==='down'){G.phase='finish';G.pt=0;G.ents=[];set(l,'daze');l.rot=0;l.f=Math.sign(w.x-l.x)||-w.f;w.f=-l.f;w.buf={};say('Make history!',w.n&&G.mode!=='two'?'':'Land your Special to turn them to stone',330)}}
  else{if(G.pt===60&&free(w)){set(w,'win');talk(w,null,95,0)}if(G.pt>150)G.final?finish():(G.round++,beginRound())}}
 else if(G.phase==='finish'){if(G.pt>330){set(G.f[1-G.win.n],'fly');G.f[1-G.win.n].vy=-3;G.f[1-G.win.n].y=-1;say(G.win.d.name+' wins');G.phase='end';G.pt=0}}
 else if(G.phase==='end'){{const w=G.win,l=G.f[1-w.n];if(l.st==='statue'&&w.y===0){const s=Math.sign(w.x-l.x)||-l.f||1;l.x+=(clamp(l.x,200,1100)-l.x)*.08;const gap=138-Math.abs(w.x-l.x);if(gap>0)w.x+=s*Math.min(3.4,gap*.12+.3)}}if(G.pt>45&&free(G.win)){set(G.win,'win');talk(G.win,null,110,0)}if(G.pt===150)finish()}}
function finish(){if(ADV.st.after(G.win,done_))return;done_()}
function done_(){G.phase='over';tq=[];$('see').hidden=GAL.won<0;reward();tq=[];clearTimeout(tt);tt=0;$('toast').hidden=true;const w=G.win,me=w.n===0||G.mode==='two',last=climb()&&me&&topRung(),cup=last&&G.mode==='title',day=G.mode==='daily'&&me;say('');$('over').hidden=false;$('pause').hidden=true;
 {const l=fresh.splice(0);$('ou').hidden=!l.length;$('ou').innerHTML=l.map(id=>`<img data-face="${id}" src="${FP(id)}" width="150" height="156" alt="">`).join('')+(l.length?`<span>Unlocked: ${l.map(id=>F.find(d=>d.id===id).name).join(', ')}</span>`:'')}
 $('ot').textContent=cup?'You hold the title':day?'Daily challenge won':last?'Champion of history':w.d.name+' wins';const q=w.quote||w.d.q[0];$('oq').textContent='“'+q[0]+'”';$('os').textContent=q[1];$('of').textContent=(cup?`${WORLDS[G.cup][1]} is yours. The trophy now shows on its button. `:day?`${PG.dy.s===1?'Your streak starts today.':PG.dy.s+' days in a row.'} ${PG.dy.s%3?`${3-PG.dy.s%3} more in a row opens a new fighter.`:''} `:last?'You beat all seven rivals. ':'')+w.d.fact;
 $('next').textContent=cup||day?'Done':climb()?(last?'See your ending':me?'Next fight':'Try again'):G.mode==='daily'?'Try again':'Rematch';
 G.after=()=>{if(cup||day){G.ladder=[];$('back').onclick();return}if(last){G.ladder=[];ending(G.pick[0]);return}if(climb()&&me)G.rung++;beginMatch()}}
/* counts the win and opens any fighter it earned */
function reward(){if(!human())return;const w=G.win,me=w.n===0,boss=G.f[1].d.id;if(!me){PG.st=0;savePG();return}PG.w++;PG.st=(PG.st||0)+1;(PG.fw=PG.fw||{})[w.d.id]=(PG.fw[w.d.id]||0)+1;if(PG.w>=5)unlock('nzin','boud');if(PG.w>=10)unlock('cath');if(PG.st>=3)unlock('ikee');if(w.d.id==='linc')unlock('gran');for(const[a,b]of[['tedd','fdro'],['ikee','lbjo'],['doug','chis'],['chis','ruth'],['eliz','that'],['cath','qeii']])if(w.d.id===a)unlock(b);for(const[a,b]of[['stal','gorb'],['muss','ceau'],['mans','gadd'],['nzin','amin'],['aman','amin'],['kenn','cast']])if(boss===a)unlock(b);if(PG.w>=6)unlock('kenn');if(PG.w>=12)unlock('nixo');if(G.stage==='berl')unlock('reag');if(G.stage==='moon')unlock('arms');if(w.d.id==='cleo')unlock('rame');if(w.d.id==='tubm')unlock('doug');if(w.d.id==='sunt')unlock('wuze');if(boss==='napo')unlock('tous');if(boss==='caes')unlock('aman');if(PG.w>=7)unlock('eliz');if(G.stage==='lab')unlock('adal');if(Object.values(GAL.own).some(o=>o[0]>2))unlock('mans');if(G.stage==='arena')unlock('spar');PG.wl[worldOf(boss)]=1;if(Object.keys(PG.wl).length>=5)unlock('alex');if(Object.keys(GAL.own).length>=2)unlock('aris');if(w.hp<15)unlock('frid');if(Object.keys(GAL.own).length>=3)unlock('jeff');if(G.mode==='arcade'&&G.rung>=6&&BOSSES.includes(boss))unlock(boss);
 if(G.mode==='title'&&topRung()){PG.tr[WORLDS[G.cup][0]]=w.d.id;const n=WORLDS[G.cup][2].find(x=>!open_(x));if(n)unlock(n)}
 if(G.mode==='daily'&&PG.dy.d!==dayKey()){PG.dy={d:dayKey(),s:streak()+1};if(PG.dy.s%3===0){const c=F.filter(d=>!open_(d.id));if(c.length)unlock(c[Math.random()*c.length|0].id)}}savePG()}
function show(){const rd=G.mode==='adv'&&G.phase==='walk'?ADV.riding():'',sk=G.mode==='adv'&&G.phase==='walk'?ADV.st.on():'';{const c=$('app').classList;c.toggle('stp',!!sk);c.toggle('stc',sk==='c');$('big').textContent={c:'Faster',s:'Fire',h:'Freeze'}[sk]||''}$('app').classList.toggle('ride',!!rd);$('app').classList.toggle('foot',rd==='e');$('app').classList.toggle('walk',G.phase==='walk');$('app').classList.toggle('talk',G.phase==='scene'||G.phase==='camp');const s=G.phase==='select',g=G.phase==='gallery'||G.phase==='ending',en=G.phase==='ending';if(s)SND.theme('menu');$('fin').hidden=!en;$('prac').hidden=G.mode!=='practice'||s||g;$('app').classList.toggle('sel',s);$('app').classList.toggle('gal',g);$('pick').hidden=$('title').hidden=!s;$('gal').hidden=!g||en;$('hud').hidden=$('pad').hidden=$('keys').hidden=$('pause').hidden=s||g||G.phase==='scene'||G.phase==='camp';$('room').textContent='Statue room '+Object.keys(GAL.own).length+' of '+F.length;$('over').hidden=true;
 if(!s&&!g){G.f.slice(0,2).forEach((f,n)=>{const e=$('n'+n);e.textContent=f.d.name;e.style.fontSize=f.d.name.length>13?(W<520?'14px':'17px'):''});const k=s=>'<b>'+s+'</b>';$('keys').innerHTML=sk?({c:`${k('W')} and ${k('S')} change lanes, ${k('Space')} faster`,s:`${k('A')} and ${k('D')} move, ${k('Space')} fire`,h:`${k('A')} and ${k('D')} move, hold ${k('Space')} to freeze`})[sk]:rd?`${k('Space')} jump${rd==='e'?`, ${k('F')} punch`:''}`:G.mode==='two'?`Player 1: ${k('WASD')} move, ${k('F')} punch, ${k('G')} kick, ${k('H')} block, ${k('R')} special, ${k('T')} super, ${k('Y')} throw<br>Player 2: ${k('arrows')} move, ${k('K')} punch, ${k('L')} kick, ${k('J')} block, ${k('O')} special, ${k('P')} super, ${k('I')} throw`:`${k('WASD')} or ${k('arrows')} move, ${k('F')} punch, ${k('G')} kick, ${k('H')} block, ${k('Y')} throw, ${k('R')} special, ${k('T')} super when the bar turns pink${G.mode==='adv'?`, ${k('E')} ally`:''}`}
 size()}
/* ---------- main loop ---------- */
function tick(){G.t++;ADV&&ADV.frame();if(G.roar>0)G.roar--;if(ct>0&&--ct===0)$('cc').textContent='';if(mt>0&&--mt===0)say('');if(G.shake>0)G.shake*=.86;if(G.dark>0)G.dark--;
 for(const f of G.f){if(f.st==='statue'&&f.turn<1)f.turn=Math.min(1,f.turn+.011);f.dm+=((G.phase==='select'?0:clamp(1.05-f.hp/100,0,1))-f.dm)*.04}
 if(G.tale){ADV.st.taleTick();for(const f of G.f.slice(0,2)){if(f.st==='gone'||f.st==='statue')continue;f.t++;if(['down','fly','hit'].includes(f.st))f.t=Math.min(f.t,60);target(f)}return}
 if(G.phase==='walk'||G.phase==='scene'){if(G.freeze>0){G.freeze--;return}ADV.tick();moveEnts();return}if(G.phase==='camp')return;
 if(G.phase==='select'||G.phase==='over'||G.phase==='gallery'||G.phase==='ending'){if(G.dark>0)G.dark=0;G.f.forEach(target);return}
 for(const f of G.f){if(f.said>0)f.said--;if(f.flash>0)f.flash--}if(G.freeze>0){G.freeze--;return}
 const[a,b]=G.f;if(G.mode!=='adv'){ADV.reach(a);ADV.reach(b);if(G.phase==='fight')ADV.scorch()}if(G.mode!=='two'&&(G.phase==='fight'||G.phase==='finish')&&(G.mode!=='practice'||$('pd').value==='fight'))cpu(b,a);
 step(a,b);step(b,a);
 if(body(a)&&body(b)&&Math.abs(a.x-b.x)<76&&Math.abs(a.y-b.y)<120){const s=(a.x<b.x||a.x===b.x)?1:-1,q=(76-Math.abs(a.x-b.x))/2;a.x-=s*q;b.x+=s*q}
 const mx=Math.min(1240,vw)-110;if(Math.abs(a.x-b.x)>mx){const m=(a.x+b.x)/2,s=Math.sign(a.x-b.x);a.x=m+s*mx/2;b.x=m-s*mx/2}
 for(const f of G.f)f.x=clamp(f.x,G.B0,G.B1);
 moveEnts();
 G.f.forEach(target);flow()}
function moveEnts(){
 for(const e of G.ents){if(e.delay>0){e.delay--;continue}e.life--;e.age=(e.age||0)+1;e.vy+=e.g;e.x+=e.vx;e.y+=e.vy;for(const o of e.all?G.f.slice(0,2):e.n?[G.f[0]]:G.phase==='walk'?G.f.slice(2,4):G.f.slice(1)){if(e.hs[o.n]||!e.d||!hitbox([e.x-e.w,e.y-e.h,e.x+e.w,e.y+e.h],body(o))||!hurt(o,e.o,e,o.x,clamp(e.y,-150,-20)))continue;e.hs[o.n]=1;if(!['flood','legion','column','crack','glow','tornado','ship','moose','train','tank','boat','horse','flame','plane','guard','chariot','bronze','flora','obelisk','phalanx','libtree','camel','elephant','stallion','fireship','gear'].includes(e.k))e.life=0}
  if(e.y>-8&&e.vy>0){spark(e.x,-8,'#fff6e6',6);G.shake=Math.max(G.shake,5);e.life=0}
  for(const q of G.ents)if(q.n!==e.n&&!q.sup&&!e.sup&&q.life>0&&e.life>0&&Math.abs(q.x-e.x)<40&&Math.abs(q.y-e.y)<40){q.life=e.life=0;spark(e.x,e.y,'#fff',12)}}
 G.ents=G.ents.filter(e=>e.life>0&&e.x>-900&&e.x<2200);
 for(const p of G.fx){p.l--;if(!p.star){p.x+=p.vx;p.y+=p.vy;if(p.r>12){p.vx*=.93;p.vy=p.vy*.93-.03}else p.vy+=.4}}G.fx=G.fx.filter(p=>p.l>0);
}
const cam=new THREE.PerspectiveCamera(30,1,2,1800),CM={x:52,w:60,y:0,z:0};cam.matrixAutoUpdate=true;
let shown=false;
/* where the camera wants to be: wide for fighting, close for speeches, supers and finishers */
const sel_=()=>G.phase==='select';
function shotFor(){if(G.mode==='adv'&&(G.phase==='walk'||G.phase==='scene'))return ADV.shot();if(G.phase==='ending')return{x:650/U+(W>Hh?15*W/Hh/1.9:0),w:Math.max(24,30*W/Hh),y:0,k:.06};if(G.phase==='gallery')return{x:CX+GAL.i*GAP_,w:Math.max(26,36*W/Hh),y:0,k:calm?1:.09};const[a,b]=G.f,mid=(a.x+b.x)/2,tall=W<Hh,far=Math.max(0,-Math.min(a.y,b.y)-60)*.5,zw=sel_()?vw:clamp(Math.abs(a.x-b.x)+(tall?186:440)+far,vw*(tall?.57:.78),vw),cx=zw>1300?650:clamp(mid,G.B0-105+zw/2,G.B1+105-zw/2),wide={x:cx/U,w:zw/U,y:0,k:zw/U<CM.w?.05:.16};
 const near=(f,z,h=13)=>({x:f.x/U+f.f*1.6,w:vw/U/z,y:h,k:.07});
 if(G.phase==='intro'&&G.t0&&G.pt<G.t0-14){if(G.mode==='adv')return near(b,W<Hh?2:1.9,15.6);if(G.pt<104)return near(a,2.2,17.2);if(G.pt<204)return near(b,2.2,17.2)}
 if(G.dark>4&&G.freeze>0){const f=a.st==='cast'?a:b;return{...near(f,1.75,11),k:.16}}
 if((G.phase==='end'||G.phase==='ko'&&G.final)&&G.pt>40&&G.win){const s=G.f.find(f=>f.st==='statue');return s&&G.pt<95?{...near(s,1.22,13.5),k:.06}:{...near(G.win,1.75,12.5),k:.05}}
 if(G.slo>0&&!calm)return{x:mid/U,w:wide.w/1.22,y:9.5,k:.12};
 return wide}
const moodOf=f=>f.mood||({atk:'fierce',dash:'fierce',cast:'angry',grab:'angry',toss:'angry',hit:'hurt',fly:'hurt',down:'hurt',held:'hurt',up:'brace',block:'brace',dodge:'brace',daze:'dizzy',statue:'shock',win:f.i%3?'glad':'proud'})[f.st]||(G.phase==='select'||G.phase==='ending'?'calm':f.said>0?'proud':f.hp<30?'brace':'grim');
const jawOf=f=>f.st==='hit'||f.st==='fly'?.7:f.st==='atk'&&f.t<16||f.st==='dash'?.75:f.st==='cast'?.9:f.said>8?Math.max(0,Math.sin(G.t*.55)*.55+Math.sin(G.t*.93)*.4):f.st==='daze'?.4:.02;
/* ---------- outfits ---------- */
const FITS=['Own colors','Second colors','Gold and black'],fitOpen=(id,n)=>n<2||(PG.fw?.[id]||0)>=3||!!PG.all;
const fitOf=n=>{const id=F[G.pick[n]].id;if(n&&G.mode!=='two')return 0;let k=PG.fit?.[id]||0;if(n&&G.pick[0]===G.pick[1])k=k===1?0:1;return fitOpen(id,k)?k:0};
const fitB=()=>{$('fit').textContent='Outfit: '+FITS[fitOf(G.slot||0)].toLowerCase();$('fit').disabled=G.slot===1&&G.mode!=='two';armB()};
const armB=()=>{const n=G.slot||0,w=ADV.weapon(ADV.armOf(n));$('arm').textContent='Weapon: '+ADV.wname(ADV.armOf(n)).toLowerCase();$('riv').textContent=`Rivals ${ADV.st.found()} of ${JOURNEY.rivals.length}`;$('arm').disabled=['adv','daily'].includes(G.mode)||n===1&&G.mode!=='two'};
$('arm').onclick=()=>{const n=G.slot||0;ADV.nextArm(n);SND.play('clang',.6);const w=ADV.weapon(ADV.armOf(n));armB();$('lk').hidden=false;$('lk').innerHTML=w.name?`<b>${w.name}.</b> ${w.up}`:`<b>Their own weapon.</b> ${ADV.unsold()?`Markets in the adventure sell ${ADV.unsold()} more.`:''}`};
$('riv').onclick=()=>{if(!G.loading){SND.wake();ADV.rivals()}};
$('fit').onclick=()=>{const d=F[G.pick[G.slot||0]],k=((PG.fit?.[d.id]||0)+1)%3;SND.play('click');PG.fit=PG.fit||{};if(fitOpen(d.id,k))PG.fit[d.id]=k;else{PG.fit[d.id]=0;$('lk').hidden=false;$('lk').innerHTML=`<b>Gold and black is locked.</b> Win 3 fights with ${d.name} (${PG.fw?.[d.id]||0} so far).`}savePG();fitB()};
/* ---------- camera shots: the big moments leave the side view ---------- */
const CINE=()=>OPT.cam!=='0'&&!calm;const CS={w:0,s:null,k:''};
function shot3(){if(G.phase==='walk'&&ADV.st.on()){return ADV.st.cam()}if(G.tale)return ADV.st.shot();if(!CINE()||!G.f[1]||['select','walk','scene','ending','load','gallery','camp'].includes(G.phase))return null;const[a,b]=G.f,hd=f=>{const p=F3[f.n].at('head');return V3(f.x/U,Math.max(0,p.y),0)},adv=G.mode==='adv';
 if(G.phase==='intro'&&G.t0&&G.pt<G.t0-10){const A=!adv&&G.pt<106,f=A?a:b;let e=clamp((G.pt-(adv||A?0:106))/100,0,1);e=1-(1-e)**2.2;const h=hd(f),s=f.f;return{k:'in'+f.n,p:V3(h.x+s*(15-5*e),2.2+(h.y-1.6)*e,29-6*e),l:V3(h.x+s*2.6,4.6+(h.y-5.6)*e,0),v:28,cut:1}}
 if(G.dark>4&&G.freeze>0&&(a.st==='cast'||b.st==='cast')){const f=a.st==='cast'?a:b;let e=1-G.freeze/(G.fz||58);e=e*e*(3-2*e);const h=hd(f),s=f.f;return{k:'su',p:V3(h.x+s*(17-8*e),h.y-5.5+5*e,21-6*e),l:V3(h.x+s*(2-.9*e),h.y-1.6+1.1*e,0),v:31-5*e,cut:1}}
 if(G.phase==='ko'&&G.win&&(G.slo>0||G.freeze>0&&G.pt<2)){const w=G.win,l=G.f[1-w.n],s=Math.sign(l.x-w.x)||1,e=clamp(1-G.slo/62,0,1),an=s*(-.12-.6*e),m=V3((l.x*.55+w.x*.45)/U,9+Math.max(0,-l.y/U)*.4,0),R=38+Math.abs(l.x-w.x)/U*1.15+5*e;return{k:'ko',p:V3(m.x+Math.sin(an)*R,m.y-2.6,Math.cos(an)*R),l:m,v:32}}
 if(G.phase==='end'||G.phase==='over'||G.phase==='ko'&&G.pt>62){if(!G.win)return null;const o=G.f[1-G.win.n];let f=G.win;if(o.st==='statue'&&G.pt<95&&G.phase==='end')f=o;else if(f.st!=='win')return null;const h=hd(f),e=G.phase==='over'?1:clamp(G.pt/260,0,1),s=f.f;return{k:'win'+f.n,p:V3(h.x+s*(13-9*e),h.y-4.6+2.2*e,24+2*e),l:V3(h.x+s*.6,h.y-2.6,0),v:33}}
 return null}
/* blends the side view into the shot. returns how far away the subject is, for the soft background */
function film(sx,sy,sz,L,Rr,T_,Bt,D){const s=shot3(),st=G.paused?0:clamp(G.t-(CS.t??G.t),0,6);CS.t=G.t;if(s){if(s.cut&&s.k!==CS.k)CS.w=1;CS.w=Math.min(1,CS.w+st*.06);CS.k=s.k;CS.s=s}else{CS.w=Math.max(0,CS.w-st*.075);if(!CS.w)CS.k=''}
 const on=CS.w>.5&&!ADV.st.on();if(CS.on!==on){CS.on=on;$('app').classList.toggle('cine',on)}if(!CS.w||!CS.s)return D;
 const c=CS.s,e=CS.w*CS.w*(3-2*CS.w),as=W/Hh,far=c.near?1:clamp(1.3/as,1,1.75),p=c.p.clone().sub(c.l).multiplyScalar(far).add(c.l),sh=G.shake*.02;p.x+=rnd(-1,1)*sh;p.y=Math.max(1,p.y+rnd(-1,1)*sh);
 const q=new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(p,c.l,V3(0,1,0)));cam.quaternion.identity().slerp(q,e);cam.position.set(sx,sy,sz).lerp(p,e);cam.updateMatrixWorld();const h=2*Math.tan(c.v*R/2),m=(a,b)=>a+(b-a)*e;
 {/* near: whatever stands between the camera and the cart is left out */const u=(c.near||2)/2;cam.projectionMatrix.makePerspective(m(L,-h*as)*u,m(Rr,h*as)*u,m(T_,h)*u,m(Bt,-h)*u,2*u,1800)};cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();return ADV.st.on()?0:m(D,p.distanceTo(c.l))}
/* bars, name card and spoken words while the camera is close */
function plate(c){const w=CS.w;if(w<.02||G.tale)return;const h=Math.min(Hh*.08,64)*w;c.fillStyle=INK;c.fillRect(0,0,W,h);c.fillRect(0,Hh-h,W,h);if(w<.5)return;const small=W<620||Hh<460,qz=small?20:28,base=Hh-h-(small?12:22);let low=base;const put=(t,x,y,z,col,al,font)=>{c.font=`${font==='c'?'900':font==='s'?'600':'700'} ${z}px ${font==='c'?'Cinzel':font==='s'?'Spectral':'"Barlow Condensed"'},Georgia,serif`;c.textAlign=al;c.textBaseline='alphabetic';c.lineJoin='round';c.lineWidth=z*.2;c.strokeStyle=INK;c.strokeText(t,x,y);c.fillStyle=col;c.fillText(t,x,y)};c.save();
 for(const f of G.f.slice(0,2))if(f.said>0&&f.quote&&G.phase!=='ko'&&G.phase!=='over'){c.globalAlpha=Math.min(1,f.said/10);const z=qz;const t='“'+f.quote[0]+'”';c.font=`600 ${z}px Spectral,Georgia,serif`;const ls=[''];for(const q of t.split(' ')){const u=ls.at(-1)?ls.at(-1)+' '+q:q;if(c.measureText(u).width>W-40&&ls.at(-1))ls.push(q);else ls[ls.length-1]=u}ls.forEach((l,i)=>put(l,W/2,base-(ls.length-1-i)*z*1.2,z,'#fff6e6','center','s'));low=base-ls.length*z*1.2}
 if(G.phase==='intro'&&G.pt<=G.t0-12){const n=CS.k==='in0'?0:1,k=G.pt-(n===0||G.mode==='adv'?0:106);let e=clamp((k-8)/18,0,1);e=1-(1-e)**3;const d=G.f[n].d,x=n?W-(small?16:48)+80*(1-e):(small?16:48)-80*(1-e),z=Math.min(small?34:62,(W-32)/d.name.length*1.55),y=(low===base?base-qz*1.2:low)-(small?8:16)-(small?22:32)-z*.22;c.globalAlpha=e;put(d.name,x,y,z,'#ffd02e',n?'right':'left','c');c.fillStyle='#ffd02e';c.fillRect(n?x-W*.24*e:x,y+z*.22,W*.24*e,4);put(d.who,x,y+z*.22+(small?26:34),small?18:24,'#fff6e6',n?'right':'left','b')}
 c.restore()}
function render(){if(G.phase==='camp')return;const gal=G.phase==='gallery',end=G.phase==='ending';if(!RD||!gal&&(!F3[0]||!F3[1]||!G.f[0]))return;
 if(!gal&&(F3[0].D.id!==G.f[0].d.id||F3[1].D.id!==G.f[1].d.id))return;
 wantStage(G.stage);const t=G.t/60,sel=G.phase==='select';GU.uT.value=t;KS.cheer=G.phase==='ko'||G.phase==='end'||G.phase==='ending'?1:G.roar>0?.75:0;KS.up.forEach(f=>f(t));if(gal)statues();
 const sc_=G.phase==='scene';G.f.forEach((f,i)=>{const m=F3[i],st=f.st==='statue';if(!m)return;if(f.st==='gone'||i&&(G.phase==='walk'||sc_)&&Math.abs(f.x/U-CM.x)>CM.w*.62+8){m.root.visible=false;return}
  if(i<2){const k=f.mob||F[G.pick[i]]?.id!==f.d.id?0:fitOf(i);m.fit.value=k===2&&DARK.includes(f.d.id)?3:k}else m.fit.value=0;m.stone.value=f.mob?f.tier||1:st||f.turn<1?1:0;m.turn.value=f.mob?1:f.turn;m.dmg.value=f.mob?0:f.dm;m.flash.value=f.flash>0?.32*f.flash/5:0;if(!st&&!G.paused)m.spring((f.vx*f.f)*.6+(f.st==='jump'?2:0),G.t+i*40);const q=f.sp||{lz:0,dip:0,pk:0},o=foeOf(f)||f,turned=f.said>0||f.st==='win'||sel||f.mood;
  if((!st||f.turn<.6)&&!G.paused&&m.ft_!==G.t){m.ft_=G.t;m.face(moodOf(f),turned?[4,0]:f.st==='daze'?[8*Math.sin(G.t/9),6]:[27,clamp((f.y-o.y)*-.12,-14,14)],f.said>8?1:0,f.st==='hit'||f.st==='atk'?.3:.15)}
  m.pose(f.pose,{rot:f.rot,jaw:st?0:jawOf(f),breath:st?0:1+Math.sin(G.t/22+i)*(1+1.6*f.dm),look:turned?-14:0,sit:f.st==='ride'?.3:0,plant:q.pk*(1-(f.mw||0)),dip:Math.max(0,q.dip),sz:q.lz,cl:f.mc&&f.mw>0?[f.mc,f.mf,f.mw,f.mu,f.mz]:null,seq:f.seq||0,dn:clamp(G.t-(m.gt??G.t),0,6)});m.n=st&&f.turn>.6?0:clamp(G.t-(m.gt??G.t-1),0,3);m.gt=G.t;m.yaw=(m.yaw||0)+((sc_&&f.st==='idle'?.5:0)-(m.yaw||0))*.06;const jx=G.freeze>0&&f.flash>0&&!calm&&(f.st==='hit'||f.st==='fly')?rnd(-1,1)*Math.min(7,G.freeze*1.1):0,up=f.st==='ride'?ADV.seat():st&&!G.walk?48*Math.min(1,f.t/18):0;m.place(f.x+jx,-f.y+up,f.f);if(m.yaw>.01){m.root.matrix.multiply(new THREE.Matrix4().makeRotationY(-m.yaw));m.root.matrixWorldNeedsUpdate=true}if(f.sc&&f.sc!==1){m.root.matrix.multiply(new THREE.Matrix4().makeScale(f.sc,f.sc,f.sc));m.root.matrixWorldNeedsUpdate=true}if(st)f.t++;m.root.visible=!(end&&i);if(G.phase==='walk'&&ADV.st.on())ADV.seat3(i,m)});
 const w=shotFor(),k=!shown?1:w.k;shown=true;CM.x+=(w.x-CM.x)*k;CM.w+=(w.w-CM.w)*k;CM.y+=(w.y-CM.y)*k;
 const Hd=CM.w*Hh/W,z=clamp(1-CM.w/(vw/U),0,1),c=9.5+z*4,D=CM.w/2/.325,pad=end&&W<Hh?Hd*.54:W<Hh&&!sel&&!gal?Math.max(54/U,Hd*.17):(sel?40:54)/U,yb0=-pad,yb=yb0+(CM.y-Hd*.56-yb0)*clamp(CM.y/12,0,1),sh=calm?0:G.shake*.03,nr=2;
 cam.position.set(CM.x+Math.sin(t*.7)*.12+rnd(-1,1)*sh,c,D);cam.rotation.set(0,0,0);cam.updateMatrixWorld();const y0=yb-c,q=nr/D;cam.projectionMatrix.makePerspective(-CM.w/2*q,CM.w/2*q,(y0+Hd)*q,y0*q,nr,1800);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();const FD=gal||end||sel?D:film(CM.x+Math.sin(t*.7)*.12,c,D,-CM.w/2*q,CM.w/2*q,(y0+Hd)*q,y0*q,D);
 KS.light(cam,CM.x);GU.uPx.value=RD.domElement.width*D/CM.w;if(gal)KS.pt.position.x=CM.x;KS.pt&&(KS.pt.intensity=KS.s.pt[1]*4*(.85+.1*Math.sin(t*11)+.06*Math.sin(t*17.3)));
 const e=G.ents.find(e=>!e.delay&&FL[e.k]);if(e){KS.fx.color.set(FL[e.k]);KS.fx.intensity=e.k==='column'?1600*Math.random():380;KS.fx.position.set(e.x/U,-e.y/U+2,7)}else if(CS.w>.5&&!ADV.st.on()&&CS.k!=='ko'&&!sel&&!gal&&!end){KS.fx.color.set('#ffe6cc');KS.fx.intensity=G.dark>0?330:G.tale?(CS.k==='tale0'?70:130):230;KS.fx.position.copy(CS.s.p).sub(CS.s.l).multiplyScalar(.6).add(CS.s.l);KS.fx.position.y+=5}else KS.fx.intensity*=.7;
 FX.update(G,t,KS,F3);const u=PO.fin.uniforms;{const L=LOOKS[KS.look];u.la.value.set(...(L?L.a:[0,0,0]));u.lb.value.set(...(L?L.b:[1,1,1]));u.sat.value=L?L.sat:1}u.ex.value=KS.s.ex*(LOOKS[KS.look]?LOOKS[KS.look].ex*1.12:1)*(KS.look==='blac'&&(G.t%430<5||G.t%430>10&&G.t%430<13)&&!calm?2.2:1)*(KS.storm&&(G.t%430<5||G.t%430>10&&G.t%430<13)&&!calm?1.7:1);u.tint.value.set(KS.s.tint);u.dark.value+=((G.dark>0?(CS.w>.5?.72:1):0)-u.dark.value)*.2;if(CS.w>0&&!sel&&!gal&&!end)MIR.o.value=0;else if(MR&&SHINE[G.stage]){const top=(y0+Hd)*q,bot=y0*q;cam.position.y=-c;cam.updateMatrixWorld();cam.projectionMatrix.makePerspective(-CM.w/2*q,CM.w/2*q,-bot,-top,nr,1800);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();MIR.o.value=0;RD.setRenderTarget(MR);RD.clear();RD.render(KS.sc,cam);MIR.t.value=MR.texture;MIR.s.value.set(PO.w,PO.h);MIR.o.value=1;RD.shadowMap.autoUpdate=false;cam.position.y=c+0;cam.updateMatrixWorld();cam.projectionMatrix.makePerspective(-CM.w/2*q,CM.w/2*q,top,bot,nr,1800);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}
 PO.render(KS.sc,cam,null,FD);RD.shadowMap.autoUpdate=true;
 X.setTransform(ov.width/W,0,0,ov.width/W,0,0);X.clearRect(0,0,W,Hh);if(G.phase==='walk'){bubble(X,G.f[0],F3[0]);ADV.bars(X,W,Hh,cam);hud()}else if(!sel&&!gal&&!end&&G.phase!=='scene'&&G.phase!=='camp'){if(CS.w<=.5)for(let i=0;i<2;i++)bubble(X,G.f[i],F3[i]);plate(X);hud()}}
const FL={flora:'#ffb0b8',medal:'#ffe0a0',chariot:'#a8ffc0',guard:'#ffc060',bolt:'#6fd0ff',column:'#7fb0ff',orb:'#8cff40',glow:'#90ff40',wave:'#ffb040',star:'#a9c8ff',note:'#ffb040',slash:'#ff9fc8',ship:'#50e0d0',train:'#ffe0a0',crack:'#ff7a20',legion:'#ffb060',moose:'#ffb870',flame:'#ff7a20',boat:'#a8d0ff',horse:'#bcd4ff',icicle:'#9fdcff'};
function bubble(c,f,m){if(!(f.said>0)||!f.quote||G.phase==='over')return;const p=m.at('head',V3(0,f.d.id==='linc'?3.9:2.7,0)).project(cam),hx=(p.x*.5+.5)*W,hy=(.5-p.y*.5)*Hh,z=20,pad=11,mw=Math.min(W-24,270);c.save();c.font=`600 ${z}px Spectral,Georgia,serif`;
 const ls=[];let l='';for(const w of f.quote[0].split(' ')){const n=l?l+' '+w:w;if(c.measureText(n).width>mw-pad*2&&l){ls.push(l);l=w}else l=n}ls.push(l);
 const w=Math.max(...ls.map(q=>c.measureText(q).width))+pad*2,h=ls.length*z*1.12+pad*1.4,y=clamp(hy-h-14,Hh<360?74:134,Hh-h-20),x0=clamp(hx-w/2,10,Math.max(10,W-w-10)),x=Hh<W&&y<116?hx<W/2?Math.min(x0,W/2-50-w):Math.max(x0,W/2+50):x0,px=clamp(hx,x+22,x+w-22),r=12;c.globalAlpha=Math.min(1,f.said/10);c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.lineTo(px+9,y+h);c.lineTo(px+2,y+h+13);c.lineTo(px-7,y+h);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();c.fillStyle='#fffaf0f2';c.shadowColor='#0009';c.shadowBlur=14;c.fill();c.shadowBlur=0;
 c.fillStyle=INK;c.textAlign='center';c.textBaseline='middle';ls.forEach((q,i)=>c.fillText(q,x+w/2,y+pad*.7+z*1.12*(i+.5)));c.restore()}
function hud(){(G.phase==='walk'?G.f.slice(0,1):G.f.slice(0,2)).forEach((f,n)=>{$('h'+n).style.transform=$('g'+n).style.transform=`scaleX(${f.hp/100})`;$('e'+n).style.transform=`scaleX(${f.en/100})`;$('E'+n).classList.toggle('full',f.en>=100);const w='●'.repeat(f.wins);if($('w'+n).textContent!==w)$('w'+n).textContent=w;const k=f.combo>1?f.combo+' hits':'';if($('c'+n).textContent!==k)$('c'+n).textContent=k});
 const s=Math.max(0,Math.ceil(G.time/60));if($('clock').textContent!=s)$('clock').textContent=s;sup.classList.toggle('rdy',G.f[0].en>=100)}
const sup=document.querySelector('#acts [data-b=x]');
let last=0,acc=0,slow=16,seen=0;function loop(n){const d=Math.min(100,n-last);last=n;
 if(d<250&&G.f[0]&&!G.loading){slow=slow*.96+d*.04;if(++seen>90&&slow>23&&ql<Q.length-1&&gq==='auto'&&!window.NOQ){ql+=slow>45&&ql<3?2:1;seen=0;slow=16;size()}} // slower phones get a lighter picture
 if(window.GAME_HIDDEN){requestAnimationFrame(loop);return}if(!G.paused&&!G.loading){acc+=d;while(acc>=16.6){tick();acc-=G.slo>0&&!calm?(G.slo--,50):16.667}}render();requestAnimationFrame(loop)}
/* ---------- stage picker: the rival's home arena, a random one, or any arena by name ---------- */
let spot='home';try{const v=localStorage.getItem('coc-stage');if(v==='random'||ARENAS.some(a=>a[0]===v))spot=v}catch{}
/* start = 1 when a match begins, so a random arena is drawn once per match and not on the menu */
function place(start){return G.mode==='daily'?today().st:spot==='home'||spot==='random'&&!start?G.f[1].d.st:spot==='random'?ARENAS[Math.random()*ARENAS.length|0][0]:spot}
const spotName=()=>spot==='home'?'Rival’s home':spot==='random'?'Random':ARENAS.find(a=>a[0]===spot)[1];
$('stg').textContent='Stage: '+spotName();
function maps(v){if(v){$('mg').innerHTML=[['home','Rival’s home','Changes with each rival'],['random','Random','A surprise every match'],...ARENAS].map(([id,n,t])=>`<button data-s="${id}" aria-pressed="${id===spot}">${t?'':`<img src="img/s_${id}.jpg${V}" alt="" loading="lazy" width="960" height="540">`}<span>${n}${t?`<small>${t}</small>`:''}</span></button>`).join('')}$('maps').hidden=!v;if(v){const b=$('mg').querySelector('[aria-pressed=true]');b.focus();b.scrollIntoView({block:'nearest'})}else $('stg').focus()}
$('stg').onclick=()=>maps(1);$('mx').onclick=()=>maps(0);
$('mg').onclick=e=>{const b=e.target.closest('button');if(!b)return;spot=b.dataset.s;try{localStorage.setItem('coc-stage',spot)}catch{}$('stg').textContent='Stage: '+spotName();for(const q of $('mg').children)q.setAttribute('aria-pressed',q===b);SND.play('click');if(G.phase==='select'&&G.f[1])G.stage=place()};
addEventListener('keydown',e=>{if(e.code==='Escape'&&!$('maps').hidden){e.stopImmediatePropagation();maps(0)}},true);
/* ---------- select screen ---------- */
$('roster').innerHTML=F.map((d,i)=>`<button data-i="${i}" aria-label="${d.name}" title="${d.name}"><img data-face="${d.id}" src="${FP(d.id)}" data-n="img/n_${d.id}.webp${V}" width="150" height="156" alt=""><span>${d.name}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10V7a5 5 0 0 1 10 0v3h2v11H5V10zm2.5 0h5V7a2.5 2.5 0 0 0-5 0z"/></svg></button>`).join('');
[...$('roster').children].forEach((b,i)=>b.onclick=()=>choose(i));
$('wd').innerHTML=WORLDS.map((w,i)=>`<button data-w="${i}"></button>`).join('');
function seeWorld(i,sc=1){world=i;$('lk').hidden=true;[...$('wd').children].forEach((b,k)=>{const w=WORLDS[k],n=opened(w);b.setAttribute('aria-pressed',k===i);b.innerHTML=`${PG.tr[w[0]]?CUP:''}${w[0]} <small>${n}/${w[2].length}</small>`;b.setAttribute('aria-label',`${w[1]}, ${n} of ${w[2].length} open${PG.tr[w[0]]?', title won':''}`);if(k===i&&sc)b.scrollIntoView({block:'nearest',inline:'center'})});[...$('roster').children].forEach((b,k)=>b.hidden=worldOf(F[k].id)!==i);$('roster').scrollLeft=0;if(!calm)[...$('roster').children].forEach((b,k)=>{const m=b.firstChild;if(!b.hidden&&open_(F[k].id)&&m.dataset.n){const w=new Image,u=m.dataset.n;w.src=u;w.decode().then(()=>m.src=u).catch(()=>{});delete m.dataset.n}})}
$('wd').onclick=e=>{const b=e.target.closest('button');if(b){SND.play('click');seeWorld(+b.dataset.w);if(G.mode==='title'){G.ladder=[];refresh();seeWorld(world)}}};
const soFar=id=>{const n={nzin:PG.w,boud:PG.w,cath:PG.w,kenn:PG.w,nixo:PG.w,eliz:PG.w,tedd:PG.th,alex:Object.keys(PG.wl).length,aris:Object.keys(GAL.own).length,ikee:PG.st}[id];return n==null?'':` (${n} so far)`};
const how=id=>{const w=WORLDS[worldOf(id)];return UNLOCK[id]+soFar(id)+(w[2].some(open_)?`, or turn a rival from ${w[1]} to stone`:'')};
function locked(i){const d=F[i];SND.play('click');$('lk').hidden=false;$('lk').innerHTML=`<b>${d.name} is locked.</b> ${how(d.id)}.`}
/* modes where you only pick your own fighter */
const solo=()=>climb()||G.mode==='daily'||G.mode==='adv';
function choose(i){if(!open_(F[i].id)){locked(i);return}$('lk').hidden=true;SND.play('click');if(solo())G.slot=0;G.pick[G.slot]=i;if(G.mode==='adv')ADV.pick(F[i].id);if(solo()){G.ladder=[];if(G.pick[1]===i)G.pick[1]=F.findIndex((d,k)=>k!==i&&open_(d.id))}else G.slot=1-G.slot;refresh()}
function refresh(){if(!open_(F[G.pick[0]].id))G.pick[0]=F.findIndex(d=>open_(d.id));if(G.mode==='title')G.pick[1]=F.findIndex(d=>d.id===CHAMPIONS[WORLDS[world][0]]);else if(G.mode==='daily')G.pick[1]=today().i;const pk=G.pick.slice();if(!broken)ready(pk.map(i=>F[i].id)).then(D=>{if(!D||G.phase!=='select')return;G.f=[mk(pk[0],0),mk(pk[1],1)];wear(D);G.stage=place();const g=Math.min(120,vw*.19);G.f[0].x=650-g;G.f[1].x=650+g}).catch(oops);
 for(const k of[0,1])if(!(k&&solo())&&!open_(F[G.pick[k]].id))G.pick[k]=F.findIndex((d,j)=>open_(d.id)&&j!==G.pick[1-k]);seeWorld(world,0);[...$('roster').children].forEach((b,i)=>{const l=!open_(F[i].id);b.classList.toggle('lock',l);b.setAttribute('aria-label',F[i].name+(l?', locked. '+UNLOCK[F[i].id]:''));b.classList.toggle('p1',i===G.pick[0]);b.classList.toggle('p2',!solo()&&i===G.pick[1])});
 G.pick.forEach((p,n)=>{const d=F[p],s=$('s'+n);s.setAttribute('aria-pressed',G.slot===n);s.innerHTML=n&&G.mode==='title'?`<strong>${WORLDS[world][1]} title</strong>${Math.min(3,WORLDS[world][2].length)} fights. The champion is ${d.name}, who takes less damage${PG.tr[WORLDS[world][0]]?'. You hold this trophy':''}`:n&&G.mode==='daily'?`<strong>Today: ${d.name}</strong>${today().r[1]}.<br>${PG.dy.d===dayKey()?`Won today. Streak: ${PG.dy.s}`:streak()?`Streak: ${streak()}. Win today to keep it`:'Win 3 days in a row to open a fighter'}`:n&&G.mode==='adv'?`<strong>The Curator</strong>${ADV.progress()}`:n&&G.mode==='arcade'?'<strong>Seven rivals</strong>Six at random, then Stalin, Mussolini, Nero or Cromwell':`<strong>${n?(G.mode==='two'?'Player 2':G.mode==='practice'?'Dummy':'Rival'):G.mode==='two'?'Player 1':'You'}: ${d.name}</strong>${d.who}<br><b>${STYLES[STYLE_OF[d.id]].n}.</b> ${d.sp} / ${d.su}`});
 document.querySelectorAll('[data-m]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===G.mode));fitB();$('go').textContent=G.mode==='adv'?'Play adventure':'Fight'}
$('s0').onclick=()=>{G.slot=0;refresh()};$('s1').onclick=()=>{if(!solo())G.slot=1;refresh()};
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{G.mode=b.dataset.m;G.slot=0;G.ladder=[];refresh();if(G.mode==='two'&&matchMedia('(pointer:coarse)').matches)say('','Two players needs a keyboard',150)});
/* graphics menu: remembered on this device; the fighters reload with sharper or lighter skins */
$('gfx').value=gq;$('gfx').onchange=e=>{gq=e.target.value;try{localStorage.setItem('coc-graphics',gq)}catch{}ql=gq==='high'||gq==='ultra'?0:gq==='light'?2:coarse?1:0;const hi=ENG.hi;ENG.hi=ql===0;size();ksId='';if(hi!==ENG.hi){for(const k in FILES)delete FILES[k];used.length=0}refresh()};
$('lvl').onchange=e=>G.lvl=+e.target.value;
$('go').onclick=()=>{if(G.loading)return;SND.wake();say('');G.ladder=[];if(G.mode==='adv')ADV.camp();else beginMatch();document.activeElement.blur()};
$('next').onclick=()=>{G.after();$('next').blur()};
$('back').onclick=()=>{ADV.close();ADV.st.replay=0;emptyRoom();G.slo=0;$('cc').textContent='';shown=false;G.paused=false;G.phase='select';G.ents=[];G.fx=[];G.dark=G.freeze=0;say('');show();refresh()};
$('parm').onclick=()=>{ADV.nextArm(0);SND.play('clang',.6);$('parm').textContent='Weapon: '+ADV.wname(ADV.armOf(0)).toLowerCase()};
function pause(v){if(!['intro','fight','ko','finish','end','walk'].includes(G.phase))return;G.paused=v;$('over').hidden=!v;$('see').hidden=$('ou').hidden=true;$('pset').hidden=!v;$('parm').hidden=!v||G.mode!=='adv';if(v)$('parm').textContent='Weapon: '+ADV.wname(ADV.armOf(0)).toLowerCase();if(v){$('ot').textContent='Paused';$('oq').textContent=$('os').textContent='';{const d=G.f[0].d;$('of').innerHTML=`<b>${d.sp}:</b> ${DESC[d.id][0]}<br><b>${d.su}:</b> ${DESC[d.id][1]}<br>Down and Punch is an uppercut. Down and Kick is a sweep. Throw beats Block. While blocking, tap left or right to dodge.`}$('next').textContent='Resume';G.after=()=>pause(false)}}
$('pause').onclick=()=>pause(true);
/* ---------- statue room ---------- */
const TIER=n=>n>=5?3:n>=3?2:1,SP_=['win','win1','up','win1','win','up','win1','chop0'];
function keep(id,by,i){const o=GAL.own[id]||[0,by];o[0]++;GAL.own[id]=o;GAL.won=i;try{localStorage.setItem('coc-statues',JSON.stringify(GAL.own))}catch{}}
function emptyRoom(){for(const m of GAL.m.values()){m.root.removeFromParent();m.dispose()}GAL.m.clear()}
function visit(i){i=(i+F.length)%F.length;GAL.i=i;GAL.a=0;const d=F[i],o=GAL.own[d.id],n=o?o[0]:0,by=o&&F.find(x=>x.id===o[1]);
 $('gn').textContent=d.name;$('gw').textContent=WORLDS[worldOf(d.id)][1]+'. '+d.who;$('gt').textContent=o?(n>=5?'Gold statue. ':n>=3?'Bronze statue. ':'Stone statue. ')+`Set in stone ${n===1?'once':n+' times'}${by?', first by '+by.name:''}.`+(n<3?` Reach 3 for bronze.`:n<5?' Reach 5 for gold.':''):`This plinth is empty. Win the match, then land your Special when “Make history!” appears.`;$('gf').textContent=o?d.fact:'';$('gq').textContent=o?'“'+d.q[0][0]+'”':'';
 {const op=open_(d.id);$('gb').textContent=op?(o?'Fight ':'Go fight ')+d.name:'Locked';$('gb').disabled=!op;$('ge').hidden=!PG.ends[d.id];if(!op)$('gt').textContent+=` To unlock ${d.name}: ${how(d.id)}.`}[...$('gs').querySelectorAll('button')].forEach((b,k)=>{b.setAttribute('aria-pressed',k===i);if(k===i)b.scrollIntoView({block:'nearest',inline:'center'})});
 const L=[0,-1,1].map(k=>i+k).filter(k=>k>=0&&k<F.length&&GAL.own[F[k].id]);
 ready(L.map(k=>F[k].id)).then(D=>{if(!D||G.phase!=='gallery')return;for(const[k,m]of GAL.m)if(!L.includes(k)){m.root.removeFromParent();m.dispose();GAL.m.delete(k)}
  L.forEach((k,j)=>{if(GAL.m.has(k))return;const m=new Fighter3(D[j],!!CAPE[D[j].id]);m.stone.value=TIER(GAL.own[F[k].id][0]);m.pose(P[SP_[k%SP_.length]],{look:-6});m.drape(0,0,1);GAL.m.set(k,m)});D.forEach(d=>touch(d.id))}).catch(()=>{$('load').hidden=true;say('','A statue did not load. Check your connection and try again.',240)})}
function statues(){GAL.back();for(const m of F3)if(m)m.root.visible=false;for(const[k,m]of GAL.m){if(m.root.parent!==KS.sc)KS.sc.add(m.root);m.root.visible=true;m.root.matrix.makeRotationY(.42+(k===GAL.i?GAL.a:0)).setPosition(CX+k*GAP_,4.9,0);m.root.matrixWorldNeedsUpdate=true}}
function enterRoom(i){if(broken||G.loading)return;busy++;$('load').hidden=true;G.paused=false;G.phase='gallery';G.f=[];G.ents=[];G.fx=[];G.dark=G.freeze=G.shake=0;G.stage='museum';SND.theme('museum');shown=false;say('');
 $('gs').innerHTML=F.map((d,k)=>{const wi=worldOf(d.id),w=WORLDS[wi];return(k&&worldOf(F[k-1].id)===wi?'':`<span>${PG.tr[w[0]]?CUP:''}${w[0]}<small>${w[2].filter(x=>GAL.own[x]).length}/${w[2].length}</small></span>`)+`<button data-k="${k}" class="${GAL.own[d.id]?'t'+TIER(GAL.own[d.id][0]):'no'}" aria-label="${d.name}${GAL.own[d.id]?'':', empty plinth'}"><img data-face="${d.id}" src="${FP(d.id)}" width="150" height="156" alt=""></button>`}).join('');show();visit(i??Math.max(0,F.findIndex(d=>GAL.own[d.id])))}
$('room').onclick=()=>enterRoom();$('see').onclick=()=>enterRoom(GAL.won);$('gs').onclick=e=>{const b=e.target.closest('button');if(b)visit(+b.dataset.k)};$('gp').onclick=()=>visit(GAL.i-1);$('gx').onclick=()=>visit(GAL.i+1);$('gz').onclick=()=>$('back').onclick();
$('gb').onclick=()=>{const i=GAL.i;emptyRoom();G.mode='single';if(G.pick[0]===i)G.pick[0]=F.findIndex((d,k)=>k!==i&&open_(d.id));G.pick[1]=i;G.slot=0;G.ladder=[];beginMatch()};
{let px=null,go=0;const s=$('stage');GAL.back=()=>{if(px==null&&G.t>go&&GAL.a){GAL.a=((GAL.a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;GAL.a*=.94;if(Math.abs(GAL.a)<.004)GAL.a=0}};s.addEventListener('pointerdown',e=>{if(G.phase==='gallery'&&!e.target.closest('button')){px=e.clientX;s.setPointerCapture(e.pointerId)}});s.addEventListener('pointermove',e=>{if(px!=null){GAL.a+=(e.clientX-px)*.011;px=e.clientX}});for(const z of['pointerup','pointercancel'])s.addEventListener(z,()=>{px=null;go=G.t+150})}
window.gameRoom=()=>enterRoom();
/* ---------- endings ---------- */
function ending(i){const d=F[i],[a,b]=ENDING[d.id];emptyRoom();PG.ends[d.id]=1;savePG();G.loading=1;$('over').hidden=true;ready([d.id,d.id]).then(D=>{if(!D)return;G.loading=0;G.f=[mk(i,0),mk(i,1)];wear(D);G.ents=[];G.fx=[];G.dark=G.freeze=G.shake=0;G.phase='ending';G.stage=d.st;wantStage(d.st);shown=false;G.f[0].x=650;G.f[1].x=1200;set(G.f[0],'win');SND.theme(d.st);SND.cheer(1.2,2.4);cc('music: '+MUSIC[d.st],200);
 $('ft').textContent=d.name+'’s ending';$('fa').textContent=a;$('fb').innerHTML='<b>True story:</b> '+b;show();$('fin').scrollTop=0}).catch(oops)}
$('fr').onclick=()=>{G.mode='arcade';$('back').onclick()};$('ge').onclick=()=>ending(GAL.i);
/* ---------- practice ---------- */
const TOUCH=coarse,PR=[['punch','Punch','Press Punch.','Press F.'],['kick','Kick','Press Kick.','Press G.'],['up','Uppercut','Hold down and press Punch.','Hold S and press F.'],['low','Sweep','Hold down and press Kick.','Hold S and press G.'],['jumpk','Jump kick','Press up, then press Kick in the air.','Press W, then G in the air.'],['block','Block','Hold Block for a moment. In a real fight, raise it just before a hit lands to counter.','Hold H for a moment. In a real fight, press it just before a hit lands to counter.'],['dodge','Dodge','Hold Block, then tap left or right. Nothing can hit you while you slide.','Hold H, then tap A or D. Nothing can hit you while you slide.'],['throw','Throw','Stand close and press Throw. It works on a rival who is blocking.','Stand close and press Y. It works on a rival who is blocking.'],['special','','Press Special.','Press R.'],['super','','Press Super when the bar turns pink.','Press T when the bar turns pink.'],['combo3','3-hit combo','Press Punch, Punch, Kick quickly.','Press F, F, G quickly.'],['air','Air combo','Hit with Kick, then hold down and press Punch. Your rival flies up. Press up, then Kick.','Hit with G, then hold S and press F. Your rival flies up. Press W, then G.']];
let left=[];function drill(){left=PR.map((_,i)=>i);teach()}
function teach(){const p=$('prac');if(!left.length){$('pn').textContent='Practice complete';$('ph').textContent='You know every move. Keep going as long as you like.';$('pk').hidden=true;$('pc').textContent=PR.length+' of '+PR.length;return}const m=PR[left[0]],d=G.f[0].d;$('pk').hidden=false;$('pc').textContent=(PR.length-left.length+1)+' of '+PR.length;$('pn').textContent=m[1]||(m[0]==='special'?d.sp:d.su);$('ph').textContent=(TOUCH?m[2]:m[3])+(m[0]==='special'?' '+DESC[d.id][0]:m[0]==='super'?' '+DESC[d.id][1]:'')}
function learned(k){const i=left.findIndex(q=>PR[q][0]===k);if(i<0)return;const cur=i===0;left.splice(i,1);SND.play('good');buzz(18);if(cur)say('','Nice: '+(PR.find(q=>q[0]===k)[1]||(k==='special'?G.f[0].d.sp:G.f[0].d.su)),55);if(!left.length)unlock('leon');setTimeout(()=>{if(G.mode==='practice'&&G.f[0])teach()},cur?700:0)}
$('pk').onclick=()=>{left.push(left.shift());teach();$('pk').blur()};
/* the practice partner stands, blocks or fights, and heals when left alone */
function coach(a,b){for(const f of[a,b]){f.rest=(f.rest||0)+1;if(f.rest>70)f.hp=Math.min(100,f.hp+2)}a.en=Math.min(100,a.en+.6);const m=$('pd').value,I=b.in;if(m!=='fight'){for(const k in I)I[k]=0;b.buf={};if(m==='block')I.b=1}}
/* ---------- settings ---------- */
for(const[k,id]of[['snd','o1'],['cap','o2'],['vib','o3'],['cam','o5']]){const e=$(id);e.value=OPT[k];e.onchange=()=>{OPT[k]=e.value;try{localStorage.setItem('coc-options',JSON.stringify(OPT))}catch{}if(k==='snd'){SND.mode(OPT.snd);sndB()}if(k==='cap'&&OPT.cap!=='1')$('cc').textContent='';if(k==='vib')buzz(40);SND.play('bell')}}
const sndB=()=>{$('snd').textContent=OPT.snd==='off'?'Sound off':'Sound on';$('snd').setAttribute('aria-pressed',OPT.snd!=='off')};$('snd').onclick=()=>{$('o1').value=OPT.snd==='off'?'all':'off';$('o1').onchange();$('snd').blur()};SND.mode(OPT.snd);sndB();
const sets=v=>{$('set').hidden=!v;$('o4').textContent=PG.all?'Everyone is unlocked':'Unlock everyone now';$('o4').disabled=!!PG.all;if(v)$('o1').focus()};$('sett').onclick=$('pset').onclick=()=>sets(1);$('sx').onclick=()=>{sets(0);refresh2()};$('o4').onclick=()=>{PG.all=1;savePG();sets(1);SND.play('unlock')};const refresh2=()=>{if(G.phase==='select')refresh()};
addEventListener('keydown',e=>{if(e.code==='Escape'&&!$('set').hidden){e.stopImmediatePropagation();$('sx').onclick()}},true);
/* ---------- input ---------- */
$('ally').addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();ADV.ally()});addEventListener('keydown',e=>{if(e.code==='KeyE'&&!e.repeat&&!window.GAME_HIDDEN&&G.mode==='adv')ADV.ally()});
const K1={KeyA:'l',KeyD:'r',KeyW:'u',KeyS:'d',KeyH:'b',KeyF:'p',KeyG:'k',KeyR:'s',KeyT:'x',KeyY:'t'},K2={ArrowLeft:'l',ArrowRight:'r',ArrowUp:'u',ArrowDown:'d',KeyJ:'b',KeyK:'p',KeyL:'k',KeyO:'s',KeyP:'x',KeyI:'t'};
/* rides and escapes: one big Jump button, the space bar, or a tap on the picture */
{const B=$('big'),k=()=>({c:'p',s:'p',h:'b'})[ADV.st.on()],dn=e=>{const q=k();if(!q||G.paused||G.tale)return;e.preventDefault();B.classList.add('on');inp[0][q]=1;press(0,q)},up=()=>{if(B.classList.contains('on')){B.classList.remove('on');inp[0].p=inp[0].b=0}};B.addEventListener('pointerdown',dn);for(const e of['pointerup','pointercancel'])addEventListener(e,up);addEventListener('keydown',e=>{if(e.code==='Space'&&!e.repeat&&!window.GAME_HIDDEN)dn(e)});addEventListener('keyup',e=>{if(e.code==='Space')up()});for(const[id,q]of[['lup','l'],['ldn','r']]){const b=$(id);b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);b.classList.add('on');inp[0][q]=1});for(const z of['pointerup','pointercancel'])b.addEventListener(z,()=>{b.classList.remove('on');inp[0][q]=0})}}
{const J=$('jump'),dn=e=>{if(!$('app').classList.contains('ride')||G.paused)return;e.preventDefault();J.classList.add('on');ADV.jump(1)},up=()=>{if(J.classList.contains('on')){J.classList.remove('on');ADV.jump(0)}};J.addEventListener('pointerdown',dn);$('stage').addEventListener('pointerdown',dn);for(const e of['pointerup','pointercancel'])addEventListener(e,up);addEventListener('keydown',e=>{if(e.code==='Space'&&!e.repeat&&!window.GAME_HIDDEN)dn(e)});addEventListener('keyup',e=>{if(e.code==='Space')up()})}
addEventListener('keydown',e=>{if(window.GAME_HIDDEN||G.phase==='select'||G.phase==='scene'||G.phase==='camp'||G.loading||e.metaKey||e.ctrlKey)return;if(G.phase==='gallery'){const n=e.code==='ArrowRight'?1:e.code==='ArrowLeft'?-1:0;if(n){e.preventDefault();visit(GAL.i+n)}else if(e.code==='Escape')$('back').onclick();return}if(G.phase==='ending')return;if(e.code==='Escape'){pause(!G.paused);return}const n=K1[e.code]?0:K2[e.code]?(G.mode==='two'?1:0):-1;if(n<0)return;e.preventDefault();const b=K1[e.code]||K2[e.code];if(!e.repeat){inp[n][b]=1;press(n,b)}});
addEventListener('keyup',e=>{const b=K1[e.code]||K2[e.code];if(b)inp[K1[e.code]||G.mode!=='two'?0:1][b]=0});
const clear=()=>inp.forEach(i=>{for(const k in i)i[k]=0});
addEventListener('blur',clear);document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();pause(true);SND.sleep()}else if(!window.GAME_HIDDEN)SND.wake()});
const dir=$('dir'),nub=$('nub');let dp=null;
const mv=e=>{const r=dir.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,m=Math.hypot(x,y),k=Math.min(1,44/(m||1)),I=inp[0],q=m>16;I.l=q&&x<-m*.42?1:0;I.r=q&&x>m*.42?1:0;I.u=q&&y<-m*.55?1:0;I.d=q&&y>m*.5?1:0;nub.style.transform=`translate(${x*k}px,${y*k}px)`};
dir.addEventListener('pointerdown',e=>{e.preventDefault();dp=e.pointerId;dir.setPointerCapture(dp);mv(e)});dir.addEventListener('pointermove',e=>{if(e.pointerId===dp)mv(e)});
for(const k of['pointerup','pointercancel'])dir.addEventListener(k,e=>{if(e.pointerId!==dp)return;dp=null;Object.assign(inp[0],{l:0,r:0,u:0,d:0});nub.style.transform=''});
document.querySelectorAll('#acts button').forEach(b=>{const k=b.dataset.b;b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);b.classList.add('on');inp[0][k]=1;press(0,k)});for(const z of['pointerup','pointercancel'])b.addEventListener(z,()=>{b.classList.remove('on');inp[0][k]=0})});
document.addEventListener('contextmenu',e=>{if(e.target.closest('#pad,#stage'))e.preventDefault()});
/* the home page calls these when the player leaves and comes back */
for(const e of['pointerdown','keydown'])addEventListener(e,()=>{if(!window.GAME_HIDDEN)SND.wake()},{passive:true});
window.gameLeave=()=>{SND.sleep();if(G.phase!=='select')$('back').onclick();clear()};window.gameEnter=()=>{size();SND.wake();last=performance.now()};window.gameSpot=id=>{spot=id;$('stg').textContent='Stage: '+spotName()};window.gameAdv=()=>{if(G.phase==='select'&&!broken){G.mode='adv';G.slot=0;refresh();ADV.camp()}};window.gamePick=i=>{if(G.phase==='select'){if(G.mode==='adv')G.mode='arcade';G.slot=0;choose(i)}};
G.CM=CM;G.draw3=F=>ADV.st.draw(F);G.FLOOR=FLOOR;ADV=makeAdventure({kinds,fx:()=>FX.S,start,shot,superOf:(d,a,far)=>superHits(a,d.id,far,.75),G,F,F3,KIT,who,ixOf,mk,set,free,step,hurt,hitbox,body,target,cpu,say,cc,buzz,spark,dust,ready,wear,wantStage,inp,show,savePG,PG,GAL,keep,unlock,open_,rnd,clamp,oops,size,CM,V3,$,vw:()=>vw,vwh:()=>[W,Hh],shown:v=>{shown=v},now:()=>{last=performance.now()},menu:()=>$('back').onclick(),fight:(a,b)=>{G.mode='single';G.look='';G.phase='select';G.slot=0;G.ladder=[];G.pick=[a,b];beginMatch()}});
/* ---------- start ---------- */
const hot=window.claude?.hot;hot?.snapshot?.(()=>({pick:G.pick,mode:G.mode,lvl:G.lvl}));
const boot=d=>{if(d?.pick){G.pick=d.pick;G.mode=d.mode;G.lvl=d.lvl;$('lvl').value=d.lvl}if(!init3()){broken=true;$('load').hidden=false;$('load').textContent='This game needs 3D graphics (WebGL 2), which this browser has turned off or does not support.';$('go').disabled=true}size();refresh();show();requestAnimationFrame(loop)};
hot?.ready?hot.ready(boot):boot(hot?.data);
}
