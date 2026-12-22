import json,os,re,glob,sys
W='/home/user/wt/'; M={}
for f in sorted(glob.glob(W+'*/amz*/music/*.ogg')): M.setdefault(f.split('/')[-1][:-4],f)
# episode -> {cue index: (piece, source start)}
S={1:{3:('grieg_aase',0),6:('grieg_aase',59.314),8:('funebre',0)},
6:{0:('hebrides',0),1:('brahms1',0),3:('mend_italian',0),4:('grieg_morning',0),5:('brahms1',81.6),6:('hebrides',75.2),8:('mend_italian',79.3)},
8:{3:('borodin_steppes',0),5:('grieg_morning',0),6:('borodin_steppes',108.433),9:('grieg_morning',122.818)},
9:{1:('saintsaens_bacchanale',0),8:('saintsaens_bacchanale',65.4),10:('saintsaens_bacchanale',130.4)},
11:{4:('brahms1',0),6:('brahms1',72.8),8:('brahms1',127.2)},
13:{1:('borodin_steppes',0),3:('mend_italian',0),5:('saintsaens_bacchanale',0),7:('saintsaens_bacchanale',59.2)},
14:{0:('brahms1',0),2:('hebrides',0),5:('brahms1',44.4)},
15:{7:('mend_italian',0)},
16:{0:('hebrides',0),4:('borodin_steppes',0),6:('hebrides',58.0)},
17:{0:('saintsaens_bacchanale',0),7:('hebrides',0)},
18:{0:('mountainking',0),9:('grieg_morning',87.8)},
19:{1:('mend_italian',0),4:('brahms1',0)},
20:{3:('hebrides',0),5:('brahms1',0)}}
BAD={'ase','tchaik5','borodin_dances','swanlake','scheherazade_sea','scheherazade_kalender','scheherazade_prince','scheherazade_festival'}
import subprocess
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def wd(n): return f'{W}{"e%d"%n if n<10 else "s%d"%n}/amz{n:03d}'
if __name__=='__main__':
  for n in S:
    e=wd(n); m=f'/home/user/mixw/amz{n:03d}'; vs=('base','safe')
    for v in vs:
        d=f'{m}/{v}'; os.makedirs(d+'/tts',exist_ok=True)
        if not os.path.lexists(d+'/timeline.json'): os.symlink(e+'/timeline.json',d+'/timeline.json')
        src=[m+'/tts_old',m+'/tts_new'] if n in(6,8,9) else [e+'/tts']
        for s in src:
            for f in glob.glob(s+'/*.wav'):
                t=d+'/tts/'+os.path.basename(f)
                if os.path.lexists(t): os.remove(t)
                os.symlink(f,t)
        J=json.load(open(e+'/amb_cues.json'))
        for r in J: r[2]='/home/user/mixw/amb/'+r[2].split('/')[-1]; assert os.path.exists(r[2])
        json.dump(J,open(d+'/amb_cues.json','w'))
        J=json.load(open(e+'/music_cues.json'))
        for i,r in enumerate(J):
            r[2]=e+'/music/'+r[2].split('/')[-1]
            if v=='safe' and i in S[n]: r[2],r[3]=M[S[n][i][0]],S[n][i][1]
            assert os.path.exists(r[2]),r[2]
        if v=='safe':
            nm=[r[2].split('/')[-1][:-4] for r in J]; assert not BAD&set(nm),(n,nm)
            for a,b in zip(nm,nm[1:]): 
                if a==b: print(n,'adjacent repeat',a)
            for i,r in enumerate(J):
                if i in S[n] and r[3]+r[1]-r[0]+3>dur(r[2]): print(n,i,'too short',nm[i])
            al={'grieg_morning':'morning'}; u={}
            for x,r in zip(nm,J):
                for a,b in u.setdefault(al.get(x,x),[]):
                    if r[3]<b-2 and a<r[3]+r[1]-r[0]-2: print(n,'overlap',x,r[3])
                u[al.get(x,x)].append((r[3],r[3]+r[1]-r[0]))
        json.dump(J,open(d+'/music_cues.json','w'))
