# split_hrv.py : hrv01 (two long parts) -> hrv02 = five self-contained 10-15 minute episodes (chapter Pn = episode n)
import json,re
O={}; SEC={}
for l in open('hrv01/script.txt'):
    if l[0]=='P': a,s,t=l.rstrip('\n').split('|',2); O[a]=t; SEC[a]=s.split(' ',1)[1]
N={ # new or changed lines: id -> (text, card, keys)
'P301':("Imagine that you've just been made the ruler of a country. You get a palace. You get the keys to the gate. And you get one month. On day thirty-one, you're out. That isn't a joke. For centuries, that's how they ran this city.","","dubrovnik14 dubrovnik1 dubrovnik25"),
'P302':("And it worked. This little place had two giants for neighbors. Venice on one side, and the Ottoman Empire on the other. Both of them would've loved to have it. And it outlived the Republic of Venice.","","dubrovnik20 pxcroatia125 croatia50"),
'P303':("So here's the question. How does one small town stay free, when everybody around it is a hundred times bigger? They did it with walls, and with gold, and with a few tricks that are a little crazy. One of those tricks, the whole world copied. You probably lived with it, in 2020.","DUBROVNIK / How a small town stays free","dubrovnik5 dubrovnik12 pxadriatic18 dubrovnik24"),
'P304':("And before we're done, a very serious court in this city will have to decide what to do about vampires. That really happened. So, stay with me.","","storm14 dubrovnik9"),
'P305':("So how does a small town stay free? You change the boss before he gets comfortable. You pay the sultan on time. You make the plague wait outside. And when somebody breaks your roof, you fix it, and you paint nothing over. You let everybody see where the new tiles are.","","dubrovnik1 dubrovnik22 dubrovnik21 dubrovnik6"),
'P306':("Now tell me in the comments. Would you take that job, for one month? And if you like this coast, there's a city up the road where three thousand people live inside a Roman emperor's house. You'll find it here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you rule for one month?","dubrovnik16 croatia13 hvar21 croatia44"),
'P311':("So how does an emperor's palace turn into somebody's kitchen? It starts with the most powerful man alive, who gave it all up for cabbages. There's a tomb with the wrong name on it. There are pirates, and a bishop who drew a parachute. And it ends with a city that was bombed flat, and taught the sea to play music.","SPLIT, CROATIA / 3,000 people live in this palace","split4 cabbage1 skydiving16 zadar12"),
'P074':("It worked so well that ships paid them to be left alone. You could pay, or you could fight. They even attacked crusaders, and the ships of the pope. On this coast, everybody had a bill.",None,None),
'P090':("An hour up the coast, there's another town. And look at this face. This was a real person. Somebody walked past the building site one day, in the fourteen-hundreds, and a stonecutter looked up and thought, you. And his head has been up here ever since. In the rain, in the sun, through every war. And nobody knows his name.",None,None),
'P312':("So look at those roofs one more time. An emperor built a house for one man. He's gone, and nobody even knows where they put him. And three thousand strangers moved in, and hung up their coats. Maybe that's how you beat an empire. You don't fight it. You just move in, and you put the coffee on.","","split5 split3 splitcroat2 split13"),
'P313':("Would you live in there? No elevator, no parking, and a Roman wall for a bedroom. Tell me in the comments. And there's more of this country waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you live inside a palace?","splitcroat10 split14 split18 split2"),
'P321':("From up here, it looks like somebody dropped a mirror. Those are islands. Croatia has more than a thousand of them. People live on only about fifty. And nearly every one of them is hiding something.","CROATIA / More than 1,000 islands","kornati18 hvar21 croatia44"),
'P322':("One of them is a perfect heart, and if you're standing on it, you can't see it. One has a beach that won't stay still. One was nearly ruined by a mongoose. And one was a secret so dark that families didn't say its name out loud.","","pxcroatia118 brac10 storm14"),
'P323':("So here's the question. What does an island do to the people who live on it? Because you can't run away, and you can't borrow sugar from the next town. You have to get clever. Let's start with that beach.","","sailboat2 korcula1 croatia40"),
'P077':("This is Brač, and that's the most famous beach in Croatia. The Golden Horn. It's a tongue of white pebbles, longer than a football field, and it sticks straight out into the sea. And it won't stay still.",None,None),
'P056':("They'll also tell you that Marco Polo was born here. Is it true? Probably not. Venice says that he's theirs, and there's no paper to prove it. But there's a tower, and there's a ticket. So somebody in this town learned how to sell a good story.",None,None),
'P047':("South of there, there's Mljet. It's the greenest island in the south. More than eighty percent of it is forest. And inside the island, there's a lake. In the lake, there's another, smaller island. And on that one, there's a monastery.",None,None),
'P324':("So what does an island do to people? It makes them build walls out of a field of stones. It makes them turn bad weather into cheese. It gives them time. And it teaches them that you can't throw anything away. Not a rock. Not a story. Not even a bad one.","","hvar1 vineyard10 pag5 kornati18"),
'P325':("Which one would you choose? The heart, the vineyard, or the beach that moves? Tell me in the comments. And come along on the next one, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Which island would you choose?","brac9 brac5 hvar21 croatia13"),
'P331':("And that's only the start of it. Behind these mountains, there's an animal with no eyes, that people thought was the baby of a dragon. There are about a thousand bears. And there's a small wooden house, where a boy was born in a storm, and then he lit up the planet.","CROATIA / The wild side","velebit16 brown3 lightning3"),
'P332':("This is the side of Croatia that isn't on the postcard. For most of history, every road out of here looked better than staying. So here's the question. Why would anybody stay? The best answer is in a cave. It's a hundred and thirty thousand years old. We'll get there at the end.","","winter16 pxcroatia98 cave11"),
'P099':("Go down toward the coast, and there's another river. It's the Krka, and it has a problem with standing still. It comes down out of the hills, and it falls. And then it falls again. At Skradinski Buk, there are seventeen waterfalls, one after the other, and they drop more than a hundred and fifty feet.",None,None),
'P102':("Remember that. Alternating current, from falling water. Because the man who made the whole world run on it was born in this country. And now, we're going to go to his house.",None,None),
'P333':("And maybe that's the answer. Why would anybody stay, in a place like this? There was somebody with a broken arm, a hundred and thirty thousand years ago. And there was somebody who brought them dinner. You don't stay for the place. You stay for each other.","","cave8 winter1 plitvice14"),
'P334':("And that river is still building, right now, while you're listening to this. Would you live out here, with the bears and the snow? Tell me in the comments. And there's another story waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you live out here?","plitvice17 plitvice1 pxcroatia118 plitvice20"),
'P341':("There's a town in these hills with its own wall, its own church, and its own mayor. They vote for him by cutting a notch in a stick. And there are fifty-two people in it. That's not the council. That's the whole town.","","motovun11 olive18 motovun8"),
'P342':("And it isn't even the strangest place around here. There's a Roman arena that's still sold out, after two thousand years. There's a city where a grandmother lived in five countries, and never left her street. And there's a capital that fires a cannon at itself, every single day.","CROATIA / The smallest town in the world","pula3 rovinj4 pxcroatia131"),
'P343':("So here's the question. How small can a town get, before it isn't a town anymore? And what makes people stay in it, when the whole world is telling them to go somewhere bigger? Let's start with a crowd.","","rovinj3 zagreb4 pula1"),
'P174':("And there's somebody else from this country that you already know. The coast south of here is called Dalmatia. And yes. The dog is named after it. In 1375, a bishop wrote about a hunting dog with short white hair and black spots, and he called it Canis Dalmaticus.",None,None),
'P180':("At the top of the sea, there's Rijeka. It's the biggest port in the country. And in the last hundred years or so, this town has been in so many different countries that people joke about it. My grandmother lived in five states, and she never left her street.",None,None),
'P344':("So how small can a town get? I don't think it's about the number. Fifty-two people, and a stick. A city that kept the holes in its water tower. A wedding dress in a jar. A town is a place where somebody remembers. If they do that, it's big enough.","","motovun11 pxcroatia122 rovinj5 extra12"),
'P345':("So, would you move there, and become number fifty-three? Tell me in the comments. And there's another corner of the world waiting for you, right here, on Traveling the World.","TELL ME IN THE COMMENTS / Would you be number 53?","motovun3 olive13 zagreb4 rovinj2"),
}
def r(a,b): return [p for p in O if f'P{a:03d}'<=p[:4]<=f'P{b:03d}']
EP=[ [('HOOK',['P301','P302','P303','P304'])]+[r(8,28),r(29,36),r(37,46),r(51,53),('END',['P305','P306'])],
 [('HOOK',['P001','P002','P003','P311']),r(59,76),r(90,98),r(111,118),('END',['P312','P313'])],
 [('HOOK',['P321','P322','P323']),r(77,86),r(54,56),r(47,50),r(87,88),r(105,110),r(103,104),r(119,123),('END',['P324','P325'])],
 [('HOOK',['P125','P331','P332']),r(126,134),r(138,144),r(135,137),r(99,102),r(145,152),r(209,213),('END',['P333','P334'])],
 [('HOOK',['P341','P342','P343']),r(154,182),r(184,187),r(189,194),r(197,199),r(203,206),('END',['P344','P345'])] ]
