# compose_cn.py OUT : original Chinese-flavoured underscore (pentatonic zheng, bamboo flute, strings, big drums), fully synthesised, no third-party licence
import numpy as np,soundfile as sf,sys,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
S=44100;O=sys.argv[1]
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=S,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=S,output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=S,output='sos'),x)
hz=lambda m:440*2**((m-69)/12)
def ir(R,T,b):
    n=int(T*S);t=np.arange(n)/S;h=np.stack([lp(R.normal(size=n),b)*np.exp(-t*6.9/T) for _ in(0,1)],1);h[:int(.012*S)]=0;return h/np.sqrt((h**2).sum(0))
def pluck(R,m,v,dur=5.,bend=0,bright=.5):  # Karplus-Strong string
    f=hz(m);n=int(dur*S);N=S/f-.5;k=int(N);fr=N-k
    ex=np.zeros(n);b=R.uniform(-1,1,k+2);b=lp(b,2200+6500*bright*v,1);pp=max(1,int(k*.13));b=b-np.roll(b,pp);ex[:k+2]=b
    g=.996 if m<60 else .9945 if m<72 else .991
    a=np.zeros(k+3);a[0]=1;a[k]-=g*.5*(1-fr);a[k+1]-=g*.5;a[k+2]-=g*.5*fr
    y=lfilter([1],a,ex)
    if bend:  # press the string behind the bridge: slide into the note + vibrato
        t=np.arange(n)/S;r=2**((bend*(np.exp(-t/.09))+.16*np.sin(2*np.pi*5.3*t)*np.clip((t-.35)*2,0,1)*np.exp(-t/2))/12);p=np.cumsum(r);y=np.interp(p,np.arange(n),y)
    e=np.ones(n);e[-int(.3*S):]=np.linspace(1,0,int(.3*S));return y*e*v/(np.abs(y).max()+1e-9)
def flute(R,m,d,v,slide=0):
    n=int((d+.35)*S);t=np.arange(n)/S;a=np.clip(t/.12,0,1)**1.3*np.clip((d+.35-t)/.35,0,1)**1.5
    f=hz(m)*2**((-slide*np.exp(-t/.07)+.22*np.sin(2*np.pi*4.9*t+.5)*np.clip((t-.45)*1.4,0,1))/12);ph=2*np.pi*np.cumsum(f)/S
    x=np.sin(ph)+.34*np.sin(2*ph+.4)+.16*np.sin(3*ph+1)+.05*np.sin(4*ph)
    br=bp(R.normal(size=n),hz(m)*.9,min(9000,hz(m)*3.2))*.16;return (x*(1+.1*np.sin(2*np.pi*4.9*t))+br)*a*v
def bow(R,m,d,v):  # soft string pad voice (stereo)
    n=int((d+2.2)*S);t=np.arange(n)/S;a=np.clip(t/1.6,0,1)*np.clip((d+2.2-t)/2.2,0,1);out=np.zeros((n,2))
    for i in range(5):
        dt=R.normal()*.06;p=R.uniform();ph=2*np.pi*np.cumsum(hz(m+dt)*(1+.0026*np.sin(2*np.pi*(4.6+R.uniform())*t+p*6)))/S+p*6
        x=sum(np.sin(h*ph+h*p)/h**1.25 for h in range(1,11) if hz(m)*h<7000);pan=.15+.7*i/4;out[:,0]+=x*np.sqrt(1-pan);out[:,1]+=x*np.sqrt(pan)
    return np.stack([lp(out[:,c],1500+900*v) for c in(0,1)],1)*a[:,None]*v*.2
def drum(R,v,f0=58,T=1.3):
    n=int(2.4*S);t=np.arange(n)/S;f=f0*(1+.9*np.exp(-t/.03));x=np.sin(2*np.pi*np.cumsum(f)/S)*np.exp(-t/T*3)+.4*np.sin(2*np.pi*np.cumsum(f*1.58)/S)*np.exp(-t/.16)+lp(R.normal(size=n),900)*np.exp(-t/.025)*1.4;return x*v
