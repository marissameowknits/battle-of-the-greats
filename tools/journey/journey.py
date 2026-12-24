import json,numpy as np
from map import XY,W,H
old=json.load(open('/home/claude/gd/game/data/adventure.json'));AR={a['who']:a for c in old['ch'] for a in c['areas']}
G=json.load(open('/home/claude/gd/game/data/game.json'));R={r['id']:r for r in G['roster']}
Q={who:a['ask'] for who,a in AR.items() if a.get('ask')}
def n(id,t,name,ll,st,to=(),who='',sub='',**k):return dict(id=id,t=t,name=name,ll=ll,st=st,to=list(to),who=who,sub=sub,**k)
E=[
dict(id='bronze',name='Bronze and Marble',years='1279 to 323 BC',sub='You land in the sand, a very long way from home.',nodes=[
 n('a1','f','Camp at Kadesh',(37,33.5),'nile',('a2','a3'),'rame','1274 BC',w=1),
 n('a2','r','The caravan road',(44,28),'mali',('a5',),sub='Ride a camel out of the desert',m='camel'),
 n('a3','v','The tomb store',(25,30),'nile',('a4','a6'),sub='Smash the crates before the guards come back'),
 n('a4','q','The oracle at Delphi',(20.5,40.5),'temple',('a7',),sub='One question. One answer.',ask=['Ramesses signed one of the oldest peace treaties that still survives. Who with?',['The Hittites','The Romans','The Persians'],0]),
 n('a5','f','The bamboo pass',(119,32),'karst',('a8',),'sunt','About 500 BC',w=2),
 n('a6','m','Harbor market',(27,34.5),'mali',('a8','a7'),sub='Spend your coins'),
 n('a7','f','The school in Athens',(24,37),'temple',('a8',),'aris','335 BC',w=2),
 n('a8','f','Alexander’s camp',(45,32.5),'temple',(),'alex','331 BC',w=2,boss=1)]),
dict(id='rome',name='Rome',years='73 BC to 68 AD',sub='One city wants the whole world. The world has opinions.',nodes=[
 n('b1','f','The slope of Vesuvius',(16,40),'arena',('b2','b3'),'spar','73 BC',w=1),
 n('b2','f','The Rubicon',(9,46),'arena',('b4','b8'),'caes','49 BC',w=2),
 n('b3','f','Palace on the Nile',(30,31),'nile',('b5','b6'),'cleo','48 BC',w=2),
 n('b4','r','The great circus',(3,41),'arena',('b9',),sub='Race the track on horseback',m='horse'),
 n('b5','v','Grain ships of Ostia',(23,36.5),'ship',('b7',),sub='Break open the cargo'),
 n('b6','f','War on the Nile',(33.7,17),'nile',('b7',),'aman','24 BC',w=2),
 n('b7','m','Market in the forum',(20,43),'mali',('b9','b10'),sub='Spend your coins'),
 n('b8','f','The burning of Londinium',(0,52),'moor',('b9',),'boud','60 AD',w=2),
 n('b9','e','The great fire',(8,38.5),'arena',('b10',),sub='64 AD. Outrun it.'),
 n('b10','f','Nero’s stage',(13,42.5),'arena',(),'nero','68 AD',w=3,boss=1)]),
dict(id='crowns',name='Crowns and Blades',years='690 to 1431',sub='The roads get longer, and the armor gets heavier.',nodes=[
 n('c1','f','The gold road',(-3,16.8),'mali',('c2','c3'),'mans','1324',w=1),
 n('c2','v','Salt and gold',(10,26),'mali',('c4','c5'),sub='Break open the caravan’s crates'),
 n('c3','f','The walls of Orléans',(1.9,48),'castle',('c5',),'joan','1429',w=2),
 n('c4','q','The House of Wisdom',(44.4,33.3),'patio',('c6',),sub='Baghdad’s great library',ask=['How old was Joan of Arc when she led soldiers at Orléans?',['17','25','31'],0]),
 n('c5','m','Bazaar in Samarkand',(62,41),'mali',('c6','c7'),sub='Spend your coins'),
 n('c6','e','The mountain pass',(86,31),'karst',('c8','c9'),sub='Something big is rolling down behind you'),
 n('c7','r','The silk road',(88,45),'plain',('c8','c9'),sub='Ride one of the wild horses',m='stallion'),
 n('c8','f','Under the cherry trees',(137,36),'bloom',('c9',),'tomo','1184',w=2),
 n('c9','f','The empress',(112,35),'karst',(),'wuze','690',w=3,boss=1)]),
dict(id='sails',name='Sails and Stages',years='1500 to 1718',sub='Ink, gunpowder and salt water.',nodes=[
 n('d1','f','The inventor’s yard',(11,44),'patio',('d2','d3'),'leon','1500',w=1),
 n('d2','q','The mirror notebook',(20,48),'lab',('d4','d5'),sub='Someone wrote this backwards',ask=['How did Leonardo write most of his notebooks?',['Right to left','Upside down','In numbers'],0]),
 n('d3','m','Lisbon docks',(-9,38.7),'mali',('d4','d10'),sub='Spend your coins'),
 n('d4','f','The camp at Tilbury',(4,53),'castle',('d6',),'eliz','1588',w=2),
 n('d5','f','The candlelit stage',(-7,51),'stage',('d6','d7'),'shak','1600',w=2),
 n('d6','r','The field at Naseby',(-6,57.5),'moor',('d8',),sub='Gallop through the smoke',m='horse'),
 n('d7','f','Falling apples',(12,56),'castle',('d8',),'newt','1666',w=2),
 n('d8','f','The Long Parliament',(-13,54),'hall',('d9','d11'),'crom','1653',w=2),
 n('d9','v','The treasure ship',(-45,30),'ship',('d11',),sub='It’s sinking. Take what you can.'),
 n('d10','f','Court of Ndongo',(16,-9),'court',('d11',),'nzin','1622',w=2),
 n('d11','f','Queen Anne’s Revenge',(-74,33),'ship',(),'blac','1718',w=3,boss=1)]),
dict(id='revolt',name='Revolutions',years='1760 to 1865',sub='Everyone wants to be free. Not everyone means everybody.',nodes=[
 n('e1','f','Crossing in the ice',(-73,41),'snow',('e2','e3'),'wash','1776',w=1),
 n('e2','v','The tea ships',(-66,44),'ship',('e4','e5'),sub='Boston harbor. You know what to do.'),
 n('e3','f','The library at Monticello',(-80,37),'hall',('e5','e6'),'jeff','1776',w=2),
 n('e4','f','The winter palace',(30.3,60),'hall',('e7',),'cath','1770',w=2),
 n('e5','f','Saint-Domingue',(-72,19.7),'castle',('e7','e8'),'tous','1791',w=2),
 n('e6','r','The midnight ride',(-76,46.5),'night',('e8',),sub='No lanterns. Just hooves.',m='horse'),
 n('e7','f','Beethoven’s last concert',(17,48.2),'stage',('e14',),'beet','1824',w=2),
 n('e8','m','French market',(-91,29),'mali',('e9','e10'),sub='New Orleans. Spend your coins.'),
 n('e9','f','Vicksburg',(-97,36),'plain',('e12',),'gran','1863',w=2),
 n('e10','e','The runaway train',(-88,34),'plain',('e11',),sub='It’s on your track',m='train'),
 n('e11','f','The North Star office',(-84,44),'night',('e12','e13'),'doug','1847',w=2),
 n('e12','f','The house divided',(-91,41),'plain',('e14',),'linc','1858',w=2),
 n('e13','f','The first program',(-3,52),'lab',('e14',),'adal','1843',w=2),
 n('e14','f','Napoleon’s guns',(3,47.5),'castle',(),'napo','1812',w=3,boss=1)]),
dict(id='modern',name='The 1900s',years='1901 to 1953',sub='Electric light, loud radios, and the last door.',nodes=[
 n('f1','f','The badlands',(-97,46),'plain',('f2','f3','f12'),'tedd','1901',w=1),
 n('f12','f','The great dam',(-114,36),'plain',('f4','f5'),'fdro','1935',w=2),
 n('f2','r','Bull moose run',(-88,50),'snow',('f4',),sub='Yes, a moose.',m='moose'),
 n('f3','f','The blue house',(-97,21),'patio',('f4','f5'),'frid','1940',w=2),
 n('f4','f','The coil room',(-74,41),'lab',('f6','f7'),'tesl','1901',w=2),
 n('f5','m','Night market',(-80,28),'mali',('f7',),sub='Spend your coins'),
 n('f6','f','The shed on rue Lhomond',(2,48),'lab',('f8','f9'),'curi','1902',w=2),
 n('f7','f','The beaches',(-3,51.5),'castle',('f8','f9'),'ikee','1944',w=2),
 n('f8','q','The prize hall',(18,59.5),'hall',('f11',),sub='Stockholm',ask=['Marie Curie won Nobel Prizes in which two sciences?',['Physics and chemistry','Chemistry and medicine','Physics and biology'],0]),
 n('f9','f','The balcony',(13,42),'arena',('f10','f11'),'muss','1936',w=2),
 n('f10','e','The night express',(25,50),'snow',('f11',),sub='It is not going to stop',m='late'),
 n('f11','f','The winter that wouldn’t end',(39,56),'snow',(),'stal','1942',w=4,boss=1)]),
dict(id='cold',name='The Cold War',years='1957 to 1989',sub='Two giants, one wall, and a very long phone call.',nodes=[
 n('h1','f','The president’s desk',(-77,39),'hall',('h2','h3'),'kenn','1961',w=1),
 n('h2','f','Havana',(-82,20),'patio',('h5','h6'),'cast','1962',w=2),
 n('h3','f','The ranch',(-104,30),'plain',('h4','h7'),'lbjo','1965',w=2),
 n('h4','r','Round up',(-112,44),'plain',('h8',),sub='The longhorns got out',m='stallion'),
 n('h5','m','Duty free',(-58,32),'mali',('h9','h10'),sub='Spend your coins'),
 n('h6','f','Tranquility Base',(-52,6),'moon',('h9','h10'),'arms','1969',w=1),
 n('h7','f','The campaign office',(-74,49),'hall',('h11',),'chis','1972',w=2),
 n('h8','f','The tape room',(-90,54),'hall',('h11',),'nixo','1974',w=2),
 n('h9','f','Kampala',(32.6,0.3),'court',('h14',),'amin','1976',w=2),
 n('h10','f','Tripoli',(13,31),'mali',('h14','h15'),'gadd','1986',w=2),
 n('h11','q','The garden party',(-28,58),'castle',('h12','h13'),sub='Everyone is being very polite',ask=['What did Neil Armstrong say had landed?',['The Eagle','The Falcon','The Raven'],0]),
 n('h12','f','The palace garden',(-10,60),'castle',('h15',),'qeii','1977',w=2),
 n('h13','f','Number Ten',(-9,48),'hall',('h15',),'that','1982',w=2),
 n('h14','e','The border run',(24,36),'snow',('h17',),sub='That is a tank',m='tankm'),
 n('h15','f','The speech',(8,52),'berl',('h16',),'reag','1987',w=2),
 n('h16','f','The night it opened',(37,56),'berl',('h17',),'gorb','1989',w=2),
 n('h17','f','The last balcony',(28,46),'snow',(),'ceau','1989',w=4,boss=1)]),
dict(id='home',name='The Museum',years='Outside of time',sub='You came back stronger. He didn’t expect that.',nodes=[
 n('g1','f','The last pedestal',(-30,40),'museum',(),'cura','Finish it',w=3,boss=1)])]
