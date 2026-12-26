# music.py EPDIR : for each line "slug|search terms" in EPDIR/sfx.txt, search Wikimedia Commons (File namespace),
# keep the first Musopen/PD audio file whose LicenseShortName is Public domain / CC0, download it to EPDIR/sfx/slug.ogg,
# and write EPDIR/sfx/licences.tsv (slug, title, licence, artist, url, description page)
import sys,os,json,urllib.request,urllib.parse,time,re
E=sys.argv[1]; os.makedirs(f'{E}/sfx',exist_ok=True)
UA={'User-Agent':'StockMediaFetcher/1.0'}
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
out=open(f'{E}/sfx/licences.tsv','a')
for line in open(f'{E}/sfx.txt'):
    line=line.strip()
    if not line or line.startswith('#'): continue
    slug,q,*m=line.split('\t') if '\t' in line else line.split('|'); must=m[0] if m else ''   # optional 3rd field: a pattern the file title must hold
    import glob
    if glob.glob(f'{E}/sfx/{slug}.*'): continue
    ok=None
    pg=api(action='query',generator='search',gsrnamespace=6,gsrsearch=q+' filetype:audio',gsrlimit=30,prop='imageinfo',iiprop='url|size|extmetadata').get('query',{}).get('pages',{})
    for r in sorted(pg.values(),key=lambda x:x.get('index',99)):
        t=r['title']; info=(r.get('imageinfo') or [{}])[0]; md=info.get('extmetadata',{})
        lic=md.get('LicenseShortName',{}).get('value',''); art=re.sub('<[^>]+>','',md.get('Artist',{}).get('value','')).strip().replace('\n',' ')
        print(slug,'|',t,'|',lic,'|',art[:50],'|',info.get('size'))
        if ok or (must and not re.search(must,t,re.I)) or re.search(r'LL-Q|\bstory\b',t): continue
        if re.search(r'public domain|^pd|cc0|cc by ?[234]',lic,re.I) and not re.search(r'-sa|-nc|-nd',lic,re.I) and 20000<info.get('size',0)<40e6: ok=(t,lic,art,info['url'],info['descriptionurl'])
    if not ok: print('NO PD FILE for',slug); continue
    dst=f'{E}/sfx/{slug}'+os.path.splitext(ok[3].split('?')[0])[1]
    for i in range(6):
        try:
            open(dst,'wb').write(urllib.request.urlopen(urllib.request.Request(ok[3],headers=UA),timeout=300).read()); break
        except urllib.error.HTTPError as e:
            ra=int(e.headers.get('Retry-After','30')); print('dl HTTP',e.code,'sleep',ra); time.sleep(ra+5)
    out.write('\t'.join([slug,*ok])+'\n'); out.flush(); time.sleep(3)
print('SFX_DONE')