def gong(R,v):
    n=int(9*S);t=np.arange(n)/S;x=0
    for i in range(26):
        f=92*(1+i*.37+R.uniform()*.3);x=x+np.sin(2*np.pi*f*t+R.uniform()*6)*np.exp(-t/(4.2/(1+i*.12)))*np.clip(t/(.01+.018*i),0,1)/(1+i*.16)
    return x*v*.16
def bell(R,m,v):
    n=int(6*S);t=np.arange(n)/S;f=hz(m);return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t/T)*g for r,T,g in((.5,3,.5),(1,2.4,1),(2.76,1.1,.35),(5.4,.5,.15),(8.9,.2,.06)))*v*.4
class M:
    def __init__(s,d,seed): s.n=int((d+8)*S);s.d=d;s.x=np.zeros((s.n,2));s.w=np.zeros((s.n,2));s.R=np.random.default_rng(seed)
    def put(s,t,y,pan=.5,wet=.35):
        i=int(t*S)
        if i<0 or i>=s.n: return
        if y.ndim==1: y=np.stack([y*np.sqrt(1-pan)*1.41,y*np.sqrt(pan)*1.41],1)
        m=min(len(y),s.n-i);s.x[i:i+m]+=y[:m];s.w[i:i+m]+=y[:m]*wet
    def out(s,name,T=3.4,b=4200,g=.8):
        h=ir(s.R,T,b);w=np.stack([fftconvolve(s.w[:,c],h[:,c])[:s.n] for c in(0,1)],1);y=s.x+w*1.15;y=np.stack([hp(y[:,c],32) for c in(0,1)],1)
        r=np.sqrt((y**2).mean());y=np.tanh(y/r*.13)/1.;y*=g/np.abs(y).max();f=int(3*S);y[:f]*=np.linspace(0,1,f)[:,None]**.7 if name[0]!='x' else 1;f=int(7*S);y[-f:]*=np.linspace(1,0,f)[:,None]
        sf.write(f'/tmp/{name}.wav',y,S);subprocess.run(['ffmpeg','-v','error','-y','-i',f'/tmp/{name}.wav','-c:a','libvorbis','-q:a','7',f'{O}/{name}.ogg']);print(name,round(len(y)/S))
# melodies: random walk on a pentatonic mode shaped into 4-bar phrases A A' B A
def mel(R,n,lo,hi,start,steps=(-2,-1,-1,1,1,2,3,-3)):
    p=start;o=[]
    for i in range(n):
        o.append(p);p+=R.choice(steps);p=lo+1 if p<lo else hi-1 if p>hi else p
    return o
