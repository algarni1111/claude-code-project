import re,wave,numpy as np,json
R=44100;D=123.0;N=int(R*D)
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
A=rd('ep1/vp.wav');B=rd('v2/vp.wav')
Y=rd('ep2/vp.wav')
# phrase: (recording, start, end). A = episode 1, B = v2, Y = this episode
K=dict(hello=(B,0,1.02),dab=(B,1.03,1.95),n1=(B,4.9,5.5),n2=(B,5.54,6.17),n3=(B,6.18,6.76),bye=(B,20.5,21.72),
 today=(A,0,1.95),bravo=(A,12.6,13.97),wherered=(A,11.38,12.45),thisred=(A,14.07,15.2),
 this=(Y,0,1.55),banana=(Y,1.72,2.95),lemon=(Y,2.97,4.15),duck=(Y,4.18,5.35),sun=(Y,5.4,6.86),say=(Y,6.9,8.3),again=(Y,8.33,10.0),yellow=(Y,9.24,10.0),
 where=(Y,10.0,11.02),thisone=(Y,11.08,12.35),ifsee=(Y,12.4,14.45),clap=(Y,14.58,16.08),many=(Y,16.17,17.42),three=(Y,17.44,18.6),find=(Y,18.88,21.1))
TL=[(1.0,'hello'),(2.8,'dab'),(5.0,'today'),(10,'this'),(13.2,'yellow')]
for s,k in((16,'banana'),(22,'lemon'),(28,'duck'),(34,'sun')): TL+=[(s+1.3,k),(s+3.7,'yellow')]
TL+=[(41,'say'),(46,'again'),(51,'bravo')]
for s,w,t in((53,'where','thisone'),(64.5,'where','thisone'),(76,'wherered','thisred')): TL+=[(s+1.5,w),(s+6.9,'bravo'),(s+8.7,t)]
TL+=[(88.7,'ifsee'),(91.3,'clap'),(95.1,'clap'),(100.2,'many'),(105,'n1'),(106.3,'n2'),(107.6,'n3'),(109.1,'three'),(110.8,'bravo'),(114,'find'),(117.6,'bye')]
CLAPS=[92.9,93.4,93.9,94.4,96.7,97.2,97.7,98.2]
o=np.zeros(N);pe=0
for s,k in TL:
    src,a,b=K[k];x=src[int(a*R):int(b*R)].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    assert s>=pe,(k,s,pe);pe=s+b-a;i=int(s*R);o[i:i+len(x)]+=x
src=open('audio.py').read();ns={}
exec(src[:src.index('b=60/112')].replace('D=34','D=123'),ns)
exec(open('v2/audio.py').read().split("def boing")[1].join(["def boing",""]).split('def horn')[0],ns)
add,mar,bass,shk,pop,whoosh,boing,tt=[ns[q] for q in('add','mar','bass','shk','pop','whoosh','boing','tt')]
b=60/92;ch=[(60,64,67),(57,60,64),(53,57,60),(55,59,62)];mel=[76,None,79,None,72,None,74,None,76,None,72,None,69,None,None,None,77,None,81,None,79,None,77,None,74,None,79,None,74,None,None,None];k=0
while k*b/2<D-3:
    t=k*b/2;x=ch[(k//8)%4]
    if mel[k%32]: add(mar(mel[k%32],.9),t,.15)
    if k%2==0: add(bass(x[0]-12 if k%4 else x[0]-24),t,.17)
    else: add(mar(x[(k//2)%3]+12,.4),t,.06);add(shk(),t,.014)
    k+=1
for n in(60,64,67,72): add(mar(n,1.6),D-2.6,.16)
music=ns['m'][:N].copy();ns['m'][:]=0
for s in(8,16,22,28,34,40,53,64.5,76,87.5,99,113): add(whoosh(),s,.12)
def ch3(t,v=.2):
    for j,n in enumerate((72,76,79,84)): add(mar(n,1),t+j*.09,v)
add(boing(),.4,.14);add(pop(),10.9,.25);ch3(11.2)
for s in(16,22,28,34): add(pop(),s+.5,.2);ch3(s+3.6,.09)
for s in(53,64.5,76):
    for i in range(3): add(pop(),s+.4+i*.2,.15)
    ch3(s+6.6)
def hand(): t=tt(.13);return np.diff(rng2.normal(size=len(t)),prepend=0)*np.exp(-t*38)
rng2=np.random.default_rng(2)
for s in CLAPS: add(hand(),s,.16)
for i,s in enumerate((105,106.3,107.6)): add(pop(),s-.1,.15);add(mar(72+[0,2,4][i],1),s,.16)
ch3(110.4);ch3(117.4,.15)
sfx=ns['m'][:N].copy()
e=np.sqrt(np.convolve(o**2,np.ones(1470)/1470,'same'));act=(e>.02)*1.;kk=int(.35*R);cs=np.cumsum(np.r_[np.zeros(kk),act,np.zeros(kk)]);d=np.clip((cs[2*kk:]-cs[:-2*kk])/(kk*.5),0,1);d=np.r_[d,np.zeros(N)][:N]
y=np.tanh(music*(1-.6*d)*.62+sfx*.8+o*1.15);y[-R:]*=np.linspace(1,0,R);y*=.9/abs(y).max()
w=wave.open('ep2/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
t=np.array([e[min(int(i/30*R),N-1)] for i in range(int(D*30)+1)]);t=np.clip(t/np.percentile(t[t>.02],85),0,1)
h=open('v2/scene.js').read();h=h[:h.index('const S=[];')].replace("CO='#FF6F61'","CO='#EE2F2B'").replace("PK='#FF9EC0'","PK='#FFB08F'").replace("YE='#FFCE3A'","YE='#FFCB1F'")
def sub(a,b):
    global h
    assert h.count(a)==1,a
    h=h.replace(a,b)
# yellow shirt for this episode, and arms that can clap in front of the body
sub('Q-104 190-97 125Z" fill="${CO}"/><circle cy="184" r="24" fill="${YE}"/>','Q-104 190-97 125Z" fill="${YE}"/><circle cy="184" r="24" fill="${BL}"/>${FR===null?"":limb(-78,95,-22-36*FR,F)+limb(78,95,22+36*FR,F)}')
sub('+limb(-78,95,a,F)+limb(78,95,b,F)+','+(FR===null?limb(-78,95,a,F)+limb(78,95,b,F):"")+')
h=h.replace("const F='#C98245'","let FR=null;const F='#C98245'")
h+="const CLAPS="+json.dumps(CLAPS)+";"
h+="let TK=0;const TALK="+json.dumps([round(float(q),2) for q in t])+";\n"+open('ep2/body.js').read()
open('ep2/scene.js','w').write(h)