QZ={'a5':'sunt','a7':'aris','b3':'cleo','b8':'boud','c1':'mans','c8':'tomo','d5':'shak','d10':'nzin','d11':'blac','e1':'wash','e12':'linc','e11':'doug','f4':'tesl','f3':'frid'}
CH={w:AR[w]['choice'] for w in('nero','napo','stal','cura')}
CH['muss']=dict(q='Mussolini is still talking. The stone has reached his chest, and he hasn’t noticed.',ask=['Free him','Leave him in stone'])
CH['ceau']=dict(q='Ceaușescu is still waving at a crowd that left hours ago. The stone is up to his collar.',ask=['Free him','Leave him in stone'])
for w in CH:CH[w]={k:v for k,v in CH[w].items() if k in('q','ask')}
# the first thing each one says when you walk up
SAY={}
for w in R:
    if w in AR:
        m=[x['t'] for x in AR[w]['meet'] if x['w']!='me'];SAY[w]=m[0]
    else:SAY[w]=R[w]['q'][0][0]
SAY['cura']='You walked all the way back. Nobody has ever wanted to come back.'
END=old['end'];END['free0']=END['free0'].replace('Three pedestals','Five pedestals').replace('for those three','for those five');END['free3']=END['free3'].replace('those three','those five');END['leave0']=END['leave0'].replace('three tyrants','five tyrants')
WP=[dict(id='khop',name='Khopesh',era=0,cost=0,d=1.10,r=8,fx='',t='Egypt’s curved bronze sword.',up='Hits 10% harder.'),
 dict(id='spear',name='Bronze spear',era=0,cost=90,d=1.05,r=34,fx='',t='The weapon most ancient armies actually carried.',up='Much longer reach.'),
 dict(id='glad',name='Gladius',era=1,cost=130,d=1.18,r=8,fx='',t='A Roman soldier’s short sword.',up='Hits 18% harder.'),
 dict(id='trid',name='Trident',era=1,cost=150,d=1.12,r=32,fx='',t='The net fighter’s weapon in the Roman arena.',up='Long reach, harder hits.'),
 dict(id='torch',name='Torch',era=1,cost=170,d=1.08,r=10,fx='burn',t='Lit from the great fire of Rome.',up='Sets people on fire.'),
 dict(id='axe',name='Dane axe',era=2,cost=210,d=1.32,r=18,fx='',t='A two-handed axe from the Viking age.',up='Hits 32% harder.'),
 dict(id='tachi',name='Tachi',era=2,cost=250,d=1.2,r=24,fx='',t='The long curved sword samurai wore on horseback.',up='Hits harder and reaches further.'),
 dict(id='nagi',name='Naginata',era=2,cost=280,d=1.16,r=40,fx='',t='A blade on a pole. Tomoe Gozen’s time knew it well.',up='The longest reach of all.'),
 dict(id='rapi',name='Rapier',era=3,cost=270,d=1.14,r=26,fx='zeal',t='Long, thin, and carried by anyone who wanted to look important.',up='Each hit fills your Super faster.'),
 dict(id='cutl',name='Cutlass',era=3,cost=290,d=1.22,r=12,fx='coin',t='Short enough to swing below deck.',up='Hits harder. Minions drop more coins.'),
 dict(id='mace',name='Flanged mace',era=3,cost=330,d=1.34,r=10,fx='push',t='Made to dent armor.',up='Knocks people far back.'),
 dict(id='toma',name='Tomahawk',era=4,cost=360,d=1.3,r=6,fx='zeal',t='Used by Native nations and soldiers alike in the 1700s.',up='Hits 30% harder and fills your Super faster.'),
 dict(id='sabre',name='Cavalry sabre',era=4,cost=400,d=1.38,r=22,fx='',t='Carried by nearly every army in Napoleon’s time.',up='Hits 38% harder.'),
 dict(id='umbr',name='Umbrella',era=5,cost=440,d=1.2,r=22,fx='heal',t='Edwardian Londoners really were taught to fight with these.',up='Heavy hits heal you a little.'),
 dict(id='shov',name='Trench shovel',era=5,cost=480,d=1.44,r=10,fx='push',t='Soldiers in World War I sharpened the edges.',up='Hits 44% harder and knocks people back.'),
 dict(id='coil',name='Coil staff',era=5,cost=520,d=1.3,r=24,fx='bolt',t='Tesla would like it back when you’re done.',up='Heavy hits call lightning.'),
 dict(id='bat',name='Baseball bat',era=6,cost=560,d=1.5,r=14,fx='push',t='Castro and Eisenhower both loved the game.',up='Hits 50% harder. Home run.'),
 dict(id='guit',name='Electric guitar',era=6,cost=640,d=1.4,r=20,fx='bolt',t='Louder than any speech of the 1980s.',up='Heavy hits call lightning.')]
