"""sharp painted cloth: each garment gets a picture wrapped round the body, in place of colours kept at mesh corners"""
import sys,math,os;sys.path.insert(0,'/home/claude/bl');from lib import *
from parts import hx
import cairocffi as cr,random
from PIL import Image
W_=2048;PAD=12
class Band:
    def __init__(s,y0,y1,rad,h):s.y0=y0;s.y1=y1;s.h=h;s.H=y1-y0;s.C=2*math.pi*rad;s.sx=W_/s.C;s.sy=h/s.H;s.im=cr.ImageSurface(cr.FORMAT_ARGB32,W_,h);s.gold=cr.ImageSurface(cr.FORMAT_ARGB32,W_,h);s.c=cr.Context(s.im);s.g=cr.Context(s.gold);[x.scale(s.sx,s.sy) for x in(s.c,s.g)]
    # units: across 0..C (front is C/2), down 0..H
    def fill(s,col):s.c.set_source_rgb(*hx(col));s.c.paint()
    def draw(s,path,col=None,gold=False,line=0,op='fill'):
        for q in((s.c,s.g) if gold or col else ()):
            q.save();path(q)
            if q is s.c:q.set_source_rgb(*hx(col or '#dba63a'))
            else:q.set_source_rgba(1,1,1,1) if gold else (q.set_operator(cr.OPERATOR_DEST_OUT),q.set_source_rgba(0,0,0,1))
            if line:q.set_line_width(line);q.set_line_cap(cr.LINE_CAP_ROUND);q.set_line_join(cr.LINE_JOIN_ROUND);q.stroke()
            else:q.fill()
            q.restore()
    def rect(s,x,y,w,h,col,gold=False):s.draw(lambda q:q.rectangle(x,y,w,h),col,gold)
    def hem(s,y,h,col,gold=False):s.rect(0,y,s.C,h,col,gold)
    def grid(s,nx,dy,f,y0=0,y1=None,half=True,skip=None):
        w=s.C/nx;j=0;y=y0+dy/2
        while y<(y1 or s.H):
            for i in range(-1,nx+1):
                x=(i+.5+(.5 if half and j%2 else 0))*w
                if not skip or not skip(x,y):f(x,y,i,j)
            y+=dy;j+=1
    def at(s,x,y,r=0,k=1):
        def t(p):
            def g(q):q.translate(x,y);q.rotate(r);q.scale(k,k);p(q)
            return g
        return t
def disc(r):return lambda q:q.arc(0,0,r,0,7)
def petals(n,r,w,off=0):
    def f(q):
        for i in range(n):
            q.save();q.rotate(i/n*2*math.pi+off);q.move_to(0,0);q.curve_to(w,-r*.35,w*.9,-r*.95,0,-r);q.curve_to(-w*.9,-r*.95,-w,-r*.35,0,0);q.close_path();q.restore()
    return f
def leaf(l,w):
    def f(q):q.move_to(0,0);q.curve_to(w,-l*.3,w*.6,-l*.8,0,-l);q.curve_to(-w*.6,-l*.8,-w,-l*.3,0,0);q.close_path()
    return f
def poly(P):
    def f(q):
        q.move_to(*P[0]);[q.line_to(*p) for p in P[1:]];q.close_path()
    return f
def flower(b,x,y,k,c1,c2,c3,gold=False,n=6,rot=0,leaves=None):
    t=b.at(x,y,rot,k)
    if leaves:
        for a in(.9,2.6,4.4):b.draw(b.at(x,y,rot+a,k)(leaf(1.75,.38)),leaves)
    b.draw(t(petals(n,1,.52)),c1,gold);b.draw(t(petals(n,.62,.3,math.pi/n)),c2,gold);b.draw(t(disc(.22)),c3,gold)
