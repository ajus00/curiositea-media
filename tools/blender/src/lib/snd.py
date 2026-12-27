"""sound kit: synthesised effects + mix under a voice (whole-word guard)"""
import sys, glob, json, math, subprocess, os, numpy as np
sys.path.insert(0,glob.glob('/root/.claude/skills/synced/*/reel-maker/scripts')[0]); import make_audio as A
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; g=np.random.default_rng(11)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(hi/(SR/2),.99)],btype='band',output='sos'),x).astype(np.float32)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x).astype(np.float32)
nz=lambda d: g.standard_normal(int(d*SR)).astype(np.float32); T=lambda d: np.arange(int(d*SR))/SR
nrm=lambda x: x/(np.max(np.abs(x))+1e-9)
def crackle(d,rate,lo=1800,hi=7500,decay=None):
    x=np.zeros(int(d*SR)+2400,np.float32); t=0
    while t<d:
        r=rate if decay is None else rate*math.exp(-t/decay)+2; t+=g.exponential(1/max(r,.5)); i=int(t*SR)
        if i<int(d*SR): n=int(g.uniform(.0012,.006)*SR); x[i:i+n]+=g.standard_normal(n)*np.exp(-np.arange(n)/n*5)*g.uniform(.15,1)**2
    return bp(x[:int(d*SR)],lo,hi)
def scrape(d=.36):
    n=int(d*SR); u=np.linspace(0,1,n); x=np.zeros(n,np.float32); w=nz(d)
    for a,b,lo,hi in ((0,.45,1400,4200),(.3,.75,2000,6200),(.6,1.01,2600,8800)): x+=bp(w,lo,hi)*np.clip(1-np.abs((u-(a+b)/2)/((b-a)/2))**2,0,1)
    gr=lp(np.abs(g.standard_normal(n)).astype(np.float32)**3,190); return nrm(x*(.35+gr/gr.max()*1.4)*np.clip(u/.06,0,1)*(.45+.75*u)*np.clip((1-u)/.05,0,1)).astype(np.float32)
def flare(d=1.5,big=1.0):
    t=T(d); w=nz(d); a=np.clip(t/.014,0,1); wh=bp(w,170,900)*np.exp(-t/(.20*big)); hs=bp(nz(d),1700,9800)*(np.exp(-t/.13)+.22*np.exp(-t/.55)); th=np.sin(2*np.pi*(70+55*np.exp(-t*30))*t)*np.exp(-t/.07); return nrm((1.5*wh/np.abs(wh).max()+1.0*hs/np.abs(hs).max()+.55*th)*a+.55*nrm(crackle(d,70,decay=.35)))
def bed(d): t=T(d); x=bp(nz(d),70,420); m=1+.55*lp(nz(d),9)/.02*.02; m=lp(np.abs(nz(d)),11); m/=m.mean(); return nrm(x)*m*.6+.35*nrm(crackle(d,9))
def coin(): 
    d=.55; t=T(d); f=g.uniform(3900,6400); x=sum(a*np.sin(2*np.pi*f*r*t+g.uniform(0,6))*np.exp(-t*k) for r,a,k in ((1,1,9),(1.31,.55,13),(2.07,.45,20),(2.86,.3,30),(.52,.25,16))); x[:int(.0009*SR)]*=np.linspace(0,1,int(.0009*SR)); return nrm(x).astype(np.float32)
def coins(d,n):
    x=np.zeros(int((d+.7)*SR),np.float32)
    for q in np.sort(g.random(n))*d:
        k=g.uniform(.25,1)
        for b in range(int(g.integers(1,4))): i=int((q+b*.055*(.75**b)+g.uniform(0,.008))*SR); c=coin(); x[i:i+len(c)]+=c[:max(0,len(x)-i)]*k*(.5**b)
    return nrm(x)
