"""ORBITAL INK | original 150 BPM soundtrack & synchronized foley"""
import sys, os, wave
from pathlib import Path
os.chdir(Path(__file__).parent)
Path("output").mkdir(exist_ok=True)
sys.path.insert(0,'.deps')
import numpy as np
import scipy.signal as dsp
rng=np.random.default_rng(8762)
combat='--original' not in sys.argv
S=48000
B=.4
N=round(S*B*64)
A=np.zeros((N,2)); D=A.copy(); E=A.copy(); V=A.copy()
pi=np.pi
def tm(d): return np.arange(round(S*d))/S
def noise(t):return rng.standard_normal(len(t))
def filt(y,hz,typ="lowpass",order=2):return dsp.sosfilt(dsp.butter(order,hz,typ,fs=S,output='sos'),y,axis=0)
def put(bus,b,y,pan=0):
    n=round(b*B*S); i=max(-n,0); j=min(N-n,len(y))
    if j<=i:return
    bus[n+i:n+j]+=y[i:j,None]*np.sqrt([1-pan,1+pan])
def gate(t,d,a=.004,r=.025):return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def sine(x):return np.sin(2*pi*x)
def saw(x):return (x%1)*2-1
def freq(m):return 440*2**((m-69)/12)
def glide(h):return np.cumsum(h)/S
kicks=[]
def kick(b,amp=1):
    t=tm(.43); base=sine(47*t+2.65*(1-np.exp(-41*t))+1.12*(1-np.exp(-250*t)))
    body=np.tanh(1.7*base)*np.exp(-t*11)+.28*filt(noise(t),6800)*np.exp(-410*t)
    put(D,b,.86*amp*body*gate(t,.43,.0005));kicks.append((b,amp))
def snare(b,amp=1):
    t=tm(.38)
    tone=sine(181*t+.62*(1-np.exp(-135*t)))*np.exp(-21*t)
    body=filt(noise(t),[950,11000],"bandpass")*np.exp(-t*17)
    put(D,b,.63*amp*np.tanh(.96*tone+.92*body)*gate(t,.38,.0006))
    for i in range(3):
        u=tm(.27)
        put(D,b+.018*i,.255*amp*filt(noise(u),[1150,6100],'bandpass')*np.exp(-(65 if i<2 else 15)*u)*gate(u,.27,.0003),i*.56-.56)
def hat(b,a=.1,op=.036,pan=.1):
    t=tm(.04+op*4)
    y=filt(noise(t),8200,"highpass")+sine(7454*t)*sine(5122*t)*.34
    put(D,b,a*y*gate(t,t[-1],.0006)*np.exp(-t/op),pan)
def crash(b,v=.18):
    t=tm(1.5)
    for side in (-1,1):
        put(E,b,v*filt(noise(t),[5600,14300],"bandpass")*np.exp(-3.9*t)*gate(t,1.5,.001),side*.78)
def rise(b,end,a=.17):
    t=tm((end-b)*B);u=t/t[-1]
    for p in (-.82,.82):
        y=(.5*filt(noise(t),[600,9400],"bandpass")+.25*sine(glide((225+2*p)*2**(u*2.5)))+.55*sine(glide((86+p)*2**(u*2.5))))*u**2
        put(E,b,a*y*gate(t,t[-1],.1,.027),p)
def whoosh(b,d=.8,a=.17,pitch=137):
    t=tm(d);u=t/d; env=np.exp(-((u-.49)/.193)**2)
    for side in (-1,1):
        y=filt(noise(t),[235,3800],"bandpass")+.46*sine(glide((pitch+side)*2**(1-2.6*u)))
        put(E,b-d*.5/B,a*y*env*np.sqrt(1+side*(2*u-1)*.95),side*.95)
def hit(b,g=1):
    t=tm(1.83)
    put(E,b,g*(.43*sine(38*t+2.45*(1-np.exp(-34*t)))+.46*filt(noise(t),685))*np.exp(-3.52*t)*gate(t,1.83,.002))
    crash(b,.19*g)
