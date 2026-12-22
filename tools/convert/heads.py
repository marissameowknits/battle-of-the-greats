"""living portraits: head and shoulders, breathing, blinking and glancing. 4 second loop"""
import io,base64,os,sys,re
from shot import *
from PIL import Image
R=open('repo/a/roster.js').read();P=re.findall(r'"id":\s*"(\w+)".*?"bg":\s*"#(\w{6})"',R);only=sys.argv[1].split(',') if len(sys.argv)>1 else None
lin=lambda h:tuple(round((int(h[i:i+2],16)/255)**2.0*.9,3) for i in(0,2,4))
JS='''async([d,c,n])=>{const D=await loadFile(d,'out/');await go([d],[[4,0,-14,-40,36,-6,28,60,10,40,0,0]],400,416,[0,15,30,9]);const m0=sc.children.find(x=>x.children&&x.children.length===3);
 const f=new Fighter3(D);m0.removeFromParent();sc.add(f.root);sc.background=new THREE.Color(...c);const base=[4,0,-6,-16,14,-2,10,30,6,24,10,0];f.sw=[6,2,0];f.pose(base,{look:-14});f.place(0,0,1);const k=f.at('head',V3(0,.5,.3));
 const t=d==='linc'?.7:d==='cath'?1:d==='nzin'||d==='frid'||d==='rame'?.35:d==='napo'||d==='blac'?.45:0;cam.fov=10.8+t*2.2;cam.updateProjectionMatrix();cam.position.set(k.x+9,k.y+.3+t,26);cam.lookAt(k.x-.28,k.y-.25+t,k.z);cam.updateMatrixWorld();const vd=l=>l.clone().normalize().transformDirection(cam.matrixWorldInverse);GU.uSun.value.copy(vd(V3(14,26,22)));GU.uRim.value.copy(vd(V3(-16,14,-18)));
 let h=7;for(const q of d)h=(h*31+q.charCodeAt(0))%997;const out=[],ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)},b0=6+h%9,b1=26+h%7,bl=(i,b)=>[.0,.75,1,.45,0][i-b]||0,g0=14+h%5,g1=32+h%4,dir=h%2?1:-1;
 for(let i=-6;i<n;i++){const q=(i+n)%n,a=q/n*6.283185,br=Math.sin(a),lk=ss((q-g0)/4)*(1-ss((q-g1)/5));const p=base.slice();p[0]=4-.9*br;p[1]=-1.1*br+1.2*Math.sin(a+1.1)+lk*1.5;p[6]=10+1.6*br;p[8]=6+1.6*br;p[7]=30+2*br;p[9]=24+2*br;p[11]=1.4*Math.sin(a+.6);
  f.gz[0]=10+dir*lk*9;f.gz[1]=-lk*2;f.sw=[6+2*Math.sin(a-.9),2+2.4*Math.sin(a-.9),1.6*Math.sin(a-.5)];f.mo.value.set(Math.min(1,bl(q,b0)+bl(q,b1)),0,0,.16+.16*lk);f.brow.value.set(-.012*bl(q,b0)+.012*lk,0);
  f.pose(p,{look:-14+dir*lk*5+1.5*Math.sin(a),breath:1.2+1.7*br});f.place(0,.05*br*12.4,1);f.n=1;P.render(sc,cam);if(i>=0)out.push(document.querySelector('canvas').toDataURL('image/jpeg',.94).slice(23))}return out}'''
os.makedirs('hd',exist_ok=True)
with PW() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for d,c in P:
        if only and d not in only:continue
        g=b.new_page(viewport={'width':400,'height':416});g.goto(f'http://127.0.0.1:{PORT}/view.html');r=g.evaluate(JS,[d,lin(c),40]);g.close();fs=[Image.open(io.BytesIO(base64.b64decode(x))).convert('RGB') for x in r]
        fs[0].save(f'hd/m_{d}.webp',save_all=True,append_images=fs[1:],duration=100,loop=0,quality=50,method=4);fs[0].save(f'hd/b_{d}.jpg',quality=86)
        sm=[f.resize((150,156),Image.LANCZOS) for f in fs];sm[0].save(f'hd/p_{d}.jpg',quality=88);sm[0].save(f'hd/n_{d}.webp',save_all=True,append_images=sm[1:],duration=100,loop=0,quality=52,method=4)
        sh=Image.new('RGB',(1200,780));[sh.paste(f,(i%8*150,i//8*156)) for i,f in enumerate(sm)];sh.save(f'hd/s_{d}.jpg',quality=88)
        if only:
            w=Image.new('RGB',(1200,416));[w.paste(fs[i],(400*n,0)) for n,i in enumerate((0,10,22))];w.save(f'hd/x_{d}.jpg')
        print(d,os.path.getsize(f'hd/m_{d}.webp')//1024,os.path.getsize(f'hd/s_{d}.jpg')//1024,flush=True)
