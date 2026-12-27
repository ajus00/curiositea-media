from kit import *
def sup(n=36,p=2.6): 
    o=[]
    for i in range(n): a=2*pi*i/n; c,s=math.cos(a),math.sin(a); o.append((abs(c)**(2/p)*(1 if c>0 else -1),abs(s)**(2/p)*(1 if s>0 else -1)))
    return o
def loft(name,rows,mat,prof=None,sub=8,axis='X',deg=60):
    """rows: (x, zc, half height, half width)"""
    R=[(p[0],p[1],0) for p in rows]; import numpy as np
    xs=np.array([r[0] for r in rows],float); u=np.linspace(0,len(rows)-1,(len(rows)-1)*sub+1); f=lambda k: np.array([s[0] for s in spline([(r[k],0,0) for r in rows],sub)]); X,Z,HH,HW=[f(k) for k in range(4)]; prof=prof or sup(); m=len(prof); V=[];F=[]
    for x,z,h,w in zip(X,Z,HH,HW): V+=[(x,a*w,z+b*h) for a,b in prof]
    n=len(X)
    for i in range(n-1):
        for k in range(m): k2=(k+1)%m; F.append((i*m+k,(i+1)*m+k,(i+1)*m+k2,i*m+k2))
    F.append(tuple(range(m))); F.append(tuple((n-1)*m+k for k in range(m-1,-1,-1))); o=mesh_obj(name,V,F,mat); weld(o); return shade(o,deg)