def click(b,f=2500,a=.19,pan=0):
    t=tm(.057)
    put(E,b,a*(sine(f*t)*.52+sine(f*1.83*t)*.23+noise(t)*.5)*np.exp(-109*t)*gate(t,.057,.0005),pan)
def spray(b,d=.48,a=.2):
    t=tm(d);click(b,1810,.3)
    for p in (-.65,.65):
        y=(filt(noise(t),[3500,10800],"bandpass")*.58+filt(noise(t),[6880,7512],"bandpass")+filt(noise(t),[1040,1580],"bandpass")*.88)
        put(E,b,a*y*gate(t,d,.018,.072)*(1+.06*sine(35*t))*(1+p*(2*t/d-1)),p)
def stab(b,m,d,v=.33):
    du=d*B+.027;t=tm(du);f=freq(m)
    env=gate(t,du,.0025,.033)*(.6+.4*np.exp(-t*10))
    x=f*t+.085*(1-np.exp(-t*72))
    low=.86*sine(x)+.135*sine(x*2)
    s=filt(np.tanh(2.6*(.5*saw(2*x)+.46*saw(2.01*x)+.35*saw(x*3)+.19*saw(x*.999))),[141,3700],"bandpass")
    put(A,b,(low+s*.64)*v*env)
def string(b,m,d,v):
    du=d*B+.045;t=tm(du)
    f=freq(m);env=gate(t,du,.002,.06)*(.68+.32*np.exp(-t*14))
    for p in (-.82,.82):
        x=t*f*(1+p*.004)+.033*sine(4.5*t+p)+.09*(1-np.exp(-t*65))
        y=sum((saw(x*o)*.41+.5*sine(x*o)) for o in (1,1.498,2.007))
        y=np.tanh(2.8*(y+.49*noise(t)*np.exp(-66*t)))
        y=filt(y,[127,4160],"bandpass",3)
        put(A,b,y*env*v,p)
def bell(b,m,v=.11,dec=4.5,pan=.2):
    t=tm(1.62);x=freq(m)*t
    y=(sine(x+.16*sine(2.002*x)*np.exp(-8*t))+.27*sine(2.005*x)+.09*sine(3.99*x))*np.exp(-dec*t)*gate(t,1.62,.002,.093)
    put(V,b,y*v,pan)
def lead(b,m,d,v=.13,slide=0):
    du=d*B+.052;t=tm(du);env=gate(t,du,.008,.059)
    for p in (-.76,.76):
        x=glide(freq(m)*(1+slide*np.exp(-33*t)+p*.005+.005*sine(t*5.2)))
        y=np.tanh(.69*sine(x)+.43*saw(x*2.005)+.4*saw(x*.994)+.3*sine(x*2))
        put(V,b,filt(y,5400)*v*env*(.85+.15*sine(2.5*t+.31)),p)
def pad(b,ch,d,v):
    du=d*B+.31;t=tm(du)
    for p in (-.77,.77):
        y=0
        for m in ch:
            x=t*freq(m)*(1+.005*p)+rng.random()
            y+=saw(x+.038*sine(t*.81))+.52*sine(x*1.002)+.4*sine(x*2)
        put(A,b,filt(y,1890)*gate(t,du,.14,.32)*v,p)
# Cold open. Two tape transport clicks, then a filtered melody and the first sub pulse.
hit(0,.67)
for b in [0.27,.42,2.88,3.02,6.98,7.12,15.51,15.75,61,61.13]:
    click(b,rng.uniform(1100,3620),.23,rng.uniform(-.7,.7))
for i,m in enumerate([78,73,76,81,80,76,73,68]):
    bell([.54,1.32,1.97,3.05,4.02,4.84,5.58,6.51][i],m,.1 if i<3 else .14,3.76,(-1)**i*.35)
for i in [3,4.5,6,7,7.5]:
    kick(i,.43)
