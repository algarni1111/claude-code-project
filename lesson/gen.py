# 16:9 lessons with their own order, place and game. Usage: python3 lesson/gen.py 3|4
import sys
EP=sys.argv[1]
import re,wave,numpy as np,json
R=44100;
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
# scene: (length, [(time in scene, phrase)], [chime times], [pop times])
Q=(11,[(1.5,'where'),(6.9,'bravo'),(8.7,'thisone')],[6.6],[.4,.6,.8])
KIND=dict(song=(11,[],[],[]),colour=(7,[(.4,'today'),(2.7,'this'),(5.1,'color')],[3.2],[]),
 obj=(5.7,[(1.2,None),(3.4,'color')],[3.4],[.4]),repeat=(12.6,[(1,'say'),(2,'color'),(6,'again'),(7.05,'color'),(10.7,'bravo')],[10.7],[]),
 quiz=Q,hide=Q,act=(10.9,[(.9,'ifsee'),(3.4,'do'),(7.3,'do')],[],[]),
 count=(12.6,[(1,'many'),(4.6,'n1'),(5.9,'n2'),(7.2,'n3'),(8.7,'three'),(10.3,'bravo')],[8.7],[4.5,5.8,7.1]),bye=(12.2,[(1,'find'),(9.1,'bye')],[9],[]))
OBJS=[('obj',i) for i in range(4)]
ORDER={'3':[('song',0),('colour',0),*OBJS,('repeat',0),('quiz',0),('quiz',1),('act',0),('count',0),('quiz',2),('bye',0)],
 '4':[('song',0),('colour',0),*OBJS,('count',0),('act',0),('hide',0),('hide',1),('repeat',0),('quiz',2),('bye',0)]}[EP]
SEQ=[];TL=[];CH=[];PO=[];s=0.
for k,i in ORDER:
    d,cu,c1,p1=KIND[k]
    if k=='act' and EP=='4': d=11.6;cu=[(.9,'ifsee'),(3.4,'do'),(7.3,'do')]
    SEQ.append([k,i,round(s,3)])
    for t,w in cu:
        if w is None: w=f'o{i+1}'
        if k=='quiz' and i==2: w={'where':'rwhere','thisone':'rthis'}.get(w,w)
        TL.append((s+t,w))
    CH+=[s+t for t in c1];PO+=[s+t for t in p1];s+=d
D=round(s,3);N=int(R*D);OFF=11.0
o=np.zeros(N);pe=0
for s,k in TL:
    src,a,b=K[k];x=src[int(a*R):int(b*R)].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    v=np.sqrt((x[abs(x)>.02]**2).mean());x*=np.clip(.17/v,.5,2)   # every phrase equally loud
    assert s>=pe,(k,s,pe);pe=s+b-a;i=int(s*R);o[i:i+len(x)]+=x
src=open('audio.py').read();ns={}
exec(src[:src.index('b=60/112')].replace('D=34',f'D={int(D)+1}'),ns)
exec(open('v2/audio.py').read().split("def boing")[1].join(["def boing",""]).split('def horn')[0],ns)
add,mar,bass,shk,pop,whoosh,boing,tt=[ns[q] for q in('add','mar','bass','shk','pop','whoosh','boing','tt')]

if EP=='3': b=60/92;ch=[(60,64,67),(57,60,64),(53,57,60),(55,59,62)];mel=[76,None,79,None,72,None,74,None,76,None,72,None,69,None,None,None,77,None,81,None,79,None,77,None,74,None,79,None,74,None,None,None]
else: b=60/104;ch=[(55,59,62),(60,64,67),(57,60,64),(62,66,69)];mel=[74,None,None,79,None,None,83,None,79,None,76,None,None,None,72,None,76,None,None,72,None,None,81,None,78,None,74,None,None,None,None,None]
k=0
while OFF+k*b/2<D-1.6:
    t=OFF+k*b/2;x=ch[(k//8)%4]
    if mel[k%32]: add(mar(mel[k%32],.9),t,.15)
    if k%2==0: add(bass(x[0]-12 if k%4 else x[0]-24),t,.17)
    else: add(mar(x[(k//2)%3]+12,.4),t,.06);add(shk(),t,.014)
    k+=1
for n in(ch[0][0],ch[0][1],ch[0][2],ch[0][0]+12): add(mar(n,1.3),D-1.5,.16)
music=ns['m'][:N].copy();ns['m'][:]=0
for _,_,t in SEQ[1:]: add(whoosh(),t,.12)
for t in CH:
    for j,n in enumerate((72,76,79,84)): add(mar(n,1),t+j*.09,.15)
for t in PO: add(pop(),t,.17)
sfx=ns['m'][:N].copy()
e=np.sqrt(np.convolve(o**2,np.ones(1470)/1470,'same'));act=(e>.02)*1.;kk=int(.35*R);cs=np.cumsum(np.r_[np.zeros(kk),act,np.zeros(kk)]);d=np.clip((cs[2*kk:]-cs[:-2*kk])/(kk*.5),0,1);d=np.r_[d,np.zeros(N)][:N]
y=np.tanh(music*(1-.6*d)*.62+sfx*.8+o*1.15);y[-R//2:]*=np.linspace(1,0,R//2);y*=.9/abs(y).max()
def rs(f): w=wave.open(f);return (np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768).reshape(-1,w.getnchannels())
song=rs('song/song.wav');y=np.stack([y,y],1);y[:len(song)]+=song*.8;y=np.clip(y,-1,1)
rms=lambda q:20*np.log10(np.sqrt((q**2).mean()));print('song dB',rms(y[:int(11*R)]),'lesson dB',rms(y[int(11*R):]))
w=wave.open(f'lesson/f{EP}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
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
pick=lambda f,names:'\n'.join(l for l in open(f).read().split('\n') if l.startswith(tuple('const '+n+'=' for n in names)))
ln=pick('wide/body.js',['sayW','roomW','waitW'])+'\n'+pick('series/helpers.js',['ball','gold','banana','apple','bl'])
ln+='\n'+pick(f'ep{EP}/body.js',['whale','bird','train','tree','cucumber','frog'])
h+="const RD=CO;let TK=0;const TALK="+json.dumps([round(float(q),2) for q in t])+f",SEQ={json.dumps(SEQ)},END={D};\n"+ln+'\n'+open(f'lesson/ep{EP}.js').read()+open('lesson/scenes.js').read()
open(f'lesson/s{EP}.js','w').write(h);print('seconds',D,SEQ)
