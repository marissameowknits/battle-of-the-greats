# 1.4 story, upgrade, boss and stop data. used by both the app and the website
import json
R=[]
def r(a,b,t,f,before,wa,wb): R.append(dict(a=a,b=b,t=t,f=f,s=before,wa=wa,wb=wb))
r('caes','cleo','Rome and the Nile','Cleopatra was staying in Rome when Caesar was killed there in 44 BC.',
 [[1,'You came to my palace with four thousand soldiers and called it a visit.'],[0,'And you came in rolled up in the bedding. I called it an entrance.'],[1,'Egypt fed people before Rome had walls.'],[0,'Then let us see who sits at the head of the table.']],
 [[1,'Enjoy it. You always did win everything except the last meeting.']],[[0,'I should have stayed in Rome.'],[1,'You should have knocked.']])
r('kenn','cast','Thirteen days','In October 1962 the two of them stood on opposite sides of a missile crisis that lasted 13 days.',
 [[0,'Ninety miles. That’s how far your porch is from mine.'],[1,'Then stop throwing things over the fence.'],[0,'You had missiles in the garden, Doctor.'],[1,'And you had thirteen days to ask nicely.']],
 [[0,'Next time we pick up the phone first.']],[[1,'You blinked. I have been waiting years to say that.']])
r('boud','nero','The fire in the north','Boudica’s army burned Roman London around the year 60, while Nero was emperor.',
 [[0,'You took my land, and you laughed when I objected.'],[1,'I was rehearsing. I never saw the letter.'],[0,'I burned three of your cities. Did you see that?']],
 [[0,'Write a song about it.']],[[1,'I will need a bigger stage for that ending.']])
r('spar','caes','The army of the kitchen knives','Caesar was a young man in his twenties when Spartacus led his revolt in 73 BC.',
 [[1,'I was young when you rose up. Every rich man in Rome slept badly.'],[0,'Good. Seventy of us walked out with kitchen knives.'],[1,'I learned a great deal from watching you lose.'],[0,'Watch closer.']],
 [[0,'Tell your senators to lock the kitchen.']],[[1,'You were the best general Rome refused to pay.']])
r('aris','alex','The student','Aristotle taught Alexander for about three years, starting when Alexander was 13.',
 [[0,'You have not written in some time.'],[1,'I have been conquering Persia, teacher.'],[0,'I asked for a short essay on moderation.'],[1,'I got as far as the title.']],
 [[0,'We will go over that again on Monday.']],[[0,'Well argued. A little loud.'],[1,'I had a good teacher.']])
r('tous','napo','The promise','Napoleon’s officers arrested Toussaint Louverture in 1802, and he died in a French prison the next year.',
 [[0,'You invited me to talk. Then you put me on a ship.'],[1,'It was policy.'],[0,'You cut down the trunk of the tree. The roots are many, and they are deep.']],
 [[0,'Haiti was free before your crown was gone. Remember which one lasted.']],[[1,'You were right about the roots.'],[0,'I know.']])
r('doug','linc','The front door','Frederick Douglass met Lincoln at the White House in 1863 to press for equal pay for Black soldiers.',
 [[0,'Your guards tried to turn me away at the door, Mr. President.'],[1,'And you got in anyway. I never doubted it.'],[0,'My sons are in your army for half of what it owes them.'],[1,'Then come and argue with me. I listen better when I’m losing.']],
 [[1,'You’re right. You were right in the letters too.']],[[0,'I will be back tomorrow.'],[1,'I’ll leave the door open.']])
r('shak','eliz','By royal command','Shakespeare’s company performed for Elizabeth I at her court.',
 [[1,'Master Shakespeare. Your last play had a queen in it.'],[0,'A different queen. Taller. Entirely made up.'],[1,'She lost.'],[0,'I can fix that in the second draft.']],
 [[0,'I’ll say it was a draw. I write the history.']],[[1,'Shorter speeches next time.']])
