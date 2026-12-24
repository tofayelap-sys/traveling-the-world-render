# synth_aus.py OUT : original synthesised effects (no third-party licence) for sounds with no safely licensed recording
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt
S=48000;O=sys.argv[1];R=np.random.default_rng(7)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=S,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=S,output='sos'),x)
def w(n,x): sf.write(f'{O}/{n}.wav',np.stack([x,np.roll(x,190)],1)/np.abs(x).max()*.8,S)
def put(x,i,y): m=min(len(y),len(x)-i); x[i:i+m]+=y[:m] if m>0 else 0
def ex(d,tau): t=np.arange(int(d*S))/S; return np.exp(-t/tau)
# distant old machine gun: ~8 rounds/s bursts + echo
x=np.zeros(8*S)
for t0,k in((.2,9),(2.1,6),(3.7,12),(6,7)):
    for i in range(k):
        n=R.normal(size=int(.25*S)); s=bp(n,120,2600)*ex(.25,.025)+np.sin(2*np.pi*70*np.arange(len(n))/S)*ex(.25,.05)*.5
        put(x,int((t0+i*.125+R.normal()*.004)*S),s*R.uniform(.8,1))
y=x.copy()
for d,g in((.31,.3),(.74,.17),(1.2,.08)): y+=lp(np.roll(x,int(d*S)),900)*g
w('machinegun',y)
# didgeridoo: drone with moving formant and breath pulse
n=16*S;t=np.arange(n)/S;f=66+.5*np.sin(2*np.pi*.23*t);ph=2*np.pi*np.cumsum(f)/S;x=np.zeros(n);c=700+500*np.sin(2*np.pi*.9*t+np.sin(2*np.pi*.21*t)*2)
for h in range(1,32):
    fr=66*h; x+=np.sin(ph*h+h)*(1/h**.9*.5+1.3*np.exp(-((fr-c)/170)**2)/h**.35)*(1 if h%2 else .6)
x*=.72+.28*np.maximum(0,np.sin(2*np.pi*1.8*t))**.6; x+=bp(R.normal(size=n),300,1500)*.12; w('didgeridoo',x)
# emu: deep drumming booms
x=np.zeros(6*S)
for i in range(11):
    m=int(.3*S);tt=np.arange(m)/S; put(x,int((.15+i*.5+R.normal()*.02)*S),np.sin(2*np.pi*(98-18*tt)*tt)*np.sin(np.pi*tt/.3)**2+.35*np.sin(2*np.pi*196*tt)*np.sin(np.pi*tt/.3)**3)
w('emu',x)
def eng(n,dur,f0,hs,noise,lo,hi,wob):
    m=dur*S;t=np.arange(m)/S;ph=2*np.pi*np.cumsum(f0*(1+wob*np.sin(2*np.pi*.35*t)))/S;x=sum(np.sin(ph*h+h*h)/h**.8 for h in range(1,hs))
    w(n,lp(x,hi)+bp(R.normal(size=m),lo,hi)*noise)
eng('propplane',20,78,16,2.2,100,1500,.006); eng('truck',16,33,20,3,40,700,.02)
# gallop: three-beat hooves
x=np.zeros(8*S)
for i in range(16):
    for d,g in((0,.7),(.11,.85),(.24,1)):
        m=int(.16*S); put(x,int((.1+i*.48+d+R.normal()*.006)*S),(lp(R.normal(size=m),420)*4*ex(.16,.02)+np.sin(2*np.pi*78*np.arange(m)/S)*ex(.16,.035))*g)
w('gallop',x)
# heavy train: rumble + wheel clacks
m=14*S;x=lp(R.normal(size=m),160)*6+bp(R.normal(size=m),900,2600)*.25
for i in range(18):
    for d in(0,.17): put(x,int((.2+i*.75+d)*S),bp(R.normal(size=int(.12*S)),250,2200)*ex(.12,.022)*3)
w('train',x)
# tram bell
x=np.zeros(5*S)
for t0 in(.1,.55,2.4,2.8):
    tt=np.arange(int(1.6*S))/S; put(x,int(t0*S),sum(np.sin(2*np.pi*fq*tt)*np.exp(-tt/ta)*g for fq,ta,g in((1180,.4,1),(2790,.22,.6),(4960,.1,.4),(610,.5,.3))))
w('tram',x)
# crocodile: low growl
m=5*S;t=np.arange(m)/S; p=(np.sin(2*np.pi*31*t)>.6).astype(float); w('crocodile',bp(p+R.normal(size=m)*.25,45,480)*np.sin(np.pi*t/5)**1.5)
# helicopter: blade slap 11/s over turbine hiss
m=14*S;t=np.arange(m)/S;p=np.maximum(0,np.sin(2*np.pi*11*t))**8; w('helicopter',lp(p*R.normal(size=m),500)*5+np.sin(2*np.pi*66*t)*p*.8+bp(R.normal(size=m),800,3000)*.05)
# shovel: three gritty digs
x=np.zeros(5*S)
for t0 in(.2,1.8,3.4):
    m=int(.45*S);tt=np.arange(m)/S; put(x,int(t0*S),bp(R.normal(size=m),700,5200)*np.sin(np.pi*tt/.45)*(1+.6*R.normal(size=m)*0+.5*np.sin(2*np.pi*37*tt)))
    m=int(.3*S); put(x,int((t0+.7)*S),lp(R.normal(size=m),700)*ex(.3,.07)*3)
w('shovel',x)
# ship horn
m=6*S;t=np.arange(m)/S; w('ship_horn',sum(np.sin(2*np.pi*98*h*t+h)/h**1.1 for h in range(1,10))*np.clip(t/.25,0,1)*np.clip((5-t)/1.2,0,1))
