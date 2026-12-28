# Shared episode template. Usage: python3 series/gen.py 3|4
import sys
EP=sys.argv[1]
import re,wave,numpy as np,json
R=44100;D=134.0;N=int(R*D)
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
A=rd('ep1/vp.wav');B=rd('v2/vp.wav')
Y=rd('ep2/vp.wav');Z=rd('series/vp-blue-green.wav')
# phrase: (recording, start, end). A = episode 1, B = v2, Y = episode 2, Z = blue + green
K=dict(hello=(B,0,1.02),dab=(B,1.03,1.95),n1=(B,4.9,5.5),n2=(B,5.54,6.17),n3=(B,6.18,6.76),bye=(B,20.5,21.72),
 today=(A,0,1.95),bravo=(A,12.6,13.97),say=(A,8.15,9.0),again=(A,9.69,10.6))
K.update({'3':dict(this=(Z,4.7,6.18),o1=(Z,6.24,7.2),o2=(Z,7.2,8.2),o3=(Z,8.2,9.24),o4=(Z,9.25,10.17),color=(Z,10.24,10.81),where=(Z,10.82,11.78),thisone=(Z,11.9,12.98),
  ifsee=(Z,13.1,15.2),do=(Z,15.22,16.6),many=(Z,16.63,17.62),three=(Z,17.75,18.8),find=(Z,19.1,20.98),rwhere=(Y,10.0,11.02),rthis=(Y,11.08,12.35)),
 '4':dict(this=(Z,21.3,22.9),o1=(Z,23.0,24.1),o2=(Z,24.2,25.3),o3=(Z,25.65,26.75),o4=(Z,26.92,28.08),color=(Z,28.42,28.98),where=(Z,29.08,29.98),thisone=(Z,30.3,31.36),
  ifsee=(Z,31.65,33.78),do=(Z,33.88,35.22),many=(Z,35.36,36.62),three=(Z,37.05,38.2),find=(Z,38.25,40.25),rwhere=(Z,10.82,11.78),rthis=(Z,11.9,12.98))}[EP])
OFF=11.0  # the song (song/make.py) comes first; every other time below is counted from its end
TL=[(1.0,'hello'),(2.8,'dab'),(5.0,'today'),(10,'this'),(13.2,'color')]
for s,k in((16,'o1'),(22,'o2'),(28,'o3'),(34,'o4')): TL+=[(s+1.3,k),(s+3.7,'color')]
TL+=[(41,'say'),(42.0,'color'),(46,'again'),(47.05,'color'),(51,'bravo')]
for s,w,t in((53,'where','thisone'),(64.5,'where','thisone'),(76,'rwhere','rthis')): TL+=[(s+1.5,w),(s+6.9,'bravo'),(s+8.7,t)]
TL+=[(88.7,'ifsee'),(91.3,'do'),(95.1,'do'),(100.2,'many'),(105,'n1'),(106.3,'n2'),(107.6,'n3'),(109.1,'three'),(110.8,'bravo'),(114,'find'),(117.6,'bye')]
TL=[(s+OFF,k) for s,k in TL]
o=np.zeros(N);pe=0
for s,k in TL:
    src,a,b=K[k];x=src[int(a*R):int(b*R)].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    assert s>=pe,(k,s,pe);pe=s+b-a;i=int(s*R);o[i:i+len(x)]+=x
