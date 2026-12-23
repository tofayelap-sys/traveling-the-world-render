# commons_audio.py EPDIR : fetch EPDIR/audio_prefix.txt lines "kind|slug|prefix1;prefix2" (kind = sfx or music) from Wikimedia
# Commons with list=allimages (file-name prefix, no search backend). sfx: PD/CC0/CC BY(-SA); music: PD/CC0 only.
# Writes EPDIR/<kind>/<slug>.<ext> and <kind>/licences.tsv; lists the other audio names found, for a second pass.
import sys,os,json,urllib.request,urllib.parse,time,re
E=sys.argv[1]; UA={'User-Agent':'StockMediaFetcher/1.0'}; T0=time.time()
def api(**p):
    p.update(format='json')
    for i in range(6):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p),headers=UA),timeout=60)); time.sleep(1); return j
        except urllib.error.HTTPError as e: print('HTTP',e.code,flush=True); time.sleep(int(e.headers.get('Retry-After','15'))+2)
        except Exception as e: print(e,flush=True); time.sleep(5)
    return {}
for line in open(f'{E}/audio_prefix.txt'):
    if not line.strip() or time.time()-T0>1300: continue
    kind,slug,pre=line.strip().split('|'); os.makedirs(f'{E}/{kind}',exist_ok=True); done=False; seen=[]
    for p in pre.split(';'):
        if done: break
        ims=api(action='query',list='allimages',aiprefix=p[:1].upper()+p[1:],ailimit=200,aiprop='url|size|extmetadata|mime').get('query',{}).get('allimages',[])
        for a in ims:
            if not re.search(r'\.(ogg|oga|wav|flac|mp3|opus)$',a['name'],re.I): continue
            md=a.get('extmetadata',{}); lic=md.get('LicenseShortName',{}).get('value',''); art=re.sub('<[^>]+>','',md.get('Artist',{}).get('value',''))
            seen.append(f"{a['name']} [{lic}] {a.get('size',0)//1000}k")
            ok=re.search(r'public domain|^pd|cc0',lic,re.I) or (kind=='sfx' and re.search(r'^cc by(-sa)? ?[1234]',lic,re.I))
            if not ok or done or re.search(r'pronunc|LL-Q|\bword\b',a['name'],re.I) or (kind=='music' and a.get('size',0)<1500000) or a.get('size',0)<20000: continue
            ext=os.path.splitext(a['name'])[1].lower()
            try: open(f'{E}/{kind}/{slug}{ext}','wb').write(urllib.request.urlopen(urllib.request.Request(a['url'],headers=UA),timeout=300).read())
            except Exception as e: print('dl',e); time.sleep(8); continue
            open(f'{E}/{kind}/licences.tsv','a').write('\t'.join([slug,'File:'+a['name'],lic,art.strip()[:80],a['url'],a.get('descriptionurl','')])+'\n'); done=True; time.sleep(2)
    print(('OK ' if done else 'NONE ')+slug,'|',' ; '.join(seen[:14]),flush=True)
