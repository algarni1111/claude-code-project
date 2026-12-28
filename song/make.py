"""Dabdoob theme song. Turns the spoken lyric (song/voice.wav) into singing: every syllable is
stretched to its beat and re-pitched to the melody with the WORLD vocoder, then mixed with a small band.
Needs: pip install pyworld soundfile scipy. Writes song/song.wav (stereo) and song/vocal.wav (lead only)."""
import numpy as np,soundfile as sf,pyworld as pw
from scipy.signal import resample_poly,butter,sosfiltfilt,fftconvolve
R=44100;Q=.5;DUR=12.5;LEN=int(DUR*R);rng=np.random.default_rng(7)   # 120 bpm, the song itself is 22 beats = 11 s
hz=lambda m:440*2**((m-69)/12)
x,r=sf.read('song/voice.wav');x=x if x.ndim==1 else x.mean(1);x=resample_poly(x,147,160).astype(float);assert r==48000
FP=5.;f0,t=pw.harvest(x,R,f0_floor=120,f0_ceil=650,frame_period=FP);f0=pw.stonemask(x,f0,t,R)
for a,b in((2.345,2.455),(2.575,2.69),(3.01,3.13),(4.68,4.775)): f0[(t>a)&(t<b)]=0      # s, h, h, t
sp=pw.cheaptrick(x,f0,t,R);ap=pw.d4c(x,f0,t,R);LSP=np.log(sp+1e-16)
C4,D4,E4,F4,G4,A4,B4,C5=60,62,64,65,67,69,71,72
# syllable: (consonant start, vowel start, vowel end, coda end) in the recording, beat in the line, beats held, melody, harmony
dab1=(.03,.135,.235,.33);doob1=(.33,.455,.73,.81);ya=(1.02,1.10,1.20,1.20);dab2=(1.20,1.25,1.335,1.42);doob2=(1.42,1.53,1.80,1.88)
LINES=[
 [(dab1,0,.5,G4,E4),(doob1,.5,.95,C5,G4),(ya,1.5,.45,A4,E4),(dab2,2,.5,G4,E4),(doob2,2.5,1.1,E4,C4)],
 [((2.16,2.26,2.34,2.34),0,.5,F4,D4),((2.34,2.46,2.57,2.69),.5,1,A4,F4),((2.69,2.745,2.835,2.90),1.5,.5,G4,E4),((2.90,2.955,3.005,3.13),2,.5,F4,D4),((3.13,3.23,3.485,3.58),2.5,1.1,D4,B4-12)],
 [((3.93,4.035,4.21,4.25),0,.5,E4,C4),((4.25,4.30,4.385,4.43),.5,.5,G4,E4),((4.43,4.475,4.55,4.56),1,.5,E4,C4),((4.56,4.60,4.665,4.72),1.5,.5,G4,E4),((4.72,4.79,4.90,4.95),2,.5,A4,F4),((4.98,5.065,5.165,5.28),2.5,.8,C5,A4)],
 [((5.74,5.79,5.82,5.85),-.5,.25,G4,E4),((5.85,5.875,5.905,5.92),-.25,.25,G4,E4),((5.92,5.985,6.06,6.12),0,.75,A4,F4),((6.12,6.19,6.26,6.27),.75,.75,G4,E4),((6.27,6.34,6.465,6.47),1.5,.5,G4,D4),(dab2,2,.5,B4,G4),(doob2,2.5,1.2,C5,G4)],
 [(dab1,1,.5,G4,E4),(doob1,1.5,.9,C5,G4)]]