r('jeff','doug','The sentence','Jefferson wrote that all men are created equal, and enslaved more than 600 people over his life.',
 [[1,'You wrote the finest sentence in the country.'],[0,'I was proud of it.'],[1,'You had people outside your window who could have told you what was missing.']],
 [[1,'You can win a fight. The sentence still isn’t finished.']],[[1,'I kept your sentence. I just made it true for more people.']])
r('beet','napo','The torn page','Beethoven first named his Third Symphony after Napoleon, then took the name off when Napoleon made himself emperor.',
 [[1,'I heard you wrote me a symphony.'],[0,'I scratched your name off so hard it left a hole in the paper.'],[1,'Because of one small crown?'],[0,'Because I thought you were different.']],
 [[0,'It is about a hero now. Any hero but you.']],[[1,'I still like the slow part.']])
r('fdro','stal','The long table','Roosevelt and Stalin met in person twice, at Tehran in 1943 and at Yalta in 1945.',
 [[0,'I crossed an ocean to sit at that table with you.'],[1,'And I moved the chairs before you arrived.'],[0,'I noticed. I notice most things.']],
 [[0,'The only thing we have to fear is a man who fears everybody.']],[[1,'Friends are for wartime.']])
r('ikee','muss','Sicily','Allied troops under Eisenhower landed in Sicily in July 1943. Mussolini was removed from power about two weeks later.',
 [[1,'Eight million bayonets! That is what I told them!'],[0,'We counted. It was a lot fewer.'],[1,'You had no right to count!']],
 [[0,'Two weeks. I had it down for three.']],[[1,'At last, a balcony worth standing on.']])
r('kenn','nixo','The first debate','Their 1960 debate was the first one between presidential candidates shown on live television.',
 [[1,'I won that debate on the radio.'],[0,'It was on television, Dick.'],[1,'I had a bad knee and a gray suit.'],[0,'I had a tan.']],
 [[0,'Same result. Better lighting.']],[[1,'Somebody please tell me the cameras were on.']])
r('reag','gorb','Trust, but verify','In 1987 they signed a treaty that got rid of a whole class of nuclear missiles.',
 [[0,'Trust, but verify.'],[1,'You say that every time we meet.'],[0,'I like it.'],[1,'It is our proverb!']],
 [[0,'Good fight. Shall we both put ours down now?']],[[1,'I will let you say it one more time.'],[0,'Trust, but verify.']])
r('qeii','that','Tuesday tea','As prime minister, Margaret Thatcher met Elizabeth II for a private talk almost every week for eleven years.',
 [[0,'You’re early, Prime Minister.'],[1,'I am never early, Ma’am. Other people are late.'],[0,'Do sit down.'],[1,'I would rather stand.']],
 [[0,'Same time next week, then.']],[[1,'I do apologize, Ma’am. I don’t turn.']])
r('chis','nixo','Unbought','Shirley Chisholm ran for president in 1972, the year Nixon was elected again.',
 [[0,'You put me on a list once.'],[1,'I had a lot of lists.'],[0,'I had a folding chair. It was more useful.']],
 [[0,'You can take me off the list now.']],[[1,'This conversation is not being recorded.']])
r('gorb','ceau','The visit','Gorbachev visited Bucharest in 1987 and talked about reform. Ceaușescu wanted none of it.',
 [[0,'Your shops are empty, and the shelves were filled for my visit.'],[1,'Lies! The oranges were real!'],[0,'The people were holding their breath. I could hear it.']],
 [[0,'Life punishes those who come too late.']],[[1,'Louder applause. LOUDER.']])
r('crom','qeii','No king, no queen','After Charles I was executed in 1649, England had no king or queen until 1660.',
 [[0,'I closed this office. I remember locking the door.'],[1,'We found a spare key.'],[0,'There were to be no more crowns.'],[1,'Eleven years, Mr. Cromwell. I have had hats longer than that.']],
 [[0,'And take the dogs with you.']],[[1,'One has seen worse. Mind the corgis on your way out.']])
