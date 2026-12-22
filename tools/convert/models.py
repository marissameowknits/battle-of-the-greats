import base64,json,os
from shot import *
OUT='/home/claude/gd/raw_m/';os.makedirs(OUT,exist_ok=True)
JS='''async k=>{await document.fonts.ready;const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 const o=(MODEL[k]||MODEL.ball)();const root=new THREE.Group;root.add(o);const e={k,f:1,x:300,y:-100,vx:8,vy:0,life:LIFE[k]||200,w:30,h:30,big:0};const Gs=[],gi=new Map,M=[],mi=new Map,N=[];
 const mat=m=>{if(mi.has(m))return mi.get(m);const q={t:'std',c:[1,1,1],r:1,m:0,op:m.opacity??1,tr:!!m.transparent,add:m.blending===THREE.AdditiveBlending,two:m.side===2,e:[0,0,0]};
  if(m.isShaderMaterial){const u=m.uniforms;if(u.c&&u.d){q.t='ghost';q.c=u.c.value.toArray();q.d=u.d.value.toArray()}else q.t=k==='flame'?'fire':k==='tornado'?'tor':'ghost',q.src=m.fragmentShader.slice(0,1500)}
  else if(m.isSpriteMaterial){q.t='glow';q.c=m.color.toArray()}else{q.c=m.color.toArray();q.vc=!!m.vertexColors;if(m.isMeshBasicMaterial)q.t='basic';else{q.r=m.roughness;q.m=m.metalness;q.e=m.emissive.toArray().map(v=>v*m.emissiveIntensity);q.flat=!!m.flatShading;q.cc=m.clearcoat||0}
   if(m.map&&m.map.image&&!m.map.image.data){const im=m.map.image,c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.translate(0,im.height);x.scale(1,-1);x.drawImage(im,0,0);q.map=c.toDataURL('image/png')}}
  mi.set(m,M.length);M.push(q);return M.length-1};
 o.traverse(q=>{if(!q.isMesh&&!q.isSprite)return;let g=-1;if(q.isMesh){if(!gi.has(q.geometry)){let z=q.geometry;if(q.material.flatShading&&z.index)z=z.toNonIndexed(),z.computeVertexNormals();gi.set(q.geometry,Gs.length);const a=z.attributes,f=x=>b64(new Float32Array(x.array));Gs.push({p:f(a.position),nn:f(a.normal),uv:a.uv?f(a.uv):null,vc:a.color&&a.color.itemSize===3?f(a.color):null,ix:z.index?b64(new Uint32Array(z.index.array)):null})}g=gi.get(q.geometry)}N.push({q,g,m:mat(q.material)})});
 const F=o.tick?48:1,T=[];for(let i=0;i<F;i++){const t=i/20;GU.uT.value=t;e.life=(LIFE[k]||200)-i*3;e.x=300+i*3*8;o.position.set(0,0,0);if(k==='apple')o.rotation.z=t*3;o.tick&&o.tick(t,e);o.updateMatrixWorld(true);const R=[];for(const n of N){let v=true;for(let p=n.q;p;p=p.parent)if(!p.visible)v=false;const E=n.q.matrixWorld.elements;for(let j=0;j<12;j++)R.push(v?E[[0,4,8,12,1,5,9,13,2,6,10,14][j]]:0)}T.push(...R)}
 return{G:Gs,M,N:N.map(n=>[n.g,n.m]),F,T:b64(new Float32Array(T))}}'''
with PW() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',e));g.goto(f'http://127.0.0.1:{PORT}/stview.html');g.add_script_tag(url='site/fx.js');g.evaluate("window.LIFE={obelisk:30,glow:20,libtree:40,flora:26,crack:22,flame:18,column:12,bolt:150}")
    src=set()
    for k in g.evaluate("Object.keys(MODEL).filter(k=>typeof MODEL[k]=='function')"):
        try:r=g.evaluate(JS,k)
        except Exception as e:print('BAD',k,str(e)[:160]);continue
        for m in r['M']:
            if m.get('src'):
                if m['src'] not in src and k not in('flame',):src.add(m['src']);print(k,m['t'],m['src'][:900])
        json.dump(r,open(OUT+k+'.json','w'));print(k,len(r['G']),len(r['M']),len(r['N']),r['F'],end=' | ')
    # glows, drifting bits and water, per arena
    ex={}
    for id_ in 'ship arena temple castle bloom nile lab karst stage plain night snow hall court mali moor patio'.split():
        q=b.new_page();q.goto(f'http://127.0.0.1:{PORT}/stview.html')
        ex[id_]=q.evaluate('''async id=>{await document.fonts.ready;const r=new THREE.WebGLRenderer({canvas:document.getElementById('c')});GU.det.value=detailArray();const K=makeStage(r,id),S=[],P=[],W=[],Z=[];K.sc.updateMatrixWorld(true);K.sc.traverse(o=>{const m=o.material;if(o.isSprite){const p=o.position;S.push([p.x,p.y,p.z,o.scale.x,o.scale.y,...m.color.toArray(),m.opacity,m.blending===THREE.AdditiveBlending?1:0])}else if(o.isPoints){const u=m.uniforms;P.push({n:o.geometry.attributes.position.count,c:u.c&&u.c.value.toArray(),v:u.v&&u.v.value.toArray?.(),s:u.s?.value,f:u.f?.value,pet:u.pet?.value,add:m.blending===THREE.AdditiveBlending})}else if(o.isMesh&&m.isShaderMaterial&&m!==K.fmat){const u=m.uniforms;Z.push([Object.keys(u).join(),m.fragmentShader.length,o.geometry.type,o.position.toArray()])}else if(o.isMesh&&m.onBeforeCompile&&String(m.onBeforeCompile).includes('float A=')){W.push({c:m.color.toArray(),y:o.position.y,z:o.position.z,p:o.geometry.parameters})}});return{S,P,W,Z,ups:K.up.length}}''',id_);q.close();print(id_,len(ex[id_]['S']),ex[id_]['P'],ex[id_]['W'],ex[id_]['Z'][1:],ex[id_]['ups'])
    json.dump(ex,open('/home/claude/gd/raw_a/extra.json','w'))