START=2  # beats before the first line
def sing(lines,part=0,formant=1.155,cents=0,delay=0,vib=22,gain=1.):
    n=int(DUR*1000/FP);src=np.full(n,-1.);pit=np.zeros(n);g=np.zeros(n);sec=lambda i:i*FP/1000
    ev=[]
    for li in lines:
        for (c,v,ve,ce),b,h,m,hm in LINES[li]: ev.append((c,v,ve,ce,(START+li*4+b)*Q+delay,h*Q,(m,hm)[part]))
    for i,(c,v,ve,ce,on,h,m) in enumerate(ev):
        nx=ev[i+1] if i+1<len(ev) else None
        cl=min(v-c,.10);off=on+h-(.02 if h<.6*Q else .03)
        if nx: off=min(off,nx[4]-min(nx[1]-nx[0],.10)-min(ce-ve,.06))
        off=max(off,on+.06);kl=min(ce-ve,.06)
        lev=np.sqrt(np.mean(x[int(v*R):int(ve*R)]**2));gg=min(3.,.12/lev)
        a=[on-cl,on,on+min(.05,(off-on)/3),off-min(.04,(off-on)/3),off,off+kl];s=[max(c,v-cl),v,v+min(.03,(ve-v)/3),ve-min(.03,(ve-v)/3),ve,ve+kl]
        for k in range(max(0,int(a[0]*1000/FP)),min(n,int(a[-1]*1000/FP)+1)):
            tt=sec(k)
            src[k]=np.interp(tt,a,s);q=tt-on;w=np.clip((q-.22)/.25,0,1)*vib*np.sin(2*np.pi*5.6*q);pit[k]=m+(cents+w)/100-.7*np.exp(-max(q,0)/.03)*(q<.15);g[k]=gg
    ok=src>=0;pi=pit.copy();idx=np.arange(n);pi=np.interp(idx,idx[ok],pit[ok]);ker=np.hanning(9);ker/=ker.sum();pi=np.convolve(np.pad(pi,4,'edge'),ker,'valid')
    g=np.convolve(np.pad(np.interp(idx,idx[ok],g[ok]),4,'edge'),ker,'valid')
    k=src*1000/FP;lo=np.clip(np.floor(k).astype(int),0,len(t)-2);fr=np.clip(k-lo,0,1)[:,None]
    S=LSP[lo]*(1-fr)+LSP[lo+1]*fr;A=ap[lo]*(1-fr)+ap[lo+1]*fr;bins=np.arange(S.shape[1]);wb=np.clip(bins/formant,0,bins[-1])
    il=np.floor(wb).astype(int);iu=np.minimum(il+1,bins[-1]);fw=wb-il;S=S[:,il]*(1-fw)+S[:,iu]*fw;A=A[:,il]*(1-fw)+A[:,iu]*fw
    voiced=(f0[lo]>0)&ok;F=np.where(voiced,hz(pi),0.);S=np.exp(S)*(g[:,None]**2);S[~ok]=1e-14;A[~ok]=1
    y=pw.synthesize(F,np.ascontiguousarray(S),np.ascontiguousarray(np.clip(A,1e-4,1)),R,FP)
    y=np.pad(y,(0,max(0,LEN-len(y))))[:LEN]*gain
    return y,F
def band(y,lo,hi): return sosfiltfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),y)
def comp(y,th=.09,ratio=3.):
    e=np.sqrt(np.convolve(y**2,np.ones(900)/900,'same'))+1e-9;return y*np.where(e>th,(e/th)**(1/ratio-1),1)
lead,F=sing(range(5));lead=comp(lead);lead+=.35*band(lead,2500,7500);lead/=abs(lead).max()
L=np.zeros(LEN);RR=np.zeros(LEN);send=np.zeros(LEN)
def put(y,s,v,pan=0.,rev=.12):
    i=int(s*R);y=y[:max(0,LEN-i)];a=(pan+1)*np.pi/4;L[i:i+len(y)]+=y*v*np.cos(a)*1.414;RR[i:i+len(y)]+=y*v*np.sin(a)*1.414;send[i:i+len(y)]+=y*v*rev
put(lead,0,.62,0,.16)
# children's choir: harmony and doubles on the answer lines and the last shout
for lines,part,fm,ce,de,pan,v in(([1,3,4],1,1.2,-6,.012,-.55,.26),([1,3,4],1,1.1,7,.02,.55,.24),([1,3,4],0,1.27,9,.016,.75,.17),([1,3,4],0,1.06,-9,.024,-.75,.17)):
    y,_=sing(lines,part,fm,ce,de,14);y=comp(y);put(band(y/abs(y).max(),180,9000),0,v,pan,.3)
tt=lambda d:np.arange(int(d*R))/R
def pluck(m,d=.9,b=.45):   # nylon string
    f=hz(m);N=int(R/f);frac=R/f-N;buf=rng.uniform(-1,1,N);buf=np.convolve(buf,np.ones(5)/5,'same');buf-=buf.mean();n=int(d*R);o=np.zeros(n+N+1);o[:N]=buf
    for i in range(N,n):o[i]=.996*((1-b)*o[i-N]+b*o[i-N-1])
    q=o[:n]*np.minimum(1,np.arange(n)/60);q[-1500:]*=np.linspace(1,0,1500);return q/abs(q).max()
cache={}
def pl(m,d=.9):
    if (m,d) not in cache:cache[m,d]=pluck(m,d)
    return cache[m,d]
CH=dict(C=(67,60,64,72),Am=(69,60,64,69),F=(69,60,65,69),G=(67,62,67,71))
def strum(c,s,v,up=False):
    for i,m in enumerate(CH[c][::-1] if up else CH[c]): put(pl(m),s+i*(.009 if up else .013),v*(1 if i else .85),-.28,.1)
def bass(m,s,d,v=.34):
    q=tt(d);y=(np.sin(2*np.pi*hz(m)*q)+.35*np.sin(4*np.pi*hz(m)*q)+.12*np.sin(6*np.pi*hz(m)*q))*np.exp(-q*3.2)*np.minimum(1,q/.006)*np.minimum(1,(d-q)/.03);put(y,s,v,0,.02)