r('eliz','blac','Permission slip','Elizabeth I gave private captains permission to rob Spanish ships.',
 [[1,'You had pirates too, Majesty. You gave them a letter first.'],[0,'I gave them a knighthood. It is called foreign policy.'],[1,'Where do I sign up?']],
 [[0,'Your letter was denied.']],[[1,'I’ll take that as a yes.']])
r('rame','cleo','Twelve centuries','Ramesses II died more than 1,100 years before Cleopatra was born.',
 [[0,'Child, whose nose is that on my coins?'],[1,'Mine. You have been gone eleven hundred years.'],[0,'I left statues so nobody would forget.'],[1,'Tourists lean on them.']],
 [[0,'Now carve that on something large.']],[[1,'I will have your statues dusted.']])
r('aman','caes','The head under the stairs','Amanirenas fought Rome’s army, and a bronze head of the emperor Augustus was buried under temple steps in her city.',
 [[1,'You fought my heir. I hear he lost his head over it.'],[0,'A bronze one. I put it under my stairs.'],[1,'Under the stairs?'],[0,'So everyone could step on it.']],
 [[0,'I have room for another step.']],[[1,'Rome signed your treaty. I would have read it more slowly.']])
r('tomo','joan','Two in armor','Tomoe Gozen rode into battle almost 250 years before Joan of Arc did.',
 [[0,'They told you armor was for men.'],[1,'They told me many things. I was busy.'],[0,'Good. Do not go easy on me.'],[1,'I was going to ask you the same.']],
 [[0,'You ride well. Again tomorrow?']],[[1,'That was an honor.'],[0,'It was. Next time I win.']])
r('tedd','fdro','Cousins','They were fifth cousins, and Franklin married Theodore’s niece Eleanor.',
 [[0,'Franklin! You took my niece, my job and my last name!'],[1,'The last name was a coincidence, Cousin Theodore.'],[0,'BULLY! Put up your fists!']],
 [[0,'Family dinner is at six. Bring ice for that eye.']],[[1,'I had it four terms. You should have asked for more.']])
r('amin','qeii','The self-made king','Idi Amin gave himself the title Conqueror of the British Empire.',
 [[0,'I am Lord of All the Beasts of the Earth and Fishes of the Seas!'],[1,'How nice. And what do you do?'],[0,'I conquered your empire!'],[1,'One hadn’t noticed.']],
 [[0,'Another medal! Bring me a longer jacket!']],[[1,'Do leave the medals at the door.']])
r('gadd','reag','The line in the gulf','In 1986 Reagan ordered air strikes on Libya after a bombing in Berlin.',
 [[0,'I drew a line across the gulf. You sailed over it.'],[1,'Well, it was drawn on water.'],[0,'I drew it very clearly!']],
 [[0,'Now I will draw it on your lawn.']],[[1,'There you go again.']])
r('wuze','cath','The empty chair','Catherine took the Russian throne from her husband in 1762. Wu Zetian is the only woman who ruled China as emperor in her own name.',
 [[0,'How did you get yours?'],[1,'I borrowed a uniform, and the guards followed me. You?'],[0,'I waited thirty-five years. Then I simply sat down.'],[1,'I like you. This is a shame.']],
 [[0,'There is one chair. I am in it.']],[[1,'Come and see my library. I bought a famous one.']])
r('tubm','doug','The midnight sun','In 1868 Douglass wrote to Tubman that only the midnight sky and the silent stars had watched her work.',
 [[1,'I had the crowds, Harriet. You had the dark.'],[0,'The dark was better company.'],[1,'Nobody I know has faced more for our people.'],[0,'Then don’t stand in the road, Frederick.']],
 [[0,'I never lost a passenger. Get up, you’re coming too.']],[[1,'You let me have that one.'],[0,'I did.']])