pad(0,[42,49,57,64],4,.031);pad(4,[38,45,54,61],3.65,.036)
whoosh(3,.52,.16);rise(5.5,7.95,.23)
# Build, half-time. The noise has three bands to imitate an aerosol nozzle.
for b,m in [(8,30),(9.5,30),(10,33),(11,28),(12,26),(13.5,26),(14,25),(14.5,25),(15,25)]:
    kick(b,.77);stab(b,m,.41,.29);string(b,m+12,.35,.087)
for i in np.arange(8,15.45,.5):hat(i,.082,.03,(-1)**round(i*2)*.42)
for i in [10,12,13,14,14.5,14.75,15,15.25]:snare(i,.74 if i%2==0 else .43)
for b in [9.56,9.72,9.83,9.96,10.08]:click(b,1800+rng.random()*1900,.34,-.47)
spray(10.18,.39,.31);whoosh(11.49,.61,.27)
rise(11.81,15.52,.26);hit(8,.63)
# First drop, returning in the second half with higher countermelody.
hook=[(0,78,.68),(.75,81,.2),(1.5,85,.48),(2.25,83,.27),(2.75,81,.28),(3,80,.68),
      (4,76,.66),(4.75,73,.27),(5.5,76,.47),(6.5,80,.67),(7.5,76,.28)]
for bar,root in [(16,30),(20,28),(24,26),(28,25),(40,26),(44,28),(48,30),(52,33)]:
    second=bar>=40
    pad(bar,[root+12,root+19,root+24,root+(27 if root==30 else 28)],3.84,.034)
    for off,a in [(0,1),(.75,.59),(1.5,.95),(2,1),(2.75,.89),(3.5,.78)]:
        if bar in [28,44] and off>=2.75:continue
        kick(bar+off,a)
    for off in [1,3]:
        snare(bar+off,1)
        if off==3 and bar%8==4:
            for j in (.25,.5,.75):snare(bar+off+j,.28+.53*j)
    for i in range(8):
        hat(bar+i*.5,(.112 if i%2 else .069),.078 if i%4==1 else .022,(-1)**i*.41)
    for i in [1.25,2.75,3.75]:hat(bar+i,.059,.021,-.47)
    riff=[(0,0,.65),(.75,0,.22),(1.5,12,.43),(2,0,.37),(2.5,0,.2),(2.75,7,.4),(3.5,10 if root!=25 else 12,.29)]
    for off,o,d in riff:
        if bar in [28,44] and off>2.55:continue
        stab(bar+off,root+o,d,.39 if o==0 else .28);string(bar+off,root+12+(o if o<10 else 0),d,.11)
    if bar%8==0:
        crash(bar)
        for i,(off,m,d) in enumerate(hook):
            key=m+({16:0,24:-4,40:-4,48:0}[bar])
            if bar==24 and off>=6:key=77 if off==6.5 else 73
            if bar==48 and off>=4:key+=5
            if bar in [24,40] and off>7:continue
            lead(bar+off,key,d,.146 if second else .125,-.17 if i in (0,2,6) else .04)
            if second:bell(bar+off,key+12,.056,7,(-1)**i*.6)
# Wind and close passes. Always advance the original noise sequence so the
# instrumentation on either side of the replacement stays sample accurate.
for b,d,amp in [(15.88,1.12,.23),(19.86,.71,.22),(22.06,.5,.18),(23.88,.88,.24),(27.05,.55,.21),(30,.69,.17),(35.9,.76,.22),(39.96,.92,.21),(43.02,.85,.25),(47.8,.95,.31),(55.9,.66,.21)]:
    whoosh(b,d,amp)
for start,d in [(12,.87),(16,2.1),(21.99,.53),(27.1,1.18)]:
    t=tm(d)
    y=filt(noise(t),[172,2350],"bandpass")+.25*sine(glide(135+160*t/d+5*sine(35*t)))
    if not combat:put(E,start,y*.093*gate(t,d,.033,.18),-.26)
