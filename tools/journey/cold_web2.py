import re
A='/home/claude/clash-of-centuries/a/';rd=lambda f:open(A+f).read()
def sub(s,a,b,n=1):
    assert a in s,a[:90];return s.replace(a,b,n)
s=rd('game.js')
# helpers for the new supers, in the style of the older ones
i=s.index("if(k==='fdro')a(4");s=s[:i]+"const pour=(kind,xs,vy,g,w,h,d,gap,push,last={})=>a(xs.length,i=>({k:kind,vy,g,x:far+xs[i],y:-vh-20,w,h,d,delay:i*gap,life:90,push,...(i===xs.length-1?{kd:1,...last}:{})}));\n "+s[i:]
seg=s[s.index("if(k==='fdro')a(4"):s.index("if(k==='eliz')a(2,")];n=seg.replace("drop(","pour(").replace("r.push({k:'sat',vx:D*5.4,x:x-D*330,y:-320,w:1,h:1,d:0,life:150})","a(1,i=>({k:'sat',vx:D*5.4,x:far-D*330,y:-320,w:1,h:1,d:0,life:150}))").replace("x:x+[0,-40","x:far+[0,-40").replace("r.push({k:'saturn',vy:-1.2,g:-.16,x,","a(1,i=>({k:'saturn',vy:-1.2,g:-.16,x:far,").replace("push:4,vy2:-15});","push:4,vy2:-15}));").replace("r.push({k:'lander',vy:4.6,g:.02,x,","a(1,i=>({k:'lander',vy:4.6,g:.02,x:far,").replace("life:130,push:8});","life:130,push:8}));")
s=s.replace(seg,n)
s=sub(s,"if(w.d.id==='linc')unlock('gran');","if(w.d.id==='linc')unlock('gran');for(const[a,b]of[['tedd','fdro'],['ikee','lbjo'],['doug','chis'],['eliz','that'],['cath','qeii']])if(w.d.id===a)unlock(b);for(const[a,b]of[['stal','gorb'],['muss','ceau'],['mans','gadd'],['nzin','amin'],['aman','amin'],['kenn','cast']])if(boss===a)unlock(b);if(PG.w>=6)unlock('kenn');if(PG.w>=12)unlock('nixo');if(G.stage==='berl')unlock('reag');if(G.stage==='moon')unlock('arms');")
s=sub(s,"cath:PG.w,","cath:PG.w,kenn:PG.w,nixo:PG.w,");open(A+'game.js','w').write(s)
s=rd('story.js');s=re.sub(r'cast:"Win the ladder[^"]*"','cast:"Beat John F. Kennedy"',s);s=sub(s,"const CAPT={","const CAPT={bark:'dogs bark',");s=sub(s,"const MUSIC={","const MUSIC={moon:'slow, lonely synth',berl:'driving 1980s synth and drums',");open(A+'story.js','w').write(s)
s=rd('sound.js');s=sub(s," hooves:()=>{"," bark:()=>{for(let i=0;i<9;i++){const t=i*.13+Math.random()*.06,f=430+Math.random()*260;tn({f,f2:f*.55,d:.09,v:.3,t,w:'sawtooth'});nz({f:f*3,q:1.4,v:.3,d:.07,t})}},\n hooves:()=>{")
s=sub(s,"const TH={","const TH={\n moon:{b:66,r:48,s:mix,c:'0530 0640',l:['glass','e-------g---....|d-------c---....|h-------g---e---|d-----------....'],a:['harp','0..4 ..2.'],p:'pad',d:{}},\n berl:{b:124,r:45,s:min,c:'0052 0036',l:['fiddle','a-a-c-e-|d-c-a---|a-a-c-e-|g-e-d---|h-h-g-e-|d-e-c---|a-c-d-e-|d---a---'.split('|').reduce((p,c,i)=>p+(i%2?c+'|':c),'').slice(0,-1)],a:['reed','0202 0424'],p:'pad',d:{B:'x...x...',S:'..x...x.',H:'x.xxx.xx'}},");open(A+'sound.js','w').write(s)
s=rd('super.js')
s=sub(s,"const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),KD={","""const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),KD={saturn:{z:[-2]},lander:{z:[-2.5]},chair:{z:[0],spin:.09},bag:{z:[0],spin:.05},wall:{z:[0],spin:.03},missile:{z:[0]},medl:{z:[0],spin:.08},
 reel:{g:1,z:[-1.5],cy:44},sat:{z:[-10]},tankm:{g:1,z:[-8.5],cy:30},corgi:{g:1,z:[-1.5,-5.5],cy:20,hoof:1},bull:{g:1,z:[-5,-13],cy:31,hoof:1},agent:{g:1,z:[-3.6,-8.4,-13.4],cy:30},
 foot:{z:[0],spin:.2},mrock:{z:[0],spin:.04},hamm:{z:[0],spin:.24},hat:{z:[0],spin:.0},jelly:{z:[0],spin:.1},bball:{z:[0],spin:.3},gbook:{z:[0],spin:.16},""")
open(A+'super.js','w').write(s)