def glass(f=1900,d=1.4): t=T(d); return nrm(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in ((1,1,3.4),(2.32,.5,6),(4.25,.28,11),(6.6,.12,18)))*np.clip(t/.0015,0,1)).astype(np.float32)
def shimmer(d=1.5,lo=3200,hi=9500): t=T(d); e=np.exp(-((t-d*.38)/(d*.22))**2); return nrm(sum(np.sin(2*np.pi*g.uniform(lo,hi)*t+g.uniform(0,6))*(.5+.5*np.sin(2*np.pi*g.uniform(2,7)*t+g.uniform(0,6))) for _ in range(26))*e).astype(np.float32)
def grains(d,rate,lo=2600,hi=9000,shape=None):
    n=int(d*SR); x=np.zeros(n+3000,np.float32); m=int(rate*d); q=np.sort(g.random(m))
    for u in q:
        if shape is not None and g.random()>shape(u): continue
        i=int(u*n); k=int(g.uniform(.002,.007)*SR); f=g.uniform(lo,hi); x[i:i+k]+=np.sin(2*np.pi*f*np.arange(k)/SR)*np.hanning(k)*g.uniform(.1,1)**2
    y=bp(nz(d),3500,9000)*.05; y=y*np.array([1.0]) ; return nrm(x[:n]+y*(np.interp(np.linspace(0,1,n),np.linspace(0,1,20),[shape(v) for v in np.linspace(0,1,20)]) if shape else 1))
def thud(f=62,d=.35): t=T(d); return nrm(np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t*34))/SR)*np.exp(-t*13)+.22*bp(nz(d),250,2600)*np.exp(-t*40)).astype(np.float32)
def boom(d=1.6): t=T(d); return nrm(np.sin(2*np.pi*np.cumsum(42+30*np.exp(-t*9))/SR)*np.exp(-t*3.2)+.15*lp(nz(d),220)*np.exp(-t*5)).astype(np.float32)
def pop_(): t=T(.09); return (np.sin(2*np.pi*np.cumsum(420+520*np.exp(-t*60))/SR)*np.exp(-t*46)).astype(np.float32)
def paper(d=.5): x=bp(nz(d),1200,7000); m=lp(np.abs(nz(d))**4,28); return nrm(x*m/m.max()*np.hanning(len(x)))
def drone(d): t=T(d); x=sum(a*np.sin(2*np.pi*f*t+a*3+.6*np.sin(2*np.pi*.23*t+f)) for f,a in ((55,1),(82.6,.5),(110.4,.35),(164.2,.14),(233,.07))); return nrm(x*np.clip(t/.8,0,1)*np.clip((d-t)/.7,0,1)).astype(np.float32)
def machine(d):
    t=T(d); x=.35*nrm(sum(a*np.sin(2*np.pi*f*t+i) for i,(f,a) in enumerate(((50,1),(100,.7),(150,.3),(301,.12)))))+.30*nrm(bp(nz(d),120,900)); step=1/3.3
    for i in range(int(d/step)+1):
        for o,k,f in ((0,1,2100),(step*.5,.55,3100)):
            j=int((i*step+o)*SR); c=bp(nz(.05),f*.5,f*2)*np.exp(-T(.05)*90)+.8*np.sin(2*np.pi*170*T(.05))*np.exp(-T(.05)*70); e=min(len(x),j+len(c)); 
            if j<len(x): x[j:e]+=k*.55*nrm(c)[:e-j]
    return nrm(x*np.clip(t/.25,0,1)*np.clip((d-t)/.25,0,1))
def buzz(d=.5): t=T(d); on=(np.sin(2*np.pi*11*t)>0)|(t>.30); return nrm((np.sign(np.sin(2*np.pi*100*t))*.3+.4*np.sin(2*np.pi*200*t))*on*np.exp(-t*5)+.8*bp(nz(d),2500,7000)*np.exp(-t*160)).astype(np.float32)
def hiss(d): t=T(d); return nrm(bp(nz(d),2500,8000))*np.clip(t/.6,0,1)*np.clip((d-t)/.5,0,1)

def env(d,a=.02,r=.05): t=T(d); return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def engine(d,f,load=.5,rough=.10,lo=60,hi=5200,seed=1):
    """two-stroke style engine. f(t) = firing frequency in Hz (array or function)"""
    t=T(d); q=np.random.default_rng(seed); F=np.array([f(x) for x in t[::480]]) if callable(f) else np.full(len(t[::480]),float(f)); F=np.interp(t,t[::480],F); j=lp(q.standard_normal(len(t)).astype(np.float32),14); j/=np.abs(j).max()+1e-9; ph=2*np.pi*np.cumsum(F*(1+rough*j))/SR; p=np.mod(ph,2*np.pi)/(2*np.pi); pulse=np.exp(-p*7.5)*np.sin(p*2*np.pi*2.6); n=q.standard_normal(len(t)).astype(np.float32); x=pulse*1.0+.55*np.exp(-p*5)*bp(n,300,4200)/.4*load+.35*np.sin(ph)+.18*np.sin(2*ph+.6)+.10*bp(n,1500,7000); x=np.tanh(1.8*x); return nrm(bp(x,lo,hi)).astype(np.float32)
