from kit import *
import props
def duptree(o,parent=None):
    q=D.objects.new(o.name,o.data); link(q); q.matrix_basis=o.matrix_basis.copy(); q.parent=parent; q.hide_render=o.hide_render; q.lightgroup=o.lightgroup
    for c in o.children: duptree(c,q)
    return q
def allkids(o): 
    r=[o]
    for c in o.children: r+=allkids(c)
    return r
def bench(z=0,size=(420,220,6),loc=(0,40),tint=(.60,.47,.36),val=.72,coat=.18,sc=.024,rot=0,name='bench',tex='oak',dirt=.4):
    return box(name,size,(loc[0],loc[1],z-size[2]/2),woodm(name,tex,tint,(.5,.95,val),(sc,sc,sc),rot,coat=coat,bump=.05,dirt=dirt),.35)
def window(loc,w,h,nx=2,ny=3,power=8,color=(.72,.86,1.0),rot=0,frame=(.055,.042,.032),t=3.2,thick=5,glasslg='amb',cam=1.0):
    """bright paned window, emits light into the room"""
    P=empty('WIN',loc); P.rotation_euler=(0,0,rot); g=glow(f'wg{power}{color}{cam}',color,power*cam); o=mesh_obj('wing',[(-w/2,1,-h/2),(w/2,1,-h/2),(w/2,1,h/2),(-w/2,1,h/2)],[(0,1,2,3)],g); o.lightgroup=glasslg; par(P,o); m=paint('wfr',frame,.6,.1)
    for i in range(nx+1): par(P,box('wf',(t if 0<i<nx else t*2,thick,h+t*2),(-w/2+w*i/nx,0,0),m,.3))
    for i in range(ny+1): par(P,box('wf',(w+t*2,thick,t if 0<i<ny else t*2),(0,0,-h/2+h*i/ny),m,.3))
    return P
def bokeh(pts,r=1.6,color=(1,.55,.22),power=60):
    g=glow(f'bk{color}{power}',color,power)
    for p in pts: 
        o=lathe('bk',[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,pi,9)],14,g); o.location=p; o.lightgroup='amb'; o.visible_diffuse=False
def workshop(y=170,warm=1.0,win=True,winx=-70,winz=95,wp=9,lamps=True,wash=((-52,60),42000),col=(.030,.021,.016)):
    """dark timber room, far behind the subject: gives depth, soft bokeh and a cool window"""
    w=box('rwall',(900,6,420),(0,y,150),woodm('rwall','oak',tuple(c*9 for c in col),(.5,1.0,1.25),(.010,.010,.010),coat=0,dirt=.6),0)
    if wash: (wx,wz),wpw=wash; spot('wash',(wx-46,y-62,wz-52),(wx+16,y,wz+14),wpw*5,(1,.56,.25),84,1.0,6); spot('washc',(wx+190,y-80,wz+80),(wx+120,y,wz+10),wpw*3,(.40,.62,1),76,1.0,6)
    if win: window((winx,y-5,winz),78,104,2,3,wp)
    m=paint('rsil',(.030,.024,.020),.7,.05)
    for i,(x,z,a,b) in enumerate(((58,62,120,4),(58,104,120,4))): box('shelf',(a,18,b),(x,y-14,z),m,.4)
    rng=np.random.default_rng(3)
    for k in range(16): x=4+k*7.4; h=rng.uniform(9,26); z0=64 if k%2 else 106; cyl('jar',rng.uniform(2.6,4.2),h,(x,y-15,z0+h/2+.2),'Z',[paint('j1',(.10,.030,.014),.25,.8),paint('j2',(.02,.045,.05),.2,.8),brass('j3',rough=.35),paint('j4',(.16,.14,.11),.5)][k%4],.6,24)
    if lamps: bokeh([(22,y-30,128),(74,y-34,136),(-128,y-26,132),(118,y-40,92)],2.6,(1,.52,.20),70*warm)
