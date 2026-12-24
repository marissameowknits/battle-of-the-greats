"""adds Ruth Bader Ginsburg to the website and the app. one time only"""
import json,re
A='/home/claude/clash-of-centuries/a/';G='/home/claude/gd/game/'
def ed(p,L):
    s=open(p).read()
    for a,b in L:
        assert a in s,(p,a[:90]);s=s.replace(a,b,1)
    open(p,'w').write(s)
j=lambda x:json.dumps(x,ensure_ascii=False)
R=dict(id='ruth',name='Ruth Bader Ginsburg',who='Supreme Court justice, 1933–2020',st='hall',bg='#4a7a8a',spd=4.0,pow=1.0,sp='Lace collar',su='I dissent',q=[['I dissent!','how she closed some of her opinions'],['Women belong in all places where decisions are being made!','interview, 2009'],['Fight for the things that you care about!','speech at Harvard, 2015']],fact='Before she was a judge, Ginsburg argued six cases at the Supreme Court and won five. In 1993 she became the second woman to join it.')
DE=['Her lace collar, spinning through the air.','Seven gavels fall, and the last one is the biggest.'];UN='Win a fight as Shirley Chisholm'
EN=['Ginsburg wins, straightens her collar, and drops to the floor for twenty push-ups.','She kept a special collar for the days she read a dissent. She was still doing push-ups in her eighties.']
SP=dict(k='lace',vx=10.6,y=-112,w=26,h=26,d=9.8)
if __name__=='__main__':
    s=open(A+'roster.js').read();assert '"ruth"' not in s
    i=s.index('\n',s.index('{"id": "chis"'))+1;s=s[:i]+j(R)+',\n'+s[i:];assert "'chis'," in s;s=s.replace("'chis',","'chis','ruth',",1);open(A+'roster.js','w').write(s)
    ed(A+'story.js',[('const DESC={','const DESC={ruth:'+j(DE)+','),('const UNLOCK={','const UNLOCK={ruth:'+j(UN)+','),('const ENDING={','const ENDING={ruth:'+j(EN)+',')])
    ed(A+'styles.js',[('const STYLE_OF={',"const STYLE_OF={ruth:'box',")])
    ed(A+'sound.js',[('const SUP={',"const SUP={ruth:'clang',")])
    ed(A+'game.js',[('const SP={',"const SP={ruth:{k:'lace',vx:10.6,y:-112,w:26,h:26,d:9.8},"),("'chis','that'","'chis','ruth','that'"),('const NEEDS={',"const NEEDS={ruth:'gavl lace',"),
      (" if(k==='chis')pour("," if(k==='ruth')pour('gavl',[-60,40,-20,60,0,-40,0],10,.28,26,28,6,8,1,{w:64,h:60,d:12,big:1,delay:58});\n if(k==='chis')pour("),("['doug','chis'],","['doug','chis'],['chis','ruth'],")])
    ed(A+'super.js',[("chair:{z:[0],spin:.09},","chair:{z:[0],spin:.09},gavl:{z:[0],spin:.1},lace:{z:[0],spin:.22},"),("case'chair':case'bag':","case'chair':case'gavl':case'lace':case'bag':")])
    ed(A+'fx.js',[('chair:2.3,','chair:2.3,gavl:2.3,')])
    ed(G+'game.gd',[('		"chis": drop.call("chair"','		"ruth": drop.call("gavl", [-60, 40, -20, 60, 0, -40, 0], 10, .28, 26, 28, 6, 8, 1, {w = 64.0, h = 60.0, d = 12.0, big = true, delay = 58})\n		"chis": drop.call("chair"'),('["doug", "chis"], ','["doug", "chis"], ["chis", "ruth"], ')])
    ed(G+'fx.gd',[('chair = {z = [0.0], spin = .09},','chair = {z = [0.0], spin = .09}, gavl = {z = [0.0], spin = .1}, lace = {z = [0.0], spin = .22},'),('chair = 2.3,','chair = 2.3, gavl = 2.3,'),('"chair", "bag", "medl"','"chair", "gavl", "lace", "bag", "medl"')])
    # the app keeps the same tables as one file
    p=G+'data/game.json';d=json.load(open(p));ids=[r['id'] for r in d['roster']];d['roster'].insert(ids.index('chis')+1,R)
    for w in d['worlds']:
        if 'chis' in w[2]:w[2].insert(w[2].index('chis')+1,'ruth')
    d['desc']['ruth']=DE;d['unlock']['ruth']=UN;d['ending']['ruth']=EN;d['styleOf']['ruth']='box';d['sp']['ruth']=SP;d['blade'].append('ruth');d['sup']['ruth']='clang'
    k=json.loads(json.dumps(d['kits']['kenn']));d['kits']['ruth']=k
    json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
    # a stop on the Cold War map
    p=G+'data/journey.json';J=json.load(open(p));N=J['eras'][6]['nodes'];q={n['id']:n for n in N};q['h7']['to']=['h11','h19']
    N.insert(N.index(q['h7'])+1,dict(id='h19',t='f',name='The highest court',st='hall',to=['h11'],who='ruth',sub='1973',w=2,x=.21,y=.2235,tx=.1335,ty=.2325));J['say']['ruth']='I dissent!';json.dump(J,open(p,'w'),ensure_ascii=False)
