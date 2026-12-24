# synth_chn.py OUT : original synthesised effects for the China film (no third-party licence)
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt
S=48000;O=sys.argv[1];R=np.random.default_rng(11)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=S,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=S,output='sos'),x)
def w(n,x,g=.8): x=np.stack([x,np.roll(x,170)],1);sf.write(f'{O}/{n}.wav',x/np.abs(x).max()*g,S)
def put(x,i,y): m=min(len(y),len(x)-i); x[i:i+m]+=y[:m] if m>0 else 0
def ex(d,tau): t=np.arange(int(d*S))/S; return np.exp(-t/tau)
def echo(x,L): 
    y=x.copy()
    for d,g in L: y+=lp(np.roll(x,int(d*S)),1500)*g
    return y
def nz(d): return R.normal(size=int(d*S))
# firecracker string: dense random cracks
x=np.zeros(9*S);t=.1
while t<8:
    t+=R.exponential(.035 if 1<t<7 else .09); put(x,int(t*S),bp(nz(.09),700,9000)*ex(.09,.006)*R.uniform(.25,1)+lp(nz(.09),500)*ex(.09,.015)*R.uniform(0,1))
w('firecracker',echo(x,[(.09,.3),(.21,.2)]))
# fireworks: whistles, booms, crackle
x=np.zeros(16*S)
for t0 in (.2,1.9,3.1,4.6,5.2,7,8.3,8.9,10.4,11.6,12.1):
    if R.uniform()<.5:
        m=int(.9*S);tt=np.arange(m)/S;put(x,int(max(0,t0-.2)*S),np.sin(2*np.pi*np.cumsum(900+900*tt)/S)*np.sin(np.pi*tt/.9)*.05)
    a=int((t0+.7)*S);put(x,a,(lp(nz(1.6),190)*9*ex(1.6,.22)+bp(nz(1.6),200,1800)*.5*ex(1.6,.06))*R.uniform(.5,1))
    for _ in range(50): put(x,a+int(R.uniform(.35,1.5)*S),bp(nz(.03),2500,9000)*ex(.03,.004)*R.uniform(.05,.25))
w('fireworks',echo(x,[(.35,.35),(.8,.2)]))
# gong and temple bell
def modes(d,L):
    t=np.arange(int(d*S))/S;return sum(np.sin(2*np.pi*f*t+f)*np.exp(-t/T)*g*np.clip(t/a,0,1) for f,T,g,a in L)
w('gong',modes(10,[(88*(1+i*.41+R.uniform()*.25),4.5/(1+i*.12),1/(1+i*.14),.006+.02*i) for i in range(24)]))
w('bell',modes(10,[(131,6,.6,.003),(262,4.5,1,.003),(314,3.5,.5,.003),(393,3,.35,.003),(524,2.2,.4,.002),(790,1,.2,.002),(1210,.5,.1,.002)]))
def dr(v,f0): t=np.arange(int(1.8*S))/S;return v*(np.sin(2*np.pi*np.cumsum(f0*(1+.9*np.exp(-t/.03)))/S)*np.exp(-t/.4)+lp(R.normal(size=len(t)),1100)*np.exp(-t/.02)*1.2)
x=np.zeros(9*S)
for i in range(18): put(x,int((.1+i*.42)*S),dr(1 if i%4==0 else .55 if i%4==2 else .35,60))
w('drum',echo(x,[(.12,.2)]))
x=np.zeros(6*S);put(x,int(.05*S),dr(1,48));w('boom',echo(x,[(.2,.4),(.45,.25),(.8,.15)]))
# pots, pans and shouting crowd noise: inharmonic metal hits
x=np.zeros(12*S);t=.1
while t<11.5:
    t+=R.exponential(.055);f=R.uniform(420,2100);tt=np.arange(int(.35*S))/S
    put(x,int(t*S),sum(np.sin(2*np.pi*f*r*tt)*np.exp(-tt/T) for r,T in((1,.09),(2.31,.05),(3.9,.03),(5.6,.015)))*R.uniform(.15,1))
w('pots',echo(x,[(.1,.3),(.23,.2)]))
# sparrows: short two-tone cheeps
x=np.zeros(14*S);t=.1
while t<13.5:
    t+=R.exponential(.24);m=int(R.uniform(.05,.12)*S);tt=np.arange(m)/m;f=R.uniform(3000,4300);k=R.uniform(-900,900)
    put(x,int(t*S),np.sin(2*np.pi*np.cumsum(f+k*tt+500*np.sin(np.pi*tt))/S)*np.sin(np.pi*tt)**1.4*R.uniform(.1,1))
w('sparrow',echo(x,[(.06,.12)]))
# locust swarm
m=12*S;t=np.arange(m)/S;w('locusts',bp(R.normal(size=m),2600,7600)*(.6+.4*np.sin(2*np.pi*31*t))*(.5+.5*np.sin(np.pi*t/12)))
# metro on concrete beam: rumble, motor whine rising and falling, passing
m=10*S;t=np.arange(m)/S;a=np.exp(-((t-5)/2.6)**2);f=260+190*np.sin(np.pi*t/10);w('metro',(lp(R.normal(size=m),220)*6+bp(R.normal(size=m),400,2400)*.7+(np.sin(2*np.pi*np.cumsum(f)/S)+.5*np.sin(2*np.pi*np.cumsum(f*2.02)/S))*.35)*a)
# very fast train pass
m=7*S;t=np.arange(m)/S;a=np.exp(-((t-2.6)/.9)**2)+.25*np.exp(-((t-3.6)/1.6)**2);w('hsr',(lp(R.normal(size=m),320)*5+bp(R.normal(size=m),500,5200)*1.3)*a*(1+.25*np.sin(2*np.pi*13*t)))
# chisel on stone
x=np.zeros(8*S)
for i in range(13):
    tt=np.arange(int(.18*S))/S;f=R.uniform(2300,3100);put(x,int((.2+i*.58+R.normal()*.03)*S),(np.sin(2*np.pi*f*tt)*np.exp(-tt/.02)+.5*np.sin(2*np.pi*f*1.7*tt)*np.exp(-tt/.012)+bp(nz(.18),900,6000)*ex(.18,.008)[:len(tt)])*R.uniform(.6,1))
w('chisel',echo(x,[(.14,.35),(.3,.2)]))
# old printing / marching feet of an army
x=np.zeros(10*S)
for i in range(18):
    for _ in range(9): put(x,int((.1+i*.54+abs(R.normal())*.03)*S),(lp(nz(.16),350)*3*ex(.16,.03)+bp(nz(.16),800,3500)*.15*ex(.16,.02))*R.uniform(.4,1))
w('march',echo(x,[(.18,.25)]))
# rope strain and river pull
m=6*S;t=np.arange(m)/S;p=(R.uniform(size=m)<(18+30*np.sin(np.pi*t/3)**2)/S).astype(float);w('rope',bp(p,250,1900)*3+bp(R.normal(size=m),200,600)*.004)
# camera-like whoosh
m=2*S;t=np.arange(m)/S;w('whoosh',bp(R.normal(size=m),250,2400)*np.exp(-((t-.8)/.28)**2))
