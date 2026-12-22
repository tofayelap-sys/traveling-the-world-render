import json,os,re,glob,csv,io,shutil,sys
sys.path.insert(0,'/home/user/sw'); from safe import S,wd,BAD
R='/mnt/project-files/Traveling_the_World/2026-12-20_Amazon_100_Series/'; OUT='/home/user/docs/'
P={'borodin_steppes':'Borodin, In the Steppes of Central Asia (Musopen Symphony)','grieg_morning':'Grieg, Morning Mood (Musopen Symphony)','morning':'Grieg, Morning Mood (Musopen Symphony)','grieg_aase':"Grieg, The Death of Åse (Musopen Symphony)",'funebre':'Chopin, Funeral March (Paul Pitman, piano)','hebrides':'Mendelssohn, Hebrides Overture (Musopen Symphony)','brahms1':'Brahms, Symphony No. 1, I (Musopen Symphony)','mend_italian':"Mendelssohn, Symphony No. 4 'Italian', I (Musopen Symphony Orchestra, CC0)",'saintsaens_bacchanale':'Saint-Saëns, Danse Bacchanale (United States Air Force Band)','mountainking':'Grieg, In the Hall of the Mountain King (Musopen Symphony Orchestra)','largo':"Dvořák, Symphony No. 9 'From the New World', II. Largo (Musopen)",'dvorak_largo':"Dvořák, Symphony No. 9 'From the New World', II. Largo (Musopen)",'dvorak9_ii':"Dvořák, Symphony No. 9 'From the New World', II. Largo (Musopen)",'dvorak9_i':"Dvořák, Symphony No. 9 'From the New World', I (Musopen)",'dvorak9_iii':"Dvořák, Symphony No. 9 'From the New World', III (Musopen)",'dvorak9_iv':"Dvořák, Symphony No. 9 'From the New World', IV (Musopen)",'prelude':'Chopin, Prelude Op. 28 No. 22 (CC0)','beethoven6':"Beethoven, Symphony No. 6 'Pastoral', III (Musopen)",'pastoral1':"Beethoven, Symphony No. 6 'Pastoral', I (Musopen)",'nocturne':'Chopin, Nocturne No. 21 (Diana Hughes)','williamtell':'Rossini, William Tell Overture (United States Marine Band)','brahms_hd':'Brahms, Hungarian Dance No. 1 (United States Air Force Bands)','moldau':'Smetana, Vltava (Musopen)','vltava':'Smetana, Vltava (Musopen Symphony)','eroica':"Beethoven, Symphony No. 3 'Eroica', II (Musopen Symphony)"}
tm=lambda s:f'{int(s)//60}:{int(s)%60:02d}'
def sec(t): a=t.strip().split(':'); return sum(float(x)*60**i for i,x in enumerate(a[::-1]))
LIC={}
for f in glob.glob(R+'EP0*/06_*.md'):
    for l in open(f):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if len(c)>=4 and c[0] in P and 'wikimedia' in c[3]: LIC[c[0]]=c[1:4]
base={1:'MOST_DANGEROUS_ANIMALS'}
def credit(cs):
    s=[]
    for c in cs:
        x=P[c[2].split('/')[-1][:-4]]
        if x not in s: s.append(x)
    return '; '.join(s)
