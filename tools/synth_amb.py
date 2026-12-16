# synth_amb.py OUTDIR : synthesized ambience loops (60 s, 48 kHz stereo) — no licence needed (made here).
import numpy as np,soundfile as sf,sys,os
from scipy.signal import butter,sosfilt
O=sys.argv[1]; os.makedirs(O,exist_ok=True); SR=48000; N=60*SR; rng=np.random.default_rng(14)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def slow(n,rate): # smooth random curve 0..1
    k=int(60*rate)+3; c=rng.random(k); return np.interp(np.linspace(0,k-1,n),np.arange(k),c)
def st(a,b=None):
    b=a if b is None else b; x=np.stack([a,b],1); x/=np.max(np.abs(x))+1e-9; f=int(2*SR); w=np.linspace(0,1,f)
    x[:f]=x[:f]*w[:,None]+x[-f:]*(1-w[:,None]); return (x[:-f]*0.8).astype(np.float32)  # seamless loop
def wind(strength):
    out=[]
    for ch in range(2):
        n=rng.standard_normal(N); m=slow(N,0.25)**1.5
        out.append(bp(n,150+250*strength,900+1500*strength)*(0.25+m)+0.3*lp(rng.standard_normal(N),200)*m)
    return st(*out)
def waves():
    out=[]
    for ch in range(2):
        t=np.arange(N)/SR; sw=np.zeros(N)
        T0=0
        while T0<60:
            p=rng.uniform(6,10); a=rng.uniform(0.6,1); i=int(T0*SR); L=int(p*SR); e=np.zeros(L)
            r=int(L*0.35); e[:r]=np.linspace(0,1,r)**2; e[r:]=np.exp(-np.linspace(0,4,L-r))
            sw[i:i+L]+=a*e[:max(0,min(L,N-i))]; T0+=p
        out.append(bp(rng.standard_normal(N),200,5000)*(0.08+sw)+0.4*lp(rng.standard_normal(N),300)*(0.2+sw))
    return st(*out)
def city():
    out=[lp(rng.standard_normal(N),180,4)*1.0+0.05*bp(rng.standard_normal(N),500,2500)*slow(N,1) for _ in range(2)]
    return st(*out)
def crowd():
    out=[]
    for ch in range(2):
        x=np.zeros(N)
        for v in range(24):
            f0=rng.uniform(300,1200); x+=bp(rng.standard_normal(N),f0,f0*1.6)*(slow(N,3)>0.55)*slow(N,2)
        out.append(x+0.5*lp(rng.standard_normal(N),250))
    return st(*out)
def fire():
    out=[]
    for ch in range(2):
        x=0.3*lp(rng.standard_normal(N),400)*(0.6+0.4*slow(N,0.5)); idx=rng.integers(0,N-2000,900)
        for i in idx: L=rng.integers(80,600); x[i:i+L]+=rng.standard_normal(L)*np.exp(-np.linspace(0,6,L))*rng.uniform(0.5,3)
        out.append(bp(x,80,9000))
    return st(*out)
def cave():
    out=[]
    for ch in range(2):
        x=0.6*lp(rng.standard_normal(N),120,4)
        for i in rng.integers(0,N-SR,40):
            t=np.arange(int(0.25*SR))/SR; f=rng.uniform(900,1800); x[i:i+len(t)]+=0.5*np.sin(2*np.pi*f*t*(1+2*t))*np.exp(-t*30)
        out.append(x)
    return st(*out)
for name,fn in [('wind_soft',lambda:wind(0.2)),('wind_strong',lambda:wind(0.8)),('waves',waves),('city_hum',city),('crowd_murmur',crowd),('fire',fire),('cave_room',cave)]:
    sf.write(f'{O}/{name}.wav',fn(),SR,subtype='PCM_16'); print(name)
