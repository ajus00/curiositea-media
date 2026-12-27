import sys; sys.path[:0]=['/home/claude/work/r2/lib','/home/claude/work/r2']
from comp2 import *; import cairocffi as cairo
SH=[('s01',0,60),('s02',60,112),('s03',112,192),('s04',192,226),('s05',226,284),('s06',284,346),('s07',346,410),('s08',410,460),('s09',460,502),('s10',502,536),('s11',536,568),('s12',568,609),('s13',609,703),('s14',703,768),('s15',768,855),('s16',855,939),('s17',939,1029),('s18',1029,1110)]
NF=1110; TMG='/home/claude/work/r2/husq/build/timing.json'; W=json.load(open(TMG))['words']
def cue(txt,k=0): return [w for w in W if w['text'].strip('.,?!').lower()==txt.lower()][k]['s']
def ray(M,f,px,py,plane_y): 
    """world point under a pixel on the plane y = plane_y"""
    M=np.asarray(M); d=M[:3,:3]@np.array([(px-TW/2)/f,-(py-TH/2)/f,-1.0]); o=M[:3,3]; k=(plane_y-o[1])/d[1]; return o+k*d
class S01(Base):
    exp=1.10; con=1.20; seed=1
    def setup(s): s.zoom=[(cue('Husqvarna'),.03)]; s.du=Dust(46,3,(1,.82,.6),.13); s.sm=Plume(-1.0,3,buoy=9,vort=8,decay=.9,amb=26)
    def frame(s,t):
        x=s.base(t); d=s.sm.follow(t,s.P((2.4,-3.0,8.6)),lambda T,p:[(p[0]/12,p[1]/12,1.5,2.6+1.4*math.sin(T*61),7,16+wob(T,2,10))]); m=np.clip((s.z-(s.P((2.4,-3.0,8.6))[2]-3))/2,0,1).astype(np.float32); smoke_mix(x,d,(.50,.48,.47),.22,2,.8,cv2.GaussianBlur(m,(0,0),1.2)); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): k=1+.02*math.exp(-t/.10); o=1-ss(1.80,1.98,t); ui.put(im,ui.pill('Husqvarna, explained',34,ui.GOLD,ui.INK,5,upper=True,r=12),540,222,1,0,1); ui.put(im,ui.title([('Guns',ui.ORANGE),('came first',ui.WHITE)],128),540,340,k,0,1)
class S02(Base):
    exp=1.68; con=1.24; seed=2; mb=.6; T0=cue('guns')+.045
    def setup(s): 
        s.zoom=[(s.T0-.02,.05,.07)]; s.du=Dust(30,5,(1,.85,.65),.10); s.sp=None; s.sm=Plume(s.T0-.05,8,buoy=17,vort=9,decay=.35,amb=22)
    def frame(s,t):
        x=s.base(t)
        if s.sp is None: M,f,_,_,_=s.S.at(92); s.c=ray(M,f,640,945,-2.6); s.pan=ray(M,f,600,1150,-3.0); s.sp=[Sparks3(4,120,s.T0,s.c,(60,230),(.25,-.55,-.10),.035,(.08,.34),500,power=26),Sparks3(5,50,s.T0+.06,s.pan,(50,190),(.1,-.5,.9),.04,(.12,.42),420,power=20)]
        T=t-s.T0; e=np.zeros_like(x); m=np.zeros(x.shape[:2],np.float32); p=s.P(s.pan); sc=s.f/p[2]
        if T>.045: g=math.exp(-max(0,T-.10)/.11)*min(1,(T-.045)/.04); fx.flame(e,p[0],p[1]+.2*sc,5.6*sc*(g**.5),2.1*sc*(g**.6),t*1.6+3,15*g,.95,2.6*math.exp(-(T-.045)/.07),.25,7,m)
        if T>-.02:
            src=lambda q,p: [((p[0]+dx*s.f/p[2]+30*math.sin(q*90+i*2))/12,(p[1]-(.6+.5*i)*s.f/p[2])/12,2.6+i*.5,(26 if .04<q-s.T0<.21 else 5*math.exp(-(q-s.T0-.21)/.06) if q-s.T0>=.21 else 0),70-14*i,34*math.sin(q*70+i*2.1)) for i,dx in enumerate((-.6,.1,.8))]; d=s.sm.follow(t,p,src); smoke_mix(x,d,np.array((.62,.58,.55))*(1+1.6*math.exp(-max(0,T-.05)/.10)),.42,2,.72)
        for q in s.sp: q.draw(e,s.z+50,s.M,s.f,t)
        s.du.draw(e,t); return x*(1-.5*m[...,None])+e
    def ov(s,im,t): banner(im,'Husqvarna',t,60/30+.02,size=54)