def shavings(n,c,R,seed=1,z=0,dust=True):
    """curls and chips of fresh wood on a surface"""
    rng=np.random.default_rng(seed); m=cached('shav',lambda: pmat('shav',(.72,.47,.24),.7,0,Subsurface_Weight=.12)[0]); P=[]
    for k in range(5):
        V=[];F=[]; T=rng.uniform(.6,1.9); r=rng.uniform(.35,.7); w=rng.uniform(.35,.7); q=26
        for i in range(q): a=2*pi*T*i/(q-1); rr=r*(1-.45*i/q); V+=[(rr*math.cos(a),-w/2+.25*i/q,rr*math.sin(a)+r),(rr*math.cos(a),w/2+.25*i/q,rr*math.sin(a)+r)]
        for i in range(q-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
        P.append(mesh_obj('curl',V,F,m,True))
    for k in range(4): P.append(box('chip',(rng.uniform(.25,.8),rng.uniform(.12,.35),.06),(0,0,0),m,0))
    for i in range(n):
        p=P[rng.integers(5)] if rng.random()<.16 else P[5+rng.integers(4)]; a=rng.random()*2*pi; d=R*rng.random()**.75; dup(p,(c[0]+d*math.cos(a),c[1]+d*math.sin(a)*.8,z+.03),(rng.normal(0,.12),rng.normal(0,.12),rng.random()*6.3),rng.uniform(.5,1.15))
    for p in P: p.location=(0,0,-900); p.hide_render=True
class Strip:
    """part of the cloth: its own render object, with the best rigid pose for the current shape"""
    def __init__(s,o,rest): s.o=o; s.rest=rest; s.co=rest; s.name=o.name
    def pose(s):
        A=s.rest; B=s.co; ca,cb=A.mean(0),B.mean(0); U,_,Vt=np.linalg.svd((A-ca).T@(B-cb)); d=np.sign(np.linalg.det(Vt.T@U.T)); R=Vt.T@np.diag([1,1,d])@U.T; T=np.eye(4); T[:3,:3]=R; T[:3,3]=cb-R@ca; M=np.array(s.o.matrix_world); return (M@T)[:3]
class Flag:
    """Swedish table flag; .set(phase) waves it. ids: strips the frame engine can follow one by one"""
    NX,NY,N=96,60,12
    def __init__(s,loc,sc=2.6,rz=0,phase=0,wood=True,amp=.55,parent=None):
        a=props.flag('flag',t=phase,amp=amp,wood=wood); r=a if not isinstance(a,(tuple,list)) else a[0]
        while r.parent: r=r.parent
        s.root=r; r.location=loc; r.scale=(sc,)*3; r.rotation_euler=(0,0,rz); r.parent=parent; s.amp=amp; c=[q for q in allkids(r) if q.type=='MESH' and len(q.data.vertices)==(s.NX+1)*(s.NY+1)][0]; s.S=[]; k=s.NX//s.N; mods=[(m.type,getattr(m,'thickness',0)) for m in c.modifiers]; X=s.shape(phase)
        for n in range(s.N):
            i0=n*k; w=k+1; V=X[:,i0:i0+w].reshape(-1,3); F=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(s.NY) for i in range(k)]; uv=[((i0+i+a)/s.NX,(j+b)/s.NY) for j in range(s.NY) for i in range(k) for a,b in((0,0),(1,0),(1,1),(0,1))]
            o=mesh_obj(f'flagstrip{n}',V.tolist(),F,c.material_slots[0].material,True,uv); o.parent=c.parent; o.matrix_basis=c.matrix_basis.copy(); s.S.append(Strip(o,V.copy())); 
        D.objects.remove(c); s.k=k; s.set(phase)
    def shape(s,t,w=9.0,h=5.6,seed=0):
        i,j=np.meshgrid(np.arange(s.NX+1),np.arange(s.NY+1)); u,v=i/s.NX,j/s.NY; k=u**.8; ph=u*7.4+v*.9-t; y=s.amp*k*(np.sin(ph)+.35*np.sin(ph*1.9+v*2.2+seed)); x=u*w-(.10*w)*k*k*.6; z=(v-.5)*h-(.075*h)*u*u-(.03*h)*np.sin(ph*.8)*u; return np.stack([x,y,z],-1).astype(np.float32)
    def set(s,t):
        X=s.shape(t); G=np.gradient(X,axis=1); H=np.gradient(X,axis=0); Nn=np.cross(G,H); Nn/=np.linalg.norm(Nn,axis=2,keepdims=True)
        for n,q in enumerate(s.S):
            V=X[:,n*s.k:n*s.k+s.k+1].reshape(-1,3); q.co=V.copy(); me=q.o.data; me.vertices.foreach_set('co',V.ravel()); me.update(); me.normals_split_custom_set_from_vertices(Nn[:,n*s.k:n*s.k+s.k+1].reshape(-1,3).tolist())
    @property
    def ids(s): return s.S