def sprig(b,x,y,k,gold=True,col='#d9a53a'):
    t=b.at(x,y,0,k);b.draw(t(petals(5,.55,.26)),col,gold);b.draw(b.at(x,y,0,k)(disc(.14)),'#fff2cf')
    b.draw(t(lambda q:(q.move_to(0,.5),q.curve_to(.1,.9,-.15,1.2,0,1.6))),col,gold,line=.07)
    for s in(-1,1):
        for yy in(.95,1.3):
            b.draw((lambda s,yy:lambda q:(q.translate(x,y),q.scale(k,k),q.translate(0,yy),q.rotate(s*1.0),leaf(.5,.14)(q)))(s,yy),col,gold)
def meander(b,y,h,col,bg=None,gold=False,n=None):
    if bg:b.hem(y,h,bg)
    n=n or int(b.C/(h*1.05));w=b.C/n;l=h*.11;m=h*.14;H=h-2*m
    for i in range(n):
        x=i*w;P=[(0,H),(0,0),(.8*w,0),(.8*w,.75*H),(.32*w,.75*H),(.32*w,.4*H),(.55*w,.4*H)]
        b.draw(lambda q,x=x:([ (q.move_to if k==0 else q.line_to)(x+p[0]+l/2,y+m+p[1]) for k,p in enumerate(P)]),col,gold,line=l)
        b.draw(lambda q,x=x:(q.move_to(x+l/2,y+m+H),q.line_to(x+w+l/2,y+m+H)),col,gold,line=l)
def scroll(b,y,h,col,gold=True,n=None):
    n=n or int(b.C/(h*1.5));w=b.C/n
    for i in range(n):
        x=i*w;s=1 if i%2 else -1
        b.draw(lambda q:(q.move_to(x,y+h/2),q.curve_to(x+w*.25,y+h/2-s*h*.55,x+w*.75,y+h/2-s*h*.55,x+w,y+h/2)),col,gold,line=h*.07)
        b.draw(b.at(x+w*.5,y+h/2+s*h*.02,0,h*.27)(petals(5,1,.45)),col,gold);b.draw(b.at(x+w*.05,y+h/2,s*.8,h*.4)(leaf(1,.3)),col,gold);b.draw(b.at(x+w*.05,y+h/2,s*.8+3.14,h*.4)(leaf(1,.3)),col,gold)
def border(b,deg,wd,col,gold=False,edge=None):# strips beside a front opening at +-deg
    for s in(-1,1):
        x=b.C*(.5+s*deg/360);b.rect(min(x,x+s*wd),0,wd,b.H,col,gold)
        if edge:b.rect(min(x+s*wd,x+s*(wd+.12)),0,.12,b.H,edge,True)
rn=random.Random(5)
# ---------- each fighter
def aman(b):
    b.fill('#efe4cc');ro=11;dy=(b.H-.55)/ro;n=34;w=b.C/n
    for j in range(ro+1)[::-1]:
        y=j*dy-.25;c=['#a8261f','#1b7f7c','#e8d9b5'][j%3]
        for i in range(-1,n+1):
            x=(i+.5*(j%2))*w+w/2
            def fe(k,l):return lambda q:(q.translate(x,y),q.move_to(-w*.5*k,0),q.line_to(-w*.5*k,l*.55),q.curve_to(-w*.5*k,l,w*.5*k,l,w*.5*k,l*.55),q.line_to(w*.5*k,0),q.close_path())
            b.draw(fe(1,dy*1.5),'#8c7a58');b.draw(fe(.9,dy*1.44),'#f3e9d2');b.draw(lambda q:(fe(.9,dy*1.44)(q),),'#f3e9d2')
            b.draw(lambda q:(q.translate(x,y+dy*.86),q.move_to(-w*.44,0),q.curve_to(-w*.44,dy*.55,w*.44,dy*.55,w*.44,0),q.curve_to(w*.2,dy*.16,-w*.2,dy*.16,-w*.44,0)),c)
            b.draw(lambda q:(q.move_to(x,y),q.line_to(x,y+dy*1.3)),'#a08d68',line=.025)
    b.hem(b.H-.62,.62,'#d9a23a',True);b.hem(b.H-.5,.1,'#8f1f1b');b.hem(b.H-.2,.1,'#1b6f6c')
