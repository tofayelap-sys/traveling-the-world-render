import json, re, sys, os, textwrap
ep = sys.argv[1]; out = sys.argv[2]
os.makedirs(out + '/subtitles', exist_ok=True)
T = json.load(open(f'{ep}/timeline.json'))
txt = {}; 
for l in open(f'{ep}/script.txt'):
    p = l.rstrip('\n').split('|', 2)
    if len(p) == 3: txt[p[0]] = p[2]
parts = {}
for s in T['sections']:
    parts.setdefault(s['sec'].split()[0], []).append(s)
starts = {k: v[0]['t0'] for k, v in parts.items()}
ends = {k: v[-1]['t1'] for k, v in parts.items()}
PT = {'P1':'The Country Older Than Rome','P2':'The First Christian Nation','P3':'Tatev, Noravank and the Wild South',
      'P4':'Lake Sevan and the Green North','P5':'1915 and 1988: Surviving the Unthinkable','P6':'Armenia Today: Is It Safe to Visit?',
      'P7':'Food, Music and the Armenian Soul'}
def ts(x, srt=False):
    x = max(0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    if srt: return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000))%1000:03d}'
    return f'{h}:{m:02d}:{int(s):02d}' if h else f'{m}:{int(s):02d}'
def nice(sec):
    n = sec.split(' ', 1)[1].title().replace("'S", "'s")
    return {'Cold Open':'Opening','End':'Coming up next'}.get(n, n)
json.dump({k: [starts[k], ends[k]] for k in parts}, open(f'{out}/part_times.json', 'w'))
# 1 script
L = ['# ARMENIA — The Oldest Christian Country in the World (4K Documentary)', '',
     'Full English narration, by part. Timestamps are from the start of each part (as uploaded) and, in brackets, from the start of the full film.', '']
for k, secs in parts.items():
    a = starts[k]; L += [f'## Part {k[1]} — {PT[k]}  (length {ts(ends[k]-a)})', '']
    for s in secs:
        L += [f'### {ts(s["t0"]-a)} [{ts(s["t0"])}] — {nice(s["sec"])}', '']
        for b in T['beats']:
            if b['sec'] == s['sec']: L.append(txt.get(b['id'], ''))
        L.append('')
open(f'{out}/01_FULL_SCRIPT.md', 'w').write('\n'.join(L))
# 2 subtitles per part
for k in parts:
    a = starts[k]; n = 1; S = []
    for b in T['beats']:
        if not b['sec'].startswith(k + ' '): continue
        words = txt.get(b['id'], '').split()
        chunks, cur = [], []
        for w in words:
            cur.append(w)
            if len(' '.join(cur)) > 74 or (w[-1] in '.?!' and len(' '.join(cur)) > 30):
                chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) for c in chunks) or 1; t = b['start'] - a
        for c in chunks:
            d = b['dur'] * len(c) / tot
            S += [str(n), f'{ts(t, True)} --> {ts(t+d-0.05, True)}', '\n'.join(textwrap.wrap(c, 42)), '']
            n += 1; t += d
    open(f'{out}/subtitles/Armenia_Part{k[1]}.srt', 'w').write('\n'.join(S))