def spinblur(E,axis=0,turn=2*pi):
    """a wheel that spins too fast to see: Cycles blurs it over one full turn, so every rendered frame shows the same smooth disc. E: empty that holds the wheel"""
    s=C.scene; s.render.use_motion_blur=True; s.render.motion_blur_shutter=1.0; s.render.motion_blur_position='CENTER'
    for f,k in((0,-1),(1,0),(2,1)):
        r=[0,0,0]; r[axis]=k*turn; E.rotation_euler=r; E.keyframe_insert('rotation_euler',frame=f)
    ac=E.animation_data.action; cv=ac.fcurves if hasattr(ac,'fcurves') else [c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
    for c in cv:
        for k in c.keyframe_points: k.interpolation='LINEAR'
    for o in allkids(E): o.cycles.use_motion_blur=True; o.cycles.motion_steps=7
    s.frame_set(1)
def lerpc(a,b,u): return {k:(tuple(x+(y-x)*u for x,y in zip(a[k],b.get(k,a[k]))) if isinstance(a[k],tuple) else a[k]+(b.get(k,a[k])-a[k])*u) for k in a}
def move(a,b,ease=.35): 
    """camera move from a to b, mostly linear with soft ends"""
    return lambda u: lerpc(a,b,u*(1-ease)+ease*u*u*(3-2*u))
def path3(a,m,b):
    f=lambda u: lerpc(lerpc(a,m,u),lerpc(m,b,u),u); return f
def running_chain(parent,L,h,y,name='rc'):
    """a chain at full speed: streaked metal band instead of single links"""
    from saw import chain_path
    P,d=chain_path(L,h); n=len(P); T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.maximum(np.hypot(*T.T),1e-9)[:,None]; N=np.stack([-T[:,1],T[:,0]],1)
    def mat(nm,alpha,col,rough):
        m,t,b=pmat(name+nm,col,rough,1.0); tc=t.add('ShaderNodeTexCoord'); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':tc.outputs['UV']}); no=t.add('ShaderNodeTexNoise',inp={'Vector':t.add('ShaderNodeCombineXYZ',inp={'X':_math(t,'MULTIPLY',sx.outputs[0],3.0),'Y':_math(t,'MULTIPLY',sx.outputs[1],26.0)}).outputs[0],'Scale':1.0,'Detail':3.0}).outputs['Fac']; t.link(_map(t,no,.32,.68,alpha*.55,min(1,alpha*1.35)),b.inputs['Alpha']); t.link(_mix(t,_map(t,no,.3,.7,0,1),tuple(c*.45 for c in col),col),b.inputs['Base Color']); return m
    out=[]
    for nm,a,b,w,al,col in(('in',-.42,.34,.42,.92,(.30,.30,.31)),('cut',.34,1.02,.34,.30,(.50,.50,.52))):
        for yy in ((-w,w) if nm=='in' else (-w*.8,w*.8)):
            V=[];F=[];uv=[]
            for i in range(n): p0=P[i]+N[i]*a; p1=P[i]+N[i]*b; V+=[(p0[0],y+yy,p0[1]),(p1[0],y+yy,p1[1])]
            for i in range(n): j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1)); uv+=[(d[i],0),(d[i+1],0),(d[i+1],1),(d[i],1)]
            out.append(mesh_obj(name+nm,V,F,mat(nm,al,col,.28),True,uv))
        V=[];F=[];uv=[]
        for i in range(n): p1=P[i]+N[i]*b; V+=[(p1[0],y-w,p1[1]),(p1[0],y+w,p1[1])]
        for i in range(n): j=(i+1)%n; F.append((2*i,2*i+1,2*j+1,2*j)); uv+=[(d[i],0),(d[i],1),(d[i+1],1),(d[i+1],0)]
        out.append(mesh_obj(name+nm+'t',V,F,mat(nm,al,col,.28),True,uv))
    for o in out: o.parent=parent; o['nodepth']=0
    return out
