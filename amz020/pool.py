# pool.py : used clip ids of every earlier episode -> used_edl_ids.txt; known, unused, landscape clips -> pool.tsv (id W H fps dur slug)
import glob,json,re,subprocess,os
used=set()
for f in ['amz019/used_edl_ids.txt']: used|=set(open(f).read().split())
for f in glob.glob('amz0*/edl_all.json')+glob.glob('/tmp/edl/*.json'):
    if not f.startswith('amz020/') and 'amz020' not in f: used|={re.sub(r'w\d+$','',s['id']) for s in json.load(open(f))['shots']}
open('amz020/used_edl_ids.txt','w').write('\n'.join(sorted(used)))
slug={}
for f in glob.glob('amz0*/slugs.tsv'):
    for l in open(f):
        a=l.rstrip('\n').split('\t')
        if len(a)>1 and a[1]: slug.setdefault(a[0],a[1])
if os.path.exists('amz011/cand_raw.txt'):
    for l in open('amz011/cand_raw.txt'):
        a=l.split(None,2)
        if len(a)==3: slug.setdefault(a[1],a[2].strip())
rows={}
for f in glob.glob('amz0*/probe/*.tsv')+glob.glob('ep*/probe/probe.tsv'):
    for l in open(f):
        a=l.rstrip('\n').split('\t')
        if len(a)<6 or not a[1].isdigit(): continue
        m=re.search(r'/video-files/(\d+)/',a[5])
        if m: a[0]=m[1]
        try: d=float(a[4] or 0)
        except ValueError: continue
        if int(a[1])>=1920 and int(a[1])>int(a[2]) and d>=5.5 and a[0] not in used:
            if a[0] not in rows or int(a[1])>int(rows[a[0]][1]): rows[a[0]]=a+[f]
with open('amz020/pool.tsv','w') as o:
    for i,a in rows.items(): o.write('\t'.join(a[:6]+[slug.get(i,''),a[6]])+'\n')
print(len(used),len(rows),sum(int(a[1])>=3840 and 'amz' in a[6] for a in rows.values()))
