"""compositor for the photoreal reels: frames from Shot2 + smoke, sparks, chips, labels, captions"""
import sys, os, json, math, subprocess, time
sys.path[:0]=['/home/claude/work/match/lib','/home/claude/work/r2/lib','/home/claude/work/r2']
import numpy as np, cv2, eng, fx, ui
from eng2 import Shot2
R2='/home/claude/work/r2/'; FPS=30; TW,TH=1080,1920; pi=math.pi
yy,xx=np.mgrid[0:TH,0:TW].astype(np.float32); VIG=1-.20*np.clip(((xx/TW-.5)**2*1.5+(yy/TH-.5)**2*1.7)*1.6,0,1).astype(np.float32)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def wob(t,s,a=1.0): return a*(.6*math.sin(t*2.1+s)+.3*math.sin(t*4.7+s*2.3)+.15*math.sin(t*9.1+s*1.7))
def rotm(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll); N=np.eye(4); N[:3,:3]=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]]); return N
def hand(t,s,a=.0011): return rotm(wob(t,s,a),wob(t,s+4,a),wob(t,s+9,a*.7))
def flick(t,s): return 1+.07*math.sin(t*23+s)+.05*math.sin(t*37+s*2)+.05*math.sin(t*11+s*3)
class Dust:
    def __init__(s,n,seed,col=(1,.95,.85),amt=.10,rmax=9,v=(5,-7)): g=np.random.default_rng(seed); s.p=g.random((n,2))*[TW,TH]; s.v=g.normal(0,9,(n,2))+v; s.r=1.6+(g.random(n)**2.2)*rmax; s.ph=g.random(n)*6.3; s.a=amt*(.4+.6*g.random(n))/(1+s.r*.22); s.c=np.array(col)
    def draw(s,x,t):
        q=(s.p+s.v*t+np.stack([8*np.sin(t*.7+s.ph),8*np.cos(t*.5+s.ph*1.7)],-1))%[TW,TH]; k=.65+.35*np.sin(t*1.3+s.ph*2); fx.streaks(x,np.concatenate([q,q+.01,s.r[:,None],s.c[None]*(s.a*k)[:,None]*1.0],1))
def smoke_mix(x,d,col,k=1.0,blur=0,soft=.62,mask=None):
    d=np.maximum(d,0); g=lambda sg: cv2.GaussianBlur(d,(0,0),sg); d=(1-soft)*cv2.GaussianBlur(d,(0,0),max(.4,blur/3)+.35)+soft*(.62*g(3.2)+.55*g(8.5)); d=cv2.resize(d.astype(np.float32),(TW,TH),interpolation=cv2.INTER_CUBIC)
    if mask is not None: d*=mask
    a=1-np.exp(-np.maximum(d,0)*k); x*=(1-a)[...,None]; x+=a[...,None]*np.array(col,np.float32)
class Plume:
    """smoke sim that is stepped up to the time asked for (random access within a shot goes forward only)"""
    def __init__(s,t0,seed=1,**k): s.sm=fx.Smoke(); s.t0=s.t=t0; s.d=None; s.p0=None; s.seed=seed; s.k={**dict(buoy=20,vort=7,decay=.55,amb=24),**k}
    def upto(s,t,src):
        while s.t<=t or s.d is None: s.d=s.sm.step(1/30,src(s.t),seed=s.seed,**s.k); s.t+=1/30
        return s.d
    def follow(s,t,p,src):
        """smoke that belongs to a point in the scene: simulated around a fixed spot, then moved and scaled with the camera"""
        if s.p0 is None: s.p0=tuple(float(v) for v in p)
        d=s.upto(t,lambda q: src(q,s.p0)); k=s.p0[2]/p[2]; M=np.float32([[k,0,(p[0]-k*s.p0[0])/3],[0,k,(p[1]-k*s.p0[1])/3]]); return cv2.warpAffine(d,M,(d.shape[1],d.shape[0]),flags=cv2.INTER_LINEAR)
