import json,numpy as np
from PIL import Image
import os
W,H=2048,1024
def srgb(h):
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
fr=lambda x:x-np.floor(x)
def h(x,y):
    a,b=fr(x*.1031),fr(y*.1030);k=a*(b+33.33)+b*(a+33.33);a=a+k;b=b+k;return fr((a+b)*a*97.)
def n(x,y):
    i,j=np.floor(x),np.floor(y);f,g=x-i,y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);A=h(i,j);B=h(i+1,j);C=h(i,j+1);D=h(i+1,j+1);return (A+(B-A)*f)*(1-g)+(C+(D-C)*f)*g
def fb(x,y):
    r=0;w=.5
    for _ in range(6):r=r+w*n(x,y);x=x*2.03+17;y=y*2.03+17;w*=.5
    return r
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
STARS={}
src=open('/home/claude/g/site/stage.js').read()
import re
import sys
for i in (sys.argv[1:] or 'ship arena temple castle bloom nile lab karst stage plain night snow hall court mali moor patio'.split()):
    s=json.load(open(f'raw_a/{i}/m.json'))['st'];m=re.search(r"(?:^|\n|\s)"+i+r":\{sun:.*?b\(K\)",src,re.S);st=re.search(r"stars:([\d.]+)",m.group(0)) if m else None;stars=float(st.group(1)) if st else 0
    u=(np.arange(W)+.5)/W*2*np.pi-np.pi;v=(np.arange(H)+.5)/H*np.pi;U,Vv=np.meshgrid(u,v);x=(np.sin(Vv)*np.sin(U)).astype(np.float32);z=(-np.sin(Vv)*np.cos(U)).astype(np.float32);y=np.cos(Vv).astype(np.float32);Y=np.maximum(y,0)
    a,b,c=map(srgb,s['sky']);e=lambda t:t[...,None]
    q=c+(b-c)*e(ss(0,.22,Y));q=q+(a-q)*e(ss(.16,.75,Y));S=np.array(s['sun'],float);S/=np.linalg.norm(S);sd=np.maximum(x*S[0]+y*S[1]+z*S[2],0);sc=srgb(s['sunC'])
    if stars:
        gx,gy=np.arctan2(x,-z)*70,y*90;I,J=np.floor(gx),np.floor(gy);r=h(I+3,J+3);d=np.hypot(gx-I-.5-.3*(h(I,J)-.5),gy-J-.5-.3*(h(I+9,J+9)-.5));q=q+e(stars*(r>.955)*(1-ss(0,.42,d))*(.4+1.6*h(I+20,J+20)))+np.array([.12,.14,.26])*e(stars*np.maximum(fb(x*3+y*2+40,y*5-x*2+40),0)**3*2)
    q=q+sc*e(sd**8*.16+sd**90*.5)+sc*e(ss(.9991,.9995,sd)*6)
    px,pz=x/(Y+.12)*1.1+60,z/(Y+.12)*1.1+60;f=fb(px*1.5,pz*1.5);f2=fb(px*1.5+S[0]*.35,pz*1.5+S[2]*.35);k=s['cover'];m=ss(1-k,1.35-k,f+.12)*ss(0,.14,Y);C,D=srgb(s['cloud']),srgb(s['cloudD']);cc=D+(C-D)*e(np.clip(.55+(f-f2)*3.2,0,1))+sc*e(sd**6*.5*(1-m*.5));q=q+(cc-q)*e(m*.9)
    Image.fromarray((np.sqrt(np.clip(q/6,0,1))*255+.5).astype(np.uint8)).save(f'game/stages/sky_{i}.jpg',quality=95);open(f'game/stages/sky_{i}.jpg.import','w').write('[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=false\ndetect_3d/compress_to=0\n');print(i,stars,end=' ')
