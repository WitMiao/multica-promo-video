# Original score + SFX, fully synthesised. Reads src/timeline.json so audio and picture share one clock.
import json,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import lfilter,butter,sosfilt,fftconvolve,resample_poly
SR=48000; T=json.load(open('src/timeline.json')); DUR=T['dur']; N=int(DUR*SR); B=.5
rng=np.random.default_rng(7); mid=lambda m:440*2**((m-69)/12)
bus={k:np.zeros((N+SR*8,2)) for k in ['pluck','pad','bass','drum','mallet','sfx','sfxwet','vo']}
def put(b,t,x,g=1,pan=0):
    i=int(round(t*SR)); 
    if i<0 or i>=N: return
    if x.ndim==1: a=(pan+1)*np.pi/4; x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
    e=min(len(x),len(bus[b])-i); bus[b][i:i+e]+=g*x[:e]
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
C={}
def ks(m,dur=2.,bright=.5,damp=.996,pick=.18):
    k=(m,dur,bright,damp,pick)
    if k in C: return C[k]
    f=mid(m); L=SR/f; n=int(L-.5); fr=L-.5-n; e=rng.uniform(-1,1,n); e=lfilter([bright],[1,-(1-bright)],e); d=max(1,int(n*pick)); e=e-np.roll(e,d); e/=np.abs(e).max()+1e-9
    x=np.zeros(int(dur*SR)); x[:n]=e; g=damp**(1 if f<200 else 200/f*1.0) if False else damp
    # two-point average loop filter with fractional delay folded in
    a=np.zeros(n+3); a[0]=1; h=np.convolve([.5,.5],[1-fr,fr]); a[n:n+3]-=g*h
    y=lfilter([1],a,x); y=filt(y,min(60,f*.6),'highpass',1); y*=np.minimum(1,np.arange(len(y))/60); t=int(.05*SR); y[-t:]*=np.linspace(1,0,t); y/=np.abs(y).max()+1e-9; C[k]=y; return y
def env(n,a,r,s=None):
    e=np.ones(n);A=int(a*SR);R=int(r*SR);e[:A]=np.sin(np.linspace(0,np.pi/2,A))**2 if A else 1;e[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2;return e
def pad(ms,dur,cut=1400,a=.8,r=1.2):
    n=int((dur+r)*SR);t=np.arange(n)/SR;o=np.zeros((n,2))
    for m in ms:
        for c in range(2):
            for d in (-.06,.05):
                f=mid(m+d*(1 if c else -1)*1.1); ph=rng.uniform(0,6.28)
                for h in range(1,14):
                    if f*h>9000: break
                    o[:,c]+=np.sin(2*np.pi*f*h*t+ph*h+.35*np.sin(2*np.pi*(.11+.03*h)*t+c))/h*(1/(1+(f*h/cut)**2.2))
    return o*env(n,a,r)[:,None]/len(ms)*.5
def mallet(m,dur=1.1):
    t=np.arange(int(dur*SR))/SR;f=mid(m);y=np.sin(2*np.pi*f*t)*np.exp(-t*5)+.28*np.sin(2*np.pi*f*3.94*t)*np.exp(-t*16)+.1*np.sin(2*np.pi*f*9.1*t)*np.exp(-t*38);return y*np.minimum(1,t*900)
def bass(m,dur):
    n=int(dur*SR);t=np.arange(n)/SR;f=mid(m);y=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*4)+.14*np.sin(6*np.pi*f*t)*np.exp(-t*7);return np.tanh(y*1.3)*env(n,.006,min(.09,dur*.4))*.7
def kick(g=1,deep=0):
    t=np.arange(int(.42*SR))/SR;f=46+110*np.exp(-t*38);y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*(9-deep*3));y+=.25*filt(rng.normal(size=len(t)),3000,'lowpass')*np.exp(-t*260);return y*g
def noise(d): return rng.normal(size=int(d*SR))
def hat(o=0): d=.05+.16*o;y=noise(d*2.4);return filt(y,8200,'highpass',3)*np.exp(-np.arange(len(y))/SR/(d*.42))*.40
def clap():
    n=int(.28*SR);t=np.arange(n)/SR;e=sum(np.where(t>=d,np.exp(-(t-d)*k),0) for d,k in((0,220),(.011,220),(.023,24)));return filt(rng.normal(size=n)*e,[900,5200],'bandpass')*.5
