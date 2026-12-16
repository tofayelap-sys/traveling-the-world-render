# tag14.py EP : footage tags per scene (keyword match first, then chapter defaults) -> EP/beat_tags.tsv
import re,sys
E=sys.argv[1]
KW=[('hagia',r'hagia sophia|great church|dome|mosaic|justinian'),('cistern',r'cistern|medusa|underground water|tunnel|passage|drain'),
('tunnel',r'tunnel'),('ancient',r'göbekli|karahan|pillar|stone age|hunter|neolithic|t-shaped|hittite|hattusa|troy|ruins?'),('carving',r'carv|relief|fox|vulture|scorpion'),
('stars',r'stars|night sky|eclipse|moon'),('ephesus',r'ephesus|celsus|artemis|herostratus|theatre|theater'),('pamukkale',r'pamukkale|hierapolis|terrace|travertine|pluto|hot spring|cleopatra'),
('lycia',r'lycia|rock tomb|myra|nicholas|patara'),('roman',r'roman|column|amphitheat|aqueduct|nemrut|commagene|antioch'),('cappadocia',r'cappadoc|fairy chimney|balloon|göreme|goreme|valley'),
('cave',r'derinkuyu|underground city|cave|kaymakl|chamber|beneath|lemon'),('istanbul',r'constantinople|byzanti|istanbul|golden horn|city'),('sea',r'ships?|fleet|navy|sea of marmara|boats?'),
('battle',r'siege|army|soldier|cannon|janissar|war|battle|sword|regiment|trench'),('horses',r'horse|cavalry|steppe|nomad|rider'),('bursa',r'bursa|osman|orhan'),
('edirne',r'edirne|selimiye|adrianople'),('mosque',r'mosque|minaret|sinan|süleymaniye|suleymaniye|blue mosque|call to prayer|prayer'),('topkapi',r'topkapı|topkapi|palace|harem|sultan|relic|kafes|kösem|hürrem|suleiman'),
('dolmabahce',r'dolmabahçe|dolmabahce|atatürk|ataturk|republic|1923|9:05|ankara'),('ankara',r'ankara|anıtkabir|parliament'),('canakkale',r'gallipoli|çanakkale|dardanelles|nusret|anzac|anafarta'),
('flag',r'flag|independence|nation'),('galata',r'galata|hezarfen|tower'),('bazaar',r'bazaar|market|merchant|spice|trade|caravan'),('cats',r'\bcats?\b|kitten'),('simit',r'simit|bread|balık|fish'),
('tea',r'\btea\b|çay|rize'),('coffee',r'coffee'),('tulip',r'tulip'),('dervish',r'rumi|dervish|sema|mevlevi|shams|ney|whirl'),('konya',r'konya|seljuk|caravanserai|sultanhan'),
('sweets',r'baklava|lokum|delight|sweet|pistachio|sugar'),('kebab',r'kebab|döner|doner|iskender|köfte|kofte|kahvaltı|breakfast|food|grill'),('carpet',r'carpet|kilim|weav|nazar'),
('hammam',r'hamam|hammam|bath'),('coast',r'coast|ölüdeniz|oludeniz|kekova|beach|bay|turquoise'),('paraglide',r'paraglid|babadağ'),('antalya',r'antalya|yanartaş|chimaera|olympos|flame'),
('kas',r'kaş|kas|kekova|sunken'),('blacksea',r'black sea|sumela|rize|hamsi|trabzon|green|mist|forest'),('mountains',r'ararat|mountain|peak|snow|volcano|van'),
('mardin',r'mardin|hasankeyf|tigris|mesopotamia|akdamar|ani\b|armenian'),('rescue',r'earthquake|rescue|rubble|collapsed'),('village',r'village|farmer|wheat|harvest|field|grain'),
('night',r'night|lantern|lights'),('islam',r'islam|quran|hadith|prophet|faith|muslim')]
DEF={'OPEN':['hagia','cistern','istanbul'],'CH01':['ancient','carving','stars','village'],'CH02':['ancient','roman','horses','village'],'CH03':['ephesus','pamukkale','roman','lycia'],
'CH04':['cappadocia','cave'],'CH05':['istanbul','hagia','cistern','sea'],'CH05B':['konya','horses','bursa','ancient'],'CH06':['istanbul','battle','sea','mosque','night'],
'CH07':['mosque','topkapi','istanbul','edirne','tulip','coffee'],'CH07B':['topkapi','battle','dolmabahce','mosque'],'CH08':['canakkale','flag','dolmabahce','ankara','battle'],
'CH09':['istanbul','galata','bazaar','cats','simit','tea','night'],'CH10':['dervish','konya','sweets','kebab','carpet','village'],'CH11':['antalya','coast','kas','lycia','blacksea','mountains','paraglide'],
'CH12':['rescue','mardin','istanbul','sea','night'],'CH13':['hagia','cistern','istanbul','ancient','night']}
o=open(f'{E}/beat_tags.tsv','w')
for l in open(f'{E}/script.txt'):
    if not l.startswith('P'): continue
    p,s,t=l.rstrip('\n').split('|',2); tl=t.lower(); hit=[]
    for tag,rx in KW:
        m=[x.start() for x in re.finditer(rx,tl)]
        if m: hit.append((min(m),tag))
    tags=[x for _,x in sorted(hit)]
    tags=[x for x in tags if x in DEF[s]]+[x for x in tags if x not in DEF[s]][:2]
    for d in DEF[s]:
        if d not in tags: tags.append(d)
    o.write(f'{p}\t{s}\t{",".join(tags)}\n')
