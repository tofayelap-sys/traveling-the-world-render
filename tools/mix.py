# mix.py EP MUSICDIR : narration + music cues (+ ambience) -> EP/audio_mix.wav (48k stereo), loudness -14 LUFS later
import json,sys,numpy as np,soundfile as sf,subprocess,os
ep,MD=sys.argv[1],sys.argv[2]; SR=48000
T=json.load(open(f'{ep}/timeline.json')); N=int(T['total']*SR)
def load(path,ss=0,dur=None):
    cmd=['ffmpeg','-v','error','-ss',str(ss),'-i',path]+(['-t',str(dur)] if dur else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    a=np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,dtype=np.float32).reshape(-1,2); return a.copy()
voice=np.zeros((N,2),np.float32); vmask=np.zeros(N,np.float32)
for b in T['beats']:
    if b['id']=='BREATH': continue
    a=load(f"{ep}/tts/{b['id']}.wav"); i=int(b['start']*SR); voice[i:i+len(a)]+=a[:N-i]; vmask[i:i+len(a)]=1
voice*=0.89/np.max(np.abs(voice))
# music cues: (film_start, film_end, file, src_start)
C=json.load(open(f'{ep}/music_cues.json'))
music=np.zeros((N,2),np.float32); X=2.5
for k,(fs,fe,f,ss) in enumerate(C):
    fe=T['total'] if fe is None else fe
    a0=max(0,fs-(X/2 if k else 0)); a1=min(T['total'],fe+(X/2 if k<len(C)-1 else 0))
    a=load(f'{MD}/{f}.ogg',max(0,ss-(fs-a0)),a1-a0)
    rms=np.sqrt(np.mean(a**2))+1e-9; a=a*(0.12/rms)    # level-match cues (quiet passages stay relatively quiet)
    n=len(a); env=np.ones(n,np.float32); x=int(X*SR)
    if k: env[:x]=np.linspace(0,1,x)
    if k<len(C)-1: env[-x:]=np.minimum(env[-x:],np.linspace(1,0,x))
    i=int(a0*SR); m=min(n,N-i); music[i:i+m]+=a[:m]*env[:m,None]
# ducking envelope: -19 dB under voice, swell to -4 dB in music-only moments, 0.35 s smoothing
g=np.where(vmask>0,10**(-19/20),10**(-4/20)).astype(np.float32)
k=int(0.35*SR); g=np.convolve(np.pad(g,(k,k),mode='edge'),np.ones(2*k+1)/(2*k+1),mode='same')[k:-k].astype(np.float32)
# lift music in the opening 1.2 s and the ending tail
music*=g[:,None]
amb=np.zeros((N,2),np.float32)
if os.path.exists(f'{ep}/amb_cues.json'):
    for (fs,fe,f,ss,vol) in json.load(open(f'{ep}/amb_cues.json')):
        a=load(f,ss,fe-fs); n=len(a); x=min(int(0.4*SR),n//3); env=np.ones(n,np.float32); env[:x]=np.linspace(0,1,x); env[-x:]=np.linspace(1,0,x)
        rms=np.sqrt(np.mean(a**2))+1e-9; i=int(fs*SR); m=min(n,N-i); amb[i:i+m]+=(a[:m]*(0.05*vol/rms))*env[:m,None]
mix=voice+music+amb
fo=int(3*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]; mix[:int(0.3*SR)]*=np.linspace(0,1,int(0.3*SR))[:,None]
mix/=max(1.0,np.max(np.abs(mix))/0.97)
sf.write(f'{ep}/audio_mix.wav',mix,SR)
print('mixed',round(N/SR,2))