class Chips:
    """solid particles in world space: born over time at src(t), thrown with velocity, gravity, hidden behind geometry"""
    def __init__(s,seed,t0,t1,rate,src,vel,spread,size=(.05,.22),life=1.0,col=((.92,.62,.30),(.62,.36,.14)),g=981,drag=1.2,ground=None,gain=1.0):
        r=np.random.default_rng(seed); n=int(rate*(t1-t0)); s.b=np.sort(r.uniform(t0,t1,n)); s.p=np.array([src(b) for b in s.b],float)+r.normal(0,1,(n,3))*[.5,.25,.35]; s.v=np.array(vel,float)+r.normal(0,1,(n,3))*np.array(spread,float); s.v*=(.45+.75*r.random(n))[:,None]; s.r=size[0]+(size[1]-size[0])*r.random(n)**2.6; s.l=life*r.uniform(.6,1.2,n); u=r.random(n)[:,None]; s.c=(np.array(col[0])*(1-u)+np.array(col[1])*u)*r.uniform(.75,1.25,n)[:,None]*gain; s.g=g; s.k=drag*(.6+.8*(size[1]-s.r)/(size[1]-size[0]+1e-9)); s.sh=r.random(n); s.gr=ground
    def draw(s,x,z,M,f,t,fd,ap,sub=3,shut=.014,alpha=.9):
        G=[]; M=np.asarray(M)
        for i in range(sub):
            a=t+shut*(i/(sub-1)-.5 if sub>1 else 0)-s.b; m=(a>0)&(a<s.l)
            if not m.any(): continue
            a=a[m]; k=s.k[m]; e=((1-np.exp(-k*a))/k)[:,None]; p=s.p[m]+s.v[m]*e; p[:,2]-=.5*s.g*a*a/(1+k*a*.55)
            if s.gr is not None: hit=p[:,2]<s.gr; p[hit,2]=s.gr
            d=(p-M[:3,3])@M[:3,:3]; w=-d[:,2]; ok=w>2; X=TW/2+f*d[:,0]/np.maximum(w,1); Y=TH/2-f*d[:,1]/np.maximum(w,1); ok&=(X>-20)&(X<TW+20)&(Y>-20)&(Y<TH+20); xi=np.clip(X.astype(int),0,TW-1); yi=np.clip(Y.astype(int),0,TH-1); ok&=(w<z[yi,xi]*1.01); fade=np.clip((s.l[m]-a)/.12,0,1); bl=np.abs(1/w-1/fd)*ap*f; G.append(np.concatenate([X[:,None],Y[:,None],(s.r[m]*f/w)[:,None],bl[:,None],s.c[m],(alpha*fade/sub*1.35)[:,None],s.sh[m][:,None],-w[:,None],ok[:,None]],1))
        if not G: return
        G=np.concatenate(G); G=G[G[:,-1]>0]; G=G[np.argsort(G[:,-2],kind='stable')][:,:9]; fx.grains(x,G)
class Sparks3:
    """glowing sparks in world space with motion streaks"""
    def __init__(s,seed,n,t0,src,speed,cone,spread=.03,life=(.10,.40),g=700,col=(1,.55,.18),power=30): r=np.random.default_rng(seed); s.b=t0+r.random(n)**1.5*spread; d=np.array(cone,float); d/=np.linalg.norm(d); v=r.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v=v*.75+d; v/=np.linalg.norm(v,axis=1)[:,None]; s.v=v*r.uniform(*speed,n)[:,None]; s.p=np.array(src,float)+r.normal(0,.12,(n,3)); s.l=r.uniform(*life,n); s.g=g; s.r=r.uniform(.8,2.2,n); s.c=col; s.w=power
    def draw(s,e,z,M,f,t,shut=.020):
        L=[]; M=np.asarray(M)
        def pos(i,a): q=(1-math.exp(-3.5*a))/3.5; p=s.p[i]+s.v[i]*q; p[2]-=.5*s.g*a*a; d=(p-M[:3,3])@M[:3,:3]; w=max(1,-d[2]); return TW/2+f*d[0]/w,TH/2-f*d[1]/w,w
        for i in range(len(s.b)):
            a=t-s.b[i]
            if a<0 or a>s.l[i]: continue
            x0,y0,_=pos(i,max(0,a-shut)); x1,y1,w=pos(i,a); xi,yi=int(min(TW-1,max(0,x1))),int(min(TH-1,max(0,y1)))
            if w>z[yi,xi]*1.02: continue
            k=(1-a/s.l[i])**.7*s.w; L.append([x0,y0,x1,y1,s.r[i],k*s.c[0],k*s.c[1],k*s.c[2]])
        fx.streaks(e,L)
