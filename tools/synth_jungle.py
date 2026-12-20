# synth_jungle.py OUTDIR : synthesized jungle ambience loops + one-shot SFX (48 kHz stereo). Made here: no licence needed.
import numpy as np,soundfile as sf,sys,os
from scipy.signal import butter,sosfilt
O=sys.argv[1]; os.makedirs(O,exist_ok=True); SR=48000; rng=np.random.default_rng(101)
def filt(x,typ,f,o=2): return sosfilt(butter(o,f,typ,fs=SR,output='sos'),x)
def slow(n,k): c=rng.random(k+3); return np.interp(np.linspace(0,k+2,n),np.arange(k+3),c)
def save(name,L,R=None,loop=True):
    R=L if R is None else R; x=np.stack([L,R],1).astype(np.float32); x/=np.max(np.abs(x))+1e-9
    if loop:
        f=2*SR; w=np.linspace(0,1,f)[:,None]; x[:f]=x[:f]*w+x[-f:]*(1-w); x=x[:-f]
    sf.write(f'{O}/{name}.wav',x*0.8,SR)
N=62*SR; t=np.arange(N)/SR
# rain: broadband hiss + droplets
def rain():
    n=filt(rng.standard_normal(N),'band',[400,9000])*(0.6+0.4*slow(N,20))
    d=np.zeros(N); idx=rng.integers(0,N,4000); d[idx]=rng.random(4000); d=filt(d,'band',[1500,7000])*3
    return n+d
save('rain',rain(),rain())
# river: low rumbling water
def river():
    n=filt(rng.standard_normal(N),'band',[80,1800])*(0.7+0.3*slow(N,40)); g=filt(rng.standard_normal(N),'band',[2000,5000])*0.15*slow(N,90)
    return n+g
save('river',river(),river())
# night insects: pulsed narrowband chirps + cricket trills
def insects(seed):
    r=np.random.default_rng(seed); x=np.zeros(N)
    for f,rate,amp in [(4200,7,1),(5600,23,0.7),(3100,3.2,0.5),(6800,41,0.4)]:
        f*=r.uniform(0.95,1.05); env=(np.sin(2*np.pi*rate*t+r.random()*6)>0.3).astype(float)
        env=filt(env,'low',60)*(0.5+0.5*slow(N,15)); x+=amp*np.sin(2*np.pi*f*t)*env
    return x+0.15*filt(r.standard_normal(N),'band',[2500,8000])
save('night_insects',insects(1),insects(2))
# forest day: soft wind in leaves + distant insects + sparse 'bird-like' whistles
def forest(seed):
    r=np.random.default_rng(seed); x=filt(r.standard_normal(N),'band',[200,3000])*0.5*(0.5+0.5*slow(N,10))
    for k in range(120):
        s=int(r.random()*(N-SR)); d=int(SR*r.uniform(0.08,0.35)); tt=np.arange(d)/SR; f0=r.uniform(1800,3800)
        ch=np.sin(2*np.pi*(f0*tt+r.uniform(-1500,1500)*tt**2))*np.hanning(d)*r.uniform(0.2,0.6); x[s:s+d]+=ch
    return x+0.3*insects(seed+5)
save('forest_day',forest(3),forest(4))
# underwater: low muffled rumble + bubbles
def under(seed):
    r=np.random.default_rng(seed); x=filt(r.standard_normal(N),'low',300)*2
    for k in range(300):
        s=int(r.random()*(N-SR)); d=int(SR*0.04); tt=np.arange(d)/SR; f=r.uniform(400,1200)
        x[s:s+d]+=np.sin(2*np.pi*f*tt*(1+tt*20))*np.exp(-tt*60)*0.5
    return x
save('underwater',under(5),under(6))
# one-shots
T=lambda s: np.arange(int(s*SR))/SR
tt=T(6); wh=np.sin(2*np.pi*(560+18*np.sin(2*np.pi*9*tt))*tt)+0.3*np.sin(2*np.pi*1120*tt); env=np.minimum(1,tt/1.5)*np.minimum(1,(6-tt)/0.5)
save('mosquito',wh*env*np.cos(2*np.pi*0.3*tt)**2,wh*env*np.sin(2*np.pi*0.3*tt)**2,loop=False)
tt=T(4); hb=np.zeros(len(tt))
for b in np.arange(0,4,0.8):
    for o in (0,0.18):
        i=int((b+o)*SR); d=int(0.15*SR); x=np.sin(2*np.pi*55*np.arange(d)/SR)*np.exp(-np.arange(d)/SR*25); hb[i:i+d]+=x[:len(hb[i:i+d])]
save('heartbeat',hb,loop=False)
tt=T(2.5); hit=filt(rng.standard_normal(len(tt)),'low',180)*np.exp(-tt*3)+np.sin(2*np.pi*42*tt)*np.exp(-tt*2)
save('impact',hit,loop=False)
tt=T(1.6); z=rng.standard_normal(len(tt))*(rng.random(len(tt))>0.97)*3+filt(rng.standard_normal(len(tt)),'band',[2000,9000])*(np.sin(2*np.pi*60*tt)>0)
save('zap',z*np.exp(-tt*2.2),loop=False)
tt=T(3); th=filt(rng.standard_normal(len(tt)),'low',120)*np.exp(-tt*1.2)*(1-np.exp(-tt*30))
save('thunder',th,filt(rng.standard_normal(len(tt)),'low',120)*np.exp(-tt*1.2)*(1-np.exp(-tt*30)),loop=False)
tt=T(1.2); sp=filt(rng.standard_normal(len(tt)),'band',[300,6000])*np.exp(-tt*6)
save('splash',sp,loop=False)
print(sorted(os.listdir(O)))
