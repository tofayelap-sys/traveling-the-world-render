import json,urllib.request,urllib.parse,time
UA={'User-Agent':'TravelingTheWorldRender/1.0 (documentary production)'}
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode()
        except Exception as e: print('retry',e); time.sleep(20)
    return ''
for l in open('tools/music_info.txt'):
    l=l.strip()
    if not l: continue
    print('=====',l,flush=True)
    if l.startswith('File:'): print(get('https://commons.wikimedia.org/w/index.php?action=raw&title='+urllib.parse.quote(l.replace(' ','_')))[:3500])
    else: print(json.dumps(json.loads(get('https://archive.org/metadata/'+l) or '{}').get('metadata',{}),indent=1)[:4000])
    time.sleep(3)