WAL=lambda: woodm('walnut','oak',(.42,.255,.155),(.497,1.15,1.0),(.045,.16,.16),coat=.22,rmul=1.0,bump=.022,dirt=.5)
def musket(sights=True,lock_detail=True):
    """muzzle towards +X, lock on the -Y side, barrel axis at z=0. returns parent, cock pivot, frizzen pivot"""
    P=empty('GUN'); wal=WAL(); st=steel('gunst',color=(.47,.47,.48),rough=.27,scratches=.8,stain=(.16,.12,.09),stain_amt=.03,edge=(.75,.75,.76)); br=brass('gunbr',rough=.24,stain=(.30,.17,.05),stain_amt=.05,edge=(.95,.72,.34)); brl=steel('gunbrl',color=(.30,.30,.32),rough=.25,brushed=(1.2,40,40),stain=(.12,.085,.06),stain_amt=.05,edge=(.62,.62,.63)); O=[]; A=O.append
    A(loft('stock',[(-46,-7.6,6.3,2.25),(-40,-6.9,5.7,2.35),(-31,-5.3,4.3,2.25),(-23,-3.7,2.9,2.0),(-16,-2.3,2.1,1.85),(-10,-1.6,2.15,2.1),(-4,-1.45,2.55,2.55),(5,-1.5,2.6,2.55),(13,-1.55,2.25,2.25),(24,-1.35,1.85,1.95),(58,-1.15,1.65,1.75),(90,-1.0,1.35,1.5)],wal,sup(40,2.5)))
    # barrel: octagonal breech, round after a turned ring
    ob=[(1.72*math.cos(a),1.72*math.sin(a)) for a in [pi/8+pi/4*i for i in range(8)]]; b=sweep('brlo',[(-2.6,0,0),(20,0,0)],ob,brl,[(1.02,1.02),(.94,.94)],deg=30); A(bevel(b,.07,2,25))
    A(turn('brlr',[(1.0,19.5),(1.62,19.5),(1.62,20.6),(1.78,20.9),(1.78,21.5),(1.60,21.8),(1.52,22.4),(1.22,97.4),(1.30,97.8),(1.30,99.2),(1.20,99.6),(.92,99.6),(.86,99.2),(.84,90)],axis='X',mat=brl,seg=64,deg=30)); A(cyl('bore',.86,.2,(91,0,0),'X',rubber('bore',(.004,.004,.004),.9,dust=0),.01,40))
    A(box('tang',(6.4,1.5,.5),(-5.2,0,.95),brl,.12,rot=(0,-.10,0))); A(screw('tgs',.42,(-6.6,0,1.22),'Z',st,.4))
    # ramrod, bands, nose cap, butt plate, trigger group
    A(cyl('rod',.42,92,(48,0,-2.95),'X',woodm('rodw','birch',(.75,.52,.30),(.5,1,.8),(.05,.3,.3),coat=.3),.1,20)); 
    for x,w,h in((30,2.02,1.95),(58,1.86,1.78),(86,1.66,1.55)): A(sweep('band',[(x-1.1,0,-.95),(x-.7,0,-.95),(x+.7,0,-.95),(x+1.1,0,-.95)],[(a*w,b*(h+.42)) for a,b in sup(48,2.4)],br,[(1,1),(1.03,1.03),(1.03,1.03),(1,1)],caps=False,deg=40)) if False else A(loft('band',[(x-1.2,-.62,h+.40,w-.02),(x-.9,-.62,h+.50,w+.12),(x+.9,-.62,h+.50,w+.12),(x+1.2,-.62,h+.40,w-.02)],br,sup(48,2.3),3,deg=35))
    A(loft('butt',[(-46.7,-7.6,6.15,2.1),(-46.4,-7.6,6.35,2.28),(-45.8,-7.6,6.36,2.30)],br,sup(40,2.5),4,deg=35)); A(tube('swv',[(29.6,-1.0,-3.2),(29.6,-1.3,-4.6),(29.6,0,-5.4),(29.6,1.3,-4.6),(29.6,1.0,-3.2)],.22,st))
    tg=sm([(-14,-4.0),(-9,-4.25),(-5.2,-4.4),(-4.6,-6.6),(-1.2,-7.4),(2.2,-6.6),(2.9,-4.6),(6,-4.35),(11,-4.05)],9,False); A(sweep('tguard',[(x,0,z) for x,z,_ in tg],[(a*.62,b*.17) for a,b in sup(20,3)],br,[(1.2,1),(1.1,1),(1,1),(1,1),(1.15,1),(1.15,1),(1,1),(1,1),(1.1,1),(1.2,1)],deg=50)); A(plate('trigger',sm([(-2.2,-3.6),(-.8,-3.6),(-.9,-4.6),(-1.5,-6.0),(-2.3,-6.7),(-2.5,-6.4),(-2.0,-5.2)],6),.7,.16,st))
    # lock
    L=empty('LOCK',(0,-2.62,0),P); lp=sm([(-9.6,-1.5,1),(-7.2,-.35),(-3.4,.35),(0,.72),(3.6,.80),(6.6,.55),(8.6,-.5),(8.3,-1.9),(5.2,-2.55),(0,-2.85),(-4,-2.6),(-7,-2.1)],8); pl=plate('lockplate',lp,.62,.10,st); par(L,pl)
    par(L,plate('lkline',sm([(-8.6,-1.5,1),(-6.9,-.62),(-3.3,.08),(0,.44),(3.5,.52),(6.4,.28),(8.1,-.6),(7.8,-1.75),(5.1,-2.28),(0,-2.55),(-4,-2.32),(-6.7,-1.88)],8),.05,.02,dsteel('lkl',color=(.10,.09,.085)),holes=[sm([(-8.4,-1.5,1),(-6.8,-.70),(-3.3,-.0),(0,.36),(3.5,.44),(6.35,.20),(8.0,-.62),(7.7,-1.7),(5.05,-2.20),(0,-2.47),(-4,-2.24),(-6.6,-1.80)],8)],loc=(0,-.32,0)))
    for x,z,r in((-6.0,-1.35,.46),(6.6,-1.05,.46),(-.2,-2.0,.34)): par(L,screw('ls',r,(x,-.33,z),'Y',st,x))
    K=empty('COCK',(-2.3,-.42,-.75),L); ck=sm([(1.12,0),(1.02,.9),(.35,1.9),(-.10,2.9),(.35,3.75),(1.75,4.05),(1.95,4.45),(1.6,4.72),(-.35,4.72),(-.75,5.2),(-.85,6.3),(-.55,7.3),(-.95,7.75),(-1.55,7.2),(-1.72,6.0),(-1.45,4.8),(-1.75,3.7),(-1.55,2.5),(-.95,1.6),(-1.08,.5),(-.95,-.55),(0,-1.12),(.95,-.55)],7)
    par(K,plate('cock',ck,1.05,.30,st,loc=(0,-.62,0),deg=60,bres=5)); par(K,plate('ujaw',sm([(-.55,5.62),(-.2,5.52),(1.5,5.52),(2.0,5.72),(1.7,6.12),(-.2,6.22),(-.6,6.0)],6),1.5,.18,st,loc=(0,-.62,0))); par(K,plate('ljaw',sm([(-.55,4.42),(1.6,4.28),(2.05,4.5),(1.7,4.72),(-.4,4.74)],6),1.6,.12,st,loc=(0,-.62,0)))
    lea=metal('lea',(.16,.075,.035),.75,.1,scratches=0); lea.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
    par(K,box('leather',(2.1,1.75,.86),(.72,-.62,5.12),lea,.14)); 
    def flintm():
        m,t,b=pmat('flint',(.075,.068,.062),.24,0,Specular_IOR_Level=.6,Transmission_Weight=.12,Subsurface_Weight=.2); v=_coord(t); n=_noise(t,v,2.2,6,.6); t.link(_ramp(t,n,.35,.7,(.045,.040,.038),(.19,.165,.14)),b.inputs['Base Color']); vo=t.add('ShaderNodeTexVoronoi',inp={'Vector':v,'Scale':1.9}); _bump(t,b,_math(t,'ADD',vo.outputs['Distance'],_math(t,'MULTIPLY',n,.3)),.12); return m
    fv=[(-.6,-.80,-.30),(-.6,.80,-.32),(-.6,.78,.34),(-.6,-.82,.30),(1.75,-.78,-.30),(1.7,.80,-.28),(1.1,.74,.36),(1.2,-.76,.33),(2.55,-.66,-.14),(2.62,.10,-.17),(2.45,.70,-.12)]
    fl=mesh_obj('flint',fv,[(0,3,2,1),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5),(4,5,10,9,8),(4,8,7),(5,6,10),(7,8,9),(6,9,10),(7,9,6)],cached('flint',flintm)); fl=bevel(fl,.03,1,10); fl.location=(.95,-.62,5.12); par(K,fl)
    par(K,cyl('jscr',.27,2.9,(-.02,-.62,6.4),'Z',st,.05,24)); jr=turn('jring',[(.0,.25),(.32,.25),(.52,.36),(.56,.62),(.52,.88),(.32,1.0),(0,1.0)],mat=st,seg=36,smooth_n=4); jr.location=(-.02,-.62,7.35); jr=cut(jr,cyl('h',.17,3,(-.02,-.62,7.98),'Y',bev=0,seg=20)); par(K,jr); par(K,screw('cks',.78,(0,-1.18,0),'Y',st,.9))
    # frizzen, pan, spring
    Z=empty('FRIZ',(6.2,-.95,.35),L); par(Z,plate('friz',sm([(-4.05,.62,1),(-4.0,.30,1),(-1.4,.16),(-.5,-.42),(.42,-.36),(.52,.38),(-.2,.62),(-1.55,.72),(-1.75,1.4),(-1.62,3.0),(-1.95,4.9),(-2.35,5.25),(-2.62,5.05),(-2.45,3.4),(-2.52,1.6),(-2.9,.72)],8),1.7,.13,st,deg=45)); par(Z,screw('fzs',.42,(0,-.92,0),'Y',st,2))
    pn=turn('pan',[(0,-1.0),(.7,-.92),(1.25,-.55),(1.42,0),(1.30,.02),(1.1,-.42),(.6,-.72),(0,-.80)],mat=st,seg=48,smooth_n=4); pn.scale=(1.15,.82,1); pn.location=(3.2,-1.15,.52); par(L,pn); par(L,box('panb',(3.6,.7,1.3),(3.2,-.5,-.05),st,.15)); 
    pw=turn('powder',[(0,-.35),(.5,-.38),(.95,-.5)],mat=castiron('pwdr',(.02,.02,.021),.9,4,.03),seg=30); pw.scale=(1.1,.8,1); pw.location=(3.2,-1.15,.52); par(L,pw)
    sp=sm([(9.4,-1.35),(8.6,-1.62),(6.4,-1.45),(4.9,-1.05),(4.45,-.75),(4.9,-.58),(6.2,-.50),(7.4,-.40)],8,False); par(L,sweep('fsp',[(x,-.75,z) for x,z,_ in sp],[(a*.55,b*.10) for a,b in sup(14,4)],st,deg=50)); par(L,screw('fss',.36,(8.9,-1.32,-1.4),'Y',st,.2))
    if sights:
        par(P,box('fsb',(2.6,.9,.32),(94.5,0,1.33),brl,.08)); par(P,plate('fsight',sm([(-1.1,0,1),(1.1,0,1),(.95,.75),(.25,1.25),(-.45,1.05),(-.95,.4)],6),.34,.09,br,loc=(94.5,0,1.42)))
        rs=plate('rsight',[(-1.05,0),(1.05,0),(1.05,1.18),(.62,1.42),(.30,1.42),(0,.92),(-.30,1.42),(-.62,1.42),(-1.05,1.18)],.42,.07,brl,plane='YZ',loc=(13.5,0,1.55)); par(P,rs); par(P,box('rsb',(3.0,1.7,.35),(13.2,0,1.62),brl,.08))
    for o in O:
        if o: o.parent=P
    return P,K,Z
HALF=.62
if __name__=='__main__':
    fresh(); hdri('pm_workshop',.55,1.0,cam=('workshop_soft',.25,1.0)); P,K,Z=musket(); P.location=(0,0,5.0); P.rotation_euler=(0,0,0); K.rotation_euler=(0,-HALF,0)
    box('bench',(400,160,4),(20,20,-6),woodm('bench','oak',(.62,.52,.42),(.5,.9,.7),(.022,.022,.022),coat=.15),.2)
    softbox('key',(30,-50,55),(0,0,4),30,26000,(1,.86,.70)); softbox('rim',(-40,45,40),(0,0,5),30,40000,(.62,.78,1)); softbox('fill',(-30,-60,10),(0,0,4),40,5000,(1,.95,.9))
    look(R2+'test/gun1.jpg',(12,-34,14),(2,0,5.5),62,scale=.42,spp=20,W=1500,H=1000); look(R2+'test/gun2.jpg',(20,-190,60),(24,0,4),50,scale=.42,spp=16,W=1700,H=700); look(R2+'test/gun3.jpg',(-14,0,8.2),(94,0,6.2),70,focus=(94,0,6),ap=.16,scale=.33,spp=24)