DROP={'P178','P179'}
out=[]; pt={}
for n,e in enumerate(EP,1):
    for b in e:
        lab,ids=b if isinstance(b,tuple) else (None,b)
        for p in ids:
            if p in DROP: continue
            s=lab or SEC[p]
            if s=='COLD OPEN': s={'P030':'THE SIEGE','P090':'SIBENIK','P154':'PULA','P184':'ZAGREB'}.get(p,s)
            if p=='P029': s='THE SIEGE'
            out.append(f"{p}|P{n} {s}|{N[p][0] if p in N else O[p]}")
open('hrv02/script.txt','w').write('\n'.join(out)+'\n')
T={}
for l in open('hrv01/plan_table.txt'):
    if l[0]=='P': T[l.split('|')[0].strip()]=l.rstrip('\n')
T['P001']="P001||split13 split17 splitcroat6"
for p,(t,c,k) in N.items():
    if k is not None: T[p]=f'{p}|{c}|{k}'
ids=[x.split('|')[0] for x in out]; assert len(ids)==len(set(ids))
open('hrv02/plan_table.txt','w').write('\n'.join(T[p] for p in ids if p in T)+'\n')
P=json.load(open('hrv01/plan_misc.json')); F=P['fallback']
last=[[x.split('|')[0] for x in out if x.split('|')[1].startswith(f'P{n} ')] for n in range(1,6)]
P.update(name='CROATIA_4K',after={l[-1]:7 for l in last[:-1]},part_end=[l[-1] for l in last],part_start=[l[0] for l in last],
 fallback={'P1':F['P1']+' '+F['P2'],'P2':F['P3']+' '+F['P4'],'P3':F['P3']+' '+F['P2'],'P4':F['P5'],'P5':F['P6']+' '+F['P7']})