# Middle break / lens spray / signature
hit(32,.94);kick(32);stab(32,30,1.55)
pad(32,[42,49,57,64],3.3,.049);pad(36,[37,44,53,59],3.65,.043)
for b,m in [(32,78),(32.75,73),(33.5,76),(34,81),(36,80),(37,76),(37.75,73),(39,68)]:
    bell(b,m,.135,4.4)
for b in (33.55,33.68,33.82,34): click(b,2400+rng.random()*950,.35,-.37)
spray(34.02,.64,.33);spray(35.75,.29,.24)
for b in [36,37.5,38,38.5,39,39.25,39.5,39.75]:
    if b%1==0:kick(b,.68)
    snare(b,.3+.12*(b-36))
rise(36.3,40,.26);rise(43.4,47.73,.19)
hit(48,.78)
# Final title chord, long dub delays and power-down
hit(56,1.05); kick(56);string(56,42,1.77,.11);stab(56,30,2,.32)
pad(56,[42,49,57,64,68],5.4,.046)
for b,m in [(56,78),(56.74,81),(57.5,85),(58.52,88),(59.53,85),(60,78)]:
    bell(b,m,.12,3.3)
kick(60,.55);hit(60,.4)
whoosh(62.72,.47,.125,448)
if combat:
    def chime(b,n,pan,g=.16):
        t=tm(.5);x=t*freq(n)
        y=(sine(x)+.38*sine(2.01*x)+.15*sine(3.99*x))*np.exp(-11*t)
        put(E,b,y*g*gate(t,.5,.0012),pan)
    chime(12,85,.38);chime(13.5,90,.26)
    for j in range(3):
        chime(14.35+j*.36,66+j*5,.53-.22*j,.104)
    rise(14.42,16,.126)
    def air(end,beats,direction,g):
        # Only the crescent's movement is audible. End before contact.
        t=tm(beats*B);u=t/t[-1]
        env=np.sin(pi*u)**1.6*u
        y=filt(noise(t),[390,5900],'bandpass')+.66*filt(noise(t),[180,1230],'bandpass')
        for p in (-1,1):
            put(E,end-beats,g*env*y*np.sqrt(.5+.48*direction*p*(2*u-1)),p)
    air(17.94,.56,1,.48);air(18.94,.64,1,.51)
    click(21.72,2760,.185)
    air(22.69,.74,-1,.51);air(23.2,.38,-1,.34)
    rise(24,25.5,.162);air(25.66,.46,-1,.44)
    for side in (-1,1):air(27.87,1.37,side,.51)
# stereo delays, early reflections, low band ducking
wet=np.zeros_like(A)
for i,(d,v) in enumerate([(.188,.113),(.3,.247),(.45,.115),(.6,.096),(.9,.069),(1.2,.039)]):
    n=int(S*d)
    wet[n:]+=V[:-n,::(-1 if i%2 else 1)]*v
for dt in [.027,.045,.068,.101,.125,.154,.197,.233,.279,.371,.511,.703,.921]:
    n=int(dt*S)
    wet[n:]+=(V[:-n]+A[:-n]*.35+D[:-n]*.3)[:,::-1]*(.063*np.exp(-dt*3.9))
side=np.ones(N)
for b,amp in kicks:
    t=tm(.31);j=round(b*B*S)
    side[j:j+len(t)]*=1-.59*amp*np.exp(-t*16)
mix=D*.92+E*.82+(A+V+filt(wet,[235,7500],'bandpass'))*side[:,None]
mix=filt(mix,29,'highpass')
mix=(mix+.13*filt(mix,5300,"highpass"))*gate(np.arange(N)/S,N/S,.004,.53)[:,None]
mix=.694*np.tanh(mix*1.38)
print('rms dB',20*np.log10(np.mean(mix**2)**.5),'peak',np.max(abs(mix)))
with wave.open('output/Orbital_Ink_Battle_NoHits.wav' if combat else 'output/Orbital_Ink.wav','wb') as ob:
    ob.setparams((2,2,S,N,'NONE',''));ob.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