def click(f=2600,d=.06,k=95): t=T(d); return nrm(bp(nz(d),f*.5,min(f*2.2,16000))*np.exp(-t*k)+.5*np.sin(2*np.pi*f*t)*np.exp(-t*k*.8)).astype(np.float32)
def clack(d=.09): t=T(d); return nrm(bp(nz(d),900,6500)*np.exp(-t*70)+.7*np.sin(2*np.pi*240*t)*np.exp(-t*55)+.4*np.sin(2*np.pi*1850*t)*np.exp(-t*60)).astype(np.float32)
def snare(d=.16): t=T(d); return nrm(bp(nz(d),1100,8000)*np.exp(-t*26)+.6*np.sin(2*np.pi*190*t)*np.exp(-t*34)).astype(np.float32)
def bell(f=523,d=3.2,k=1.1): t=T(d); return nrm(sum(a*np.sin(2*np.pi*f*r*t+i)*np.exp(-t*k*q) for i,(r,a,q) in enumerate(((.5,.55,.7),(1,1,1),(1.19,.55,1.3),(1.5,.35,1.6),(2.0,.6,1.8),(2.52,.25,2.6),(3.01,.2,3.4),(4.1,.12,5))))*np.clip(t/.003,0,1)).astype(np.float32)
def ding(f=2900,d=.9): return bell(f,d,4.2)
def bikebell(): 
    x=np.zeros(int(.95*SR),np.float32)
    for i in range(9): j=int(i*.052*SR); c=ding(2350+40*(i%2),.55)*(.55+.45*(i%2==0)); e=min(len(x),j+len(c)); x[j:e]+=c[:e-j]
    return nrm(x)
def ticks(d,rate,f=3200): 
    x=np.zeros(int(d*SR)+3000,np.float32); t=0
    while t<d: r=rate(t/d) if callable(rate) else rate; c=click(f*(1 if not callable(rate) else .8+.5*t/d),.02,260); i=int(t*SR); x[i:i+len(c)]+=c; t+=1/r
    return nrm(x[:int(d*SR)])
def rumble(d,lo=28,hi=140,am=3): t=T(d); n=bp(nz(d),lo,hi,3); m=1+.45*np.sin(2*np.pi*am*t+1)*np.sin(2*np.pi*.7*t); return nrm(n*m*env(d,.25,.3)).astype(np.float32)
def cracks(d,n=16,seed=3):
    q=np.random.default_rng(seed); x=np.zeros(int(d*SR)+20000,np.float32)
    for u in np.sort(q.random(n)**1.3)*d*.85: k=q.uniform(.03,.16); c=bp(nz(k),q.uniform(150,500),q.uniform(1800,7000))*np.exp(-T(k)*q.uniform(28,70)); i=int(u*SR); x[i:i+len(c)]+=nrm(c)*q.uniform(.3,1)
    return nrm(x[:int(d*SR)])
def debris(d,rate=60): return nrm(crackle(d,rate,500,4200))
def gravel(d,rate=170): return nrm(crackle(d,rate,900,6500)+.4*nrm(bp(nz(d),500,3000))*env(d,.1,.1))
def wind(d,lo=180,hi=900): t=T(d); m=.55+.45*np.sin(2*np.pi*.31*t+.4)*np.sin(2*np.pi*.17*t+1); return nrm(bp(nz(d),lo,hi)*m*env(d,.4,.4)).astype(np.float32)
def flap(d): t=T(d); m=np.clip(np.sin(2*np.pi*3.1*t)+.5*np.sin(2*np.pi*5.3*t+1),0,2)**2; return nrm(bp(nz(d),160,1900)*m*env(d,.1,.2)).astype(np.float32)
def crowdn(d,seed=5,claps=26):
    q=np.random.default_rng(seed); t=T(d); x=np.zeros(len(t),np.float32)
    for f,a in((330,1),(520,.9),(880,.6),(1350,.4),(2400,.22)): m=lp(np.abs(nz(d)),q.uniform(3,7)); m/=m.mean(); x+=a*nrm(bp(nz(d),f*.82,f*1.22))*m
    c=np.zeros(len(t)+9000,np.float32)
    for u in q.random(int(claps*d))*d: k=bp(nz(.05),q.uniform(700,1100),q.uniform(2200,3800))*np.exp(-T(.05)*85); i=int(u*SR); c[i:i+len(k)]+=nrm(k)*q.uniform(.2,1)
    return nrm((nrm(x)+.8*nrm(c[:len(t)]))*env(d,.25,.3)).astype(np.float32)