def tartan(b,big=1):
    b.fill('#1c5a34');n=max(8,round(b.C/1.55));w=b.C/n
    c=b.c
    def stripe(vert,p,wd,col,a):
        c.set_source_rgba(*hx(col),a);c.rectangle(*((p,0,wd,b.H) if vert else (0,p,b.C,wd)));c.fill()
    for v in(1,0):
        for i in range(n if v else int(b.H/w)+2):
            p=i*w;[stripe(v,p+o*w,z*w,col,a) for o,z,col,a in((0,.36,'#0b2f1e',.55),(.60,.05,'#d8a62c',.8),(.70,.05,'#d8a62c',.8),(.17,.035,'#b3261e',.85),(.88,.03,'#e9dfc0',.55))]
def cath_front(b):
    b.fill('#f3ead8');b.grid(20,1.35,lambda x,y,i,j:sprig(b,x,y-.25,.34),0,b.H-1.9);H=b.H;b.hem(H-1.75,.1,'#d9a53a',True);scroll(b,H-1.6,1.0,'#d9a53a');b.hem(H-.55,.1,'#d9a53a',True);b.hem(H-.36,.36,'#d9a53a',True)
def crownm(b,x,y,k,col='#dca83c'):
    b.draw(b.at(x,y,0,k)(poly([(-.6,.35),(-.75,-.3),(-.35,.02),(0,-.55),(.35,.02),(.75,-.3),(.6,.35)])),col,True);b.draw(b.at(x,y,0,k)(lambda q:q.rectangle(-.6,.42,1.2,.14)),col,True)
    for p in((-.75,-.38),(0,-.65),(.75,-.38)):b.draw(b.at(x+p[0]*k,y+p[1]*k,0,k)(disc(.1)),col,True)
def cath_mantle(b):
    b.fill('#8f1428');b.grid(16,1.5,lambda x,y,i,j:(crownm(b,x,y,.4) if (i+j)%2 else b.draw(b.at(x,y,0,.42)(petals(4,1,.4)),'#dca83c',True)),.2,b.H-1.2);H=b.H
    def erm(x,y):b.draw(b.at(x,y,0,.2)(lambda q:(leaf(1.2,.35)(q),)),'#1a1412')
    border(b,45,1.35,'#f3ede2',edge='#d9a53a');b.hem(H-1.1,1.1,'#f3ede2');b.hem(H-1.2,.12,'#d9a53a',True)
    for s in(-1,1):
        for k in range(int(H/.7)):
            for q in(.38,.95):erm(b.C*(.5+s*45/360)+s*q,.35+k*.7+(.35 if q>.5 else 0))
    b.grid(40,.55,lambda x,y,i,j:erm(x,y+.12),H-1.08,H-.02,skip=lambda x,y:abs(x/b.C-.5)<45/360)
def cath_top(b):b.fill('#f3ead8');b.grid(16,1.05,lambda x,y,i,j:sprig(b,x,y-.2,.28))
def lattice(b,col,bg,dx,dy,pearl='#fffaf0',gem='#a3182c'):
    b.fill(bg);n=round(b.C/dx);w=b.C/n
    def f(x,y,i,j):
        b.draw(lambda q:(q.move_to(x,y-dy),q.line_to(x+w/2,y),q.line_to(x,y+dy),q.line_to(x-w/2,y),q.close_path()),col,True,line=.07);
        b.draw(b.at(x,y,0,.2)(petals(6,1.2,.5)),col,True);b.draw(b.at(x,y,0,.085)(disc(1)),gem);b.draw(b.at(x,y-dy,0,.1)(disc(1)),'#c9b98f');b.draw(b.at(x-.015,y-dy-.015,0,.082)(disc(1)),pearl)
    b.grid(n,dy,f)
