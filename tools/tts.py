import sys,os,soundfile as sf
from kokoro_onnx import Kokoro
os.chdir('/home/user/sw')
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
FIX=[('Charmey','Shar-MAY'),('Leukerbad','LOY-ker-bahd'),('Gemmi','GEM-ee'),('Appenzell','AH-pen-tsel'),('Fribourg','Free-BOOR'),("L'Etivaz",'Lay-tee-VAH'),('Emmentaler','EM-en-tah-ler'),('Vaud','Voh'),('Aarmühle','AHR-mew-leh'),('Unspunnen','OON-shpoon-en'),('Höhematte','HUR-eh-mah-teh'),('Höheweg','HUR-eh-vayg'),('Kursaal','KOOR-zahl'),('Harder Kulm','HAR-der Koolm'),('Unterseen','OON-ter-zayn'),('Lake Thun','Lake Toon'),('Iseltwald','EE-zelt-vahld'),('Giessbach','GEES-bahk'),('Unterwalden','OON-ter-vahl-den'),('Matten','MAH-ten'),('BLS','B L S'),('Trümmelbach','TROOM-el-bahk'),('Staubbach','SHTOWB-bahk'),('Mürrenbach','MUR-en-bahk'),('Mürren','MUR-en'),('Schmadribach','SHMAH-dree-bahk'),('Schmadri','SHMAH-dree'),('Stechelberg','SHTECK-el-berg'),('Lütschine','LOOT-shee-neh'),('Goethe','GUR-tuh'),('Mönch','Munk'),('Brienz','bree-ENTS'),('Aare','AH-reh'),('Reuel','ROO-el'),('Wengen','VENG-en'),('Breithorn','BRITE-horn'),('Grindelwald','GRIN-del-vald'),('Eigerwand','EYE-ger-vahnt'),('Eiger','EYE-ger'),('Mordwand','MORT-vahnt'),('Nordwand','NORT-vahnt'),('Vörg','Ferg'),('Bachalpsee','BAHK-alp-zay'),('Jungfraujoch','YOONG-frow-yock'),('Kleine Scheidegg','KLY-neh SHY-deg'),('Wetterhorn','VET-er-horn'),('Heckmair','HECK-my-er'),('Kasparek','KAS-pa-rek'),('Egere','EH-geh-reh'),('Interlaken','IN-ter-lah-ken'),('Lauterbrunnen','LOW-ter-broon-en'),('Bohren','BOR-en'),('Almer','AHL-mer'),('Oberland','OH-ber-lahnd'),('Anderl','AHN-derl'),('Jungfrau','YOONG-frow')]
ep,voice,sp=sys.argv[1],sys.argv[2],float(sys.argv[3])
os.makedirs(f'{ep}/tts',exist_ok=True)
for l in open(f'{ep}/script.txt'):
    if not l.startswith('P'): continue
    pid,sec,t=l.rstrip('\n').split('|',2)
    out=f'{ep}/tts/{pid}.wav'
    if os.path.exists(out): continue
    s=t
    for a,b in FIX: s=s.replace(a,b)
    a,sr=k.create(s,voice=voice,speed=sp,lang='en-us')
    sf.write(out,a,sr); print(pid,round(len(a)/sr,1),flush=True)
