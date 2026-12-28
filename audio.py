import numpy as np, wave
R=44100;D=34;N=R*D;m=np.zeros(N+R*3);rng=np.random.default_rng(4)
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
b=60/112;ch=[(60,64,67,72),(57,60,64,69),(53,57,60,65),(55,59,62,67)];pat=[0,2,1,3,2,1,3,2]
k=0
while k*b/2<D-1.6:
    t=k*b/2;c=ch[(k//8)%4];add(mar(c[pat[k%8]]+12),t,.16)
    if k%4==0: add(bass(c[0]-24),t,.34)
    if k%4==3: add(bass(c[0]-12),t,.14)
    if k%2: add(shk(),t,.035)
    k+=1
for n in(60,64,67,72): add(mar(n,1.5),D-1.5,.16)
S=[0,4.2,10.4,16.8,23.2,29.6]
for s in S[1:]: add(whoosh(),s,.22)
add(whoosh(),2.1,.22)
for i in range(4): add(pop(),2.5+i*.16,.25); add(pop(),S[5]+.35+i*.12,.22)
for s in S[1:5]: add(pop(300,700),s+.2,.2)
for i in range(6): add(clack(),S[1]+.9+i*.36+.36,.22); add(clack(),S[1]+4.36+i*.07,.32); add(pop(400,800),S[2]+.75+i*.09,.13)
for i in range(3): add(ding(76+[0,3,7][i]),S[2]+2.45+i*.95,.22)
add(pop(),S[3]+1,.2);add(pop(),S[3]+1.9,.2);add(ding(79),S[3]+5,.22)
add(clack(),S[4]+.5,.3)
for i,n in enumerate((72,76,79,84)): add(mar(n,1),S[4]+4.1+i*.09,.28)
m=m[:N];m[-int(.4*R):]*=np.linspace(1,0,int(.4*R));m=np.tanh(m*1.3);m*=.8/abs(m).max()
w=wave.open('a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((m*32767).astype('<i2').tobytes());w.close()
