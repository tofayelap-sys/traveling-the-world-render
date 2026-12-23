import json, sys
ep, out = sys.argv[1], sys.argv[2]
T = json.load(open(f'{ep}/timeline.json'))
parts = {}
for s in T['sections']: parts.setdefault(s['sec'].split()[0], []).append(s)
def ts(x):
    x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=int(x%60)
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'
def nice(sec):
    n = sec.split(' ',1)[1].title().replace("'S","'s").replace('Mig','MiG')
    return {'Cold Open':'Opening','End':'Coming up next'}.get(n,n)
P = {
 'P1':('Older Than Rome','A 5,500-year-old shoe. The oldest winery on Earth. A capital founded before Rome. Part 1 travels from the Areni-1 cave to Mount Ararat, Erebuni fortress and Yerevan, the Pink City.'),
 'P2':('The First Christian Nation','In 301 AD Armenia became the first country to adopt Christianity as its state religion. Part 2: Khor Virap, Etchmiadzin, Zvartnots, the pagan temple of Garni, Geghard carved into the rock, and the alphabet that saved a nation.'),
 'P3':('Tatev, Noravank and the Wild South','A record-breaking cable car over a canyon (Guinness: longest non-stop double-track cable car), a cave town, the Devil\'s Bridge and the red cliffs of Noravank. Part 3 explores Armenia\'s wild south, from Tatev to Areni wine country and Zorats Karer, "Armenia\'s Stonehenge".'),
 'P4':('Lake Sevan and the Green North','Soviet planners nearly drained one of the largest high-altitude lakes in the world. Part 4: Lake Sevan, Sevanavank, Dilijan "Armenian Switzerland", Haghartsin, Goshavank, the Debed Canyon monasteries and the village that built the MiG.'),
 'P5':('1915 and 1988: Surviving the Unthinkable','The Armenian Genocide of 1915, the stand at Musa Dagh, the man who coined the word "genocide", Sardarapat, and the 1988 Spitak earthquake. Part 5 tells how a nation survived and rebuilt.'),
 'P6':('Armenia Today: Is It Safe to Visit?','Independence, Karabakh, and the Armenia travelers find today: is it safe, what does it cost, the Vernissage market, Mount Aragats, Yerevan nights, a wine revival and a booming tech scene.'),
 'P7':('Food, Music and the Armenian Soul','Lavash, khorovats, apricots and pomegranates, the duduk, Vardavar water fights, the brandy Churchill loved, and an Armenian diaspora that reaches all the way to Los Angeles.'),
}
TAGS = ['armenia','armenia documentary','armenia travel','armenia 4k','oldest christian country','first christian nation','yerevan','lake sevan','geghard monastery','tatev monastery','noravank','garni temple','mount ararat','khor virap','etchmiadzin','dilijan','armenian history','armenia drone','armenia travel guide','is armenia safe','caucasus travel','armenian food','travel documentary']
CRED = ('Music: public-domain and CC0 recordings from Wikimedia Commons (Rimsky-Korsakov, Borodin, Grieg, Dvořák, Mozart, Saint-Saëns).\n'
        'Sound: "Waterfall and birds sounds" by Blight55, CC BY-SA 4.0 (Wikimedia Commons); "rbh-thunder-storm" by RHumphries, CC BY 3.0 (Wikimedia Commons).\n'
        'Footage: Pexels and Pixabay (free licences). Some named places are shown with illustrative footage, marked on screen.\n'
        'Narration voice is AI-generated (Kokoro TTS).')
meta = []; L = ['# YouTube SEO package — Armenia, 7 parts', '',
  'Channel: Traveling the World (@travelingtheworldusa). All parts upload as PRIVATE. Audience: USA.', '',
  '## Search research', 'Top phrases people search about Armenia (vidIQ keyword data + the reference video "ARMENIA | The oldest Christian country in the world", 326K views): armenia, armenia travel, yerevan, lake sevan, geghard monastery, tatev, mount ararat, is armenia safe, armenian food, armenia documentary. Each part title leads with the strongest phrase and each description has place-name chapters.', '',
  '## Playlist', 'Title: ARMENIA 4K — The Oldest Christian Country in the World (Full Documentary, 7 Parts)', '',
  '## Thumbnail concept', 'Drone shot of Tatev or Khor Virap with Mount Ararat behind. Big text: "OLDER THAN ROME" (Part 1), "FIRST CHRISTIAN NATION" (Part 2), "CABLE CAR OVER A CANYON" (Part 3), "THEY NEARLY DRAINED IT" (Part 4), "THEY SURVIVED" (Part 5), "IS IT SAFE?" (Part 6), "ARMENIA IN L.A.?" (Part 7).', '',
  '## Pinned comment', 'Which place in Armenia would you visit first: Tatev, Geghard, Lake Sevan or Noravank? Tell us below. The full journey is in the playlist, Part 1 to Part 7.', '']
for i,(k,secs) in enumerate(parts.items(),1):
    a = secs[0]['t0']; sub, hook = P[k]
    title = f'ARMENIA 4K | The Oldest Christian Country in the World | Part {i}: {sub}'
    if len(title) > 100: title = f'ARMENIA 4K | Oldest Christian Country | Part {i}: {sub}'
    ch = '\n'.join(f'{ts(s["t0"]-a)} {nice(s["sec"])}' for s in secs)
    nxt = f'Next: Part {i+1} — {P["P"+str(i+1)][0]}.' if i < 7 else 'This is the final part. Start from Part 1 to see the whole journey.'
    desc = (f'{hook}\n\nPart {i} of 7 of our full Armenia travel documentary in 4K. {nxt}\n\nCHAPTERS\n{ch}\n\n'
            f'#Armenia #ArmeniaTravel #Yerevan #TravelDocumentary #4K\n\n{CRED}')
    assert len(title) <= 100 and len(desc.encode()) < 5000, (title, len(desc))
    meta.append({'part': i, 'title': title, 'description': desc, 'tags': TAGS, 'file': f'arm01_ch{i}'})
    L += [f'## Part {i}', f'**Title:** {title}', '', '**Description:**', '```', desc, '```', '']
L += ['## Tags (all parts)', ', '.join(TAGS), '', '## Social post',
      'Armenia is older than Rome, was the first Christian nation, and hides a monastery on the edge of a canyon. Our new 7-part 4K documentary is out now on Traveling the World.']
open(f'{out}/02_YOUTUBE_SEO.md','w').write('\n'.join(L)); json.dump(meta, open(f'{out}/uplika_meta.json','w'), indent=1)
print([len(m['title']) for m in meta], [len(m['description'].encode()) for m in meta])
