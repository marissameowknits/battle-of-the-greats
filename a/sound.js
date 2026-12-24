/* all sound is made here in the browser: hits, weapons, crowds, weather and music. No audio files. */
const SND=(()=>{
let BO=1,A=null,out,sfx,mus,amb,rev,noise,mode='all',KSB={},ST=null,tm=0,duckT=0;
const now=()=>A.currentTime,mf=m=>440*Math.pow(2,(m-69)/12),live=()=>A&&mode!=='off'&&A.state==='running';
function init(){if(A)return;const C=window.AudioContext||window.webkitAudioContext;if(!C)return;A=new C;const G=v=>{const g=A.createGain();g.gain.value=v;return g};const cp=A.createDynamicsCompressor();cp.threshold.value=-14;cp.ratio.value=5;cp.attack.value=.003;cp.release.value=.18;out=G(.9);out.connect(cp).connect(A.destination);sfx=G(1);mus=G(.5);amb=G(.5);
 noise=A.createBuffer(1,A.sampleRate*3,A.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
 const ir=A.createBuffer(2,A.sampleRate*1.7,A.sampleRate);for(let c=0;c<2;c++){const q=ir.getChannelData(c);let l=0;for(let i=0;i<q.length;i++){const t=i/q.length;l+=((Math.random()*2-1)-l)*(.7-.55*t);q[i]=l*Math.pow(1-t,3)}}rev=A.createConvolver();rev.buffer=ir;const w=G(.32);rev.connect(w).connect(out);
 sfx.connect(out);sfx.connect(G(.25)).connect(rev);mus.connect(out);const ms=G(.45);mus.connect(ms).connect(rev);amb.connect(out)}
/* ---------- building blocks ---------- */
function env(v,a,d,to,t=now()){const g=A.createGain();g.gain.setValueAtTime(0.0001,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.exponentialRampToValueAtTime(.0001,t+a+d);g.connect(to);return g}
function nz(o){const t=(o.t||0)+now(),s=A.createBufferSource(),f=A.createBiquadFilter();s.buffer=noise;s.loop=true;s.playbackRate.value=o.r||1;f.type=o.ty||'bandpass';f.Q.value=o.q??1;f.frequency.setValueAtTime(o.f,t);if(o.f2)f.frequency.exponentialRampToValueAtTime(o.f2,t+(o.a||.002)+o.d);s.connect(f).connect(env(o.v*BO,o.a||.002,o.d,o.to||sfx,t));s.start(t,Math.random()*2);s.stop(t+(o.a||.002)+o.d+.05)}
function tn(o){const t=(o.t||0)+now(),s=A.createOscillator();s.type=o.w||'sine';s.frequency.setValueAtTime(o.f,t);if(o.f2)s.frequency.exponentialRampToValueAtTime(o.f2,t+(o.sl||o.d));s.connect(env(o.v*BO,o.a||.002,o.d,o.to||sfx,t));s.start(t);s.stop(t+(o.a||.002)+o.d+.05)}
const ring=(f,v,d,t=0,P=[1,2.32,3.86,5.27,6.9])=>P.forEach((p,i)=>tn({f:f*p*(1+(Math.random()-.5)*.01),v:v/(1+i*.7),d:d/(1+i*.45),t}));
/* ---------- effects ---------- */
const S={
 whoosh:k=>nz({f:700*k,f2:2100*k,q:1.4,v:.16,a:.03,d:.12}),
 punch:h=>{tn({f:170,f2:48,sl:.09,d:.17,v:.62*h});nz({f:1500,f2:320,q:.7,v:.5*h,d:.075});nz({f:3400,q:1.2,v:.17*h,d:.028})},
 kick:h=>{tn({f:135,f2:36,sl:.13,d:.27,v:.8*h});nz({f:950,f2:170,q:.6,v:.62*h,d:.12});nz({f:2600,q:1,v:.2*h,d:.035})},
 blade:h=>{ring(1150+Math.random()*350,.1*h,.5);nz({f:5200,f2:2600,q:2.2,v:.3*h,d:.09});S.punch(.7*h)},
 block:()=>{nz({f:600,q:1.1,v:.42,d:.07});tn({f:210,f2:120,d:.1,v:.3,w:'triangle'})},
 clang:()=>{ring(780+Math.random()*180,.12,.42);nz({f:3800,q:2,v:.2,d:.05})},
 fall:()=>{tn({f:92,f2:30,d:.34,v:.8});nz({f:240,q:.5,v:.62,d:.2});nz({f:900,q:.6,v:.16,d:.28,t:.05})},
 quake:()=>{for(let i=0;i<6;i++)nz({f:180+Math.random()*420,q:1.6,v:.42,d:.09,t:i*.05});tn({f:74,f2:32,d:.6,v:.7})},
 land:()=>nz({f:210,q:.6,v:.3,d:.09}),jump:()=>nz({f:380,f2:900,q:1,v:.12,a:.02,d:.12}),
 step:k=>nz({f:k==='snow'?2300:k==='sand'||k==='soil'?1100:k==='wood'?320:560,q:k==='wood'?3:.9,v:k==='wood'?.16:.07,d:k==='snow'?.09:.045}),
 dodge:()=>nz({f:420,f2:1500,q:1.1,v:.24,a:.05,d:.2}),
 grab:()=>{nz({f:1700,q:.8,v:.24,d:.05});tn({f:150,f2:95,d:.12,v:.32})},
 cast:()=>{nz({f:300,f2:2600,q:1.3,v:.17,a:.16,d:.12})},
 superc:()=>{tn({f:55,f2:220,sl:.6,d:.8,v:.45,a:.1,w:'sawtooth'});nz({f:200,f2:5200,q:.9,v:.32,a:.55,d:.35});ring(392,.11,1.4,.1,[1,1.5,2,3])},
 stone:()=>{for(let i=0;i<9;i++)nz({f:260+Math.random()*900,q:2.5,v:.4,d:.06+Math.random()*.07,t:i*.055+Math.random()*.03});tn({f:70,f2:28,d:.9,v:.8});ring(196,.1,2.2,.3,[1,2.01,2.76,5.4])},
 ko:()=>{tn({f:120,f2:26,d:1.2,v:1});nz({f:420,f2:60,q:.5,v:.7,d:.6});ring(98,.24,2.6,.04,[1,1.48,2.1,2.96,3.9])},
 bell:()=>ring(523,.17,1.6,0,[1,2.76,5.4,8.9]),click:()=>tn({f:880,f2:660,d:.05,v:.09,w:'triangle'}),good:()=>[0,4,7,12].forEach((n,i)=>tn({f:mf(72+n),d:.35,v:.11,t:i*.07,w:'triangle'})),
 unlock:()=>[0,4,7,12,16,19].forEach((n,i)=>{tn({f:mf(64+n),d:.8,v:.11,t:i*.09,w:'triangle'});ring(mf(76+n),.02,.8,i*.09)}),
 bolt:()=>{for(let i=0;i<7;i++)nz({f:2200+Math.random()*4200,q:1.5,v:.28,d:.03+Math.random()*.05,t:i*.028});tn({f:110,f2:60,d:.3,v:.22,w:'sawtooth'})},
 boom:()=>{tn({f:95,f2:24,d:.75,v:1});nz({f:900,f2:80,q:.5,v:.75,d:.45})},
 bow:()=>{tn({f:330,f2:120,d:.16,v:.22,w:'triangle'});nz({f:2600,f2:900,q:1.6,v:.2,a:.02,d:.2})},
 fire:()=>{for(let i=0;i<10;i++)nz({f:600+Math.random()*1600,q:1,v:.13,d:.05,t:i*.05});nz({f:320,q:.5,v:.34,a:.1,d:.6})},
 wave:()=>{nz({f:260,f2:1300,q:.5,v:.5,a:.3,d:.9});nz({f:4200,q:.6,v:.12,a:.4,d:.9})},
 wind:()=>{nz({f:380,f2:1100,q:3,v:.5,a:.4,d:1.1});nz({f:900,f2:300,q:4,v:.24,a:.2,d:1.2})},
 bark:()=>{for(let i=0;i<9;i++){const t=i*.13+Math.random()*.06,f=430+Math.random()*260;tn({f,f2:f*.55,d:.09,v:.3,t,w:'sawtooth'});nz({f:f*3,q:1.4,v:.3,d:.07,t})}},
 hooves:()=>{for(let i=0;i<14;i++){const t=(i*.42/3+(i%3===2?.05:0));nz({f:420+(i%2)*160,q:2.6,v:.42,d:.05,t});tn({f:120,f2:60,d:.07,v:.26,t})}},
 march:()=>{for(let i=0;i<8;i++){nz({f:260,q:1,v:.5,d:.08,t:i*.19});ring(1500,.015,.1,i*.19)}},
 train:()=>{[523,622,740].forEach(f=>tn({f,f2:f*.97,d:1.1,v:.09,a:.06,w:'square'}));for(let i=0;i<12;i++)nz({f:520,q:.7,v:.34,d:.07,t:.2+i*.1})},
 horn:()=>{[146.8,220,293.7].forEach(f=>tn({f:f*.97,f2:f,sl:.08,d:.7,v:.13,a:.05,w:'sawtooth'}))},
 organ:()=>[174.6,207.7,261.6,349.2].forEach(f=>tn({f,d:.6,v:.11,a:.03,w:'square'})),
 fate:()=>[0,.17,.34,.56].forEach((t,i)=>[1,2].forEach(k=>tn({f:mf(i<3?55:51)*k,d:i<3?.13:1.1,v:.24/k,t,w:'sawtooth'}))),
 paper:()=>{for(let i=0;i<5;i++)nz({f:3200+Math.random()*2200,q:.9,v:.2,d:.04,t:i*.045})},
 ice:()=>{for(let i=0;i<6;i++)ring(2100+Math.random()*1500,.045,.22,i*.05,[1,1.7])},
 geiger:()=>{for(let i=0;i<16;i++)nz({f:3000,q:3,v:.32,d:.008,t:Math.random()*.6});tn({f:92,f2:184,d:.6,v:.2,w:'sawtooth'})},
 hiss:()=>nz({f:5200,q:1.4,v:.26,a:.06,d:.4}),splat:()=>{nz({f:700,f2:180,q:1.6,v:.6,d:.13});tn({f:300,f2:90,d:.12,v:.3})},
 sour:()=>[370,392.5,523].forEach(f=>tn({f,f2:f*.93,d:.7,v:.1,w:'sawtooth'})),bird:()=>{for(let i=0;i<5;i++)tn({f:2100+i*160,f2:3000,d:.07,v:.07,t:i*.08})},
 shout:()=>crowd(1.3,.5),blast:()=>{S.boom();S.fire()}};
const KIND={asp:'hiss',ball:'boom',bolt:'bolt',orb:'geiger',arrow:'bow',ink:'splat',wave:'horn',keg:'fire',apple:'whoosh',star:'ice',scroll:'paper',crate:'whoosh',curtain:'clang',note:'sour',glider:'whoosh',axe:'whoosh',spear:'bow',medal:'bell',paint:'splat',obelisk:'quake',swallow:'bird',slash:'clang',cleaver:'clang',paper:'paper',root:'quake',nugget:'bell',goldarrow:'bow',mace:'whoosh',rose:'whoosh',card:'paper'};
const SUP={ruth:'clang',fdro:'wave',lbjo:'hooves',nixo:'march',reag:'bolt',kenn:'boom',arms:'boom',chis:'clang',that:'clang',gorb:'quake',qeii:'bark',cast:'boom',amin:'bell',gadd:'quake',ceau:'march',cura:'quake',cleo:'wave',caes:'march',joan:'bow',tomo:'wind',napo:'boom',tesl:'bolt',linc:'boom',curi:'geiger',shak:'wind',beet:'fate',blac:'wave',newt:'whoosh',tedd:'hooves',tubm:'train',sunt:'bow',leon:'boom',wash:'wave',jeff:'paper',gran:'boom',ikee:'boom',stal:'wind',muss:'train',nero:'fire',crom:'hooves',nzin:'march',boud:'hooves',cath:'hooves',frid:'bird',rame:'hooves',aris:'bird',alex:'march',spar:'fire',doug:'horn',tous:'quake',mans:'march',aman:'quake',wuze:'hooves',eliz:'fire',adal:'clang'};
/* ---------- crowds and places ---------- */
let bed=[];const HAS={arena:1,stage:1,hall:1};
function crowd(v=1,d=1.4){for(const[f,q,k]of[[620,1.6,1],[1150,2,.8],[2100,1.6,.35]])nz({f:f*(.94+Math.random()*.1),f2:f*1.12,q,v:.34*v*k,a:.18,d});for(let i=0;i<9;i++){const f=260+Math.random()*420;tn({f,f2:f*(1.1+Math.random()*.3),sl:.4,d:.35+Math.random()*d*.6,v:.022*v,a:.08,w:'sawtooth',t:Math.random()*.5})}for(let i=0;i<26*v;i++)nz({f:1500+Math.random()*1500,q:1.4,v:.06*v,d:.018,t:.2+Math.random()*d})}
const gasp=()=>nz({f:900,f2:420,q:1.3,v:.22,a:.12,d:.45});
function place(id){bed.forEach(x=>{try{x.g.gain.linearRampToValueAtTime(0,now()+.6);x.s.stop(now()+.7)}catch{}});bed=[];if(!A||mode==='off')return;
 const B=(f,q,v,l=.13,k=.4,ty='bandpass')=>{const s=A.createBufferSource(),b=A.createBiquadFilter(),g=A.createGain(),o=A.createOscillator(),h=A.createGain();s.buffer=noise;s.loop=true;b.type=ty;b.frequency.value=f;b.Q.value=q;g.gain.value=v;o.frequency.value=l;h.gain.value=v*k;o.connect(h).connect(g.gain);s.connect(b).connect(g).connect(amb);s.start(0,Math.random()*2);o.start();bed.push({s,g},{s:o,g:h})};
 if(HAS[id]){B(480,1,id==='arena'?.2:.09,.21,.3);B(1250,1.6,id==='arena'?.08:.035,.37,.5)}
 if(id==='ship'||id==='nile'){B(420,.5,.16,.11,.8);B(3000,.5,.03,.11,.9)}if(['snow','karst','plain','moor','court'].includes(id))B(520,1.6,id==='snow'?.2:.09,.09,.8);
 if(id==='night'||id==='court')B(4300,14,.05,3.1,.95);if(id==='lab'){B(120,6,.22,.4,.3);B(6000,2,.012,5,1)}if(id==='castle'||id==='museum')B(180,.7,.1,.07,.5);if(id==='patio'||id==='bloom')B(3600,9,.022,1.3,1)}
/* ---------- instruments ---------- */
function ksb(damp,br){const k=damp+'|'+br;if(KSB[k])return KSB[k];const sr=A.sampleRate,N=Math.round(sr/220),L=Math.round(sr*2.4),b=A.createBuffer(1,L,sr),d=b.getChannelData(0),r=new Float32Array(N);let l=0;for(let i=0;i<N;i++){l+=((Math.random()*2-1)-l)*br;r[i]=l}let p=0,m=0;for(let i=0;i<L;i++){const q=(p+1)%N;d[i]=r[p];r[p]=(r[p]*(1-.5)+r[q]*.5)*damp;m=Math.max(m,Math.abs(d[i]));p=q}for(let i=0;i<L;i++)d[i]/=m||1;return KSB[k]=b}
const I={
 pluck:(damp,br,g=1)=>(m,t,d,v)=>{const s=A.createBufferSource(),e=A.createGain();s.buffer=ksb(damp,br);s.playbackRate.value=mf(m)/220;e.gain.setValueAtTime(v*g,t);e.gain.setValueAtTime(v*g,t+d*1.4);e.gain.exponentialRampToValueAtTime(.0001,t+d*1.4+.5);s.connect(e).connect(mus);s.start(t);s.stop(t+d*1.4+.6)},
 osc:(w,a,rl,cut,vib=0,det=[0])=>(m,t,d,v)=>{const g=A.createGain(),f=A.createBiquadFilter();f.type='lowpass';f.frequency.setValueAtTime(cut*.5,t);f.frequency.linearRampToValueAtTime(cut,t+a+.04);g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.setValueAtTime(v*.85,t+Math.max(a,d));g.gain.exponentialRampToValueAtTime(.0001,t+Math.max(a,d)+rl);f.connect(g).connect(mus);for(const c of det){const o=A.createOscillator();o.type=w;o.frequency.value=mf(m);o.detune.value=c;if(vib){const l=A.createOscillator(),h=A.createGain();l.frequency.value=5.2;h.gain.value=vib;l.connect(h).connect(o.detune);l.start(t);l.stop(t+d+a+rl+.1)}o.connect(f);o.start(t);o.stop(t+Math.max(a,d)+rl+.1)}}};
const IN={harp:I.pluck(.997,.5,1.1),koto:I.pluck(.996,.95,.9),oud:I.pluck(.99,.6,1.3),kora:I.pluck(.995,.75,1),harpsi:I.pluck(.994,1,.75),guitar:I.pluck(.996,.42,1.3),banjo:I.pluck(.986,1,.9),
 flute:I.osc('triangle',.05,.12,3200,9),reed:I.osc('sawtooth',.04,.1,1500,8),brass:I.osc('sawtooth',.05,.12,1700,3,[-5,5]),str:I.osc('sawtooth',.16,.3,1500,5,[-9,0,9]),pad:I.osc('sawtooth',.5,.7,650,3,[-11,0,11]),organ:I.osc('square',.03,.12,1400,0,[0,1200]),choir:I.osc('triangle',.25,.5,1100,10,[-8,8]),bass:I.osc('triangle',.012,.12,520),glass:I.osc('sine',.01,1.1,6000,0,[0,1902]),fiddle:I.osc('sawtooth',.05,.09,2300,12),marim:(m,t,d,v)=>{for(const[k,z,e]of[[1,1,.45],[3.93,.3,.12]]){const o=A.createOscillator();o.frequency.value=mf(m)*k;const g=A.createGain();g.gain.setValueAtTime(v*z*1.5,t);g.gain.exponentialRampToValueAtTime(.0001,t+e);o.connect(g).connect(mus);o.start(t);o.stop(t+e+.05)}}};
const DR={B:(t,v)=>{const o=A.createOscillator(),g=A.createGain();o.frequency.setValueAtTime(118,t);o.frequency.exponentialRampToValueAtTime(44,t+.16);g.gain.setValueAtTime(v*1.15,t);g.gain.exponentialRampToValueAtTime(.0001,t+.42);o.connect(g).connect(mus);o.start(t);o.stop(t+.45);dn(t,300,.8,.05,v*.5)},T:(t,v)=>{const o=A.createOscillator(),g=A.createGain();o.frequency.setValueAtTime(230,t);o.frequency.exponentialRampToValueAtTime(135,t+.1);g.gain.setValueAtTime(v*.75,t);g.gain.exponentialRampToValueAtTime(.0001,t+.2);o.connect(g).connect(mus);o.start(t);o.stop(t+.25);dn(t,1300,1,.03,v*.4)},S:(t,v)=>{dn(t,1900,.6,.12,v*.7);dn(t,330,1.2,.06,v*.5)},H:(t,v)=>dn(t,8200,1.2,.035,v*.4),K:(t,v)=>{dn(t,1700,9,.05,v*1.5)},C:(t,v)=>{dn(t,1250,1.6,.09,v*.9)},A:(t,v)=>dn(t,6200,.5,.7,v*.3)};
function dn(t,f,q,d,v){const s=A.createBufferSource(),b=A.createBiquadFilter(),g=A.createGain();s.buffer=noise;b.type='bandpass';b.frequency.value=f;b.Q.value=q;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0001,t+d);s.connect(b).connect(g).connect(mus);s.start(t,Math.random()*2);s.stop(t+d+.03)}
/* ---------- themes: every tune is original. Letters are scale steps, - holds, . rests; 8 steps to a bar ---------- */
const maj=[0,2,4,5,7,9,11],min=[0,2,3,5,7,8,10],har=[0,2,3,5,7,8,11],dor=[0,2,3,5,7,9,10],hij=[0,1,4,5,7,8,10],mix=[0,2,4,5,7,9,10],pen=[0,2,4,7,9],ins=[0,1,5,7,8],mip=[0,3,5,7,10],phr=[0,1,3,5,7,8,10];
const TH={
 moon:{b:66,r:48,s:mix,c:'0530 0640',l:['glass','e-------g---....|d-------c---....|h-------g---e---|d-----------....'],a:['harp','0..4 ..2.'],p:'pad',d:{}},
 berl:{b:124,r:45,s:min,c:'0052 0036',l:['fiddle','a-a-c-e-|d-c-a---|a-a-c-e-|g-e-d---|h-h-g-e-|d-e-c---|a-c-d-e-|d---a---'.split('|').reduce((p,c,i)=>p+(i%2?c+'|':c),'').slice(0,-1)],a:['reed','0202 0424'],p:'pad',d:{B:'x...x...',S:'..x...x.',H:'x.xxx.xx'}},
 menu:{b:112,r:50,s:har,c:'0053 0344',l:['brass','a--ce-d-c--ba---|a--cf-e-d--bc---|e--gh-g-f--ed---|c-b-a-b-g---....'],a:['harp','0246 4202'],p:'pad',d:{B:'x..x..x.',S:'....x..x',T:'..x...x.'}},
 nile:{b:104,r:50,s:hij,c:'0010 0610',l:['reed','a--b-c-ba---....|c-d-c-b-c-b-a-..|e---dcd-c-b-a---|b-c-b-a-a---....'],a:['oud','0.42 0.24'],p:'pad',d:{B:'x.....x.',T:'..x.x..x',H:'x.xxx.xx'}},
 arena:{b:126,r:45,s:min,c:'0065 0364',l:['brass','a-a-e---d-c-d---|c-c-g---f-e-d---|h---g-f-e---c---|d-d-c-b-a---....'],a:['str','0.0. 0.00'],p:'choir',d:{B:'x..xx...',T:'....x.xx',S:'x...x...',A:'x.......'}},
 castle:{b:108,r:50,s:dor,c:'0060 0360',l:['reed','a-c-d-e-d-c-b-g-|a-c-d-e-g---....|e-g-h-g-e-d-c-d-|e-d-c-b-a---....'],a:['harp','0424 0424'],p:'str',d:{T:'x..x.x..',K:'x.x.x.xx',B:'x.......'}},
 bloom:{b:92,r:50,s:ins,c:'0020 0320',l:['koto','a...c.d.c.a.....|e...d.c.d.......|f.e.d.c.a.c.....|d.c.a...a.......'],a:['koto','0..2 ..4.'],p:'pad',d:{B:'x.......',T:'....x...',K:'......x.'}},
 lab:{b:128,r:45,s:har,c:'0045 0354',l:['glass','a.e.c.e.h.e.c.e.|a.f.d.f.h.f.d.b.|c.g.e.g.j.g.e.c.|b.e.d.b.g.b.e...'],a:['organ','0.2. 4.2.'],p:'pad',d:{H:'x.xxx.xx',B:'x...x..x',S:'....x...'}},
 plain:{b:118,r:55,s:maj,c:'0040 3404',l:['fiddle','aacdeec-ddb-g---|aacdeeh-gedc....|hhg-eeg-ddefe---|c-e-d-b-a---....'],a:['banjo','0242 0242'],p:null,d:{B:'x...x...',C:'..x...x.',H:'x.x.x.x.'}},
 stage:{b:122,r:48,s:har,c:'0034 0544',l:['str','....eeec--------|....dddb--------|ggge--ffd--eec--|ddb-cca-b---....'],a:['harpsi','0246 4246'],p:'str',d:{B:'x...x..x',S:'......xx'}},
 ship:{b:116,r:50,s:dor,c:'0066 0364',l:['fiddle','a-abc-cdefe-dcb-|g-gab-bcd-c-b-a-|e-efg-gfe-dcd-e-|c-dcb-bga---....'],a:['reed','0.4. 0.4.'],p:null,d:{B:'x..x..x.',C:'....x...',H:'x.xx.xx.'}},
 karst:{b:84,r:50,s:pen,c:'0000 3000',l:['flute','a---b-c-d-------|e-d-c-b-c-------|d---e-f-g---e-d-|c-b-a-b-a-------'],a:['koto','0.2. 4.3.'],p:'pad',d:{B:'x.......',K:'....x.x.',A:'x.......'}},
 night:{b:82,r:45,s:mip,c:'0000 3000',l:['choir','a---c-d-e---d-c-|a---c-b-a-------|e---d-e-f-e-d-c-|d-c-b-a-a-------'],a:['guitar','0.3. 4.3.'],p:'pad',d:{B:'x.....x.',C:'....x...'}},
 snow:{b:98,r:43,s:min,c:'0055 3044',l:['choir','a---e---d-c-b-a-|c---g---f-e-d---|f---e-d-e---c---|d-c-b-g-a-------'],a:['harp','0.24 0.42'],p:'choir',d:{B:'x...x...',S:'..x...xx',A:'x.......'}},
 hall:{b:120,r:50,s:maj,c:'0045 3044',l:['harpsi','a-c-e-c-f-e-d---|b-d-f-d-g-f-e---|h-g-f-e-f-e-d-c-|b-c-d-b-a---....'],a:['str','0.2. 4.2.'],p:'str',d:{B:'x.......',T:'....x.x.'}},
 court:{b:116,r:50,s:pen,c:'0030 0430',l:['marim','a.cd.e.dc.ac....|e.dc.d.eg.e.....|h.ge.g.ed.ed.c..|d.ca.c.ba.......'],a:['kora','0314 2413'],p:null,d:{B:'x..x..x.',T:'..x.xx.x',H:'xx.xx.xx',K:'x..x.x..'}},
 moor:{b:110,r:45,s:dor,c:'0060 0660',l:['brass','a---..e-g-e-d-e-|a---..g-e-d-b-a-|h---g-e-g-e-d-b-|d---b-g-a-------'],a:['harp','0.4. 0.4.'],p:'choir',d:{B:'x.xx..x.',T:'x...x.xx',S:'.......x'}},
 patio:{b:106,r:52,s:phr,c:'0010 3010',l:['guitar','a.bcb.a.e---....|d.cbc.b.a---....|e.fgf.e.d.c.b...|c.b.a.b.a---....'],a:['guitar','0.24 .242'],p:'str',d:{C:'..x..x.x',T:'x..x..x.',H:'x.x.x.x.'}},
 mali:{b:112,r:50,s:mix,c:'0060 0360',l:['kora','a.c.e.g.e.c.d...|c.e.g.h.g.e.d...|h.g.e.g.e.d.c.b.|a.c.d.c.a.......'],a:['oud','0.42 .024'],p:'pad',d:{B:'x..x..x.',T:'.xx..xx.',H:'x.xxx.xx'}},
 temple:{b:100,r:50,s:dor,c:'0030 0630',l:['harp','a.c.e.d.c.b.a...|c.d.e.g.e.d.c...|e.g.h.g.e.d.e...|d.c.b.g.a.......'],a:['reed','0... 2...'],p:'pad',d:{B:'x...x...',T:'..x...xx',H:'x.x.x.x.'}},
 museum:{b:70,r:52,s:maj,c:'0350 0340',l:['glass','e...g...c.......|d...f...b.......|c...e...h...g...|f...d...e.......'],a:['harp','0.2. 4.2.'],p:'pad',d:{}}};
let cur='',step=0,next=0,fast=1;const deg=(T,n,o=0)=>{const L=T.s.length;return T.r+T.s[((n%L)+L)%L]+12*(Math.floor(n/L)+o)};
function sched(){if(!live()||!cur||mode==='fx')return;const T=TH[cur],q=60/T.b/2/fast;if(next<now()-.3)next=now()+.05;while(next<now()+.22){const bar=step>>3,k=step&7,t=next,ch=+T.c.replace(' ','')[bar%8],L=T.l[1].replace(/\|/g,''),i=step%64,c=L[i];
  if(/[a-z]/.test(c)){let h=1;while(i+h<64&&L[i+h]==='-')h++;IN[T.l[0]](deg(T,c.charCodeAt(0)-97,1),t,q*h*.95,/pluck|guitar|koto|marim|harpsi|glass/.test(T.l[0])?.22:.16);if((step>>6)%2)IN[T.l[0]](deg(T,c.charCodeAt(0)-95,1),t,q*h*.95,.07)}
  if(T.a){const z=T.a[1].replace(' ','')[k];if(z!=='.')IN[T.a[0]](deg(T,ch+ +z,1),t,q*1.2,.085)}
  if(k===0){IN.bass(deg(T,ch,-1)+(T.r<48?12:0),t,q*3,.23);if(T.p)for(const j of[0,2,4])IN[T.p](deg(T,ch+j,0)+(T.r<48?12:0),t,q*7.6,.034)}if(k===5)IN.bass(deg(T,ch,-1)+(T.r<48?12:0),t,q*1.5,.15);
  if(step>=16)for(const n in T.d)if(T.d[n][k]==='x'&&!(n==='A'&&bar%4))DR[n](t,k?.2:.27);
  step++;next+=q}}
return{init,S,HAS,TH,get on(){return mode},get ctx(){return A},
 mode(m){mode=m;if(m!=='off'){init();A?.resume()}else A?.suspend();if(A){mus.gain.value=m==='all'?.5:0;place(cur)}},
 wake(){if(mode!=='off'){init();if(A&&A.state!=='running')A.resume().then(()=>place(cur)).catch(()=>{});if(A&&!bed.length)place(cur)}},sleep(){A?.suspend()},
 play(n,...a){if(live()&&S[n])try{S[n](...a)}catch{}},kind(k){const n=KIND[k]||'whoosh';BO=n==='boom'?.9:2;this.play(n,1);BO=1},sup(id){const n=SUP[id]||'boom';BO=n==='boom'?1:2.2;this.play(n);BO=1},kindOf:k=>KIND[k]||'whoosh',supOf:k=>SUP[k]||'boom',
 cheer(v,d){if(live()&&HAS[cur])crowd(v,d)},gasp(){if(live()&&HAS[cur])gasp()},
 theme(id,f=1){fast=f;if(cur===id)return;cur=id;step=0;next=A?now()+.25:0;if(A)place(id)},duck(s=1.2,v=.12){if(!live()||mode!=='all')return;const g=mus.gain;g.cancelScheduledValues(now());g.setTargetAtTime(v,now(),.04);g.setTargetAtTime(.5,now()+s,.35)},
 tick:setInterval(()=>{try{sched()}catch(e){}},70),
 async test(id,sec=8){const o=A;return null}}})();
