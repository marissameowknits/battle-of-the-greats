import base64,json,struct,sys,os,numpy as np
from shot import *
from PIL import Image
OUT='/home/claude/gd/raw_a/';os.makedirs(OUT,exist_ok=True)
JS='''async id=>{await document.fonts.ready;if(!window.__r){__r=new THREE.WebGLRenderer({canvas:document.getElementById('c')});GU.det.value=detailArray()}
 const K=makeStage(__r,id),sc=K.sc;sc.updateMatrixWorld(true);const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 const TX=new Map,tex=[];const T=t=>{if(!t)return-1;if(TX.has(t))return TX.get(t);const im=t.image;let w=im.width,h=im.height,d;if(im.data)d=im.data instanceof Uint8Array||im.data instanceof Uint8ClampedArray?im.data:null;else{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(im,0,0);d=x.getImageData(0,0,w,h).data}if(!d)return-1;const i=tex.length;tex.push({w,h,d:b64(d),flip:!!t.flipY,srgb:t.colorSpace===THREE.SRGBColorSpace,rep:[t.repeat.x,t.repeat.y]});TX.set(t,i);return i};
 const M=[],mi=new Map,ms=[],fires=[],skip=[],ppl=[];const mat=m=>{if(mi.has(m))return mi.get(m);const c=m.color.clone().convertLinearToSRGB();const i=M.length;M.push({c:[c.r,c.g,c.b],r:m.roughness??1,m:m.metalness??0,map:T(m.map),n:T(m.normalMap),rm:T(m.roughnessMap),mm:!!m.metalnessMap,ns:m.normalScale?m.normalScale.x:1,at:m.alphaTest||0,two:m.side===2,tr:m.transparent,op:m.opacity,vc:!!m.vertexColors,e:m.emissive?[m.emissive.r,m.emissive.g,m.emissive.b]:[0,0,0],k:m.userData.k?1:0});mi.set(m,i);return i};
 const f32=a=>b64(a instanceof Float32Array?a:new Float32Array(a));
 sc.traverse(o=>{if(!o.isMesh){if(o.isPoints||o.isSprite)skip.push(o.type);return}const m=o.material;if(K.fmat&&m===K.fmat){fires.push([o.position.x,o.position.y,o.position.z,o.scale.x]);return}
  if(o.isInstancedMesh&&o.geometry.attributes.aP){const g=o.geometry.attributes;ppl.push({n:o.count,mtx:f32(o.instanceMatrix.array),S:f32(g.iS.array),C:f32(g.iC.array),D:f32(g.iD.array),H:f32(g.iH.array),R:f32(g.iR.array)});return}
  if(!m.isMeshStandardMaterial&&!m.isMeshBasicMaterial&&!m.isMeshPhysicalMaterial){skip.push(m.type);return}if(!o.visible)return;
  let g=o.geometry;const p=g.attributes.position;if(!g.attributes.normal)return;const q={mat:mat(m),n:p.count,p:f32(p.array),nn:f32(g.attributes.normal.array),uv:g.attributes.uv?f32(g.attributes.uv.array):null,vc:g.attributes.color?f32(g.attributes.color.array):null,ix:g.index?b64(new Uint32Array(g.index.array)):null,x:Array.from(o.matrixWorld.elements),sh:o.castShadow};if(o.isInstancedMesh){q.inst=o.count;q.im=f32(o.instanceMatrix.array);q.ic=o.instanceColor?f32(o.instanceColor.array):null}ms.push(q)});
 const s=ST[id];return{M,ms,tex,fires,ppl,skip,st:{sun:s.sun,sunC:s.sunC,sky:s.sky,cloud:s.cloud,cloudD:s.cloudD,cover:s.cover,key:s.key,rim:s.rim,fog:s.fog,amb:s.amb,gnd:s.gnd,ex:s.ex,tint:s.tint,pt:s.pt,wear:(WEAR[id]||{}).w??0,gap:window.GAP_??0}}}'''
with PW() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ids=sys.argv[1:] or 'ship arena temple castle bloom nile lab karst stage plain night snow hall court mali moor patio museum'.split()
    for id_ in ids:
        g=b.new_page(viewport={'width':300,'height':200});g.on('pageerror',lambda e:print('ERR',e));g.goto(f'http://127.0.0.1:{PORT}/stview.html');r=g.evaluate(JS,id_);g.close()
        os.makedirs(OUT+id_,exist_ok=True);B=bytearray();D=base64.b64decode
        def put(x):
            if x is None:return None
            d=D(x);o=len(B);B.extend(d);return[o,len(d)]
        for q in r['ms']:
            for k in('p','nn','uv','vc','ix','im','ic'):
                if k in q:q[k]=put(q[k])
        for q in r['ppl']:
            for k in('mtx','S','C','D','H','R'):q[k]=put(q[k])
        for i,t in enumerate(r['tex']):
            a=np.frombuffer(D(t.pop('d')),np.uint8).reshape(t['h'],t['w'],4);im=Image.fromarray(a);al=a[...,3].min()<250;(im if al else im.convert('RGB')).save(f'{OUT}{id_}/t{i}.png');t['a']=bool(al)
        open(f'{OUT}{id_}/m.bin','wb').write(bytes(B));json.dump(dict(M=r['M'],ms=r['ms'],tex=r['tex'],fires=r['fires'],ppl=r['ppl'],st=r['st']),open(f'{OUT}{id_}/m.json','w'));print(id_,'meshes',len(r['ms']),'tex',len(r['tex']),'verts',sum(q['n'] for q in r['ms']),'inst',sum(q.get('inst',0) for q in r['ms']),'fires',len(r['fires']),'people',sum(q['n'] for q in r['ppl']),'MB',len(B)>>20,set(r['skip']),flush=True)
    # one person
    g=b.new_page();g.goto(f'http://127.0.0.1:{PORT}/stview.html');r=g.evaluate("()=>{const g=personG();return{p:[...g.attributes.position.array],n:[...g.attributes.normal.array],a:[...g.attributes.aP.array],i:[...g.index.array]}}");json.dump(r,open(OUT+'person.json','w'));print('person',len(r['p'])//3,len(r['i'])//3)