class S03(Base):
    exp=1.42; con=1.26; seed=3
    def setup(s): s.du=Dust(70,9,(1,.88,.66),.16,10); s.zoom=[(cue('rifle'),.03)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): banner(im,'1689',t,cue('1689'),size=64); tag(im,'Rifle factory',540,408,-2,t,cue('rifle')+.02,size=46); note(im,"On the king's command. Source: Husqvarna Motorcycles",t,cue('it')+.05)
class S04(Base):
    exp=1.52; con=1.18; seed=4
    def setup(s): s.du=Dust(44,11,(1,.9,.75),.13)
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'The crown',540,350,-2,t,cue('crown')-.02,size=50)
class S05(Base):
    exp=1.10; con=1.18; seed=5; mb=.8
    def setup(s): s.hit=264/30; s.du=Dust(30,13,(1,.9,.75),.10); s.zoom=[(s.hit-.01,.035,.06)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): note(im,"The crown's rifle contract ended. Source: Husqvarna",t,8.25,1300)
def machine_paths():
    """front view of a sewing machine as pencil strokes: list of (points, width)"""
    from kit_lite import spl
    L=[]; A=lambda p,w=7,sm=0: L.append((spl(p,sm) if sm else p,w)); circ=lambda x,y,r,n=60,a0=0: [(x+r*math.cos(a0+2*pi*i/n),y+r*math.sin(a0+2*pi*i/n)) for i in range(n+1)]
    A([(360,1250),(1340,1250)],3); A([(330,1190),(370,1160),(1330,1160),(1370,1190),(1370,1262),(330,1262),(330,1190)],8)
    A([(1000,1160),(1010,1000),(985,800),(940,735),(860,712),(690,712),(640,742),(628,800),(628,880),(610,905),(470,905),(446,880),(440,640),(462,560),(540,520),(760,522),(980,508),(1090,520),(1160,580),(1180,700),(1176,900),(1190,1080),(1230,1160)],9,8)
    A(circ(1262,640,118),8); A(circ(1262,640,94),4); A(circ(1262,640,24),6)
    for k in range(5): a=2*pi*k/5+.3; A([(1262+26*math.cos(a),640+26*math.sin(a)),(1262+92*math.cos(a),640+92*math.sin(a))],5)
    A([(505,905),(505,1010),(548,1010),(548,905)],6); A([(526,1010),(526,1150)],5); A([(576,905),(576,1085),(600,1085),(600,905)],5); A([(556,1088),(566,1142),(640,1146),(622,1120),(604,1086)],6)
    A([(760,522),(760,430),(840,430),(840,522)],6); A([(748,430),(852,430)],8); A([(800,430),(800,395)],5); A(circ(540,650,30),6); A(circ(540,650,10),4); A([(800,470),(700,500),(560,600),(538,622),(512,660),(520,820),(526,1010)],3,8)
    A([(790,360),(790,1330)],2); A([(300,640),(1420,640)],2)      # centre lines
    for a,b in(((330,1262),(330,1400)),((1370,1262),(1370,1400)),((440,520),(230,520)),((330,1262),(230,1262))): A([a,b],2)
    A([(330,1372),(1370,1372)],4); A([(262,520),(262,1262)],4)
    for x,y,dx,dy in((330,1372,1,0),(1370,1372,-1,0),(262,520,0,1),(262,1262,0,-1)): A([(x+dx*26-dy*9,y+dy*26-dx*9),(x,y),(x+dx*26+dy*9,y+dy*26+dx*9)],4)
    return L