for e in E:
    N=e['nodes'];P0=np.array([XY(*q['ll']) for q in N]);w0=max(1150.,np.ptp(P0[:,0])*1.28,np.ptp(P0[:,1])*2.35);w0=min(w0,W)
    P=P0.copy();D0=w0*.082
    for _ in range(5000):
        for i in range(len(N)):
            for j in range(i):
                d=P[i]-P[j]+1e-3;L=np.hypot(*d)
                if L<D0:P[i]+=d/L*(D0-L)*.25;P[j]-=d/L*(D0-L)*.25
        P+=(P0-P)*.006;P[:,0]=np.clip(P[:,0],170,W-150);P[:,1]=np.clip(P[:,1],150,1250)
    c=(P.max(0)+P.min(0))/2;w0=max(w0,np.ptp(P[:,0])*1.2,np.ptp(P[:,1])*2.5);e['view']=[round(float(np.clip(c[0]/W,w0/2/W,1-w0/2/W)),4),round(float(c[1]/H),4),round(w0/W,4)]
    for q,p,p0 in zip(N,P,P0):
        q['x']=round(p[0]/W,4);q['y']=round(p[1]/H,4);q['tx']=round(p0[0]/W,4);q['ty']=round(p0[1]/H,4);del q['ll']
        if 0:q['qz']=Q[QZ[q['id']]]
    ids={q['id'] for q in N};assert all(t in ids for q in N for t in q['to'])
