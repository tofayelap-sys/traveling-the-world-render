# music.py EPDIR : for each line "slug|search terms" in EPDIR/music.txt, search Wikimedia Commons (File namespace),
# keep the first Musopen/PD audio file whose LicenseShortName is Public domain / CC0, download it to EPDIR/music/slug.ogg,
# and write EPDIR/music/licences.tsv (slug, title, licence, artist, url, description page)
import sys,os,json,urllib.request,urllib.parse,time,re
E=sys.argv[1]; os.makedirs(f'{E}/music',exist_ok=True)
UA={'User-Agent':'TravelingTheWorldRender/1.0 (documentary production; github.com/tofayelap-sys)'}
def api(**p):
    p.update(format='json')
    for i in range(12):
        try:
            r=urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p),headers=UA),timeout=60)
            j=json.load(r)
            if 'too-busy' in str(j.get('error',{}).get('code','')): print('busy, sleep 60'); time.sleep(60); continue
            time.sleep(2); return j
        except urllib.error.HTTPError as e:
            ra=int(e.headers.get('Retry-After','30')); print('HTTP',e.code,'sleep',ra); time.sleep(ra+5)
    raise SystemExit('api failed')
out=open(f'{E}/music/licences.tsv','a')
XF=open(f'{E}/music_filter.txt').read().strip() if os.path.exists(f'{E}/music_filter.txt') else 'musopen'

for line in open(f'{E}/music.txt'):
    line=line.strip()
    if not line or line.startswith('#'): continue
    slug,q=line.split('|',1)
    if os.path.exists(f'{E}/music/{slug}.ogg'): continue
    rr=api(action='query',list='search',srnamespace=6,srsearch=q+' filetype:audio',srlimit=15); res=rr.get('query',{}).get('search',[])
    if not res: print('no results',q,str(rr)[:300]); continue
    ok=None
    for r in res:
        t=r['title']
        ii=api(action='query',titles=t,prop='imageinfo',iiprop='url|size|extmetadata').get('query',{}).get('pages',{})
        if not ii: continue
        info=list(ii.values())[0]['imageinfo'][0]; md=info.get('extmetadata',{})
        lic=md.get('LicenseShortName',{}).get('value','')
        art=re.sub('<[^>]+>','',md.get('Artist',{}).get('value',''))
        print(slug,'|',t,'|',lic,'|',art[:60])
        if re.search(r'public domain|^pd|cc0',lic,re.I) and (re.search(XF,t+art,re.I) or re.search(r'musopen|rossini|beethoven|dvorak|dvořák|smetana|grieg|vltava|moldau|peer gynt|debussy|tchaikovsky|mendelssohn|schubert|chopin|dvorak|brahms|wagner|valkyr',t+art,re.I)) and not re.search(r'NBC|Toscanini|Hmv',t):
            ok=(t,lic,art,info['url'],info['descriptionurl']); break
    if not ok: print('NO PD FILE for',slug); continue
    dst=f'{E}/music/{slug}.ogg'
    for i in range(6):
        try:
            open(dst,'wb').write(urllib.request.urlopen(urllib.request.Request(ok[3],headers=UA),timeout=300).read()); break
        except urllib.error.HTTPError as e:
            ra=int(e.headers.get('Retry-After','30')); print('dl HTTP',e.code,'sleep',ra); time.sleep(ra+5)
    out.write('\t'.join([slug,*ok])+'\n'); out.flush(); time.sleep(3)
print('MUSIC_DONE')