class S06(Base):
    exp=1.10; con=1.18; seed=6
    def setup(s): 
        s.L=machine_paths(); s.len=[sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1)) for p,_ in s.L]; s.tot=sum(s.len); s.du=Dust(40,15,(1,.88,.68),.13); g=np.random.default_rng(2); s.gr=np.clip(cv2.GaussianBlur(g.normal(0,1,(2100,1700)).astype(np.float32),(0,0),1.0)*1.5+.92,.55,1.1); s.J=[g.normal(0,1.5,(len(p),2)) for p,_ in s.L]
    def draw(s,u):
        sf=cairo.ImageSurface(cairo.FORMAT_A8,1700,2100); c=cairo.Context(sf); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); rem=u*s.tot; 
        for (p,w),l,j in zip(s.L,s.len,s.J):
            if rem<=0: break
            c.set_line_width(w); c.set_source_rgba(0,0,0,.92 if w>3 else .5); c.move_to(*(np.array(p[0])+j[0])); r=min(rem,l); 
            for i in range(len(p)-1):
                d=math.dist(p[i],p[i+1]); 
                if r<=0: break
                k=min(1,r/max(d,1e-6)); q=np.array(p[i])+(np.array(p[i+1])-np.array(p[i]))*k; c.line_to(*(q+j[min(i+1,len(j)-1)]*.6)); r-=d
            c.stroke(); rem-=l
        if u>.97: ui.font(c,'xb',66); c.set_source_rgba(0,0,0,.85*min(1,(u-.97)/.03)); w=ui.twidth('SEWING MACHINE','xb',66,6); x=850-w/2
        if u>.97:
            for ch in 'SEWING MACHINE': c.move_to(x,1500); c.show_text(ch); x+=c.text_extents(ch)[4]+6
        a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(2100,-1)[:,:1700].astype(np.float32)/255; return a*s.gr
    def frame(s,t):
        x=s.base(t); u=ss(9.62,11.28,t)*.6+.4*min(1,max(0,(t-9.62)/1.62))
        if u>0:
            C=[(-17,-21),(17,-21),(17,21),(-17,21)]; Q=np.float32([s.P((a,b,.10))[:2] for a,b in C]); H=cv2.getPerspectiveTransform(np.float32([((a+17)*50,(21-b)*50) for a,b in C]),Q); m=cv2.warpPerspective(cv2.GaussianBlur(s.draw(u),(0,0),.8),H,(TW,TH),flags=cv2.INTER_AREA)
            M=np.asarray(s.M); X=(xx+.5-TW/2)/s.f; Y=-(yy+.5-TH/2)/s.f; dz=M[2,0]*X+M[2,1]*Y-M[2,2]; w=(.10-M[2,3])/np.minimum(dz,-1e-4); vis=np.clip((s.z-w*(1-.0085))/(w*.003),0,1); vis=cv2.GaussianBlur(vis.astype(np.float32),(0,0),1.0); x*=1-(m*vis*.86)[...,None]*np.array([1,.96,.86],np.float32)
        e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'What now?',540,330,-2,t,284/30+.02,10.55,size=58); tag(im,'Something new',540,330,-2,t,cue('something')+.02,1e9,ui.ORANGE,ui.WHITE,size=52)
class S07(Base):
    exp=1.16; con=1.20; seed=7; mb=.7
    def setup(s): s.du=Dust(36,17,(1,.9,.75),.12); s.zoom=[(cue('1872'),.03)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): banner(im,'1872',t,cue('1872'),size=64)
class S08(Base):
    exp=1.12; con=1.20; clean=3; softkeep=True; seed=8; mb=.6
    def setup(s): s.du=Dust(40,19,(1,.9,.75),.12); s.zoom=[(cue('sewing'),.03)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): banner(im,'1872',t,0,size=64); tag(im,'Sewing machines',540,408,-2,t,cue('sewing'),1e9,size=48); note(im,'Made on the rifle machinery',t,cue('sewing')+.10)
class S09(Base):
    exp=1.10; con=1.18; seed=9
    def setup(s): s.du=Dust(30,21,(1,.9,.75),.10); s.sm=Plume(460/30-1.6,21,buoy=16,vort=6,decay=1.1,amb=18)
    def frame(s,t):
        x=s.base(t,dict(amb=1.0,fire=1.0+.30*math.sin(t*19)*math.sin(t*7.3)+.16*math.sin(t*31))); p=s.P((-.6,-5.8,95.2)); d=s.sm.follow(t,p,lambda q,p:[(p[0]/12,p[1]/12,1.3,3.4,24,16+wob(q,3,9))]); smoke_mix(x,d,(.92,.92,.92),.34,5,.8); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'Stoves',760,330,-2,t,cue('stoves')-.03,size=58)