def birds(d,n=9,seed=4):
    q=np.random.default_rng(seed); x=np.zeros(int(d*SR)+20000,np.float32)
    for u in np.sort(q.random(n))*d*.9:
        f=q.uniform(2800,5200)
        for r in range(int(q.integers(2,5))): k=q.uniform(.05,.10); t=T(k); c=np.sin(2*np.pi*np.cumsum(f*(1+.18*np.sin(2*np.pi*t/k*q.uniform(.5,1.4))))/SR)*np.hanning(len(t)); i=int((u+r*.12)*SR); x[i:i+len(c)]+=c*q.uniform(.25,1)
    return nrm(x[:int(d*SR)])
def pencil(d,n=9): 
    x=np.zeros(int(d*SR),np.float32); t=0
    while t<d-.1: k=g.uniform(.08,.26); c=bp(nz(k),2200,7800)*np.hanning(int(k*SR))*(.6+.4*np.abs(np.sin(2*np.pi*g.uniform(20,40)*T(k)))); i=int(t*SR); e=min(len(x),i+len(c)); x[i:e]+=nrm(c)[:e-i]*g.uniform(.5,1); t+=k+g.uniform(.01,.06)
    return nrm(x)
def whoosh(d=.45,lo=250,hi=3200): t=T(d); return nrm(bp(nz(d),lo,hi)*np.sin(np.pi*np.clip(t/d,0,1))**2.2).astype(np.float32)
def woodhit(f=330): t=T(.12); return nrm(np.sin(2*np.pi*f*t)*np.exp(-t*60)+.6*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*80)+.4*bp(nz(.12),600,4000)*np.exp(-t*120)).astype(np.float32)
def drip(f=1500): t=T(.22); return nrm(np.sin(2*np.pi*np.cumsum(f*(1+.8*np.exp(-t*40)))/SR)*np.exp(-t*26)).astype(np.float32)
class Mix:
    """add(sound, time, dB, pan, wet) then render(...)"""
    def __init__(s,dur,timing,vo,out): s.D=dur; s.N=int(dur*SR); n=s.N+SR*4; s.L=np.zeros(n,np.float32); s.R=s.L.copy(); s.Lw=s.L.copy(); s.Rw=s.L.copy(); s.W=json.load(open(timing))['words']; s.vo=vo; s.out=out
    def cue(s,txt,k=0): return [w for w in s.W if w['text'].strip('.,?!').lower()==txt.lower()][k]['s']
    def add(s,x,t,db,pan=0.0,wet=.18):
        i=int(max(0,t)*SR); x=np.asarray(x,np.float32)[int(max(0,-t)*SR):]; j=min(len(s.L),i+len(x)); x=x[:max(0,j-i)]*10**(db/20); a,b=math.cos((pan+1)*math.pi/4)*1.414,math.sin((pan+1)*math.pi/4)*1.414; s.L[i:j]+=x*a; s.R[i:j]+=x*b; s.Lw[i:j]+=x*a*wet; s.Rw[i:j]+=x*b*wet
    def render(s,music,shots,sfx_lim=13.0,mus_lim=12.5,mus_db=-14.0):
        N=s.N; ir=g.standard_normal(int(.9*SR)).astype(np.float32)*np.exp(-T(.9)*7.5); ir=bp(ir,250,6000); ir/=np.sqrt((ir**2).sum()); ir2=np.roll(ir,331); sfx=np.stack([s.L+fftconvolve(s.Lw,ir)[:len(s.L)],s.R+fftconvolve(s.Rw,ir2)[:len(s.R)]],1)[:N].astype(np.float32); mus=music[:N]; mus=np.pad(mus,((0,N-len(mus)),(0,0))) if len(mus)<N else mus; z=int(1.1*SR); mus=mus.copy(); mus[-z:]*=np.linspace(1,0,z)[:,None]**.7
        vo=A.load_mono(s.vo)[:N]; vo=np.pad(vo,(0,N-len(vo))); fr=960; M=N//fr; vr=np.sqrt((vo[:M*fr].reshape(M,fr)**2).mean(1)+1e-12); sp=float(np.median(vr[vr>np.percentile(vr,60)])); act=(vr>sp*10**(-24/20)).astype(np.float32); e=np.zeros_like(act)
        for i in range(1,M): e[i]=e[i-1]+(act[i]-e[i-1])*(1-math.exp(-.02/(.03 if act[i]>e[i-1] else .28)))
        ev=np.repeat(e,fr); ev=np.pad(ev,(0,N-len(ev)),mode='edge'); mr=np.sqrt((mus**2).mean()); mus*=sp*10**(mus_db/20)/mr*10**(-(5.5*ev)/20)[:,None]; sfx*=(sp/.12)*10**(-(4.0*ev)/20)[:,None]
        va=np.maximum.accumulate(np.stack([np.roll(vr,k) for k in range(-3,4)]),0)[-1]; sr_=np.sqrt((sfx[:M*fr].mean(1).reshape(M,fr)**2).mean(1)+1e-12); gn=np.where(act>0,np.minimum(1,va*10**(-sfx_lim/20)/np.maximum(sr_,1e-6)),1.0); gn=np.min(np.stack([np.roll(gn,k) for k in (-1,0,1)]),0); gn=np.convolve(np.pad(gn,2,mode='edge'),np.ones(5)/5,'valid'); sfx*=np.interp(np.arange(N),np.arange(M)*fr+fr/2,gn).astype(np.float32)[:,None]
        def guard(x,lim):
            H=480; n=N//H; G=np.ones(n); m=x.mean(1)
            for w in s.W:
                i,j=int(w['s']*SR),int(w['e']*SR)
                if j-i<1500: continue
                r=math.sqrt((vo[i:j]**2).mean()+1e-12)*10**(-lim/20)/math.sqrt((m[i:j]**2).mean()+1e-12); a_,b_=max(0,i//H-7),min(n,j//H+7); G[a_:b_]=np.minimum(G[a_:b_],max(10**(-9/20),min(1,r)))
            k=np.hanning(13)[1:-1]; G=np.convolve(np.pad(G,5,mode='edge'),k/k.sum(),'valid'); return np.interp(np.arange(N)/H-.5,np.arange(n),G).astype(np.float32)[:,None]
        mus=mus*guard(mus,mus_lim); sfx=sfx*guard(sfx,sfx_lim); mix=np.stack([vo,vo],1)+mus+sfx; pk=np.abs(mix).max(); mix*=.89/pk if pk>.89 else 1; os.makedirs(s.out,exist_ok=True)
        for n,x in(('mix_raw',mix),('vo',vo),('music',mus),('sfx',sfx)): A.save(f'{s.out}/{n}.wav',x)
        A.loudnorm(f'{s.out}/mix_raw.wav',f'{s.out}/mix.wav',-14.0,-1.5); v=act>0; b=(mus+sfx).mean(1)[:M*fr].reshape(M,fr); br=np.sqrt((b**2).mean(1)+1e-12); print('voice minus bed while speaking: %.1f dB'%(20*np.log10(np.sqrt((vr[v]**2).mean())/np.sqrt((br[v]**2).mean()))))
        for n,a_,b_ in shots:
            i,j=int(a_/30*50),int(b_/30*50); q=v[i:j]; sx=np.sqrt((sfx.mean(1)[:M*fr].reshape(M,fr)[i:j]**2).mean()+1e-12); (q.any() and print(n,'bed -%.1f'%(20*np.log10(np.sqrt((vr[i:j][q]**2).mean())/np.sqrt((br[i:j][q]**2).mean()))),'sfx %.0f'%(20*np.log10(sx/sp)),end='  '))
        w=[]; 
        for x in s.W:
            i,j=int(x['s']*SR),int(x['e']*SR); m=(mus+sfx).mean(1)[i:j]; r=20*np.log10(math.sqrt((vo[i:j]**2).mean()+1e-12)/math.sqrt((m**2).mean()+1e-12)); w.append((round(r,1),x['text']))
        print('\nquietest words over the bed:',sorted(w)[:6]); print(subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f'{s.out}/mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
def join_music(parts,dur,xf=.35):
    """parts: [(mood, start, seed)] crossfaded"""
    N=int(dur*SR)+SR; mus=np.zeros((N,2),np.float32)
    for i,(mood,t0,seed) in enumerate(parts):
        t1=parts[i+1][1] if i+1<len(parts) else dur+.5; A.RNG=np.random.default_rng(seed); m=A.make_music(mood,t1-t0+1.0); k=int(t0*SR); m=m[:max(0,N-k)]; h=np.ones(len(m),np.float32); n=int(.2*SR); h[:n]*=np.linspace(0 if i else 1,1,n)
        if i+1<len(parts): c=int((t1-t0)*SR); h[c:]*=np.clip(1-np.arange(len(h)-c)/(xf*SR),0,1)
        mus[k:k+len(m)]+=m*h[:,None]
    return mus