if __name__=='__main__':
  for n in S:
    d=glob.glob(R+f'EP{n:03d}_*/')[0]; o=OUT+os.path.basename(d[:-1])+'/'; os.makedirs(o,exist_ok=True)
    new=json.load(open(f'/home/user/mixw/amz{n:03d}/safe/music_cues.json')); old=json.load(open(wd(n)+'/music_cues.json')); key=lambda c:c[2].split('/')[-1][:-4]
    name=json.load(open(wd(n)+'/edl_ch1.json'))['name'].rsplit('_ch',1)[0]+'_SAFE_MUSIC.mp4'
    at=lambda t,J:next((key(c) for c in J if c[0]<=t<c[1]),key(J[-1]))
    note=f'> **Updated 22 Dec 2026:** the music described here is that of `{name}` (release amz{n:03d}-4k). Earlier files of this episode still contain a commercial-label recording and should not be uploaded.'
    chg=[]
    # shot lists
    for f in glob.glob(d+'08*.csv'):
        rows=list(csv.reader(open(f,encoding='utf-8-sig',newline=''))); h=rows[0]
        if 'music' not in h: continue
        i,j=h.index('music'),h.index('start'); k=0
        for r in rows[1:]:
            q=r[i]; e=sec(r[h.index('end')]); m=(sec(r[j])+e)/2
            if q in BAD: r[i]=at(m,new); k+=1
            assert r[i] not in BAD,(n,f,r)
        b=io.StringIO(); csv.writer(b,lineterminator='\r\n' if b'\r\n' in open(f,'rb').read(3000) else '\n').writerows(rows); raw=b.getvalue()
        if open(f,'rb').read(3)==b'\xef\xbb\xbf': raw='\ufeff'+raw
        open(o+os.path.basename(f),'w',newline='',encoding='utf-8').write(raw); chg.append((os.path.basename(f),k))
    # timeline
    f=glob.glob(d+'03_*.md')[0]; L=open(f,encoding='utf-8').read().split('\n'); t=0; k=0
    if n!=1:
        for i,l in enumerate(L):
            m=re.match(r'^## .*\((\d+:\d\d)\s*[–-]\s*(\d+:\d\d)',l)
            if m: t=(sec(m[1])+sec(m[2]))/2
            if re.match(r'^- (\*\*Background music:\*\*|Music:)',l) and at(t,old) in BAD:
                x=at(t,new); k+=1
                L[i]=(f'- **Background music:** {P[x]}, public domain or CC0, ducked under voice' if 'Background' in l else re.sub(r'Music: \w+',f'Music: {x}',l))
        L.insert(1,'\n'+note)
        s='\n'.join(L); assert not re.search('scheherazade|swan ?lake|borodin_dances|tchaik5|Rimsky',s,re.I),(n,[l for l in L if re.search('scheherazade|swan ?lake|Rimsky',l,re.I)][:3])
        open(o+os.path.basename(f),'w',encoding='utf-8').write(s); chg.append((os.path.basename(f),k))
    # audio plan
    f=glob.glob(d+'06_*.md')[0]; L=open(f,encoding='utf-8').read().split('\n'); M=[]
    used={}
    for c in new: used.setdefault(key(c),[]).append(f'{tm(c[0])}–{tm(c[1])}')
    if n==1:
        rows=[f"| {', '.join(u)} | {P[x]} | {LIC[x][1] if x in LIC else {'largo':'Public domain','prelude':'CC0','mountainking':'Public domain'}[x]} | "+(LIC[x][2] if x in LIC else next(re.search(r'https://\S+',l)[0] for l in L if l.startswith('|') and {'largo':'Largo','prelude':'Prelude'}[x] in l))+' |' for x,u in used.items()]
        i=next(i for i,l in enumerate(L) if l.startswith('| Sections |')); e=i
        while L[e].startswith('|'): e+=1
        L[i:e]=['| Used | Piece and performer | Licence | Source page |','|---|---|---|---|']+rows
    elif n==6:
        i=next(i for i,l in enumerate(L) if l.startswith('| Start | End | Piece')); e=i
        while L[e].startswith('|'): e+=1
        L[i+2:e]=[f'| {tm(c[0])} | {tm(c[1])} | {key(c)} | File:{LIC[key(c)][0]} | {LIC[key(c)][1]} |' for c in new]
    else:
        i=next(i for i,l in enumerate(L) if l.startswith('| Slug |')); e=i
        while L[e].startswith('|'): e+=1
        L[i+2:e]=[f'| {x} | {LIC[x][0]} | {LIC[x][1]} | {LIC[x][2]} | '+', '.join(u)+' |' for x,u in used.items()]
    L.insert(1,'\n'+note); s='\n'.join(L); b=re.findall(r'.*(?:scheherazade|swan ?lake|borodin_dances|tchaik5|Rimsky|Blech|Fricsay).*',s,re.I)
    if b: print('LEFT',n,[x[:200] for x in b])
    open(o+os.path.basename(f),'w',encoding='utf-8').write(s); chg.append((os.path.basename(f),len(used)))
    # description credit
    f=glob.glob(d+'04_*.md')[0]; s=open(f,encoding='utf-8').read(); cr=f'Music (public domain or CC0, via Wikimedia Commons): {credit(new)}.'
    ex=re.search(r'^Music[ (:].*$',s,re.M)
    if ex: s=s.replace(ex[0],cr+(' Ambience and sound effects were created for this film.' if n==1 else '')); s=re.sub(r' Music: public-domain and CC0 recordings via Wikimedia Commons\.','',s)
    else:
        s,c=re.subn(r' Music: public-domain [^\n]*?(?=Narration:)',' ',s); assert c==1,(n,c)
        s=re.sub(r'^(Footage: .*)$',lambda m:m[1]+'\n'+cr,s,count=1,flags=re.M)
    assert cr in s and not re.search('scheherazade|swan lake|Blech|Rimsky',s,re.I),n
    open(o+os.path.basename(f),'w',encoding='utf-8').write(s); chg.append((os.path.basename(f),len(cr)))
    print(n,name,chg)
