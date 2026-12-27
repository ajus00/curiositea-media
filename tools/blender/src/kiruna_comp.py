import sys; sys.path[:0]=['/home/claude/work/r2/lib','/home/claude/work/r2']
from comp2 import *; import cairocffi as cairo
SH=[('k01',0,76),('k02',76,118),('k03',118,223),('k04',223,268),('k05',268,324),('k06',324,412),('k07',412,516),('k08',516,597),('k09',597,668),('k10',668,748),('k11',748,808),('k12',808,864),('k13',864,909),('k14',909,972),('k15',972,1087),('k16',1087,1161)]
NF=1161; TMG='/home/claude/work/r2/kiruna/build/timing.json'; W=json.load(open(TMG))['words']; PAID=942/30
def cue(txt,k=0): return [w for w in W if w['text'].strip('.,?!').lower()==txt.lower()][k]['s']
def dusty(s,x,t,k=1.0): e=np.zeros_like(x); s.du.draw(e,t); return x+e*np.float32(k)
_NT=None
def goldsky(x,z,M,f,haze=9000.,amt=1.0,top=7.0):
    """luminous evening sky with thin clouds where nothing was hit, and air between the camera and far hills"""
    global _NT
    if _NT is None:
        g=np.random.default_rng(77); _NT=np.zeros((512,2048),np.float32)
        for k,a in((8,1.0),(16,.6),(32,.36),(64,.2),(128,.11)): _NT+=a*cv2.resize(np.pad(g.random((max(2,k//2),k)).astype(np.float32),((0,1),(0,1)),mode='wrap'),(2048,512),interpolation=cv2.INTER_CUBIC)
        _NT=(_NT-_NT.min())/(_NT.max()-_NT.min())
    M=np.asarray(M,np.float32); X=(xx+.5-TW/2)/f; Y=-(yy+.5-TH/2)/f; D=[M[i,0]*X+M[i,1]*Y-M[i,2] for i in range(3)]; n=np.sqrt(D[0]**2+D[1]**2+D[2]**2); el=np.degrees(np.arcsin(np.clip(D[2]/n,-1,1))); az=np.degrees(np.arctan2(D[0],D[1]))
    u=np.clip(el/top,0,1)[...,None]; H=np.array((1.62,1.16,.72),np.float32); sky=H*(1-u)**1.5+np.array((.52,.78,1.20),np.float32)*(1-(1-u)**1.5)
    c=cv2.remap(_NT,((az*13)%2047).astype(np.float32),np.clip(el*17,0,511).astype(np.float32),cv2.INTER_LINEAR); c=np.clip((c-.46)/.26,0,1)[...,None]*np.clip((el+1)/3,0,1)[...,None]; sky=sky*(1-.70*c)+np.array((1.95,1.52,1.18),np.float32)*.70*c
    far=min(4.0e4,.985*float(z.max())); m=cv2.GaussianBlur((z>far).astype(np.float32),(0,0),.9)[...,None]; h=(1-np.exp(-(np.minimum(z,far)/haze)**1.35))[...,None]*amt; x=x*(1-h)+np.array((1.05,.86,.66),np.float32)*h; return (x*(1-m)+sky*m).astype(np.float32)
def cleansky(x,z,k=1.0):
    """takes the violet cast out of the blue parts of the sky; clouds stay warm"""
    far=min(4.0e4,.985*float(z.max())); m=cv2.GaussianBlur((z>far).astype(np.float32),(0,0),.9); b=x[...,2]; w=np.clip((b-x[...,0])/np.maximum(b,1e-4)*3.2,0,1)*m*k; return (x*(1+w[...,None]*np.array((-.20,.035,.05),np.float32))).astype(np.float32)
class K01(Base):
    exp=1.10; con=1.20; sat=1.12; seed=1
    def setup(s): s.du=Dust(56,3,(1,.88,.66),.13,9,(10,-4)); s.zoom=[(cue('town'),.03)]; s.sm=Plume(-1.2,3,buoy=2,vort=8,decay=.55,amb=20)
    def frame(s,t):
        x=cleansky(s.base(t),s.z); L=[s.P((sx,150-26*t-205,3)) for sx in(-82,82)]; d=s.sm.upto(t,lambda q:[(min(max(p[0]/12,1),89),min(p[1]/12+1,158),2.4,2.2,5,10+wob(q,i,14)) for i,p in enumerate(L)]); m=cv2.GaussianBlur(np.clip((s.z-(L[0][2]-60))/50,0,1).astype(np.float32),(0,0),2.0); smoke_mix(x,d,(.80,.70,.58),.12,6,.9,m); return dusty(s,x,t,ss(.1,.9,t))   # no dust specks on the cover
    def ov(s,im,t): k=1+.02*math.exp(-t/.10); ui.put(im,ui.pill('Kiruna, Sweden',34,ui.GOLD,ui.INK,5,upper=True,r=12),540,222,1,0,1); ui.put(im,ui.title([('Moving',ui.WHITE),('a',ui.ORANGE),('town',ui.ORANGE)],133),540,340,k,0,1)
class K02(Base):
    exp=1.14; con=1.20; sat=1.12; seed=2; mb=.6
    def setup(s): s.du=Dust(50,5,(1,.88,.66),.13,9,(16,-4))
    def frame(s,t): return dusty(s,cleansky(s.base(t),s.z),t)
    def ov(s,im,t): tag(im,'Church included',540,320,-2,t,cue('Church')-.02,size=60)
Base.clean=3; Base.softkeep=True; Base.fine=True   # clean borders between moving things, soft edges kept as rendered
def label(s,im,txt,X,t,t0,t1=1e9,size=40,bg=ui.WHITE,fg=ui.INK,dy=0,rot=0,lead=0,top=215):
    """tag tied to a world point; hidden once the point leaves the picture"""
    p=s.P(X); vis=ss(top,top+50,p[1]+dy)*(1-ss(1290,1340,p[1]+dy)); k,a=ui.pop(t-t0); a*=(1-ss(t1-.12,t1,t))*vis
    if a<=.01: return
    w=ui.twidth(txt,'black',size)/2+46; x=min((940 if p[1]+dy>850 else 1040)-w,max(40+w,p[0])); ui.put(im,ui.pill(txt,size,bg,fg),x,p[1]+dy,k,rot,a)
class K03(Base):
    exp=1.20; con=1.20; sat=1.14; seed=3; fine='lamps'
    def setup(s): s.du=Dust(60,9,(1,.85,.6),.12); s.A=s.S.J['anchors']; s.zoom=[(cue('mine'),.03)]
    def frame(s,t): return dusty(s,s.base(t,dict(amb=1.0,mine=1.35*flick(t*.4,3))),t)
    def ov(s,im,t): banner(im,'Under the town',t,118/30+.03,y=250); label(s,im,'The town',s.A['town'],t,cue('Kiruna')+.1,size=44,dy=70,rot=-1.5,top=335); label(s,im,'Iron ore',(-6,-74,-127),t,cue('iron')-.02,1e9,54,ui.ORANGE,ui.WHITE,0,-2); note(im,"Europe's biggest underground mine. Source: AFP",t,cue('giant')-.05,1300)
class K04(Base):
    exp=1.45; con=1.20; sat=1.12; seed=4; logmix=True
    def setup(s): s.du=Dust(120,11,(1,.80,.52),.22,9,(4,6)); s.sm=Plume(223/30-1.4,31,buoy=3,vort=8,decay=.30,amb=18)
    def frame(s,t):
        x=s.base(t,dict(amb=1.0,mine=1.0)); d=s.sm.upto(t,lambda q:[(40+22*math.sin(q*1.3+i*2),86+i*4,5.0,1.7,3,wob(q,i,20)) for i in range(3)]); smoke_mix(x,d,(.34,.23,.13),.10,8,.95); return dusty(s,x,t)
    def ov(s,im,t): tag(im,'Deeper and deeper',540,330,-2,t,cue('deeper')-.02,size=54)
class K05(Base):
    exp=1.06; con=1.20; sat=1.10; seed=5; mb=.6; amp=.0012
    def setup(s): s.S.uni=('chunk',); s.du=Dust(60,13,(.85,.72,.55),.16,9,(0,10)); s.sm=Plume(268/30-.3,41,buoy=6,vort=9,decay=.8,amb=22); s.zoom=[(cue('cracks'),.05,.08)]
    def frame(s,t):
        x=s.base(t); q0=268/30; P=[s.P((2,y,2)) for y in(20,110,240)]; d=s.sm.upto(t,lambda q:[(min(88,max(1,p[0]/12)),min(158,p[1]/12),1.8+1.2*(i==0),max(0,3.6*math.exp(-abs(q-q0-.35-.2*i)/.5)),14,wob(q*2,i*2,18)) for i,p in enumerate(P)]); smoke_mix(x,d,(.62,.52,.42),.30,5,.85); return dusty(s,x,t)
    def ov(s,im,t): stamp(im,'Cracks',540,322,-3,t,cue('cracks')-.02,ui.RED,96)
class K06(Base):
    exp=1.12; con=1.18; sat=1.10; seed=6; mb=.5
    def setup(s): s.du=Dust(40,15,(1,.9,.72),.12); s.A=s.S.J['anchors']
    def frame(s,t):
        x=s.base(t); u=ss(11.55,13.05,t); 
        if u>0:   # arrow drawn on the map, behind the little houses
            n=60; f=lambda v: np.array([-34+30*v,-15-6*math.sin(v*pi),.62]); L=[f(u*i/n) for i in range(n+1)]; sf=cairo.ImageSurface(cairo.FORMAT_A8,TW,TH); c=cairo.Context(sf); V=[]; R=[]
            for i,p in enumerate(L): d=(L[min(n,i+1)]-L[max(0,i-1)]); d/=np.linalg.norm(d[:2])+1e-9; o=np.array([-d[1],d[0],0])*2.3; V.append(s.P(p+o)); R.append(s.P(p-o))
            c.move_to(*V[0][:2]); [c.line_to(*q[:2]) for q in V[1:]]; [c.line_to(*q[:2]) for q in R[::-1]]; c.close_path(); c.fill(); d=(L[-1]-L[-3]); d/=np.linalg.norm(d[:2])+1e-9; o=np.array([-d[1],d[0],0]); T=[s.P(L[-1]+o*7)[:2],s.P(L[-1]+d*12)[:2],s.P(L[-1]-o*7)[:2]]; c.move_to(*T[0]); c.line_to(*T[1]); c.line_to(*T[2]); c.close_path(); c.fill()
            m=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(TH,-1)[:,:TW].astype(np.float32)/255; M=np.asarray(s.M); X=(xx+.5-TW/2)/s.f; Y=-(yy+.5-TH/2)/s.f; dz=M[2,0]*X+M[2,1]*Y-M[2,2]; w=(.6-M[2,3])/np.minimum(dz,-1e-4); vis=cv2.GaussianBlur(np.clip((s.z-w*(1-.006))/(w*.003),0,1).astype(np.float32),(0,0),1.0); a=(m*vis*.90)[...,None]; x=x*(1-a)+a*x.mean(2,keepdims=True)*np.array([2.4,.62,.10],np.float32)
        return dusty(s,x,t)
    def ov(s,im,t): banner(im,'The plan',t,324/30+.03,y=250); label(s,im,'Old centre',s.A['old'],t,cue('town',1)-.05,size=38,dy=215,rot=-1.5); label(s,im,'New centre',s.A['new'],t,cue('moving',1)-.02,1e9,38,ui.ORANGE,ui.WHITE,-80,1.5); tag(im,'East',540,352,-2,t,cue('east')-.02,size=54)
class K07(Base):
    exp=1.10; con=1.20; sat=1.12; seed=7; lamps=False
    def setup(s): s.du=Dust(60,17,(1,.86,.62),.14,9,(9,-4)); s.zoom=[(cue("church's"),.03)]
    def frame(s,t): return dusty(s,cleansky(s.base(t),s.z),t)
    def ov(s,im,t): banner(im,'August 2025',t,cue('August'),y=262,size=60); tag(im,'Kiruna Church, built 1912',540,376,-1.5,t,cue("church's"),size=42)
class K08(Base):
    exp=1.10; con=1.20; sat=1.08; seed=8
    def setup(s): s.du=Dust(50,19,(1,.86,.62),.14); s.t0=cue('672')-.06; s.t1=cue('tonnes')-.02; s.zoom=[(s.t1,.03)]
    def frame(s,t): return dusty(s,s.base(t),t)
    def ov(s,im,t): u=min(1,max(0,(t-s.t0)/(s.t1-s.t0-.15))); n=int(round(672*(1-(1-u)**2.2))); k=1+.12*math.exp(-max(0,t-s.t1)/.07) if t>=s.t1 else 1; ui.put(im,ui.title([(str(n),ui.ORANGE),('tonnes',ui.WHITE)],150),540,360,k,0,ss(s.t0-.05,s.t0+.05,t)); tag(im,'A wooden church',540,490,-2,t,cue('wood')-.04,size=48)
class K09(Base):
    exp=1.14; con=1.20; sat=1.10; seed=9; mb=.6
    def setup(s): s.du=Dust(60,21,(1,.84,.6),.15,9,(18,-3)); s.zoom=[(cue('224'),.03)]
    def frame(s,t): return dusty(s,s.base(t),t)
    def ov(s,im,t): k,a=ui.punch(t-cue('224')+.04); ui.put(im,ui.title([('224',ui.ORANGE),('wheels',ui.WHITE)],156),540,360,k,0,a); note(im,'Source: LKAB (weight), Ny Teknik (wheels)',t,cue('224')+.25,1300)
class K10(Base):
    exp=1.30; con=1.30; sat=1.24; seed=10; amp=.0007
    def setup(s): s.du=Dust(30,23,(1,.9,.7),.08)
    def frame(s,t):
        x=s.base(t); x=goldsky(x*np.array((1.12,1.02,.88),np.float32),s.z,s.M,s.f,17000.); yc=190-67.6*(t-668/30); u=ss(cue('rolled')-.1,cue('days')+.2,t); y1=yc+215; far=1500
        if u>0:
            sf=cairo.ImageSurface(cairo.FORMAT_A8,TW,TH); c=cairo.Context(sf); y=far; end=far-(far-y1)*u
            while y>end:
                b=max(end,y-62); Q=[s.P((a,q,2))[:2] for a,q in((-9,y),(9,y),(9,b),(-9,b))]; c.move_to(*Q[0]); [c.line_to(*q) for q in Q[1:]]; c.close_path(); c.fill(); y-=104
            m=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(TH,-1)[:,:TW].astype(np.float32)/255; M=np.asarray(s.M); X=(xx+.5-TW/2)/s.f; Y=-(yy+.5-TH/2)/s.f; dz=M[2,0]*X+M[2,1]*Y-M[2,2]; w=(1.5-M[2,3])/np.minimum(dz,-1e-4); vis=cv2.GaussianBlur((s.z>w*.985).astype(np.float32),(0,0),.8); a=(m*vis*.92)[...,None]; x=x*(1-a)+a*np.array([1.25,.36,.05],np.float32)
        return dusty(s,x,t)
    def ov(s,im,t): tag(im,'5 km',392,330,-2,t,cue('five')-.02,1e9,ui.ORANGE,ui.WHITE,size=68); tag(im,'2 days',700,330,2,t,cue('two')-.02,size=68)
class K11(Base):
    exp=1.14; con=1.18; sat=1.12; seed=11; far=True; mb=.4
    def setup(s): s.du=Dust(24,25,(1,.9,.7),.08)
    def frame(s,t): return dusty(s,s.base(t),t)
    def ov(s,im,t): tag(im,'0.5 km/h',648,1202,-2,t,cue('half')-.02,1e9,ui.ORANGE,ui.WHITE,size=60); tag(im,'Slower than walking',540,1312,-1.5,t,cue('hour')-.05,size=46)
class K12(Base):
    exp=1.12; con=1.20; sat=1.12; seed=12
    def setup(s): s.du=Dust(50,27,(1,.9,.7),.12,9,(8,-5))
    def frame(s,t): return dusty(s,cleansky(s.base(t),s.z),t)
    def ov(s,im,t): tag(im,'Thousands came to watch',540,300,-2,t,cue('Thousands')-.02,size=46)
class K13(Base):
    exp=1.10; con=1.18; sat=1.12; seed=13; mb=0.0   # the blurred flag behind the sharp crown gave scratches along the crown
    def setup(s): s.du=Dust(40,29,(1,.92,.75),.13)
    def frame(s,t): return dusty(s,cleansky(s.base(t),s.z),t)
    def ov(s,im,t): tag(im,'The king',540,290,-2,t,cue('king')-.04,1e9,ui.GOLD,ui.INK,size=60); note(im,'King Carl XVI Gustaf attended on 20 August 2025',t,864/30+.12,366)
class K14(Base):
    exp=1.10; con=1.18; sat=1.10; seed=14; mb=.8
    def setup(s): s.du=Dust(30,31,(1,.9,.72),.10); s.zoom=[(PAID-.01,.035,.06)]; s.S.empty=lambda x: ([928] if x<PAID*30+2.5 else [965,928],[1])   # the bill without the stamp
    def frame(s,t): return dusty(s,s.base(t),t)
    def ov(s,im,t): banner(im,'Who pays?',t,909/30+.03,y=250,size=56); note(im,'LKAB, the state-owned mining company',t,cue('mining')+.02,338)
class K15(Base):
    exp=1.15; con=1.18; sat=1.16; seed=15; far=True; base_zoom=1.022
    L=[('The church?',None),('The school?',(196,742)),('The pub?',(884,742)),('The library?',(196,838)),('The cinema?',(884,838))]
    def setup(s): s.du=Dust(36,33,(1,.72,.42),.10)
    def frame(s,t): return dusty(s,s.base(t),t)
    def ov(s,im,t):
        banner(im,'Your turn',t,972/30+.04,y=250,size=52)
        for i,(n,p) in enumerate(s.L):
            if p is None: label(s,im,n,(0,-60,372),t,33.9+i*.26,size=36,rot=-1.5)
            else: tag(im,n,*p,(-1.5,1.5)[i%2],t,33.9+i*.26,size=36)
class K16(Base):
    exp=1.08; con=1.18; sat=1.12; seed=16; far=True
    def setup(s): s.sm=Plume(1087/30-1.6,53,buoy=14,vort=5,decay=1.0,amb=15); s.du=Dust(46,35,(1,.9,.72),.13)
    def frame(s,t):
        x=s.base(t); p=s.P((0,0,4.8)); sc=s.f/p[2]; d=s.sm.follow(t,p,lambda q,p:[((p[0]+dx*s.f/p[2])/12,(p[1]-6)/12,2.1,2.0,10,wob(q,i*2,8)) for i,dx in enumerate((-2.0,0,1.9))]); smoke_mix(x,d,(1.0,.96,.90),.22,4,.72); return dusty(s,x,t)
    def ov(s,im,t): k,a=ui.pop(t-37.20); ui.put(im,ui.pill('@curiositea.tea',54,ui.WHITE,ui.INK,5,r=20),540,1218,k,0,a); k,a=ui.pop(t-37.46); ui.put(im,ui.pill('Follow for one story a day',36,ui.GOLD,ui.INK,4,r=14),540,1310,k,0,a)
CL={k.lower():v for k,v in list(globals().items()) if k[0]=='K' and k[1:].isdigit()}
class KReel(Reel):
    def plate(s,name): return 'kiruna_'+name
if __name__=='__main__': KReel(SH,CL,TMG,R2+'out').main('k')
