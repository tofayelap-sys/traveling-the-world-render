# cmp2.py N v : compare a mix with the audio in use now, second by second; differences must sit only in replaced cues
import sys,json,numpy as np,subprocess
sys.path.insert(0,'/home/user/sw'); from safe import S,wd
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
n,v=int(sys.argv[1]),sys.argv[2]; m=f'/home/user/mixw/amz{n:03d}'
a=ld(f'/home/user/traveling-the-world-render/amz{n:03d}/audio_full.m4a' if n in(6,8,9) else wd(n)+'/audio_full.m4a'); b=ld(f'{m}/{v}/audio_mix.wav'); L=min(len(a),len(b)); s=8000
c=np.array([1 if a[i:i+s].std()<1e-4 and b[i:i+s].std()<1e-4 else float(np.corrcoef(a[i:i+s],b[i:i+s])[0,1]) for i in range(0,L-s,s)])
J=json.load(open(wd(n)+'/music_cues.json')); R=[J[i][:2] for i in S[n]] if v=='safe' else []
inr=np.array([any(p-2.6<=i<=q+1.6 for p,q in R) for i in range(len(c))],bool)
out=np.where((c<.97)&~inr)[0]
print(n,v,'len',len(a)/s,len(b)/s,'outside: min',round(float(c[~inr].min()),3),'n<.97',len(out),out[:15].tolist(),'| inside median',round(float(np.median(c[inr])),3) if inr.any() else '-','rms',round(float(b[:L].std()/a[:L].std()),3))