def shafts(x,z,sun,amt=.12,far=600,col=(1,.86,.62),q=8):
    """soft light beams: far bright background smeared away from the sun"""
    s=cv2.resize(x,(TW//q,TH//q),interpolation=cv2.INTER_AREA); m=cv2.resize((z>far).astype(np.float32),(TW//q,TH//q),interpolation=cv2.INTER_AREA); l=np.minimum(s.max(2),2.0)*m; cx,cy=sun[0]/q,sun[1]/q; h,w=l.shape; gy,gx=np.mgrid[0:h,0:w].astype(np.float32); o=np.zeros_like(l); k=1.0; tot=0
    for i in range(28): f=1-.030*i; o+=k*cv2.remap(l,cx+(gx-cx)*f,cy+(gy-cy)*f,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); tot+=k; k*=.955
    o=cv2.GaussianBlur(o/tot,(0,0),2.0); return x+amt*cv2.resize(o,(TW,TH),interpolation=cv2.INTER_CUBIC)[...,None]*np.array(col,np.float32)
# ------------------------------------------------------------------ labels
def banner(im,txt,t,t0,t1=1e9,y=290,size=44):
    k,a=ui.pop(t-t0+.02); a*=1-ss(t1-.12,t1,t); ui.put(im,ui.pill(txt,size,ui.GOLD,ui.INK,5,upper=True,r=14),540,y,k,0,a)
def tag(im,txt,x,y,rot,t,t0,t1=1e9,bg=ui.WHITE,fg=ui.INK,size=40): k,a=ui.pop(t-t0); a*=1-ss(t1-.12,t1,t); ui.put(im,ui.pill(txt,size,bg,fg),x,y,k,rot,a)
def stamp(im,txt,x,y,rot,t,t0,col,size=96,t1=1e9):
    k,a=ui.punch(t-t0); a*=1-ss(t1-.12,t1,t); q=ui.stamp(txt,col,size); k=min(k,max(1,(min(x,TW-x)-18)/(q.shape[1]/2))); j=6*math.exp(-max(0,t-t0-.13)/.05) if t>t0+.13 else 0; ui.put(im,q,x+j*math.sin(t*140),y+j*math.cos(t*120),k,rot,a)
def note(im,txt,t,t0,y=1296,t1=1e9): ui.put(im,ui.note(txt),540,y,1,0,ss(t0,t0+.2,t)*(1-ss(t1-.12,t1,t)))
class Base:
    exp=1.0; con=1.18; sat=1.14; look=(1,1,1); amp=.0009; zoom=(); base_zoom=1.0; mb=.5; seed=1; vig=1.0; clean=0; softkeep=False; soft=(1.06,.12); fine=False; big=1.0; far=False; lamps=True; logmix=False
    def __init__(s,name,a,b,plate=None): s.n,s.a,s.b=name,a,b; s.S=Shot2((plate or name)+('_d' if os.environ.get('DRAFT') else '')); s.S.clean=s.clean; s.S.softkeep=s.softkeep; s.S.soft=s.soft; s.S.fine=type(s).fine; s.S.big=s.big; s.S.far=s.far; s.S.lamps=s.lamps; s.S.logmix=s.logmix; s.setup()
    def setup(s): pass
    def z_(s,t):
        z=s.base_zoom
        for q in s.zoom: tz,k=q[:2]; z*=1+k*ss(tz,tz+(q[2] if len(q)>2 else .10),t)
        return z
    def base(s,t,gains=None): 
        x,z,d,cam=s.S.frame(min(t*FPS,s.b-1),gains,True,hand(t,s.seed,s.amp),s.mb,s.z_(t)); s.z,s.id=z,d; s.M,s.f,s.fd,s.ap=cam; return x
    def P(s,X): return eng.project(s.M,s.f,X)
    def frame(s,t): return s.base(t)
    def ov(s,im,t): pass
class Reel:
    def __init__(s,shots,classes,timing,out,cap_y=1411,cap_size=72): s.sh=shots; s.cl=classes; s.TM=json.load(open(timing)); s.W=s.TM['words']; s.cap=ui.Captions(s.W,size=cap_size,y=cap_y,width=850); s.out=out; s.cap_y=cap_y; s.trim()
    def trim(s):
        """a caption that has been spoken goes off at the cut, so it never names the wrong picture"""
        c=s.cap
        for i,q in enumerate(c.ch):
            for _,a,_b in s.sh:
                if q[-1]['e']-.04<=a/FPS<c.t1[i]: c.t1[i]=a/FPS-.004
    def cue(s,txt,k=0): return [w for w in s.W if w['text'].strip('.,?!').lower()==txt.lower()][k]['s']
    def finish(s,o,x,t,n,text=True):
        x=fx.bloom(np.ascontiguousarray(x,np.float32),1.0,.070); im=eng.tone(x,[o.exp*c for c in o.look],o.con,o.sat,VIG if o.vig else None,seed=n%64)
        if getattr(s,'keep',None) is not None: s.keep.append(cv2.resize(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),(540,960),interpolation=cv2.INTER_AREA))   # copy without text, for the glitch finder
        if text: o.ov(im,t); s.cap.draw(im,t)
        return im
    def run(s,name,frames=None,out=None,text=True):
        a,b=[(q[1],q[2]) for q in s.sh if q[0]==name][0]; o=s.cl[name](name,a,b,s.plate(name)); t0=time.time(); res=[]; w=None; s.keep=[] if out else None
        if out: w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-g','30','-bf','2',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for n in (frames if frames is not None else range(a,b)):
            im=s.finish(o,o.frame(n/FPS),n/FPS,n,text)
            if w: w.stdin.write(im.tobytes())
            else: res.append(im)
        if w: w.stdin.close(); assert w.wait()==0; os.rename(out+'.tmp.mp4',out+'.mp4'); np.save(out+'_g.npy',np.array(s.keep))
        print(name,'done',round(time.time()-t0,1),'s',flush=True); return res
    def plate(s,name): return name
    def main(s,pre):
        if sys.argv[1]=='pv':
            nm=sys.argv[2]; fr=[int(x) for x in sys.argv[3].split(',')]; r=s.run(nm,fr,text='notext' not in sys.argv); cv2.imwrite(R2+f'test/{pre}cv_{nm}.jpg',np.hstack([cv2.resize(i,(486,864),interpolation=cv2.INTER_AREA) for i in r])[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
            for i,n in zip(r,fr): cv2.imwrite(R2+f'test/{pre}cv_{nm}_{n}.png',i[...,::-1])
        else:
            for nm in sys.argv[2:]: s.run(nm,out=f'{s.out}/{nm}')