def eliz_front(b):lattice(b,'#d6a137','#f5ecd9',1.3,1.1);H=b.H;b.hem(H-.9,.9,'#d6a137',True);b.hem(H-.8,.06,'#8a1428');b.hem(H-.16,.06,'#8a1428');n=60;[b.draw(b.at((i+.5)*b.C/n,H-.45,0,.15)(disc(1)),'#fffaf0') for i in range(n)]
def eliz_mantle(b):b.fill('#7d1428');H=b.H;b.grid(18,1.6,lambda x,y,i,j:b.draw(b.at(x,y,0,.4)(petals(4,1,.35,math.pi/4)),'#9d2438'));border(b,33,.95,'#d6a137',True,'#5f0f1e');b.hem(H-.7,.7,'#d6a137',True)
def frid_skirt(b):
    b.fill('#15553f');H=b.H
    def f(x,y,i,j):
        k=.62+.18*((i*7+j*3)%3)/2;c=[('#d62f4a','#f6b3a5','#f2c230'),('#ef8a2c','#ffd98a','#a3182c'),('#f3e8dc','#f2a3b3','#e0a020')][(i+j*2)%3];flower(b,x+.2*math.sin(i*5+j),y+.15*math.cos(i*3),k,*c,leaves='#4f9a4e',rot=(i*1.3+j)%6)
    b.grid(9,1.75,f,.3,H-2.1)
    b.grid(18,.9,lambda x,y,i,j:b.draw(b.at(x,y,0,.09)(disc(1)),'#f2c230'),.2,H-2.2)
    b.hem(H-1.95,.28,'#d62f4a');b.hem(H-1.67,.2,'#f2c230');n=44;[b.draw(b.at((i+.5)*b.C/n,H-1.57,0,.075)(disc(1)),'#15553f') for i in range(n)];b.hem(H-1.47,.2,'#d62f4a')
    b.hem(H-1.27,1.27,'#f6f0e4');n=52;w=b.C/n
    for i in range(n):
        x=(i+.5)*w;b.draw(b.at(x,H-.35,0,1)(lambda q:q.arc(0,0,w*.44,0,7)),'#ddd2bd',line=.035);b.draw(b.at(x,H-.35,0,.13)(petals(6,1,.4)),'#cdbfa5');b.draw(lambda q:(q.move_to(x,H-1.25),q.line_to(x,H-.7)),'#ddd2bd',line=.03)
def frid_top(b):
    b.fill('#a3142c');n=26;w=b.C/n
    for yy in(.25,b.H-1.0):
        b.hem(yy,.62,'#1f7a55')
        for i in range(n):b.draw(b.at((i+.5)*w,yy+.31,0,1)(poly([(-w*.4,0),(0,-.25),(w*.4,0),(0,.25)])),'#f2c230' if i%2 else '#f6efe2');b.draw(b.at((i+.5)*w,yy+.31,0,.07)(disc(1)),'#d62f4a')
    for s in(-1,1):b.rect(b.C/2+s*.62-.17,0,.34,b.H,'#f2c230')
    for k in range(int(b.H/.5)):
        for s in(-1,1):b.draw(b.at(b.C/2+s*.62,.25+k*.5,0,1)(poly([(-.14,0),(0,-.2),(.14,0),(0,.2)])),'#1f4fa0')
def mans_robe(b):
    b.fill('#f5ecda');H=b.H;h=1.7;b.hem(H-h,h,'#1d4687');b.hem(H-h,.16,'#dba63a',True);b.hem(H-.2,.2,'#dba63a',True);n=30;w=b.C/n
    for i in range(n):
        x=(i+.5)*w;y=H-h/2
        b.draw(b.at(x,y,0,1)(poly([(-w*.48,0),(0,-.56),(w*.48,0),(0,.56)])),'#dba63a',True);b.draw(b.at(x,y,0,1)(poly([(-w*.3,0),(0,-.35),(w*.3,0),(0,.35)])),'#1d4687');b.draw(b.at(x,y,0,1)(poly([(-w*.13,0),(0,-.15),(w*.13,0),(0,.15)])),'#dba63a',True)
        for s in(-1,1):b.draw(b.at(x+w/2,y+s*.4,0,1)(poly([(-w*.2,s*.22),(w*.2,s*.22),(0,-s*.12)])),'#dba63a',True)