class S10(Base):
    exp=1.34; con=1.18; seed=10; mb=.8
    def setup(s): s.du=Dust(30,23,(1,.9,.75),.10)
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'Typewriters, 1895',540,462,2,t,cue('typewriters')-.03,size=52)
class S11(Base):
    exp=1.04; con=1.16; sat=1.12; seed=11; mb=.6
    def setup(s): s.du=Dust(30,25,(1,.95,.8),.10)
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'Bicycles, 1896',540,256,-2,t,cue('bicycles')-.03,size=54)
class S12(Base):
    exp=1.16; con=1.20; clean=3; softkeep=True; seed=12
    def setup(s): s.du=Dust(44,27,(1,.9,.75),.12)
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): tag(im,'Motorcycles, 1903',540,300,2,t,cue('motorcycles')-.03,size=52)
def air(x,z,z0=430.,z1=1700.,amt=.62):
    """hazy light between the trunks: far ground and trees melt into whatever background stands at that height"""
    sky=(z>4e4); n=sky.sum(1).astype(np.float32); c=(x*sky[...,None]).sum(1)/np.maximum(n,1)[:,None]; ok=np.nonzero(n>30)[0]
    if len(ok)<5: return x
    r=np.stack([np.interp(np.arange(TH),ok,c[ok,k]) for k in range(3)],-1).astype(np.float32); r=cv2.GaussianBlur(r[:,None],(0,0),1.0,sigmaY=26)[:,0]
    h=np.clip((z-z0)/(z1-z0),0,1); h=cv2.GaussianBlur((h*h*(3-2*h)*(z<4e4)*amt).astype(np.float32),(0,0),1.0)[...,None]; return (x*(1-h)+r[:,None]*h).astype(np.float32)
def greenleaf(x,z,z0=230,z1=900,col=(.62,.92,.16),k=.34,lo=.26):
    """sunlit leaves in the background: the glossy white glare becomes light shining on green"""
    l=x.mean(-1); m=cv2.GaussianBlur(((z>z0)&(z<z1)).astype(np.float32),(0,0),1.2); e=np.maximum(l-lo,0)*m; keep=(l-e)/np.maximum(l,1e-5); return x*keep[...,None]+(k*np.minimum(e,1.6))[...,None]*np.array(col,np.float32)
class S13(Base):
    exp=1.36; con=1.20; sat=1.12; seed=13; mb=.6
    def setup(s):
        import husq_const as hc; s.z0=hc.bar_z; a=609/30; s.zoom=[(cue('1959'),.035)]; jet=lambda b: (15.6,-7.4,s.z0(b-a)-3.6)
        s.ch=[Chips(6,a-.7,703/30,2600,jet,(-250,-80,-40),(60,52,60),(.05,.27),.80,ground=1.5,gain=1.35),Chips(7,a-.7,703/30,700,jet,(-150,-70,70),(80,60,70),(.04,.15),1.0,ground=1.5,gain=1.4)]; s.du=Dust(110,29,(1,.84,.55),.24,8,(14,9)); s.sm=Plume(a-1.2,33,buoy=5,vort=9,decay=.5,amb=22); s.jet=jet; s.a0=a; s.ex=Plume(a-1.2,35,buoy=14,vort=7,decay=.9,amb=20)
    def frame(s,t):
        x=air(greenleaf(s.base(t),s.z),s.z); p=s.P(s.jet(t-0)); d=s.sm.follow(t,p,lambda q,p:[(p[0]/12-3,p[1]/12+3,2.6,5.0,-6,-46+wob(q*2,3,16))]); m=cv2.GaussianBlur(np.clip((s.z-(p[2]-14))/10,0,1).astype(np.float32),(0,0),1.5); smoke_mix(x,d,(1.05,.78,.46),.11,6,.85,m); p2=s.P((17.2,-5.6,s.z0(t-s.a0)+9.4)); d=s.ex.follow(t,p2,lambda q,p:[(p[0]/12,p[1]/12,1.3,3.0+1.2*math.sin(q*50),18,14+wob(q,5,9))]); smoke_mix(x,d,(.80,.78,.74),.16,3,.8,cv2.GaussianBlur(np.clip((s.z-(p2[2]-6))/5,0,1).astype(np.float32),(0,0),1.2))
        x=shafts(x,s.z,(900,-260),.20,500); 
        for c in s.ch: c.draw(x,s.z,s.M,s.f,t,s.fd,s.ap)
        e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): banner(im,'1959',t,cue('1959'),size=64); tag(im,'The first one',540,330+78*ss(cue('1959')-.12,cue('1959')+.06,t),-2,t,cue('first')+.02,1e9,ui.ORANGE,ui.WHITE,size=52)
