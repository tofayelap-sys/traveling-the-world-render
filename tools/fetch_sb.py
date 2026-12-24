# fetch_sb.py : Scott Buckley library (CC BY 4.0, credit in every video description) -> out/*.mp3 + index.tsv
# musiclib/sb_want.txt lists track-page slugs. Reads each page's "MP3 (Full Mix)" link. Slow, one file at a time.
import urllib.request,re,time,os,subprocess
UA={'User-Agent':'StockMediaFetcher/1.0'}; os.makedirs('out',exist_ok=True)
def get(u,t=120): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
R=[]
for s in open('musiclib/sb_want.txt').read().split():
    try:
        h=get(f'https://www.scottbuckley.com.au/library/{s}/').decode('utf8','ignore'); time.sleep(1)
        L=list(dict.fromkeys(re.findall(r'https?://[^"\'\s<>]+?\.mp3',h)))
        if 'CC-BY' not in h or not L: print('NONE',s,'no licence text or link',len(h),L[:3],flush=True); continue
        b=get(L[0].replace('http://','https://'),300)
    except Exception as e: print('NONE',s,e,flush=True); time.sleep(2); continue
    f=f'out/{s}.mp3'; open(f,'wb').write(b)
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:format_tags=title,artist','-of','default=nw=1',f],capture_output=True,text=True).stdout.replace('\n',' | ')
    print('OK',s,len(b)//1000,'k',d,L[1:3],flush=True); R.append(f'{s}\t{L[0]}\t{d}'); time.sleep(2)
open('out/index.tsv','w').write('\n'.join(R)+'\n')