def mans_top(b):
    b.fill('#f5ecda');C=b.C/2;b.rect(C-.78,0,1.56,b.H,'#1d4687')
    for s in(-1,1):b.rect(C+s*.78-.06,0,.12,b.H,'#dba63a',True)
    k=0
    while k*.92<b.H:
        y=.46+k*.92;b.draw(b.at(C,y,0,1)(poly([(-.66,0),(0,-.42),(.66,0),(0,.42)])),'#dba63a',True);b.draw(b.at(C,y,0,1)(poly([(-.42,0),(0,-.26),(.42,0),(0,.26)])),'#1d4687');b.draw(b.at(C,y,0,.13)(disc(1)),'#dba63a',True)
        for s in(-1,1):b.draw(b.at(C+s*.6,y+.46,0,.09)(disc(1)),'#dba63a',True)
        k+=1
def kente(b):
    b.fill('#15120f');n=round(b.C/1.15);w=b.C/n;h=.62;col=['#e2a62a','#a51f1e','#1d6b48','#c8651d']
    for i in range(n):
        for j in range(int(b.H/h)+1):
            x=i*w;y=j*h;c=col[(i*3+j)%4];c2=col[(i*3+j+1)%4]
            if (i+j)%2:
                for k in range(4):b.rect(x+.05*w,y+k*h/4+.01,w*.9,h/8,c if k%2 else c2)
            else:
                b.rect(x+.05*w,y+.03,w*.9,h-.06,c);m=(i+j*3)%3
                if m==0:[b.rect(x+w*(.14+.3*q),y+.1+(q%2)*.18,w*.14,h*.3,'#15120f') for q in range(3)]
                elif m==1:b.draw(b.at(x+w/2,y+h/2,0,1)(poly([(-w*.32,0),(0,-h*.36),(w*.32,0),(0,h*.36)])),'#15120f');b.draw(b.at(x+w/2,y+h/2,0,1)(poly([(-w*.16,0),(0,-h*.18),(w*.16,0),(0,h*.18)])),c2)
                else:[b.rect(x+w*(.12+.2*q),y+h*(.12+.18*q),w*.2,h*.18,'#15120f') for q in range(4)]
        b.rect(i*w-.025,0,.05,b.H,'#15120f')
def alex_top(b):
    b.fill('#f1e8d6');H=b.H;meander(b,H-1.75,.62,'#8c1c2c','#f1e8d6');b.hem(H-1.86,.09,'#d6a137',True);b.hem(H-1.1,.09,'#d6a137',True);C=b.C/2
    def star(q):
        for i in range(16):
            q.save();q.rotate(i*math.pi/8);q.move_to(-.13,-.24);q.line_to(0,-1. if i%2==0 else -.72);q.line_to(.13,-.24);q.close_path();q.restore()
    b.draw(b.at(C,H-2.75,0,.62)(star),'#d6a137',True);b.draw(b.at(C,H-2.75,0,.14)(disc(1)),'#d6a137',True);b.hem(H-.5,.09,'#d6a137',True)
def braid(b,xs,step=0):
    for x in xs:b.rect(x-.09,0,.18,b.H,'#c9973a',True);b.rect(x-.02,0,.04,b.H,'#7a5418')
def shak_body(b):
    b.fill('#4a1630');C=b.C;n=14;xs=[(i+.5)*C/n for i in range(n)];braid(b,xs)
    for i in range(n):
        for k in range(int(b.H/.62)+1):b.draw(b.at(i*C/n+(C/n)*0,.31+k*.62,.5 if k%2 else -.5,1)(lambda q:(q.save(),q.scale(.05,.17),q.arc(0,0,1,0,7),q.restore())),'#c78a8f')
def shak_skirt(b):
    b.fill('#4a1630');n=16;braid(b,[(i+.5)*b.C/n for i in range(n)]);b.hem(b.H-.26,.2,'#c9973a',True)
