# cues13.py EP ASSETDIR : amb_cues.json (sound matched to what each shot shows) + music_cues.json (one PD piece per chapter)
import json,sys,glob,os
E,A=sys.argv[1],sys.argv[2]
def snd(slug):
    f=glob.glob(f'{A}/sfx/{slug}.*'); return f[0] if f else None
# clip-specific sounds (what is on screen)
CLIP={}
def c(ids,s):
    for i in ids.split(): CLIP[i]=s
c('12803376 12803380 20143604 34703982 35570959',[('macaque',.9),('birds_forest',.3)])
c('3209859 32772258 40861828 4091962',[('waterfall',1.0)])
c('36391399 38995935 6719306',[('waves_cliff',1.0),('seagulls',.4)])
c('14206419 13882868 7696120 10251671 13177519 13177522 13177525',[('waves_cliff',.6),('seagulls',.5),('wind_mountain',.3)])
c('28965702 33609004 40066487',[('helicopter',.9),('wind_mountain',.3)])
c('35587322 36965355 36999631 37009941 38098984 34509724 37218117',[('rainforest_birds',.8),('cicadas',.35),('frogs_night',.15)])
c('13978398 13978913 13978917 13978919',[('river_gorge',.9)])
c('31242054 36012591 36506323 39292014',[('wind_strong',.6),('temple_bell',.25)])
c('7976610 9529899 34718600',[('wind_strong',.7),('carabiner',.5),('footsteps_stone',.3)])
c('15739000',[('wind_strong',.8)])
c('36742529',[('elevator',.4),('wind_mountain',.5)])
c('31243201 36362942 16478477 34307732 31801694',[('temple_bell',.6),('wind_mountain',.3)])
c('30574738 8497384',[('footsteps_stone',.5),('temple_bell',.35),('crowd',.2)])
c('30288192',[('temple_bell',.5),('birds_forest',.3)])
c('8436034 8436035 8436036 35964784',[('church_bells',.5),('waves_cliff',.2)])
c('15969603 10663676 6671662 8955264',[('river_gorge',.7),('swifts',.3)])
c('37480762',[('horse_bells',.5),('wind_mountain',.3)])
c('26595807 31920203',[('river_gorge',.5),('wind_mountain',.4),('raven',.2)])
# section defaults
SEC={'INTRO':[('wind_strong',.8)],'S01':[('wind_mountain',.7),('hawk',.25)],'S02':[('wind_mountain',.6),('birds_forest',.3)],
'S03':[('wind_strong',.8),('chain',.3)],'S04':[('wind_strong',.9)],'S05':[('wind_strong',.8)],'S06':[('wind_mountain',.5),('swifts',.3)],
'S07':[('rainforest_birds',.8),('cicadas',.3)],'S08':[('wind_strong',.7),('temple_bell',.3)],'S09':[('wind_mountain',.6),('chant',.35)],
'S10':[('wind_mountain',.6),('chant',.3)],'S11':[('wind_strong',.9)],'S12':[('river_gorge',.4),('chant',.3),('raven',.2)],
'S13':[('wind_mountain',.5),('church_bells',.3),('swifts',.25)],'S14':[('wind_mountain',.5),('temple_bell',.35)],
'S15':[('wind_mountain',.6),('raven',.3)],'S16':[('wind_mountain',.5),('cicadas',.35),('crow',.25)],'S17':[('river_gorge',.4),('birds_forest',.4)],
'S18':[('rain_forest',.4),('temple_bell',.3)],'S19':[('waterfall',.4),('birds_forest',.35)],'S20':[('church_bells',.4),('wind_mountain',.4)],
'S21':[('river_gorge',.5),('church_bells',.25)],'S22':[('stream',.5),('goat_bells',.35)],'S23':[('river_gorge',.7),('swifts',.35)],
'S24':[('elevator',.35),('wind_mountain',.5)],'S25':[('river_gorge',.5),('birds_forest',.35)],'S26':[('waterfall',.6),('temple_bell',.25)],
'S27':[('macaque',.4),('temple_bell',.35)],'S28':[('waves_cliff',.8),('seagulls',.4)],'S29':[('wind_mountain',.6),('raven',.35)],
'S30':[('wind_mountain',.6),('river_gorge',.3)],'OUTRO':[('wind_mountain',.5)]}
EDL=json.load(open(f'{E}/edl_all.json'))
amb=[]; miss=set()
for s in EDL['shots']:
    for slug,v in CLIP.get(s['id'],SEC[s['sec']]):
        f=snd(slug)
        if not f: miss.add(slug); continue
        a,b=s['t0'],s['t0']+s['dur']
        prev=[x for x in amb if x[2]==f and abs(x[1]-a)<0.05]
        if prev: prev[0][1]=b
        else: amb.append([a,b,f,round(a%45,2),v])
# music: one piece per chapter, cycling the PD list
pieces=sorted(glob.glob(f'{A}/music/*'))
pieces=[p for p in pieces if not p.endswith('.tsv')]
order=['grieg_morning','dvorak_largo','smetana_vltava','mend_hebrides','debussy_clair','beethoven7','schubert_unfinished','tchaik_swan','grieg_aase','brahms3']
pl=[p for o in order for p in pieces if os.path.basename(p).startswith(o)] or pieces
chs={}
for s in EDL['shots']: chs.setdefault(s['ch'],[s['t0'],0]); chs[s['ch']][1]=s['t0']+s['dur']
mus=[[a,b,pl[(c-1)%len(pl)],0 if c<=len(pl) else 240] for c,(a,b) in sorted(chs.items())]
json.dump(amb,open(f'{E}/amb_cues.json','w')); json.dump(mus,open(f'{E}/music_cues.json','w'))
print(len(amb),'amb cues',len(mus),'music cues','missing sfx:',sorted(miss)); print([os.path.basename(m[2]) for m in mus])
