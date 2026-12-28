import numpy as np, wave
R=44100;D=38.5;N=int(R*D);m=np.zeros(N+R*3);rng=np.random.default_rng(4)
def add(s,t,v):
    i=int(t*R)
    if i<len(m): s=s[:len(m)-i]; m[i:i+len(s)]+=s*v
def tt(d): return np.arange(int(d*R))/R
def f(n): return 440*2**((n-69)/12)
def mar(n,d=.6): t=tt(d);return (np.sin(2*np.pi*f(n)*t)+.35*np.sin(2*np.pi*4*f(n)*t)*np.exp(-t*25))*np.exp(-t*7)*np.minimum(1,t*400)
def bass(n): t=tt(.45);return (np.sin(2*np.pi*f(n)*t)+.25*np.sin(4*np.pi*f(n)*t))*np.exp(-t*5)*np.minimum(1,t*200)
def shk(): t=tt(.06);return np.diff(rng.normal(size=len(t)),prepend=0)*np.exp(-t*70)
def pop(a=350,b=900): t=tt(.12);return np.sin(2*np.pi*np.cumsum(a+(b-a)*t/.12)/R)*np.exp(-t*22)
def whoosh():
    t=tt(.5);x=np.convolve(rng.normal(size=len(t)),np.ones(24)/24,'same');return x*np.sin(np.pi*t/.5)**2*3
def clack(): t=tt(.12);return (np.sin(2*np.pi*rng.uniform(500,1000)*t)+rng.normal(size=len(t))*.4)*np.exp(-t*45)
def ding(n): return mar(n,1)+.6*np.roll(mar(n+7,1),0)

b=.5
def kick(): t=tt(.2);return np.sin(2*np.pi*np.cumsum(50+110*np.exp(-t*35))/R)*np.exp(-t*16)
def clap(): t=tt(.13);return np.diff(rng.normal(size=len(t)),prepend=0)*np.exp(-t*32)
def boing(): t=tt(.35);return np.sin(2*np.pi*np.cumsum(260+420*t/.35+50*np.sin(2*np.pi*14*t))/R)*np.exp(-t*7)
def horn(): t=tt(.2);return (np.sign(np.sin(2*np.pi*440*t))*.3+np.sin(2*np.pi*554*t)*.6)*np.minimum(1,np.minimum(t,.2-t)*60)
ch=[(60,64,67),(55,59,62),(57,60,64),(53,57,60)]
mel=[79,None,76,79,84,None,79,None, 74,None,79,74,83,None,79,None, 76,None,72,76,81,None,76,None, 77,76,74,72,74,None,79,None]
k=0
while k*b/2<D-2:
    t=k*b/2;x=ch[(k//8)%4];n=mel[k%32];quiet=27.6<t<31.5
    if n: add(mar(n,.7),t,.10 if quiet else .17)
    if k%2: 
        for q in x: add(mar(q+12,.25),t,.035)
        add(shk(),t,.03)
    if k%4==0 and not quiet: add(kick(),t,.34)
    if k%4==2 and not quiet: add(clap(),t,.09)
    if k%2==0: add(bass(x[0]-24 if k%4==0 else x[2]-24),t,.22)
    k+=1
for n in(60,64,67,72,84): add(mar(n,1.6),D-1.75,.17)
S=[0,4.5,13.2,20.4,27.6,34]
for s in S[1:]: add(whoosh(),s,.18)
for t in(.2,2.3,2.9,3.5): add(boing(),t,.2)
for i,n in enumerate((72,74,76,77,79,84)): add(clack(),S[1]+1.33+i*.75,.14);add(mar(n,1),S[1]+1.33+i*.75,.36)
for i in range(7): add(clack(),S[1]+6.35+i*.07,.28)
add(kick(),S[1]+6.35,.6)
for i in range(6): add(pop(400,800),S[2]+.3+i*.1,.14)
for i in range(3):
    for j,n in enumerate((76,79,84)): add(mar(n+i*2,.9),S[2]+2.55+i*1.45+j*.08,.24)
for t in(.95,1.2): add(horn(),S[3]+t,.17)
for t in(1.7,3.3,5.5): add(boing(),S[3]+t,.16)
for j,n in enumerate((79,83,86,91)): add(mar(n,1),S[3]+5.1+j*.08,.24)
add(pop(),S[4]+2.5,.2);add(pop(),S[4]+3.2,.24);add(boing(),S[4]+3.9,.28)
for j,n in enumerate((72,76,79,84,88)): add(mar(n,1),S[4]+3.95+j*.08,.26)
m=m[:N];m[-int(.4*R):]*=np.linspace(1,0,int(.4*R));m=np.tanh(m*1.3);m*=.8/abs(m).max()
w=wave.open('v2/a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((m*32767).astype('<i2').tobytes());w.close()