src=open('audio.py').read();ns={}
exec(src[:src.index('b=60/112')].replace('D=34','D=134'),ns)
exec(open('v2/audio.py').read().split("def boing")[1].join(["def boing",""]).split('def horn')[0],ns)
add,mar,bass,shk,pop,whoosh,boing,tt=[ns[q] for q in('add','mar','bass','shk','pop','whoosh','boing','tt')]
b=60/92;ch=[(60,64,67),(57,60,64),(53,57,60),(55,59,62)];mel=[76,None,79,None,72,None,74,None,76,None,72,None,69,None,None,None,77,None,81,None,79,None,77,None,74,None,79,None,74,None,None,None];k=0
while OFF+k*b/2<D-3:
    t=OFF+k*b/2;x=ch[(k//8)%4]
    if mel[k%32]: add(mar(mel[k%32],.9),t,.15)
    if k%2==0: add(bass(x[0]-12 if k%4 else x[0]-24),t,.17)
    else: add(mar(x[(k//2)%3]+12,.4),t,.06);add(shk(),t,.014)
    k+=1
for n in(60,64,67,72): add(mar(n,1.6),D-2.6,.16)
music=ns['m'][:N].copy();ns['m'][:]=0
for s in(0,8,16,22,28,34,40,53,64.5,76,87.5,99,113): add(whoosh(),s,.12)
_add=add
def add(x,t,v): _add(x,t+OFF,v)
def ch3(t,v=.2):
    for j,n in enumerate((72,76,79,84)): add(mar(n,1),t+j*.09,v)
add(boing(),.4,.14);add(pop(),10.9,.25);ch3(11.2)
for s in(16,22,28,34): add(pop(),s+.5,.2);ch3(s+3.6,.09)
for s in(53,64.5,76):
    for i in range(3): add(pop(),s+.4+i*.2,.15)
    ch3(s+6.6)
for s in (92.0,95.8): add(boing(),s,.14);ch3(s+.5,.1)
for i,s in enumerate((105,106.3,107.6)): add(pop(),s-.1,.15);add(mar(72+[0,2,4][i],1),s,.16)
ch3(110.4);ch3(117.4,.15)
sfx=ns['m'][:N].copy()
e=np.sqrt(np.convolve(o**2,np.ones(1470)/1470,'same'));act=(e>.02)*1.;kk=int(.35*R);cs=np.cumsum(np.r_[np.zeros(kk),act,np.zeros(kk)]);d=np.clip((cs[2*kk:]-cs[:-2*kk])/(kk*.5),0,1);d=np.r_[d,np.zeros(N)][:N]
y=np.tanh(music*(1-.6*d)*.62+sfx*.8+o*1.15);y[-R:]*=np.linspace(1,0,R);y*=.9/abs(y).max()
def rs(f): w=wave.open(f);return (np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768).reshape(-1,w.getnchannels())
song=rs('song/song.wav');y=np.stack([y,y],1);y[:len(song)]+=song*.8;y=np.clip(y,-1,1)
rms=lambda q:20*np.log10(np.sqrt((q**2).mean()));print('song dB',rms(y[:int(11*R)]),'lesson dB',rms(y[int(11*R):]))
w=wave.open(f'ep{EP}/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
v=rs('song/vocal.wav')[:int(OFF*R),0];ve=np.sqrt(np.convolve(v**2,np.ones(1470)/1470,'same'));e[:len(ve)]+=ve/np.percentile(ve[ve>.02],85)*np.percentile(e[e>.02],85)
t=np.array([e[min(int(i/30*R),N-1)] for i in range(int(D*30)+1)]);t=np.clip(t/np.percentile(t[t>.02],85),0,1)
h=open('v2/scene.js').read();h=h[:h.index('const S=[];')].replace("CO='#FF6F61'","CO='#EE2F2B'").replace("PK='#FF9EC0'","PK='#FFB08F'").replace("YE='#FFCE3A'","YE='#FFCB1F'")
def sub(a,b):
    global h
    assert h.count(a)==1,a
    h=h.replace(a,b)
# the shirt takes the colour of the lesson
sub('Q-104 190-97 125Z" fill="${CO}"/><circle cy="184" r="24" fill="${YE}"/>','Q-104 190-97 125Z" fill="${COL}"/><circle cy="184" r="24" fill="${YE}"/>')
h=h.replace("BL='#4A9BFF'","BL='#2F7BFF'")
h+="let TK=0;const TALK="+json.dumps([round(float(q),2) for q in t])+";\n"+open('series/helpers.js').read()+open(f'ep{EP}/body.js').read()+open('series/scenes.js').read()
open(f'ep{EP}/scene.js','w').write(h)
