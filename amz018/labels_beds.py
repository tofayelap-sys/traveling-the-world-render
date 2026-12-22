L={
"Illustrative":"darkwater2 daq3 sanddunes13 daq5 fishingtrawler16 darkwater8 seasponge13 caveriver17 underwaterplants1 underwaterplants5 underwaterplants19 fishfeeding10 seeds7 hphone1 soundwave2 sonar1 sonar3 darkwater10 6738879 gfish3 5548130 underwatersand11 underwatersand14 underwatersand22 underwaterriver4 36034914 petroglyphs9 waterrock5 caveriver24 caveriver12 caveriver5 29906414 7009786 6979933 34476904 4121354 8325997 32145270 39598564 seasponge5 reeffish2 seasponge4 35588053 fishingnet9 lobster7 murkywater1 submarine8 murkywater2 fishingnet15 fishingtrawler4 fishingtrawler7 stoneface15 stoneface12",
"Illustrative: other fish":"gfish1 daq4 freshwaterfish1 freshwaterfish5 catfish6 fishingnet14",
"Illustrative: another river":"18410915 17909139 39324533 32596605 3149008 8803473 17117204 floodedforest3 floodedforest7 11888677 32596167 17960880 39896199 rivermouth16 rivermouth15 34207296 rivermouth14 18165099 fishingtrawler1 34037578 32585517",
"Not the Amazon: another river":"muddyriver1",
"Illustrative: another turtle species":"riverturtle4 riverturtle12 riverturtle14",
"Illustrative: sea turtle hatchlings":"turtlehatchling2 turtlehatchling4",
"Illustrative: sea dolphins":"dolphinunderwater8 dolphinunderwater11",
"Illustrative: a sea sponge":"seasponge1",
"Illustrative: desert dunes":"sanddunes17 sanddunes12 sanddunes8",
"Illustrative: Maori carving, New Zealand":"carve1",
"Illustrative: ancient rock art":"petroglyphs2",
"Illustrative: crocodile":"crocodile5",
"Illustrative: actor":"oldman2",
"Illustrative: another boat":"sonar2 sonar7 bnight4",
"Manaus, Brazil":"20256983 20256986 20256980",
"-":"statueofliberty3 37496907 10485734 7830 fruittree13 7829850 soundwave6 oilwell8 snail8 andes1 rivermouth7"}
L["-"]=L["-"].replace('7830 ','')
B={
"underwater":"seasponge13 underwaterplants5 underwaterplants19 fishfeeding10 submarine8 seasponge1 dolphinunderwater8 dolphinunderwater11 underwatersand11 underwatersand14 underwatersand22 35588053 reeffish2 seasponge4 seasponge5 daq3 daq5 gfish1 catfish6 gfish3 5548130 daq4 freshwaterfish5 lobster7 riverturtle12 underwaterplants1",
"water":"8803473 17117204 floodedforest3 11888677 34776 17909139 riverturtle14 riverturtle4 34207296 murkywater2",
"calm":"darkwater2 fishingtrawler16 darkwater8 darkwater10 39598564 bnight4 rivermouth14 18165099 caveriver17 underwaterriver4 waterrock5 fishingtrawler4 fishingtrawler7 fishingtrawler1 sonar7 39896199 murkywater1 fishingnet15",
"aerial_water":"39324533 32596605 3149008 20256983 20256986 20256980 18410915 muddyriver1 floodedforest7 sonar2 32596167 17960880 rivermouth16 rivermouth15 fishingnet9 34037578 32585517",
"beach":"fishingnet14 rivermouth7 turtlehatchling4 turtlehatchling2",
"wind":"statueofliberty3 sanddunes13 sanddunes17 sanddunes12 sanddunes8 36034914 stoneface12 stoneface15 petroglyphs9 andes1 oilwell8",
"forest":"37496907 10485734 fruittree13 7829850 carve1 petroglyphs2 oldman2 crocodile5",
"quiet":"seeds7 hphone1 soundwave6 soundwave2 sonar1 sonar3 6738879 8325997 4121354 29906414 7009786 6979933 snail8 34476904 freshwaterfish1 caveriver12 caveriver5 caveriver24"}
B["water"]=B["water"].replace('34776 ',''); L["Illustrative"]=L["Illustrative"].replace('32145270 ','')
open('amz018/labels.tsv','w').write(''.join(f'{k}\t{v}\n' for v,ks in L.items() for k in ks.split()))
open('amz018/beds.txt','w').write(''.join(f'{c} {k}\n' for c,k in B.items()))
s=set(l.split()[1] for l in open('amz018/slots.txt')); a=set(' '.join(L.values()).split()); b=set(' '.join(B.values()).split())
print('nolabel',s-a,'nobed',s-b,'extra',(a|b)-s)
