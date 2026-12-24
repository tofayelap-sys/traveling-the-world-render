# mix_long.py EP : memory/CPU-light mixer for long films (60+ min).
# narration (tts/*.wav per timeline.json) + music_cues.json [[fs,fe,path,src_start],...] (paths absolute)
# + amb_cues.json [[fs,fe,path,src_start,vol],...] -> EP/audio_mix.wav (48 kHz stereo float)
import json,sys,numpy as np,soundfile as sf,subprocess,os
ep=sys.argv[1]; SR=48000
T=json.load(open(f'{ep}/timeline.json')); N=int(T['total']*SR)
# optional EP/mix.json: {"duck":-16,"gap":-6,"music_af":"..."} (defaults keep the older, quieter balance)
MX=json.load(open(f'{ep}/mix.json')) if os.path.exists(f'{ep}/mix.json') else {}
def load(path,ss=0,dur=None,loop=False,af=None):
    cmd=['ffmpeg','-v','error']+(['-stream_loop','-1'] if loop else [])+['-ss',str(max(0,ss)),'-i',path]+(['-t',str(dur)] if dur else [])+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,dtype=np.float32).reshape(-1,2).copy()
mix=np.zeros((N,2),np.float32)
# voice mask at 100 Hz -> ducking gain
H=100; M=int(T['total']*H)+1; vm=np.zeros(M,np.float32)
peak=0
for b in T['beats']:
    if b['id']=='BREATH': continue
    a=load(f"{ep}/tts/{b['id']}.wav"); i=int(b['start']*SR); m=min(len(a),N-i); mix[i:i+m]+=a[:m]
    vm[int(b['start']*H):int((b['start']+b['dur'])*H)+1]=1
vi=vm[(np.arange(0,N,SR//100)*H//SR).clip(0,M-1)]>0
vs=mix[::SR//100][vi]; mix*=0.1/(np.sqrt(np.mean(vs**2))+1e-9)  # speech RMS -> -20 dBFS
g=np.where(vm>0,10**(MX.get('duck',-20)/20),10**(MX.get('gap',-9)/20)).astype(np.float32)
k=35; c=np.cumsum(np.pad(g,(k,k),mode='edge'),dtype=np.float64); g=((c[2*k:]-np.concatenate([[0],c[:-2*k-1]]))/(2*k+1)).astype(np.float32)[:M]
X=3.0
for k2,(fs,fe,f,ss) in enumerate(json.load(open(f'{ep}/music_cues.json'))):
    a0=max(0,fs-X/2); a1=min(T['total'],fe+X/2)
    a=load(f,ss-(fs-a0),a1-a0,loop=True,af=MX.get('music_af')); n=len(a)
    if n==0: print('EMPTY',f); continue
    rms=np.sqrt(np.mean(a**2))+1e-9; a*=0.12/rms
    x=min(int(X*SR),n//2); env=np.ones(n,np.float32)
    if a0>0: env[:x]=np.linspace(0,1,x)
    env[-x:]=np.minimum(env[-x:],np.linspace(1,0,x))
    i=int(a0*SR); m=min(n,N-i)
    gi=np.interp((np.arange(m)+i)/SR*H,np.arange(M),g).astype(np.float32)
    mix[i:i+m]+=a[:m]*(env[:m]*gi)[:,None]
    print('music',k2,round(fs),round(fe),os.path.basename(f),round(n/SR,1),flush=True)
if os.path.exists(f'{ep}/amb_cues.json'):
    DUR={}
    for (fs,fe,f,ss,vol) in json.load(open(f'{ep}/amb_cues.json')):
        if f not in DUR: DUR[f]=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
        short=DUR[f]<6
        if short: ss=0
        elif ss>DUR[f]-2: ss=ss%max(1,DUR[f]-2)
        a=load(f,ss,fe-fs,loop=not short); n=len(a)
        if n==0: continue
        x=min(int(0.5*SR),n//3); env=np.ones(n,np.float32); env[:x]=np.linspace(0,1,x); env[-x:]=np.linspace(1,0,x)
        rms=np.sqrt(np.mean(a**2))+1e-9; i=int(fs*SR); m=min(n,N-i); ga=np.interp((np.arange(m)+i)/SR*H,np.arange(M),np.where(g<0.2,0.4,1.0)).astype(np.float32)
        mix[i:i+m]+=(a[:m]*(0.05*vol/rms))*(env[:m]*ga)[:,None]
fo=int(3*SR); mix[-fo:]*=np.linspace(1,0,fo,dtype=np.float32)[:,None]
mix/=max(1.0,float(np.max(np.abs(mix)))/0.97)
sf.write(f'{ep}/audio_mix.wav',mix,SR,subtype='FLOAT')
print('mixed',round(N/SR,2))