def peony(b,x,y,k,i):flower(b,x,y,k,*[('#b3202a','#e8848a','#f6e4b0'),('#f7f0e2','#f0c0b8','#c8902a')][i%2],n=7,leaves='#3f7a58',rot=i)
def cloud(b,x,y,k):
    for dx,r in((-.55,.3),(0,.42),(.55,.3)):b.draw(b.at(x+dx*k,y,0,k)(disc(r)),'#fbf3df')
    b.draw(b.at(x,y+.2*k,0,k)(lambda q:q.rectangle(-.85,-.05,1.7,.16)),'#fbf3df')
    for dx in(-.55,0,.55):b.draw(b.at(x+dx*k,y,0,k)(lambda q:q.arc(0,0,.17,-2.6,2.6)),'#c48f2c',line=.06)
def wu_robe(b):
    b.fill('#d9a531');H=b.H;b.grid(9,1.7,lambda x,y,i,j:(peony(b,x,y,.55,i+j) if (i+j)%3 else cloud(b,x,y,.6)),.1,H-.6);border(b,30.5,.7,'#8c1420',edge='#f0d080');b.hem(H-.75,.75,'#8c1420');n=40;[b.draw(b.at((i+.5)*b.C/n,H-.38,0,.2)(petals(4,1,.42)),'#e8bc4a',True) for i in range(n)]
def wu_top(b):b.fill('#d9a531');b.grid(9,1.2,lambda x,y,i,j:(peony(b,x,y,.36,i+j) if (i+j)%3 else cloud(b,x,y,.4)))
def sun_plate(b):
    b.fill('#241612');n=46;w=b.C/n;h=.52
    for j in range(int(b.H/h)+1):
        for i in range(n):
            x=i*w;y=j*h;b.rect(x+.02,y+.03,w-.04,h-.05,'#6d241f' if (j%2) else '#5c1d19');b.rect(x+.02,y+.03,w-.04,.05,'#9a4038');b.rect(x+w*.3,y+h*.42,w*.4,.06,'#d6b05a');b.rect(x+w*.3,y+h*.66,w*.4,.06,'#d6b05a')
    b.hem(b.H-.2,.2,'#caa040',True)
def tomo_plate(b):
    b.fill('#1a1214');n=60;w=b.C/n;h=.6;cs=['#a81e2c','#f0e6d4','#a81e2c','#5a3a8a']
    for j in range(int(b.H/h)+1):
        y=j*h;b.hem(y,h,'#151012');b.hem(y+h-.09,.07,'#c79c3e',True)
        for i in range(n):b.rect(i*w+w*.18,y+.05,w*.64,h-.2,cs[j%4]);b.rect(i*w+w*.18,y+h*.35,w*.64,.03,'#1a1214')
def cleo_skirt(b):
    b.fill('#f6efdf');H=b.H;b.hem(H-1.0,1.0,'#d9a53a',True);n=64;w=b.C/n
    for i in range(n):b.draw(b.at((i+.5)*w,H-.18,0,1)(leaf(.64,w*.36)),['#1b5f9c','#a3202a','#1a8a7c'][i%3]);b.draw(b.at((i+1)*w,H-.72,0,.07)(disc(1)),'#a3202a')
def tubm_plaid(b):
    b.fill('#5c1a1c');n=26;w=b.C/n;c=b.c
    for v in(1,0):
        for i in range(n if v else int(b.H/w)+2):
            for o,z,col,a in((0,.3,'#1c1412',.5),(.55,.07,'#c9a36a',.45),(.75,.05,'#1c1412',.6)):c.set_source_rgba(*hx(col),a);c.rectangle(*((i*w+o*w,0,z*w,b.H) if v else (0,i*w+o*w,b.C,z*w)));c.fill()