json.dump(P,open('hrv02/plan_misc.json','w'),indent=1,ensure_ascii=False)
M={}
for l in open('hrv01/sb_map.txt'):
    a,t,o=[x.strip() for x in l.split('|')]; M.setdefault(a.split(' ',1)[1],f'{t}|{o}')
M.update({'THE SIEGE':'within-our-nature|45','SIBENIK':'sanctum|30','PULA':'titan|75','ZAGREB':'escape-velocity|120','PLITVICE':'white-dawn|30','DIOCLETIAN':'victor-lux|60'})
H={1:('vanguard|45','reawakening|45'),2:('ignis|30','moonlight|30'),3:('age-of-wonder|30','clear-skies|15'),4:('jul|45','freedom|120'),5:('clarion|30','the-rise|30')}
sec=[];[sec.append(x.split('|')[1]) for x in out if x.split('|')[1] not in sec]; m=[]; used=set()
for s in sec:
    n,k=int(s[1]),s.split(' ',1)[1]; v=H[n][0] if k=='HOOK' else H[n][1] if k=='END' else M.get(k)
    if v and not (m and m[-1].split('|')[1]==v.split('|')[0]): m.append(f'{s}|{v}')
open('hrv02/sb_map.txt','w').write('\n'.join(m)+'\n')
print(len(out),'lines; no table row:',[p for p in ids if p not in T]); print(sec)