class S14(Base):
    exp=1.10; con=1.18; seed=14; base_zoom=1.024
    def edge(s,th): return float(np.interp((-th)%(2*math.pi),s.EA,s.ER))/25.8
    def setup(s): s.EA,s.ER=np.load(R2+'tex/log_edge.npy'); s.R=np.load(R2+'tex/rings_R.npy'); s.t0,s.t1=cue('two')-.06,cue('years')-.02; s.du=Dust(30,31,(1,.92,.75),.10)
    def pt(s,r,th):
        """point of the ring with texture radius r at angle th (radians, v down), on the cut face"""
        w=1+.018*math.sin(3*th+.6)+.012*math.sin(5*th+2)+.007*math.sin(9*th); q=r*w; u,v=q*math.cos(th),q*math.sin(th)
        for _ in range(4): h=math.hypot(u,v); u=.035*(1-h)+q*math.cos(th); v=-.03*(1-h)+q*math.sin(th)
        return (u*25.8,-.02,-v*25.8)
    def lim(s,th):
        """largest ring radius that still lies on wood in this direction"""
        lo,hi=.0,1.2
        for _ in range(14):
            m=(lo+hi)/2; u,_,v=s.pt(m,th); r=math.hypot(u,v); lo,hi=(m,hi) if r<25.8*s.edge(math.atan2(-v,u))*.985 else (lo,m)
        return lo
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t):
        u=min(1,max(0,(t-s.t0)/(s.t1-s.t0))); u=u*u*(3-2*u)*.45+u*.55; yr=int(round(270*u)); r=0 if yr==0 else float(s.R[min(269,yr-1)]); sf,c=ui._ctx(TW,TH); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); a=ss(s.t0-.12,s.t0,t)
        if a>0:
            th=-.16
            if r>.004:
                for lw,col,al in((13,ui.INK,.42),(6,ui.ORANGE,1.0)):
                    for i in range(181): th_=2*pi*i/180; q=s.P(s.pt(min(r,s.lim(th_)),th_)); (c.move_to if i==0 else c.line_to)(q[0],q[1])
                    c.set_source_rgba(*col,al*a); c.set_line_width(lw); c.stroke()
                for lw,col,al in((17,ui.INK,.55),(9,ui.WHITE,1.0)): p=s.P(s.pt(0,th)); q=s.P(s.pt(r,th)); c.set_source_rgba(*col,al*a); c.set_line_width(lw); c.move_to(p[0],p[1]); c.line_to(q[0],q[1]); c.stroke()
            p=s.P(s.pt(0,th)); c.arc(p[0],p[1],15,0,7); c.set_source_rgba(*ui.INK,a); c.fill(); c.arc(p[0],p[1],10,0,7); c.set_source_rgba(*ui.ORANGE,a); c.fill(); ui.put(im,ui._arr(sf),TW/2,TH/2,1,0,1)
            k,al=ui.pop(t-s.t0+.10); ui.put(im,ui.pill('1689',44),max(110,p[0]-70),p[1]+74,k,0,al)
            if yr>=270: q=s.P(s.pt(r,th)); k,al=ui.pop(t-s.t1); ui.put(im,ui.pill('1959',44,ui.ORANGE,ui.WHITE),min(960,q[0]-60),q[1]-78,k,0,al)
        k=1+.10*math.exp(-max(0,t-s.t1)/.07) if t>=s.t1 else 1; ui.put(im,ui.title([(str(yr),ui.ORANGE),('years',ui.WHITE)],150),540,360,k,0,ss(s.t0-.1,s.t0,t))
class S15(Base):
    exp=1.06; con=1.16; sat=1.12; clean=3; softkeep=True; seed=15; mb=.5
    def setup(s): s.du=Dust(70,37,(1,.95,.75),.16,7,(9,-4)); s.zoom=[(cue('robot'),.03)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): banner(im,'Today',t,cue('today'),size=52); tag(im,'Robot lawn mowers',540,400,-2,t,cue('robot'),size=48); note(im,'Since 1995. Source: Husqvarna Group',t,cue('robot')+.12,1300)
