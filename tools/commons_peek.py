# commons_peek.py EPDIR : for each "key|File:title" in EPDIR/pick.txt fetch the file once and write a 40-frame sheet EPDIR/probe/peek_<key>.jpg + peek.tsv
import sys,os,json,urllib.request,urllib.parse,subprocess,re,time
E=sys.argv[1]; os.makedirs(f'{E}/probe',exist_ok=True); UA='StockMediaFetcher/1.0'; out=open(f'{E}/probe/peek.tsv','w')
for l in open(f'{E}/pick.txt'):
    if '|' not in l: continue
    k,t,*rg=l.strip().split('|')
    q=urllib.parse.urlencode(dict(action='query',titles=t,prop='imageinfo',iiprop='url|size|extmetadata',format='json'))
    for i in range(6):
        try: j=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+q,headers={'User-Agent':UA}),timeout=60)); break
        except Exception as e: print(e); time.sleep(40)
    p=list(j['query']['pages'].values())[0]
    if 'imageinfo' not in p: print('MISSING',t); continue
    ii=p['imageinfo'][0]; md=ii['extmetadata']; g=lambda x:re.sub('<[^>]+>','',md.get(x,{}).get('value','')).strip().replace('\n',' ')[:120]
    url=ii['url'].split('?')[0]; r=subprocess.run(['curl','-sSfL','--retry','5','-A',UA,'-o','/tmp/v',url])
    if r.returncode: print('FAIL',k,r.returncode); continue
    pr=lambda a:subprocess.run(['ffprobe','-v','error',*a,'-of','csv=p=0','/tmp/v'],capture_output=True,text=True).stdout.strip()
    d=float(pr(['-show_entries','format=duration'])); st=pr(['-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,color_transfer'])
    fs=[]; subprocess.run('rm -f /tmp/p*.jpg',shell=True)
    TS=[d*(i+.5)/40 for i in range(40)]
    if rg: TS=[float(a.split('-')[0])+j for a in rg[0].split(',') for j in range(int(float(a.split('-')[1])-float(a.split('-')[0])))]
    for i,s in enumerate(TS):
        f=f'/tmp/p{i:03d}.jpg'
        subprocess.run(['ffmpeg','-v','error','-ss',f'{s:.1f}','-i','/tmp/v','-frames:v','1','-vf',f'scale=384:-2,drawtext=text={s:.0f}:fontsize=26:fontcolor=yellow:box=1:boxcolor=black','-y',f])
        if os.path.exists(f): fs+=['(',f,'-gravity','NorthWest','-fill','yellow','-undercolor','black','-pointsize','20','-annotate','+3+3',f'{s:.0f}',')']
    subprocess.run(['montage',*[x for x in fs if x.startswith('/tmp')],'-tile','6x','-geometry','+2+2','-quality','80',f'{E}/probe/peek_{k}.jpg'])
    out.write('\t'.join([k,t,st,f'{d:.1f}',g('LicenseShortName'),g('Artist'),url,ii['descriptionurl']])+'\n'); out.flush(); print(k,st,d)
