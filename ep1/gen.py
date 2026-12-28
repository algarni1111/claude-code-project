import re,wave,numpy as np,json
R=44100;D=111.0;N=int(R*D)
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
A=rd('ep1/vp.wav');B=rd('v2/vp.wav')
K=dict(today=(A,0,1.95),this=(A,2.03,3.5),apple=(A,3.6,4.78),balloon=(A,4.9,5.98),rose=(A,6.05,6.98),bus=(A,7.03,8.05),say=(A,8.15,9.0),red1=(A,9.13,9.66),again=(A,9.69,10.6),red2=(A,10.64,11.32),where=(A,11.38,12.45),bravo=(A,12.6,13.97),thisred=(A,14.07,15.2),ifsee=(A,15.42,16.6),jump=(A,16.68,19.1),many=(A,19.45,20.85),three=(A,20.95,22.2),find=(A,22.5,24.5),hello=(B,0,1.02),dab=(B,1.03,1.95),n1=(B,4.9,5.5),n2=(B,5.54,6.17),n3=(B,6.18,6.76),bye=(B,20.5,21.72))
TL=[(1.0,'hello'),(2.8,'dab'),(5.0,'today'),(10,'this'),(13.2,'red1')]
for s,k in((16,'apple'),(22,'balloon'),(28,'rose'),(34,'bus')): TL+=[(s+1.3,k),(s+3.7,'red2' if s%4 else 'red1')]
TL+=[(41,'say'),(42.1,'red1'),(46.4,'again'),(47.5,'red2'),(51,'bravo')]
for s in(53.5,65): TL+=[(s+1.5,'where'),(s+6.9,'bravo'),(s+8.7,'thisred')]
TL+=[(77.3,'ifsee'),(78.7,'jump'),(83,'jump'),(88.2,'many'),(93,'n1'),(94.3,'n2'),(95.6,'n3'),(97.1,'three'),(98.8,'bravo'),(102,'find'),(105.6,'bye')]
o=np.zeros(N);pe=0
for s,k in TL:
    src,a,b=K[k];x=src[int(a*R):int(b*R)].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    assert s>=pe,(k,s,pe);pe=s+b-a;i=int(s*R);o[i:i+len(x)]+=x
src=open('audio.py').read();ns={}
exec(src[:src.index('b=60/112')].replace('D=34','D=111'),ns)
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
for s in(8,16,22,28,34,40,53,64.5,76,87,101): add(whoosh(),s,.12)
def ch3(t,v=.2):
    for j,n in enumerate((72,76,79,84)): add(mar(n,1),t+j*.09,v)
add(boing(),.4,.14);add(pop(),10.9,.25);ch3(11.2)
for s in(16,22,28,34): add(pop(),s+.5,.2);ch3(s+3.6,.09)
for s in(53.5,65):
    for i in range(3): add(pop(),s+.4+i*.2,.15)
    ch3(s+6.6)
for s in(78.7,83):
    for q in(.04,.8,1.29,1.88): add(boing(),s+q,.1)
for i,s in enumerate((93,94.3,95.6)): add(pop(),s-.1,.15);add(mar(72+[0,2,4][i],1),s,.16)
ch3(98.4);ch3(105.4,.15)
sfx=ns['m'][:N].copy()
e=np.sqrt(np.convolve(o**2,np.ones(1470)/1470,'same'));act=(e>.02)*1.;kk=int(.35*R);cs=np.cumsum(np.r_[np.zeros(kk),act,np.zeros(kk)]);d=np.clip((cs[2*kk:]-cs[:-2*kk])/(kk*.5),0,1);d=np.r_[d,np.zeros(N)][:N]
y=np.tanh(music*(1-.6*d)*.62+sfx*.8+o*1.15);y[-R:]*=np.linspace(1,0,R);y*=.9/abs(y).max()
w=wave.open('ep1/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
t=np.array([e[min(int(i/30*R),N-1)] for i in range(int(D*30)+1)]);t=np.clip(t/np.percentile(t[t>.02],85),0,1)
h=open('v2/scene.js').read();h=h[:h.index('const S=[];')].replace("CO='#FF6F61'","CO='#EE2F2B'").replace("PK='#FF9EC0'","PK='#FFB08F'")
h+="let TK=0;const TALK="+json.dumps([round(float(q),2) for q in t])+";\n"+open('ep1/body.js').read()
open('ep1/scene.js','w').write(h)