who=[q['who'] for e in E for q in e['nodes'] if q['who']];assert len(who)==len(set(who));print(len(who),set(R)-set(who),sum(len(e['nodes']) for e in E))
J=dict(eras=E,choice=CH,say=SAY,end=END,weapons=WP,tyr=['nero','muss','napo','stal','ceau'],start='tubm',pieces=3)
json.dump(J,open('/home/claude/gd/game/data/journey.json','w'),ensure_ascii=False,separators=(',',':'))
import cv2
S=[]
for e in E[:7]:
    im=cv2.imread('map.jpg');D={q['id']:q for q in e['nodes']};x,y,w=e['view'];x0=int((x-w/2)*W);y0=int(y*H-w*W*.28);k=900/(w*W);im=cv2.warpAffine(im,np.array([[k,0,-x0*k],[0,k,-y0*k]]),(900,505));f=lambda q:(int((q['x']*W-x0)*k),int((q['y']*H-y0)*k))
    for q in e['nodes']:
        for t in q['to']:cv2.line(im,f(q),f(D[t]),(30,30,160),2)
    for q in e['nodes']:cv2.circle(im,f(q),29,(40,60,200) if q['t']=='f' else (160,110,30),-1);cv2.putText(im,q['id']+q['t'],(f(q)[0]-20,f(q)[1]+6),0,.6,(255,255,255),1)
    S.append(im)
cv2.imwrite('/tmp/eras.jpg',np.concatenate([np.concatenate(S[i:i+2],1) for i in(0,2,4)],0))
