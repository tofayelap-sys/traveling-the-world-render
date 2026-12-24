# sb_cues.py FILMDIR MUSICDIR : FILMDIR/sb_map.txt lines "section | track | start offset" -> music_cues.json (cue runs until the next line's section)
import json,sys,os
E,M=sys.argv[1:3]; T=json.load(open(f'{E}/timeline.json')); S={s['sec']:s['t0'] for s in T['sections']}
L=[[x.strip() for x in l.split('|')] for l in open(f'{E}/sb_map.txt') if l.strip()]
C=[[S[a],0,os.path.abspath(f'{M}/{t}.mp3'),float(o)] for a,t,o in L]
for i,c in enumerate(C): c[1]=C[i+1][0] if i+1<len(C) else T['total']; assert os.path.exists(c[2]) and c[1]>c[0],c
json.dump(C,open(f'{E}/music_cues.json','w'),indent=0); print(len(C),[(os.path.basename(c[2])[:-4],round(c[1]-c[0])) for c in C])