class S16(Base):
    exp=1.08; con=1.18; sat=1.12; clean=3; softkeep=True; fine=lambda k: k<=887; seed=16
    def setup(s): s.du=Dust(44,41,(1,.95,.8),.14); s.g=cue('gun'); s.zoom=[(s.g,.05)]
    def frame(s,t): x=s.base(t); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t):
        tag(im,'The logo?',540,300,-2,t,cue('logo')-.06,s.g-.02,size=62)
        k=t-s.g+.03
        if k>0:
            p=s.P((94.5,0,2.75)); q=ui.pop(k); sf,c=ui._ctx(TW,TH); R=118+40*math.exp(-k/.08)
            for lw,col in((16,ui.INK),(8,ui.ORANGE)): c.set_source_rgba(*col,min(1,k/.06)*(.5 if col==ui.INK else 1)); c.set_line_width(lw); c.arc(p[0],p[1],R,0,7); c.stroke()
            ui.put(im,ui._arr(sf),TW/2,TH/2)
        stamp(im,'A gun sight',540,300,-3,t,s.g,ui.ORANGE,84); note(im,"Based on a musket's sight. Source: Husqvarna",t,s.g-.02,1300)
class S17(Base):
    exp=1.12; con=1.18; seed=17; base_zoom=1.014
    L=[('Rifles',(97,50,275)),('Bicycles',(-67,46,233)),('Sewing machines',(-50,30,140)),('Typewriters',(40,28,143)),('Stoves',(-84,-14,88)),('Motorcycles',(80,-44,52)),('Chainsaws',(-58,-108,33)),('Robot mowers',(56,-112,33))]
    PT={6:(-67,-111,11),7:(60,-122,11)}
    def setup(s): s.du=Dust(50,43,(1,.9,.72),.14)
    def frame(s,t): x=s.base(t,dict(amb=1.0,fire=1.0+.25*math.sin(t*17)*math.sin(t*6))); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t):
        banner(im,'Your turn',t,939/30+.04,y=228,size=46)
        for i,(n,p) in enumerate(s.L):
            n=f'{i+1}. {n}'; q=s.P(p); hw=ui.twidth(n,'black',30)/2+30; x=min((940 if q[1]>850 else 1040)-hw,max(40+hw,q[0])); T0=31.46+i*.115; Y=min(q[1],1318) if i>5 else q[1]
            if i in s.PT and t>T0+.06:      # a thin pointer from the label down to the thing it names
                k=ss(T0+.06,T0+.22,t); g=s.P(s.PT[i]); x0=x+(-1 if i==6 else 1)*(hw-34); sf,c=ui._ctx(TW,TH); ex,ey=x0+(g[0]-x0)*k,Y+20+(g[1]-Y-20)*k
                for lw,col in((11,ui.INK),(5,ui.WHITE)): c.set_source_rgba(*col,1); c.set_line_width(lw); c.set_line_cap(1); c.move_to(x0,Y+20); c.line_to(ex,ey); c.stroke(); c.arc(ex,ey,(11 if lw>6 else 7),0,7); c.fill()
                ui.put(im,ui._arr(sf),TW/2,TH/2)
            tag(im,n,x,Y,(-1.5,1.5)[i%2],t,T0,size=30)
class S18(Base):
    exp=1.06; con=1.16; sat=1.12; clean=3; softkeep=True; fine=True; seed=18
    def setup(s): s.sm=Plume(1029/30-1.6,51,buoy=14,vort=5,decay=1.0,amb=15); s.du=Dust(50,47,(1,.9,.72),.14)
    def frame(s,t):
        x=s.base(t); p=s.P((0,0,3.95)); sc=s.f/p[2]; d=s.sm.follow(t,p,lambda q,p:[((p[0]+dx*s.f/p[2])/12,(p[1]-8)/12,2.0,2.0,10,wob(q,i*2,8)) for i,dx in enumerate((-1.6,0,1.5))]); smoke_mix(x,d,(1.0,.97,.90),.20,4,.72); e=np.zeros_like(x); s.du.draw(e,t); return x+e
    def ov(s,im,t): k,a=ui.pop(t-35.42); ui.put(im,ui.pill('@curiositea.tea',54,ui.WHITE,ui.INK,5,r=20),540,1218,k,0,a); k,a=ui.pop(t-35.70); ui.put(im,ui.pill('Follow for one story a day',36,ui.GOLD,ui.INK,4,r=14),540,1310,k,0,a)
CL={k.lower():v for k,v in list(globals().items()) if k[0]=='S' and k[1:].isdigit()}
if __name__=='__main__': Reel(SH,CL,TMG,R2+'out').main('h')
