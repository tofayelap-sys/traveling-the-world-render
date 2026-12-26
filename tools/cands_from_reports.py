"""cands_from_reports.py EP TRANSCRIPT ID...: agent clip lists -> EP/candidates.txt + slugs.tsv, skipping ids used by earlier episodes and non-place slugs"""
import sys,json,re,glob,os
ep,tr,ids=sys.argv[1],sys.argv[2],set(sys.argv[3:])
bad=re.compile(r'budva|kotor|perast|sveti|petrovac|montenegr|bratislav|wroclaw|belgrade|albania|sarande|turk|istanbul|galata|piran|miramare|ital|trieste|pescara|silvi|puglia|apulia|hawaii|cartoon|3d|astronaut|superhero|baby|business-man|ai-generated|serbia|bosnia|greec|santorini|amalfi|norway|herceg|slovenia|paris|spain|portug|taghan|pliva',re.I)
used=set()
for f in glob.glob('*/candidates.txt'):
    if f.startswith(ep+'/'): continue
    for l in open(f):
        a=l.split()
        if a and not l.startswith('#'): used.add(a[0])
rep={}
for l in open(tr):
    try: d=json.loads(l)
    except: continue
    s=json.dumps(d,ensure_ascii=False)
    if 'agent-message from=' not in s: continue
    def walk(x):
        if isinstance(x,str): yield x
        elif isinstance(x,dict):
            for v in x.values(): yield from walk(v)
        elif isinstance(x,list):
            for v in x: yield from walk(v)
    for t in walk(d):
        for m in re.finditer(r'<agent-message from=\\?"(\w+)\\?">(.*?)</agent-message>',t,re.S):
            if m[1] in ids: rep.setdefault(m[1],m[2])
out={};slug={};n={}
sk=0
for a,t in rep.items():
    w='x'
    for l in t.split('\n'):
        l=l.strip()
        m=re.match(r'#+ (.+)',l)
        if m: w=m[1].split()[0]; continue
        url='-'
        m=re.search(r'(https://cdn\.pixabay\.com/video/\d+/\d+/\d+/(\d+)\S*_large\.mp4)',l)
        if m: i='px'+m[2];url=m[1];sl=re.split(r'\s\|\s',l);sl=sl[1] if sl[0].isdigit() else sl[0]
        else:
            m=re.match(r'[-*]?\s*(\d{6,9})[\s|:]+([a-z0-9][\w-]+)',l)
            if not m: continue
            i,sl=m[1],m[2]
        if bad.search(sl) or i in used: sk+=1; continue
        if i in out: continue
        k=re.sub(r'[^a-z]','',w.lower())[:10] or 'x'
        n[k]=n.get(k,0)+1
        out[i]=(('px' if url!='-' else '')+k+str(n[k]),url); slug[i]=(sl,w)
print(len(rep),'reports',len(out),'clips',sk,'skipped'); print(n)
mode='a' if os.environ.get('APPEND') else 'w'
with open(ep+'/candidates.txt',mode) as f:
    if mode=='w': f.write('# id key\n')
    for i,(k,u) in out.items(): f.write(f'{i} {k}'+(f' {u}' if u!='-' else '')+'\n')
with open(ep+'/slugs.tsv',mode) as f:
    for i,(s,w) in slug.items(): f.write(f'{i}\t{s}\t{w}\n')
