# fetch_sb.py : Scott Buckley library (CC BY 4.0, credit in every video description) -> out/*.mp3 + index.tsv
# musiclib/sb_want.txt lists slugs. Slow, one file at a time.
import urllib.request,re,time,os,subprocess,html
UA={'User-Agent':'StockMediaFetcher/1.0'}; os.makedirs('out',exist_ok=True)
def get(u,t=120): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
seen={}
for p in range(1,30):
    try: h=get('https://www.scottbuckley.com.au/library/'+(f'page/{p}/' if p>1 else '')).decode('utf8','ignore')
    except Exception as e: print('page',p,e); break
    new=0
    for m in re.finditer(r'https?://[^"\']*?/wp-content/audio/(sb_[\w-]+)\.mp3',h):
        if m[1] not in seen: seen[m[1]]=m[0]; new+=1
    if p==1: print(len(h),re.findall(r'href="(https://www\.scottbuckley\.com\.au/library/[^"]+)"',h)[:60])
    time.sleep(3)
    if not new and p>2: break
print('listed',len(seen),' '.join(sorted(seen)))
R=[]
for s in open('musiclib/sb_want.txt').read().split():
    u=seen.get('sb_'+s,f'https://www.scottbuckley.com.au/wp-content/audio/sb_{s}.mp3').replace('http://','https://')
    try: b=get(u,300)
    except Exception as e: print('NONE',s,e,flush=True); time.sleep(2); continue
    f=f'out/sb_{s}.mp3'; open(f,'wb').write(b)
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:format_tags=title,artist,genre,comment','-of','default=nw=1',f],capture_output=True,text=True).stdout.replace('\n',' | ')
    print('OK',s,len(b)//1000,'k',d,flush=True); R.append(f'{s}\t{u}\t{d}'); time.sleep(4)
open('out/sb_index.tsv','w').write('\n'.join(R)+'\n')