def scale(root,mode): return [root+12*o+i for o in range(-2,4) for i in mode]
GONG=(0,2,4,7,9);YU=(0,3,5,7,10);SHANG=(0,2,5,7,10)
def piece(name,dur,bpm,root,mode,seed,chords,dens=.55,fl=.6,dr=0,bass=1,arp=1,pad=.8,rev=3.6,gongs=0,zv=.8,bells=0):
    m=M(dur,seed);R=m.R;b=60/bpm;sc=scale(root,mode);c0=sc.index(root)
    bar=4*b;nb=int(dur/bar);ph={}
    for k in 'ABC':
        L=[];t=0
        for d in R.permutation([1,1,1.5,.5,2,1,1,2,.5,.5,1,2,2]): L.append((t,d));t+=d
        L=[(a,d) for a,d in L if a<14.5];ph[k]=list(zip(L,mel(R,len(L),c0+4,c0+11,c0+7)))
    form='-A-BA-CB-AB-C'
    for i in range(nb):
        t=i*bar;sec=i/nb;ch=chords[(i//2)%len(chords)];inten=.65+.35*np.sin(np.pi*min(1,sec*1.15))
        if i%2==0:
            for q in ch: m.put(t,bow(R,root+q,2*bar*.96,pad*inten*.3),.5,.5)
            if bass: m.put(t+R.normal()*.01,pluck(R,root-12+ch[0],.75*inten,6,0,.2),.42,.3)
        if arp:
            pat=[ch[0],ch[1],ch[2],ch[0]+12,ch[1]+12,ch[2],ch[0]+12,ch[1]]
            for j in range(8):
                if R.uniform()<dens*(1 if arp==1 else arp): m.put(t+j*b/2+R.normal()*.009,pluck(R,root+pat[j%8]-(0 if j%4 else 0),(.36+.12*(j%4==0))*inten*zv,4,0,.35),.3+.4*(j%2),.4)
        if i%4==0:
            k=form[(i//4)%len(form)]
            if k!='-':
                usefl=R.uniform()<fl
                for (a,d),p in ph[k]:
                    if t+a*b>dur-3: break
                    if usefl: m.put(t+a*b+R.normal()*.012,flute(R,sc[min(p,len(sc)-1)],d*b*.95,.23*inten,R.choice([0,0,.0,1.2])),.6,.75)
                    else: m.put(t+a*b+R.normal()*.012,pluck(R,sc[min(p,len(sc)-1)],.8*inten*zv,5,R.choice([0,0,-2,-1.5,1]),.6),.45,.5)
            elif arp:  # glissando down the zheng
                for j,p in enumerate(range(c0+12,c0+1,-1)): m.put(t+j*.055*(1+j*.02),pluck(R,sc[p],(.42-.02*j)*inten*zv,3.5,0,.55),.75-.045*j,.5)
        if gongs and i%8==0: m.put(t,gong(R,gongs*.6),.5,.5)
        if bells and i%4==2: m.put(t,bell(R,root+12+ch[R.integers(3)],bells),.65,.7)
        if dr:
            if dr==1:
                for a,v in((0,.8),(1.5,.3),(2.5,.5)): m.put(t+a*b,drum(R,v*.55*inten,52),.5,.35)
            else:
                for a in np.arange(0,4,.5):
                    v=(.95 if a==0 else .62 if a in(1.5,3) else .26 if R.uniform()<.75 else 0)
                    if v: m.put(t+a*b,drum(R,v*.62*inten,56 if a in(0,1.5,3) else 84,1. if a==0 else .6),.35+.3*(a%1),.3)
    m.out(name,rev)
I,V,vi,ii,IV=(0,7,16),(7,14,23-12),(-3,4,12),(2,9,17-12),(5,12,21-12)
D=300
P={
 'cn_river':lambda:piece('cn_river',D,66,62,GONG,1,[I,vi,V,I,vi,ii,V,I],.6,.65),
 'cn_mist':lambda:piece('cn_mist',D,54,57,YU,2,[(0,7,15),(-4,3,12),(-2,5,14),(0,7,15)],.38,.8,rev=5,bells=.35),
 'cn_epic':lambda:piece('cn_epic',D,84,50,YU,3,[(0,7,15),(-4,8,15),(3,10,19),(-2,10,17)],.7,.35,2,pad=1.1,gongs=.9),
 'cn_tomb':lambda:piece('cn_tomb',D,48,50,YU,4,[(0,7,12),(0,7,15),(-4,3,12),(0,7,12)],.22,.5,1,pad=1.,rev=5.5,gongs=.8,bells=.4,arp=.6),
 'cn_city':lambda:piece('cn_city',D,96,60,GONG,5,[I,V,vi,IV],.85,.4,1,pad=.7),
 'cn_garden':lambda:piece('cn_garden',D,72,65,GONG,6,[I,IV,vi,V],.7,.45,rev=2.8,bells=.2),
 'cn_sorrow':lambda:piece('cn_sorrow',D,50,55,YU,7,[(0,7,15),(3,10,19),(-4,3,12),(-2,5,14)],.3,.85,rev=5,pad=1.),
 'cn_hope':lambda:piece('cn_hope',D,76,62,GONG,8,[I,V,vi,IV,I,IV,V,I],.72,.6,1,pad=1.05,rev=4),
}
for k in (sys.argv[2:] or P): P[k]()