def whoosh(d=.7,lo=300,hi=3800,pk=.6):
    n=int(d*SR);x=np.linspace(0,1,n);e=np.where(x<pk,(x/pk)**2.4,((1-x)/(1-pk))**1.7);y=np.zeros((n,2));z=rng.normal(size=n);bands=6
    for i in range(bands):
        c=lo*(hi/lo)**(i/(bands-1));w=np.exp(-((e*(bands-1)-i)**2)/1.4);b=filt(z,[c*.75,c*1.33],'bandpass')*w*e
        p=np.linspace(-.5,.5,n);y[:,0]+=b*np.cos((p+1)*np.pi/4);y[:,1]+=b*np.sin((p+1)*np.pi/4)
    return y*1.1
def click(f=2300,d=.03): t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t)*np.exp(-t*240)+.5*filt(rng.normal(size=len(t)),3500,'highpass')*np.exp(-t*600))
def thunk(f=140): t=np.arange(int(.22*SR))/SR;return np.sin(2*np.pi*np.cumsum(f*(1+1.3*np.exp(-t*60)))/SR)*np.exp(-t*24)+.35*click(1500,.22)[:len(t)]
def pop(m=79): t=np.arange(int(.09*SR))/SR;f=mid(m)*(1+.45*np.exp(-t*70));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*48)*np.minimum(1,t*2500)
# ---------- harmony (D major / B minor)
D=[('D',[62,66,69,73],38),('Bm',[59,62,66,69],35),('G',[59,62,67,71],31),('A',[61,64,69,71],33)]
PENT=[62,64,66,69,71,74,76,78,81,83,86]
bar=lambda n:n*2.
# hook: B minor pulse that crowds as the windows do
drone=pad([35,47,54],19.4,420,2.5,.25); put('pad',0,drone,.55)
for i in range(32):
    t=i*B; 
    if t<16: put('pluck',t,ks([47,54,50,54,47,55,50,54][i%8],1.4,.28,.992),.20+.10*min(1,t/12),(-1)**i*.25)
for i in range(int(6/.25)):
    t=10+i*.25; put('pluck',t,ks([66,62,69,61,66,62,71,61][i%8],.7,.55,.985),.05+.10*i/24,(-1)**i*.5)
for i in range(20,32): put('drum',i*B,kick(.5),.4*min(1,(i-18)/9))
for i in range(int(12/.25)): put('drum',4+i*.25,hat(),.10+.16*i/48,.3*(-1)**i)
for i,(t,w) in enumerate(T['visits']): put('sfx',t,ks([59,62,66,69,71,74,78][w],.9,.7,.986),.34 if t<10 else .24,[-.5,.5,0,-.7,.7,0,.6][w]); put('sfx',t,pop(76+w),.10)
for t in (.35,2.95,4.95,7.4,7.9,8.4,8.9): put('sfxwet',t-.12,whoosh(.4,500,2600,.5),.10)
for a,b,cps in((.4,1.2,20),(3.0,3.5,20),(5.0,5.5,20)):
    for t in np.arange(a,b,1/cps): put('sfx',t+rng.uniform(0,.008),click(rng.uniform(1700,2700)),.045,rng.uniform(-.2,.2))
# tension
n=int(3.7*SR);x=np.linspace(0,1,n);t=np.arange(n)/SR;sweep=np.sin(2*np.pi*np.cumsum(mid(47)*(1+1.0*x**2.4))/SR)*(1+.6*np.sin(2*np.pi*(5+13*x)*t))*x**1.6;put('sfxwet',16.05,sweep*env(n,.3,.03),.13);put('sfxwet',16.05,filt(rng.normal(size=n),[400,5200],'bandpass')*x**3*env(n,.2,.02),.12)
for i,t in enumerate([17.0,18.0,18.75,19.25,19.5]): put('sfx',t,ks(42+i,.8,.35,.985),.16+.03*i,(-1)**i*.3)
# snap / drop
def impact(t,g=1):
    put('pluck',t,ks(26,5,.8,.9985),.95*g);put('pluck',t,ks(38,4,.75,.998),.75*g,-.2);put('pluck',t+.012,ks(50,3,.7,.997),.45*g,.25);put('drum',t,kick(1.2,1),.95*g);tt=np.arange(int(1.6*SR))/SR;put('bass',t,np.sin(2*np.pi*36.7*tt)*np.exp(-tt*2.1),.6*g);put('sfxwet',t,filt(noise(1.2),[1500,9000],'bandpass')*np.exp(-np.arange(int(1.2*SR))/SR*6),.14*g)
