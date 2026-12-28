import wave,numpy as np,json
R=44100
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
v=rd('v2/vp.wav');m=rd('v2/a.wav').copy();print('dur',len(v)/R)
C=[(0,1.02,.7),(1.03,1.95,1.62),(2.04,3.32,2.5),(3.42,4.8,4.5)]
n=[(4.9,5.5),(5.54,6.17),(6.18,6.76),(6.76,7.36),(7.38,7.92),(7.96,8.5)]
C+=[(a,b,5.74+.75*i) for i,(a,b) in enumerate(n)]
C+=[(8.51,9.17,10.83),(9.2,10.1,11.65),(10.16,11.38,13.3),(11.42,12.2,14.6),(12.24,13.18,15.68),(13.2,14.16,17.13),(14.22,15.2,18.58),(15.23,16.5,20.5),(16.55,17.18,22.0),(17.25,17.82,24.7),(17.84,18.45,25.5),(18.47,19.4,28.05),(19.45,20.15,31.5),(20.5,21.72,34.2),(21.73,22.65,35.55)]
o=np.zeros(len(m));prev=0
for a,b,s in C:
    x=v[int(a*R):int(b*R)].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    if s<prev-.03: print('overlap',a,s,prev)
    prev=s+b-a;i=int(s*R);o[i:i+len(x)]+=x
e=np.sqrt(np.convolve(o**2,np.ones(1470)/1470,'same'))
act=(e>.02).astype(float);k=int(.3*R);cs=np.cumsum(np.r_[np.zeros(k),act,np.zeros(k)]);d=np.clip((cs[2*k:]-cs[:-2*k])[:len(m)]/(k*.5),0,1);d=np.r_[d,np.zeros(len(m)-len(d))]
y=np.tanh((m*(1-.68*d)*.75+o*1.15))
y*=.9/abs(y).max();w=wave.open('v2/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
t=np.array([e[min(int(i/30*R),len(e)-1)] for i in range(1156)]);t=np.clip(t/np.percentile(t[t>.02],85),0,1)
s=open('v2/scene.js').read()
if 'TALK' not in s:
    a="const face=(t,m='happy',w=1)=>{";assert a in s;s=s.replace(a,"const face=(t,m='happy',w=1,mk=1)=>{")
    a="+mo};";assert s.count(a)==1;s=s.replace(a,"+`<g transform=\"translate(0 16) scale(1 ${mk}) translate(0 -16)\">${mo}</g>`};")
    a="${face(t,m,1.15).replace('','')}";assert a in s;s=s.replace(a,"${face(t,m,1.15,.45+.85*TK)}")
    a="window.draw=t=>{";s=s.replace(a,"let TK=0;const TALK=/*T*/[]/*E*/;"+a+"TK=TALK[Math.round(t*30)]||0;")
i,j=s.index('/*T*/')+5,s.index('/*E*/');s=s[:i]+json.dumps([round(float(q),2) for q in t])+s[j:]
open('v2/scene.js','w').write(s)