S={# fighter: [(pieces outside, pieces inside (plain), painter, height)]
'aman':[([(6558,14876)],[(14877,23195)],aman,900)],
'boud':[([(12442,20760)],[(20761,29079)],tartan,768),([(8363,12441),(2484,5408)],[],tartan,900)],
'cath':[([(12093,22900)],[(22901,33708)],cath_front,780),([(33709,41816)],[(41817,49924)],cath_mantle,780),([(7846,12092)],[],cath_top,400)],
'eliz':[([(9650,20426)],[(20427,31203)],eliz_front,900),([(31204,40237)],[(40238,49271)],eliz_mantle,900)],
'frid':[([(11739,22740)],[(22741,33742)],frid_skirt,1100),([(7867,11738)],[],frid_top,512)],
'mans':[([(8649,19468)],[(19469,30288)],mans_robe,1000),([(3452,6984)],[],mans_top,640)],
'nzin':[([(5679,15833)],[(15834,25988)],kente,1000),([(2484,5678)],[],kente,600)],
'alex':[([(4618,8028)],[],alex_top,768)],
'shak':[([(7764,13143)],[],shak_body,640),([(13144,18921)],[(18922,24699)],shak_skirt,512)],
'wuze':[([(36740,46262)],[(46263,55785)],wu_robe,1000),([(7857,11257)],[],wu_top,600)],
'sunt':[([(34732,39561)],[(39562,44391)],sun_plate,512)],
'tomo':[([(18364,22233)],[(22234,26103)],tomo_plate,512)],
'tubm':[([(13064,23895)],[(23896,34727)],tubm_plaid,900)],
'cleo':[([(5879,15647)],[(15648,25416)],cleo_skirt,1000)],
}
def run(i,src='raw_keep3'):
    h,d=load(f'/home/claude/gd/{src}/{i}.bin');a=arr(d);T=[];G=[];pr=[];y=0
    for k,(o,inn,f,ht) in enumerate(S[i]):
        m=np.zeros(len(a['cp']),bool)
        for s,e in o:m[s:e+1]=1
        p=a['cp'][m];core=p[np.abs(p[:,0])<3.4+9*(p[:,1].max()<4)];y0,y1=float(p[:,1].min()-.03),float(p[:,1].max()+.03);b=Band(y0,y1,float(np.hypot(core[:,0],core[:,2]).mean()),ht);f(b)
        A=np.ndarray((ht,W_,4),np.uint8,np.frombuffer(b.im,np.uint8).data if 0 else bytes(b.im.get_data()));g=np.ndarray((ht,W_,4),np.uint8,bytes(b.gold.get_data()))[...,3];rgb=A[...,[2,1,0]]
        q=np.concatenate([rgb,(255-(g.astype(int)*200//255))[...,None].astype('u1')],2);q=np.concatenate([q[:1].repeat(PAD,0),q,q[-1:].repeat(PAD,0)]);T.append(q);pr.append([y0,y1,y+PAD,y+PAD+ht]);y+=ht+2*PAD
        base=rgb.reshape(-1,3).mean(0)/255
        a['cc'][m,:3]=1;a['c2'][m,1]=k+1
        for s,e in inn:a['cc'][s:e+1,:3]=base*.6
    H=1
    while H<y:H*=2
    im=np.concatenate(T+[T[-1][-1:].repeat(H-y,0)] if H>y else T);Image.fromarray(im,'RGBA').save(f'/home/claude/gd/game/pats/{i}.webp',quality=90,method=4,exact=True)
    h['pt']=[[p[0],p[1],p[2]/H,p[3]/H] for p in pr];save(f'/home/claude/gd/raw/{i}.bin',h,d,a);return i,H,[round(x,3) for x in pr[0]]
if __name__=='__main__':
    os.makedirs('/home/claude/gd/raw_keep3',exist_ok=True);import shutil
    for i in sys.argv[1:] or S:
        if not os.path.exists(f'/home/claude/gd/raw_keep3/{i}.bin'):shutil.copy(f'/home/claude/gd/raw/{i}.bin',f'/home/claude/gd/raw_keep3/{i}.bin')
        print(run(i))