r('kenn','lbjo','The number two','Lyndon Johnson was Kennedy’s vice president, and became president in November 1963.',
 [[1,'You put me in the smallest office they had.'],[0,'You filled it, Lyndon.'],[1,'I passed your bills. Every last one of them.'],[0,'I saw. Thank you. Now put your hands up.']],
 [[0,'Still the best vote counter I ever met.']],[[1,'I counted the punches. You were short by two.']])
r('newt','arms','The long fall','The path to the Moon was worked out with the laws of motion Newton published in 1687.',
 [[0,'You went there? In person?'],[1,'We used your math the whole way.'],[0,'And does an apple fall, up there?'],[1,'Slowly. You’d love it.']],
 [[0,'Every action has an equal reaction. That was yours.']],[[1,'One small step. Sorry about your wig.']])
r('adal','tesl','The machine that thinks','Ada Lovelace published instructions for a computing machine in 1843, thirteen years before Tesla was born.',
 [[0,'My machine was all brass and no engine. You had the lightning.'],[1,'And you had the instructions. Where were you?'],[0,'Early.'],[1,'So was I.']],
 [[0,'Your coil has an error on line four.']],[[1,'We should have built something together.'],[0,'We still could.']])
# before and after the one who holds each road. 0 is whoever you play, 1 is the boss
B={
'alex':dict(n='The king’s last camp',s=[[1,'I ran out of world to win. Then you walked in.'],[0,'I’m only passing through.'],[1,'Nobody passes through me. My archers are bored, and it shows.']],w=[[1,'So that is what it feels like. I never found out.'],[1,'Take the road to Rome. They are building one in every direction.']],h='arrow',hn='Arrows',hc='arrows whistle down'),
'nero':dict(n='The burning stage',s=[[1,'You came! I have been singing to an empty house.'],[0,'The house is on fire.'],[1,'Atmosphere! Nobody leaves before the last song.']],w=[[1,'Was I good, at least? Be honest.'],[0,'You were loud.']],h='flame',hn='Fire',hc='fire roars up'),
'wuze':dict(n='The storm terrace',s=[[1,'Sixteen men sat in my way. I outlived their opinions.'],[0,'I don’t want your throne.'],[1,'Everyone says so on the stairs. The wind here listens to me.']],w=[[1,'You did not ask for the chair. How strange. How refreshing.']],h='wind',hn='The wind',hc='wind howls'),
'blac':dict(n='The Revenge in a storm',s=[[1,'Smell that? That’s my beard. It’s on fire.'],[0,'Why?'],[1,'So nobody asks questions. My gunners never miss. Mostly.']],w=[[1,'Five shots and twenty cuts, last time. You did it quicker.'],[1,'Keep the ship. She leaks.']],h='ball',hn='Cannon fire',hc='cannon booms'),
'napo':dict(n='The last battery',s=[[1,'You are standing where I would have put the cannons.'],[0,'Would have?'],[1,'Look behind you.']],w=[[1,'Impossible is a word for my dictionary after all.']],h='shell',hn='Cannon fire',hc='cannon booms'),
'stal':dict(n='The white night',s=[[1,'Everyone who stood where you stand is missing from the photograph.'],[0,'I know their names.'],[1,'Then you are a very dangerous person. Let it snow.']],w=[[0,'We’re putting them back in the picture.']],h='ice',hn='Ice',hc='ice cracks overhead'),
'ceau':dict(n='The balcony, 21 December',s=[[1,'Hello? HELLO? Why are they shouting?'],[0,'They stopped being afraid of you.'],[1,'It is only a technical problem with the sound! Drop the medals on them!']],w=[[1,'The helicopter. Where is the helicopter?']],h='medal',hn='Medals',hc='medals rain down'),
'cura':dict(n='The last pedestal',s=[[1,'I only wanted to keep them. People leave. Stone stays.'],[0,'You never asked them.'],[1,'No. I was afraid of the answer. Look, I made room for you.']],w=[[1,'I can hear them all talking. It’s wonderful.']],h='plinth',hn='The pedestals',hc='stone groans'),
}
# what a better weapon costs, and what it is called. marble chips come from stars, bosses and every piece of marble you find
UP=dict(names=['','Sharpened','Gilded','Legendary'],coin=[70,150,300],chip=[2,5,9],d=[0,.06,.13,.22],r=[0,3,6,10],
  t=['','6% harder, a little longer reach.','13% harder. Gold, and it leaves a trail.','22% harder. It glows, and its power doubles.'])
