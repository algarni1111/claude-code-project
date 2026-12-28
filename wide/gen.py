# 16:9 compilation of episodes 1 and 2. Run after ep1/gen.py and ep2/gen.py.
import wave,json,re,numpy as np
R=44100;CUT=101.0;IN=4.5  # leave episode 1 before its goodbye, join episode 2 after its hello
def rd(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
a=rd('ep1/mix.wav');b=rd('ep2/mix.wav');x=int(.35*R);c=int(CUT*R);i=int(IN*R)
head=a[:c+x].copy();tail=b[i-x:].copy();r=np.linspace(0,np.pi/2,2*x)
head[-2*x:]*=np.cos(r);tail[:2*x]*=np.sin(r)
y=np.zeros(c-x+len(tail));y[:len(head)]+=head;y[c-x:]+=tail;y*=.9/abs(y).max()
w=wave.open('wide/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes())
e1=open('ep1/scene.js').read();e2=open('ep2/scene.js').read()
talk=lambda s:json.loads(re.search(r'const TALK=(\[.*?\]);',s)[1])
h=e2[:e2.index('let TK=0;const TALK=')]
shirt='Q-104 190-97 125Z" fill="${YE}"/><circle cy="184" r="24" fill="${BL}"/>';assert h.count(shirt)==1
h=h.replace(shirt,shirt.replace('${YE}','${SH}').replace('${BL}','${SH==CO?YE:BL}'))
pick=lambda s,names:[l for l in s.split('\n') if l.startswith(tuple('const '+n+'=' for n in names))]
objs=pick(open('ep1/body.js').read(),['RD','apple','rose','bus'])+pick(open('ep2/body.js').read(),['ball','banana','lemon','duck','sunO','gold'])
assert len(objs)==10,len(objs)
open('wide/scene.js','w').write(h+f"let TK=0,SH=CO;const TALKS=[{json.dumps(talk(e1))},{json.dumps(talk(e2))}];const CUT={CUT},IN={IN},END={len(y)/R:.3f};\n"+'\n'.join(objs)+'\n'+open('wide/body.js').read())
print('seconds',len(y)/R)
