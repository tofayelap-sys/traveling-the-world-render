import json
B='/home/user/sw/beds/'; R='/home/user/traveling-the-world-render/'
AMB={'sahara':[('desert_wind',.9)],'ocean':[('surf',.8)],'canopyAerial':[('dawn_chorus',.6),('piha',.35)],
'mist':[('howler',1.0),('dawn_chorus',.3)],'sunrise':[('dawn_chorus',.7)],'riverAerial':[('river',.5),('oropendola',.3)],
'macaw':[('macaw',.9)],'parrots':[('macaw',.7)],'sunbeams':[('oropendola',.4),('cicadas',.25)],'rainforest':[('oropendola',.35),('cicadas',.3)],
'bigTree':[('oropendola',.4)],'sloth':[('piha',.3),('cicadas',.3)],'toucan':[('toucan',.9)],'hummingbird':[('dawn_chorus',.5)],
'blueButterfly':[('dawn_chorus',.4)],'butterfly':[('dawn_chorus',.4)],'ants':[('cicadas',.4)],'poisonFrog':[('frogs_night',.3),('cicadas',.3)],
'frog':[('frogs_night',.35),('cicadas',.25)],'iguana':[('cicadas',.4)],'squirrelMonkey':[('piha',.4),('oropendola',.3)],'monkey':[('piha',.4),('oropendola',.3)],
'capuchin':[('piha',.35),('oropendola',.3)],'marmoset':[('oropendola',.35)],'clouds':[('desert_wind',.4)],'lightning':[('thunder',1.0),('rain',.5)],
'rain':[('rain',1.0)],'waterfall':[('waterfall',1.0)],'capybara':[('river',.5),('oropendola',.3)],'caiman':[('river',.5)],'anaconda':[('river',.5),('frogs_night',.2)],
'otter':[('river',.6)],'arapaima':[('stream',.5)],'piranha':[('stream',.5)],'fish':[('stream',.5)],'riverDark':[('river',.4),('crickets',.4)],
'tapir':[('stream',.5),('cicadas',.3)],'agouti':[('stream',.4),('cicadas',.3)],'sunset':[('cicadas',.7)],'bat':[('crickets',.7),('frogs_night',.4)],
'moon':[('crickets',.7),('frogs_night',.4)],'nightFrog':[('frogs_night',.9)],'spider':[('crickets',.6),('frogs_night',.3)],'snake':[('crickets',.6),('frogs_night',.3)],
'night':[('crickets',.6),('frogs_night',.4)],'jaguar':[('crickets',.6),('frogs_night',.3)],'caimanNight':[('frogs_night',.6),('crickets',.4)],
'mushroom':[('crickets',.5)],'forestFloor':[('crickets',.4),('cicadas',.2)],'aerialFire':[('desert_wind',.5)],'deforestation':[('chainsaw',.3)]}
MUS={1:'ep11a/music/la_mer.ogg',2:'ep02/music/grieg_morning.ogg',3:'ep12s/music/anitra.ogg',4:'ep01/music/dvorak9_ii.ogg',5:'ep05m/music/pastoral1.ogg',
6:'ep10/music/mend_italian.ogg',7:'ep02/music/grieg_hall.ogg',8:'ep03/music/nocturne.ogg',9:'ep01/music/dvorak9_iii.ogg',10:'ep02/music/vltava.ogg',
11:'ep03/music/hebrides.ogg',12:'ep03/music/swanlake.ogg',13:'ep11a/music/aase.ogg',14:'ep11a/music/moonlight.ogg',15:'ep11a/music/la_mer.ogg',16:'ep01/music/dvorak9_iv.ogg'}
OFF={15:300}
E=json.load(open(R+'ep12/edl_all.json')); T=json.load(open(R+'ep12/timeline.json'))
amb=[]
for s in E['shots']:
    for (snd,v) in AMB.get(s['tag'],[]):
        a,b=s['t0'],s['t0']+s['dur']
        if amb and amb[-1][2]==B+snd+'.wav' and abs(amb[-1][1]-a)<0.05: amb[-1][1]=b
        else: amb.append([a,b,B+snd+'.wav',a%600,v])
# remove other channels' overlaps for same sound ok
chs={}
for s in E['shots']: chs.setdefault(s['ch'],[s['t0'],0]); chs[s['ch']][1]=s['t0']+s['dur']
mus=[[a,b,R+MUS[c],OFF.get(c,0)] for c,(a,b) in sorted(chs.items())]
json.dump(amb,open(R+'ep12/amb_cues.json','w')); json.dump(mus,open(R+'ep12/music_cues.json','w'))
print(len(amb),'amb cues', len(mus),'music cues')