import garden
def floor_height(x,y,seed=0,a=1.0): return a*(3.2*noise.noise(Vector((x*.012,y*.012,seed)))+1.3*noise.noise(Vector((x*.045,y*.045,seed+5)))+.45*noise.noise(Vector((x*.16,y*.16,seed+9))))
def forest(cam,look_,seed=1,clear=None,half=26,far=900,n=(5200,1500,2600),trunkn=15,shrubs=26,trunk_gap=.10):
    """mossy forest floor filled only where this camera looks. cam, look_: (x,y) of camera and target. n = moss tufts, grass clumps, litter"""
    rng=np.random.default_rng(seed); ax=math.atan2(look_[1]-cam[1],look_[0]-cam[0]); h2=math.radians(half); H=lambda x,y: floor_height(x,y,seed); ok=lambda x,y: not(clear and clear(x,y))
    def pick(k,r0,r1,p=1.0,h=1.0):
        out=[]
        while len(out)<k:
            r=r0+(r1-r0)*rng.random()**p; d=rng.uniform(-h2,h2)*h; x,y=cam[0]+r*math.cos(ax+d),cam[1]+r*math.sin(ax+d)
            if ok(x,y): out.append((x,y))
        return out
    nr,na=170,110; V=[];F=[]
    for j in range(nr+1):
        r=12+(far+300)*(j/nr)**2.0
        for i in range(na+1): d=(i/na*2-1)*h2*1.7; x,y=cam[0]+r*math.cos(ax+d),cam[1]+r*math.sin(ax+d); V.append((x,y,H(x,y)))
    for j in range(nr):
        for i in range(na): a=j*(na+1)+i; F.append((a,a+1,a+na+2,a+na+1))
    def moss():
        m,t,b=pmat('moss',(.05,.06,.02),1.0,Specular_IOR_Level=.15); v=_coord(t); n1=_noise(t,v,.035,8,.65); n2=_noise(t,v,.45,8,.78); n3=_noise(t,v,2.4,7,.75); c=_mix(t,_map(t,n1,.42,.58,0,1),(.050,.024,.011),(.036,.050,.006)); c=_mix(t,_map(t,n2,.42,.66,0,.85),c,(.070,.078,.010)); c=_mix(t,_map(t,n3,.42,.68,0,.8),c,(.012,.008,.004)); t.link(c,b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',n2,_math(t,'MULTIPLY',n3,.7)),2.2); return m
    mesh_obj('floor',V,F,cached('moss',moss),True)
    ms=garden.leafmat('mosst',(.040,.075,.006),(.105,.145,.012),.45,.7); P2=[garden.clump(f'ms{i}',90,4.2,2.3,.20,ms,seed+40+i,.8) for i in range(5)]; pts=[(x,y,H(x,y)-.3) for x,y in pick(n[0],30,520,1.5) if noise.noise(Vector((x*.03,y*.03,seed+8)))>-.28]; garden.scatter(P2,pts,(.8,1.7),seed+2,tilt=.12)
    g=garden.leafmat('fgrass',(.040,.090,.010),(.12,.155,.025),.5,.45,(.27,.27,.06),9); P=[garden.clump(f'fg{i}',18,3.4,rng.uniform(7,14),.28,g,seed+20+i,.55) for i in range(5)]; garden.scatter(P,[(x,y,H(x,y)-.2) for x,y in pick(n[1],40,700,1.4) if noise.noise(Vector((x*.02,y*.02,seed+3)))>-.02],(.6,1.3),seed+1,tilt=.14)
    lv=garden.leafmat('dleaf',(.20,.070,.014),(.34,.17,.038),.35,.6); Q=[]
    for k in range(4):
        q=9; V=[];F=[]; cu=rng.uniform(.3,.9)
        for i in range(q+1): u=i/q; w=1.25*math.sin(pi*u**.8)**.8*(1+.18*math.sin(u*18)); z=cu*(u-.5)**2*3; V+=[((u-.5)*4.2,-w,z+.35*abs(w)),((u-.5)*4.2,0,z),((u-.5)*4.2,w,z+.35*abs(w))]
        for i in range(q): F+=[(3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4)]
        Q.append(mesh_obj('dlf',V,F,lv,True))
    garden.scatter(Q,[(x,y,H(x,y)+.5) for x,y in pick(n[2]//3,34,420,1.6)],(.5,1.1),seed+5,tilt=.45); nd=pmat('needle',(.19,.085,.028),.8)[0]; N=[]
    for k in range(3):
        parts=[tube('nd',[(0,0,0),(rng.uniform(-3,3),rng.uniform(-3,3),rng.uniform(.0,.5)),(rng.uniform(-5,5),rng.uniform(-5,5),.1)],.06,nd,res=1,smooth_n=3) for _ in range(9)]; N.append(join(parts,f'nds{k}'))
    garden.scatter(N,[(x,y,H(x,y)+.35) for x,y in pick(n[2],34,420,1.6)],(.7,1.4),seed+15,tilt=.1); tw=pmat('twig',(.075,.045,.030),.85)[0]; T=[tube(f'tw{k}',[(-9,0,0),(-3,rng.uniform(-1,1),.5),(3,rng.uniform(-1.5,1.5),.3),(9,rng.uniform(-1,1),.2)],.28,tw,res=3,radii=[1.2,1,.8,.4]) for k in range(3)]; garden.scatter(T,[(x,y,H(x,y)+.5) for x,y in pick(110,40,420,1.4)],(.5,1.5),seed+6,tilt=.06)
    # blueberry shrubs and ferns behind the subject
    bb=bush('blueb',24,2300,seed+4,(.030,.075,.010),(.105,.165,.020),2.5); garden.scatter([bb],[(x,y,H(x,y)-6) for x,y in pick(shrubs,230,far,1.0,1.2)],(.55,1.5),seed+7,tilt=.1); fm=garden.leafmat('fern',(.040,.115,.012),(.095,.19,.022),.55,.4); V=[];F=[]
    for k in range(9):
        a=2*pi*k/9+rng.uniform(-.2,.2); L=rng.uniform(26,40)
        for i in range(30):
            u=(i+1)/31; r=L*u*.86; z=L*(.95*u-.78*u*u); w=L*.28*math.sin(pi*min(1,u*.86+.14))**.8*(1-u*.55)
            for s in(-1,1):
                c=Vector((r*math.cos(a),r*math.sin(a),z)); sd=Vector((-math.sin(a),math.cos(a),0))*s; f=Vector((math.cos(a),math.sin(a),-.2)); b=len(V); tip=c+sd*w+f*w*.35+Vector((0,0,-.16*w)); V+=[tuple(c-f*L*.011),tuple(c+f*L*.014),tuple(c+(tip-c)*.55+f*L*.010),tuple(tip),tuple(c+(tip-c)*.55-f*L*.010)]; F.append((b,b+1,b+2,b+3,b+4))
    fern=mesh_obj('fernm',V,F,fm,True); garden.scatter([fern],[(x,y,H(x,y)) for x,y in pick(24,170,620,1.2,1.1)],(.7,1.4),seed+3,tilt=.1)
    L=garden.log(14,620,'TRUNK',False); L.rotation_euler=(pi/2,0,0); L.location=(0,0,-1e4); got=[]
    tries=0
    while len(got)<trunkn and tries<900:
        tries+=1
        r=rng.uniform(330,far+250); d=rng.uniform(-h2,h2)*1.05; x,y=cam[0]+r*math.cos(ax+d),cam[1]+r*math.sin(ax+d); s=rng.uniform(.65,1.45)
        if all(abs(d-d1)>trunk_gap*(.6 if abs(r-r1)>200 else 1) for d1,r1 in got): got.append((d,r)); q=duptree(L); q.location=(x,y,-8); q.rotation_euler=(pi/2+rng.normal(0,.035),rng.normal(0,.035),rng.random()*0); q.rotation_euler.rotate_axis('Y',0); q.scale=(s,s,1.0)
    return H
def bush(name='bush',R=30,n=2600,seed=1,c1=(.035,.10,.012),c2=(.085,.17,.025),leaf=2.6):
    rng=np.random.default_rng(seed); m=garden.leafmat(name+'m',c1,c2,.45,.4); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.abs(d[:,2]); r=R*(.72+.28*rng.random(n))*(1+.18*np.sin(d[:,0]*7+seed)*np.sin(d[:,1]*6)*1.0); V=[];F=[]
    for i in range(n):
        c=Vector(d[i]*r[i]); a=(Vector(d[i])+Vector(rng.normal(0,.6,3))).normalized(); s=a.cross(Vector((0,0,1))).normalized(); L=leaf*rng.uniform(.7,1.3); f=a.cross(s); b=len(V); V+=[tuple(c-f*L*.6),tuple(c+s*L*.32),tuple(c+f*L*.6+a*L*.15),tuple(c-s*L*.32)]; F.append((b,b+1,b+2,b+3))
    return mesh_obj(name,V,F,m,True)
def cottage(loc=(0,0,0),w=620,h=250,d=300):
    """Swedish red wooden house with white trim, front wall facing -Y"""
    P=empty('HOUSE',loc); red=paint('falu',(.215,.022,.014),.82,0,var=.1,scale=.05,grain=.4,grain_s=.5); wh=paint('hwh',(.80,.79,.75),.45,.2); gl=paint('hgl',(.02,.028,.035),.03,1.0,.02,.02); st=paint('hst',(.20,.19,.18),.9,0,scale=.05); rf=paint('hrf',(.055,.040,.036),.7,.1); par(P,box('hw',(w,d,h),(0,d/2,h/2+30),red,.5),box('hb',(w+8,d+8,34),(0,d/2,14),st,1.5))
    for i in range(int(w/15)): par(P,box('hbt',(3.6,2.4,h),(-w/2+8+i*15,-1.0,h/2+30),red,.4))
    for x in(-w/2,w/2): par(P,box('hc',(17,5,h),(x,-2.0,h/2+30),wh,.5))
    par(P,box('hcor',(w+40,34,14),(0,-10,h+34),wh,1.0),box('hro',(w+70,d+90,8),(0,d/2-10,h+62),rf,1,rot=(.42,0,0)))
    for x in(-w*.27,w*.02,w*.30):
        z=165; par(P,box('hwg',(80,2,104),(x,-2.2,z),gl,.2)); [par(P,box('hwf',s,(x+a,-4.6,z+b),wh,.4)) for s,a,b in (((96,6,9),0,56),((104,9,8),0,-57),((9,6,118),-44,0),((9,6,118),44,0),((5,5,104),0,0),((80,5,4),0,18))]; b1=box('flb',(88,16,14),(x,-13,z-72),wh,.6); par(P,b1); q=bush(f'fl{int(x)}',9,420,3,(.42,.03,.05),(.62,.10,.12),2.2); q.scale=(4.6,1,1); q.location=(x,-13,z-66); q.parent=P
    return P
def teacup(loc=(0,0,0)):
    """porcelain cup with gold rim, tea and saucer; tea surface at z=3.94 above loc"""
    P=empty('TEA',loc); go=gold('goldc',rough=.12); po=cached('porc',lambda: pmat('porc',(.84,.81,.75),.14,Coat_Weight=.7,Coat_Roughness=.04,Subsurface_Weight=.08)[0]); out=spline([(.0001,.35),(1.55,.35),(1.62,.12),(1.75,.12),(1.80,.42),(2.75,1.25),(3.45,2.6),(3.72,3.95),(3.80,4.25)],9); inn=spline([(3.72,4.30),(3.60,3.95),(3.32,2.65),(2.65,1.42),(1.6,.72),(.0001,.62)],9)
    tea=cached('teav',lambda: pmat('teav',(.40,.105,.014),.02,0,Transmission_Weight=.75,IOR=1.33,Coat_Weight=.3)[0]); S=[lathe('cup',out+inn,160,po),lathe('rim',[(3.765+.066*math.cos(a),4.28+.066*math.sin(a)) for a in np.linspace(0,2*pi,18)[:-1]],160,go,close=True),lathe('band',[(r+.012,z) for r,z in out if 3.0<z<3.28] or [(3.55,3.0),(3.6,3.25)],160,go),lathe('teal',[(.0001,3.62),(3.40,3.62),(3.50,3.64),(3.56,3.70)],120,tea)]
    for q in S: shade(q,50); q.location=(0,0,.32); q.parent=P
    S2=[lathe('saucer',spline([(.0001,.16),(1.9,.16),(2.1,.10),(2.3,.16),(3.95,.52),(5.05,.98),(5.25,1.02),(5.22,1.12),(3.95,.68),(2.3,.32),(.0001,.30)],8),160,po),lathe('srim',[(5.23+.055*math.cos(a),1.07+.055*math.sin(a)) for a in np.linspace(0,2*pi,16)[:-1]],160,go,close=True),lathe('sband',[(4.35,.795),(4.55,.875),(4.55,.885),(4.35,.805)],160,go,close=True)]
    for q in S2: shade(q,50); q.parent=P
    h=tube('hd',[(3.52,0,3.75),(4.35,0,4.02),(5.25,0,3.55),(5.35,0,2.55),(4.5,0,1.75),(3.25,0,1.62),(2.62,0,1.60)],.27,po,res=8,radii=[1.25,1,.95,.95,.95,1.05,1.3]); h.location=(0,0,.32); h.rotation_euler=(0,0,-.5); h.parent=P; return P
__all__=[n for n in list(globals()) if not n.startswith('__')]