K={ # new stops
 'b4':dict(t='c',name='The great circus',sub='Seven laps, two rivals, no rules',st='arena'),
}
N={
 'rome':[dict(id='b11',t='s',name='The battle of Actium',st='ship',to=['b7'],who='',sub='31 BC. Sink their fleet.',x=.5835,y=.3,tx=.537,ty=.321,n=8,m='galley')],
 'crowns':[dict(id='c10',t='c',name='The Hippodrome',st='arena',to=['c6'],who='',sub='Constantinople. The whole city picked a color.',x=.592,y=.262,tx=.5897,ty=.2988)],
 'sails':[dict(id='d12',t='s',name='The Armada',st='ship',to=['d8','d10'],who='',sub='1588. A hundred and thirty ships. Start with ten.',x=.412,y=.262,tx=.3936,ty=.2037,n=10,m='spain')],
 'revolt':[dict(id='e15',t='s',name='Trafalgar',st='ship',to=['e14'],who='',sub='1805. Aim low, move fast.',x=.352,y=.352,tx=.368,ty=.348,n=12,m='france')],
 'cold':[dict(id='h18',t='h',name='The listening post',st='hall',to=['h15'],who='',sub='1961. Three keys, and nobody can know.',x=.49,y=.078,tx=.4911,ty=.1773,g=2)],
 'home':[dict(id='g0',t='h',name='The side door',st='museum',to=['g2','g1'],who='',sub='Three keys. The guards know every statue.',x=.17,y=.375,tx=.17,ty=.375,g=3),
         dict(id='g2',t='v',name='The storeroom',st='museum',to=['g1'],who='',sub='Everything he never finished',x=.215,y=.235,tx=.215,ty=.235)],
}
LINK={'b3':['b11'],'c2':['c10'],'d3':['d12'],'e5':['e15'],'h12':['h18']}
def patch(J):
    J['rivals']=R;J['boss']=B;J['up']=UP
    for e in J['eras']:
        ids=[n['id'] for n in e['nodes']]
        for n in e['nodes']:
            if n['id'] in K:
                n.update(K[n['id']]);n.pop('m',None)
            for q in LINK.get(n['id'],[]):
                if q not in n['to']:n['to'].append(q)
        new=[q for q in N.get(e['id'],[]) if q['id'] not in ids]
        e['nodes']=(new+e['nodes']) if e['id']=='home' else (e['nodes'][:-1]+new+e['nodes'][-1:])
    return J
if __name__=='__main__':
    p='/home/claude/gd/game/data/journey.json';J=json.load(open(p));ids={x['id'] for x in json.load(open('/home/claude/gd/game/data/game.json'))['roster']}
    for q in R:
        assert q['a'] in ids and q['b'] in ids
        for s in q['s']+q['wa']+q['wb']: assert s[0] in(0,1) and len(s[1])<110,(q['t'],s)
    import re
    js=json.dumps([R,B,UP,N],ensure_ascii=False);assert '—' not in js and "'" not in js
    patch(J);json.dump(J,open(p,'w'),ensure_ascii=False)
    al={n['id'] for e in J['eras'] for n in e['nodes']}
    for e in J['eras']:
        for n in e['nodes']: assert all(t in al for t in n['to'])
        # reach
        seen={e['nodes'][0]['id']};ch=True
        while ch:
            ch=False
            for n in e['nodes']:
                if n['id'] in seen:
                    for t in n['to']:
                        if t not in seen: seen.add(t);ch=True
        print(e['id'],len(e['nodes']),len(seen))
    print(len(R),'rivals')