impact(20.0); put('sfxwet',20.02,whoosh(.55,300,5000,.7),.32)
for i,t in enumerate(T['logo']): put('sfx',t,ks([62,66,69,71,73,74,78,81,83][i],1.8,.6,.994),.30,-.5+i*.12)
def starhit(t): put("sfx",t,thunk(120),.5);[put("sfx",t+.006*k,ks(m,1.9,.7,.994),.22,p) for k,(m,p) in enumerate(((74,-.4),(81,.4),(86,0),(90,.2)))];put('mallet',t,mallet(86,1.6),.22)
starhit(23.0); put('sfxwet',22.45,whoosh(.55,600,4200,.9),.12)
# ---------- groove sections
def chord(i): return D[i%4]
for i in range(10,43):
    t=bar(i); nm,ch,bs=chord(i-10); full=24<=i<34 or 40<=i<43; mid_=14<=i<24; brk=34<=i<40
    if t<86: put('pad',t,pad(ch if not full else ch+[ch[0]+12],2.0,1500 if not full else 2300,.35,.7),.50 if brk or i<14 else .38)
    if i>=11 and not brk or i in(38,39):
        pat=[0,1.5,2,3.5] if not full else [0,.75,1.5,2,2.75,3.5]
        for p in pat: put('bass',t+p*B,bass(bs+(12 if p in(3.5,2.75) else 0),B*.55),.36 if i<14 else .44)
    if t<86:   # string arpeggio = the line
        arp=[0,2,1,3,2,1,3,2]; dens=16 if full else 8
        for k in range(dens):
            if brk and k%2: continue
            m=ch[arp[k%8]]+(12 if (k//4)%2 else 0); acc=1 if k%4==0 else .72
            put('pluck',t+k*2/dens+rng.uniform(-.003,.003),ks(m,1.3,.5 if not full else .62,.991),(.21 if not brk else .17)*acc,.45*np.sin(k*1.9))
    if (mid_ or full or i in(12,13)):
        for k in range(4): put('drum',t+k*B,kick(.8),.50 if i>=14 else .28)
        for k in range(8): put('drum',t+k*.25,hat(k%2),(.20 if k%2 else .12)*(1 if i>=14 else .5),.25)
        if full:
            for k in(1,3): put('drum',t+k*B,clap(),.30,-.05)
            for k in range(16): put('drum',t+k*.125,hat(),.055 if k%2 else .03,-.35)
        elif mid_ and i>=17:
            for k in(1,3): put('drum',t+k*B,clap(),.15)
    if brk and i>=37:
        for k in range(4): put('drum',t+k*B,kick(.7),.22+.07*(i-37))
        for k in range(8): put('drum',t+k*.25,hat(),.07+.03*(i-37),.3)
# mallet motif over the feature run and the board
mot=[(0,74),(.75,78),(1.5,81),(2.5,78),(3.25,76),(4,74),(5.5,71),(6,69),(6.75,71)]
for s in(48,52,56,60,64,80):
    for k,(b,m) in enumerate(mot):
        if s+b*B<86.0: put('mallet',s+b*B,mallet(m),.17,(-1)**k*.35)
put('sfxwet',18.5+27.0,whoosh(.55,400,3000,.85),.12)
# transitions
for t,g in((28.1,.2),(33.05,.22),(40.1,.22),(46.65,.26),(47.85,.26),(51.55,.24),(56.1,.24),(60.2,.24),(67.5,.24),(79.65,.24),(85.95,.28)): put('sfxwet',t,whoosh(.8,260,3600,.55),g*1.15)
for t in(30.4,34.4,41.1,44.3,47.85,48.9): put('sfx',t+.05,pop(74),.16)
# journey details
for k,t in enumerate(np.arange(29.2,30.55,1/12)): put('sfx',t+rng.uniform(0,.01),click(rng.uniform(1700,2600)),.055,rng.uniform(-.2,.2))
for t in np.arange(30.45,31.6,1/14): put('sfx',t+rng.uniform(0,.01),click(rng.uniform(1700,2600)),.035,rng.uniform(-.2,.2))
for t in(31.05,31.3,31.5,45.2,45.5): put('sfx',t,click(3200,.02),.05)
def tap(t): put('sfx',t,click(1500,.04),.30);put('sfx',t,thunk(190),.30)
tap(T['assign']);tap(T['approve'])
def status(t,ms,g=.3): [put('sfx',t+k*.07,ks(m,1.8,.6,.995),g,.2*(-1)**k) or put('mallet',t+k*.07,mallet(m),g*.45) for k,m in enumerate(ms)]
status(T['start'],[69,74]);status(T['review'],[71,78]);status(T['approve']+.12,[74,78,81,86],.34)
for k,t in enumerate([35.0,35.5,36,36.5,37,37.5,38,38.5]): put('sfx',t,pop(PENT[k+2]),.13,-.3+k*.08);put('sfx',t,click(2600,.02),.06)
put('sfx',T['gate']-.05,thunk(95),.6);put('sfx',T['gate']-.05,ks(50,1.6,.8,.995),.4);put('sfxwet',46.4,whoosh(.5,300,2600,.4),.12)
# squads / skills / autopilots / tools / host
put('sfx',49.0,ks(50,2,.6,.996),.35);[put('sfx',49.0+k*.09,ks(m,1.6,.6,.994),.24,p) for k,(m,p) in enumerate(((62,-.6),(66,0),(69,.6)))]
for k in range(3): put('sfx',49.4+k*.125,pop(74+k*4),.2,(k-1)*.4);put('sfx',50.9+k*.16,mallet(78+k*4,.8),.2,(k-1)*.4)
put('sfx',53.85,thunk(150),.5);put('sfx',53.85,ks(62,1.5,.7,.994),.3)
for k in range(5): put('sfx',52.35+k*.125,pop(70+k*2),.11,-.3+k*.15);put('sfx',54.75+k*.25,ks([69,71,74,78,81][k],1.5,.65,.993),.30,-.3+k*.15);put('sfx',54.75+k*.25,click(1800,.03),.12)
for k in range(24): put('sfx',57+k*.125,click(3400 if k%8 else 1700,.022),.07 if k%8 else .17,.2*(-1)**k)
for k in range(3): put('sfx',58+k*.75,mallet([81,78,86][k],1.),.26,.3);put('sfx',57.95+k*.75,pop(72+k*3),.16,.3)
for k in range(31): put('sfx',61.0+k*.054,pop(PENT[k%11]+(0 if k<16 else 5 if k<24 else 7)),.10+.002*k,-.6+1.2*(k%8)/7);put('sfx',61+k*.054,click(2200+40*k,.02),.045)
put('sfx',62.75,mallet(86,1.4),.26)
n=int(1.6*SR);x=np.linspace(0,1,n);put('sfxwet',64.0,filt(rng.normal(size=n),[700,2400],'bandpass')*np.sin(np.pi*x)**.6*.5,.10);[put('sfx',64.0+k*.4,ks([50,57,62,66,69][k],1.8,.6,.995),.26,-.4+.2*k) for k in range(5)];put('sfx',65.6,thunk(100),.5)
# difference
for t in(69.45,69.7): put('sfxwet',t,whoosh(.55,250,2400,.5),.14);put('sfx',t+.5,thunk(130),.22)
status(73.2,[66],.3);status(76.3,[62,69,74,78],.32)
for k in range(3): put('sfx',73.55+k*.5,pop(71+k*2),.13,-.35);put('sfx',76.65+k*.5,pop(74+k*4),.15,.35)
put('sfx',80.5,thunk(110),.35)
for k in range(14): put('sfx',80.65+k*.125,pop(PENT[k%11]),.12,-.6+(k%4)*.4)
put('sfxwet',83.9,whoosh(.6,400,2800,.6),.12);status(84.55,[74,81],.28)
# close
put('sfxwet',84.6,filt(noise(1.9),[600,6000],'bandpass')*np.linspace(0,1,int(1.9*SR))**3,.10)
for i,t in enumerate(T['logo2']): put('sfx',t,ks([62,66,69,71,73,74,78,81,83][i],2,.62,.995),.30,-.5+i*.12)
impact(88.0,.85);starhit(88.0)
put('pad',88,pad([50,62,66,69,73],4.4,1700,.1,3.6),.62)
for k,(t,m) in enumerate(((89,74),(89.5,78),(90,81),(91,76),(91.5,78),(92,69),(93,74),(94,86))): put('pluck',t,ks(m,3,.5,.9965),.24,(-1)**k*.35);put('mallet',t,mallet(m,1.6),.09)
# ---------- voice
al=json.load(open('audio/align.json'));vog=np.zeros(N+SR*8);mt=pl.Meter(SR)
for id,t in T['vo'].items():
    x,sr=sf.read(f'audio/vo/{id}.wav');x=resample_poly(x,2,1);x=filt(x,78,'highpass');lo=filt(x,220,'lowpass',1);x=x-.18*lo;hi=filt(x,3200,'highpass',1);x=x+.22*hi
    e=np.sqrt(filt(x**2,14,'lowpass',1).clip(1e-9));th=.09*np.abs(x).max()/.3;g=np.minimum(1,(th/np.maximum(e,1e-6))**.42);x=x*g
    x*=10**((-16.5-mt.integrated_loudness(np.pad(x,(0,max(0,SR-len(x))))))/20);put('vo',t,np.stack([x,x],1));i=int(t*SR);vog[max(0,i-int(.12*SR)):i+len(x)+int(.10*SR)]=1
# ---------- mix
def verb(sec,dec,lp,seed):
    r=np.random.default_rng(seed);n=int(sec*SR);t=np.arange(n)/SR;y=r.normal(size=(n,2))*np.exp(-t*dec)[:,None];y=filt(filt(y,lp,'lowpass',1),220,'highpass',1);y[:int(.012*SR)]*=.0;return y/np.sqrt((y**2).sum(0))
hall=verb(3.2,2.1,5200,1);room=verb(.7,9,6500,2);conv=lambda x,h:fftconvolve(x,h,axes=0)[:len(x)]
sg=lfilter([1-np.exp(-1/(.11*SR))],[1,-np.exp(-1/(.11*SR))],vog);duck=(1-.50*sg)[:,None];sduck=(1-.32*sg)[:,None]
pump=np.ones(N+SR*8)
for i in range(28*2,86*2):
    if 68<=i*.5<74: continue
    a=int(i*.5*SR);n=int(.24*SR);pump[a:a+n]*=1-.26*np.exp(-np.arange(n)/SR*14)
mel=(bus['pluck']+conv(bus['pluck'],hall)*.30)*1.0+(bus['mallet']+conv(bus['mallet'],hall)*.45);padb=filt(bus['pad'],110,'highpass',1)*pump[:,None]
mel=mel+.40*filt(mel,2400,'highpass',1)
music=mel*.95+(padb+conv(padb,hall)*.25)*.9+bus['bass']*pump[:,None]*.95+bus['drum']*.85+conv(bus['drum'],room)*.10
# carve speech band out of the music only while the voice is on
band=filt(music,[900,4200],'bandpass',1);music=music-band*(.42*sg)[:,None]
fx=bus['sfx']+conv(bus['sfx'],hall)*.22+bus['sfxwet']+conv(bus['sfxwet'],hall)*.5
vo=bus['vo']+conv(bus['vo'],room)*.045
music=(music*.62*duck)[:N];fx=(fx*.60*sduck)[:N];vo=vo[:N]
fade=np.ones(N);k=int(1.3*SR);fade[-k:]=np.cos(np.linspace(0,np.pi/2,k))**2;music*=fade[:,None];fx*=fade[:,None]
mix=music+fx+vo
def tp(x): return np.abs(resample_poly(x,4,1,axis=0)).max()
def limit(x,c):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    pk=np.abs(resample_poly(x,4,1,axis=0)).max(1);pk=pk[:len(x)*4].reshape(-1,4).max(1);g=np.minimum(1,c/np.maximum(pk,1e-9));w=int(.006*SR);g=-maximum_filter1d(-g,2*w+1);g=uniform_filter1d(g,w);return x*g[:,None]
for _ in range(5):
    L=mt.integrated_loudness(mix);mix*=10**((-14-L)/20);mix=limit(mix,10**(-2.6/20))
for n_,x in dict(master=mix,vo=vo,bed=music+fx,music=music,sfx=fx).items(): sf.write(f'audio/{n_}.wav',x,SR,subtype='PCM_24')
print('LUFS',round(mt.integrated_loudness(mix),2),'TP dB',round(20*np.log10(tp(mix)),2),'min',np.isfinite(mix).all())
bed=music+fx
for id,t in T['vo'].items():
    a=int(t*SR);b=a+int(al[id]['dur']*SR);f=lambda x:20*np.log10(np.sqrt((filt(x[a:b],[300,4000],'bandpass')**2).mean())+1e-9);print(id,'voice-over-bed SNR (300-4k)',round(f(vo)-f(bed),1),end=' | ')
print(); s=lambda x:[round(20*np.log10(np.sqrt((x[i*4*SR:(i+1)*4*SR]**2).mean())+1e-9),1) for i in range(24)]; print('bed rms/4s',s(bed)); print('mix rms/4s',s(mix))