def kick(s,v=.5):
    q=tt(.28);put(np.sin(2*np.pi*(48*q+95/38*(1-np.exp(-38*q))))*np.exp(-q*15),s,v,0,.02)
def clap(s,v=.3):
    q=tt(.22);y=np.zeros(len(q))
    for j,d in enumerate((0,.011,.021)):i=int(d*R);y[i:]+=rng.normal(size=len(q)-i)*np.exp(-q[:len(q)-i]*(95 if j<2 else 26))*.5
    put(band(y,900,6500),s,v,.1,.25)
def shake(s,v): q=tt(.07);put(band(rng.normal(size=len(q))*np.exp(-q*60)*np.minimum(1,q/.008),5500,15000),s,v,.45,.05)
def bell(m,s,v,pan=.35):
    q=tt(1.1);f=hz(m);put((np.sin(2*np.pi*f*q)+.45*np.sin(2*np.pi*f*2.76*q)*np.exp(-q*9)+.2*np.sin(2*np.pi*f*5.4*q)*np.exp(-q*18))*np.exp(-q*4.5),s,v,pan,.3)
def tom(s,f,v=.35): q=tt(.25);put(np.sin(2*np.pi*(f*q+f*.012*(1-np.exp(-30*q))))*np.exp(-q*13),s,v,-.2,.12)
# chord changes in beats from the first sung line
PROG=[(-2,'C'),(0,'C'),(2,'Am'),(4,'F'),(6,'G'),(8,'C'),(10,'F'),(12,'F'),(13,'G'),(14.5,'C')]
at=lambda b:[c for s,c in PROG if s<=b][-1];T0=START*Q;ROOT=dict(C=48,Am=45,F=41,G=43)
for i,(m) in enumerate((G4,C5,76,79)): bell(m+12,i*.5*Q,.13);pass
for i,f in enumerate((210,170,130)): tom(T0-(3-i)*.5*Q,f)
strum('C',0,.2)
for b in np.arange(0,16,.5):
    s=T0+b*Q+(.02 if b%1 else 0);c=at(b);k=b%4
    if k in(0,1,1.5,2.5,3,3.5): strum(c,s,.2 if k in(0,2.5) else .13,bool(b%1))
    if b%2==0: kick(s)
    if b%4==2.5: kick(s,.35)
    if b%2==1: clap(s)
    shake(s,.10 if b%1 else .06)
    if b%1==0:
        r0=ROOT[at(b)];bass(r0 if b%2==0 else r0+7-(12 if r0+7>50 else 0),s,Q*.9)
for li,l in enumerate(LINES[:4]):                      # glockenspiel follows the tune, with an answer in each gap
    for _,b,h,m,_h in l:
        if b>=0: bell(m+12,T0+(li*4+b)*Q,.045)
    for j,m in enumerate(((79,76),(74,79),(84,81),(76,79,84))[li]): bell(m+12,T0+(li*4+3.25+j*.25)*Q,.09)
e=T0+16*Q
for b,c in((0,'G'),(1,'G'),(1.5,'C')): strum(c,e+b*Q,.26);kick(e+b*Q,.55);clap(e+b*Q,.3);bass(ROOT[c],e+b*Q,.45 if b<1.5 else 1.1)
for j,m in enumerate((72,76,79,84,88,91)): bell(m+12,e+(1.5+j*.125)*Q,.1,-.4+j*.16)
n=int(.9*R);ir=rng.normal(size=(2,n))*np.exp(-np.arange(n)/R*6.5);ir=np.array([band(i,350,6500) for i in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
L+=fftconvolve(send,ir[0])[:LEN]*1.5;RR+=fftconvolve(send,ir[1])[:LEN]*1.5
m=np.stack([L,RR],1);m=np.tanh(m/np.percentile(abs(m),99.9)*1.05)*.85;fo=int(1.2*R);m[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5
sf.write('song/song.wav',m,R,subtype='PCM_16');sf.write('song/vocal.wav',lead*.8,R,subtype='PCM_16')
if __name__=='__main__':
    g,tg=pw.harvest(lead.astype(float),R,f0_floor=200,f0_ceil=650,frame_period=FP);err=[]
    for li,l in enumerate(LINES):
        for s,b,h,mm,_ in l:
            a=int(((START+li*4+b)*Q+.05)*200);z=int(((START+li*4+b+h)*Q-.06)*200);u=g[a:max(z,a+4)];u=u[u>0];c=1200*np.log2(np.median(u)/hz(mm)) if len(u) else np.nan;err.append(round(float(c)))
    print('cents off per note',err);print('peak',abs(m).max(),'rms song',np.sqrt((m**2).mean()),'lead rms',np.sqrt((lead**2).mean()))
