# verify.sh N : new SAFE_MUSIC film vs the previous film in the release
n=$1; k=$(printf %03d $n); d=/home/user/qc/s$k; mkdir -p $d; cd $d; R=repos/tofayelap-sys/traveling-the-world-render
gh api $R/releases/tags/amz$k-4k --jq '.assets[]|"\(.id) \(.name) \(.size) \(.state)"' > a
new=$(grep -E "_SAFE_MUSIC.mp4" a); prev=$(if [ $n -ge 2 ] && [ $n -le 9 ]; then grep -E "_NAMES_FIXED.mp4" a; else grep " $(echo $new | cut -d' ' -f2 | sed 's/_SAFE_MUSIC//') " a; fi)
echo "EP$k NEW $new | PREV $prev"
for x in "new ${new%% *}" "prev ${prev%% *}"; do set -- $x; gh api -H "Accept: application/octet-stream" $R/releases/assets/$2 > $1.mp4 & done; wait
for f in new prev; do echo "EP$k $f $(ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 $f.mp4 | tr '\n' ' ') md5 $(ffmpeg -v error -i $f.mp4 -map 0:v -c copy -f md5 -)"; ffmpeg -v error -y -i $f.mp4 -vn -ac 1 -ar 16000 $f.wav; done
rm -f new.mp4 prev.mp4
/home/user/sw/v/bin/python - $n <<'P'
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/sw'); from safe import S,wd
n=int(sys.argv[1]); a,sr=sf.read('prev.wav'); b,_=sf.read('new.wav'); L=min(len(a),len(b))//sr
c=np.array([1 if a[i*sr:i*sr+sr].std()<1e-4 and b[i*sr:i*sr+sr].std()<1e-4 else np.corrcoef(a[i*sr:i*sr+sr],b[i*sr:i*sr+sr])[0,1] for i in range(L)])
J=json.load(open(wd(n)+'/music_cues.json')); R=[J[i][:2] for i in S[n]]; I=np.array([any(p-2.6<=i<=q+1.6 for p,q in R) for i in range(L)])
B=json.load(open(wd(n)+'/timeline.json'))['beats']; V=np.array([any(x['start']<=i and i+1<=x['start']+x['dur'] for x in B if x['id']!='BREATH') for i in range(L)])
sil=[i for i in range(L-4) if b[i*sr:i*sr+sr].std()<1e-3]
gap=[round(float(1-c[int(p)+2:int(q)-1][~V[int(p)+2:int(q)-1]].mean()),2) for p,q in R]
print(f'EP{n} changed outside cues: {np.where((c<.95)&~I)[0].tolist()} | voice seconds inside cues, corr median {np.median(c[I&V]):.3f} min {c[I&V].min():.2f} | music really different in gaps (1-corr) {gap} | silent seconds {sil} | peak {abs(b).max():.2f}')
P
