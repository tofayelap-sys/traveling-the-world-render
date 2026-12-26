# seo_eps.py EP CFG.json : one folder EPeN per episode (timeline slice, upload.json, seo.md, full.srt). CFG: {eps:[{title,intro,outro,hashtags,pinned,tags,names:{LABEL:chapter}}],credits_footage,narration}
import json,sys,os,subprocess
E,C=sys.argv[1],json.load(open(sys.argv[2])); T=json.load(open(f'{E}/timeline.json'))
MU=[[x.strip() for x in l.split('|')] for l in open(f'{E}/sb_map.txt') if l.strip()]
FIX={'bring-me-the-sky':'Bring me the Sky','three-sheets-to-the-wind':'Three Sheets to the Wind','a-dragons-lullaby-2023':"A Dragon's Lullaby (2023)",'adrift-among-infinite-stars':'Adrift among Infinite Stars'}
for n,c in enumerate(C['eps'],1):
    D=f'{E}e{n}'; os.makedirs(D,exist_ok=True); J=json.load(open(f'{E}/edl_ch{n}.json')); a=J['a0']; tot=round(J['a1']-a,3)
    P=f'P{n} '; beats=[dict(b,start=round(b['start']-a,3)) for b in T['beats'] if b['sec'].startswith(P)]
    secs=[dict(s,t0=max(0,round(s['t0']-a,3)),t1=round(s['t1']-a,3)) for s in T['sections'] if s['sec'].startswith(P)]
    json.dump(dict(total=tot,beats=beats,sections=secs),open(f'{D}/timeline.json','w'))
    mus=[]; [mus.append(FIX.get(t,t.replace('-',' ').title().replace(' The ',' the ').replace(' Of ',' of ').replace(' In ',' in '))) for s,t,o in MU if s.startswith(P)]
    lab=[s['sec'] for s in secs]; nm={P+k:v for k,v in c['names'].items()}
    cfg=dict(title=c['title'],intro=c['intro'],outro=c['outro'],hashtags=c['hashtags'],pinned=c['pinned'],tags=c['tags'],rename=nm,skip=[s for s in lab if s not in nm],
      credits=f"{c.get('footage',C['footage'])}\nMUSIC: {', '.join(dict.fromkeys(mus))} by Scott Buckley - released under CC-BY 4.0 (edited). www.scottbuckley.com.au\n{C['narration']}")
    json.dump(cfg,open(f'{D}/seo_cfg.json','w'),indent=1,ensure_ascii=False)
    subprocess.run(['python3','tools/seo_full.py',D],check=True); subprocess.run(['python3','tools/srt_full.py',E,D,f'{D}/full.srt'],check=True)
