"""simplified red wooden church on self-propelled trailers. 10 units = 1 m"""
from kit import *
FR=rgb('#8c2318')
def shingletex():
    """tileable shingle rows: colour variation + height. 24 x 20 shingles"""
    S=2048; nx,ny=24,20; rng=np.random.default_rng(5); col=np.zeros((S,S),np.float32); h=np.zeros((S,S),np.float32); hue=np.zeros((S,S),np.float32); g=lambda s,sg: cv2.GaussianBlur(np.random.default_rng(s).normal(0,1,(S,S)).astype(np.float32),(0,0),sg,borderType=cv2.BORDER_WRAP) if False else cv2.GaussianBlur(np.tile(np.random.default_rng(s).normal(0,1,(S//2,S//2)).astype(np.float32),(2,2)),(0,0),sg)
    for j in range(ny):
        y0,y1=int(j*S/ny),int((j+1)*S/ny); off=rng.uniform(0,1)
        w=rng.uniform(.75,1.25,nx); w=np.cumsum(w)/w.sum(); e=np.r_[0,w]
        for i in range(nx):
            a,b=int((e[i]+off/nx)*S),int((e[i+1]+off/nx)*S); xs=np.arange(a,b)%S; c=rng.uniform(.62,1.18); dy=int(rng.integers(-3,5)); yy_=np.arange(y0,y1+0); v=np.linspace(0,1,y1-y0)
            col[np.ix_(yy_,xs)]=c; h[np.ix_(yy_,xs)]=(.35+.55*v)[:,None]*rng.uniform(.9,1.08); hue[np.ix_(yy_,xs)]=rng.uniform(-1,1); n=len(xs); ed=np.minimum(np.arange(n),n-1-np.arange(n)); gap=np.clip((3.2-ed)/2.0,0,1); h[np.ix_(yy_,xs)]-=gap[None]*.55; col[np.ix_(yy_,xs)]*=(1-.62*gap)[None]
        sh=np.exp(-np.arange(0,26)/7.5); q=np.arange(y0,y0+26)%S; col[q]*=(1-.66*sh)[:,None]; h[q]-=(sh*.18)[:,None]
    gr=cv2.resize(np.random.default_rng(3).normal(0,1,(64,S//2)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC); col*=1+.075*gr+.10*g(7,34)*34*.9*.3; h+=.035*gr; cv2.imwrite(TX+'shingle_c.png',(np.clip(col*.62,0,1)*255).astype(np.uint8)); cv2.imwrite(TX+'shingle_h.png',(np.clip(h,0,1)*65535).astype(np.uint16)); cv2.imwrite(TX+'shingle_v.png',(np.clip(hue*.5+.5,0,1)*255).astype(np.uint8))
def shmat(name,c0,c1,rough=.8,scale=1/40,bump=.5,wx=.35):
    """shingles; uv in units, one tile = 1/scale units"""
    def f():
        m,t,b=pmat(name,rough=rough,Specular_IOR_Level=.25); uv=_coord(t,(scale,scale,1),'UV'); I=lambda p: t.add('ShaderNodeTexImage',image=img(TX+p,'Non-Color'),interpolation='Cubic',extension='REPEAT',inp={'Vector':uv}).outputs['Color']; v=_coord(t)
        k=I('shingle_c.png'); c=_mix(t,I('shingle_v.png'),c0,c1); c=_mix(t,1.0,c,k,'MULTIPLY'); c=_mix(t,1.0,c,(2.1,2.1,2.1),'MULTIPLY'); c=_mix(t,_map(t,_noise(t,v,.022,8,.7),.45,.72,0,wx),c,tuple(x*.38+.012 for x in c0)); t.link(c,b.inputs['Base Color']); _bump(t,b,I('shingle_h.png'),bump); return m
    return cached(name,f)
def face(V,mat,name='f',thick=0):
    """planar polygon with uv in units: u horizontal, v up the slope"""
    P=[Vector(p) for p in V]; n=(P[1]-P[0]).cross(P[2]-P[0]).normalized(); u=Vector((0,0,1)).cross(n); u=u.normalized() if u.length>.02 else Vector((1,0,0)); v=n.cross(u); uv=[(p.dot(u),p.dot(v)) for p in P]; o=mesh_obj(name,[tuple(p) for p in P],[tuple(range(len(P)))],mat,False,uv)
    if thick: add_mod(o,'SOLIDIFY',thickness=thick,offset=-1)
    return o
def beam(a,b,w,h,mat,name='bm',up=(0,0,1),bev=.15):
    a,b=Vector(a),Vector(b); d=b-a; o=box(name,(d.length,w,h),(0,0,0),mat,bev,2); x=d.normalized(); y=Vector(up).cross(x); y=y.normalized() if y.length>1e-3 else Vector((0,1,0)); z=x.cross(y); o.matrix_basis=Matrix.Translation((a+b)/2)@Matrix((x,y,z)).transposed().to_4x4(); return o
def window(P,c,w,h,nx,ny,rot,fr,gl,arch=0,bar=.55,frame=2.2,depth=1.6):
    """paned window centred at c, facing -Y before rot (about Z)"""
    Q=empty('W',c,P); Q.rotation_euler=(0,0,rot); par(Q,box('gl',(w,.3,h),(0,.2,0),gl,0))
    if arch: par(Q,face([(-w/2,.05,h/2),(w/2,.05,h/2),(0,.05,h/2+arch)],gl,'gla'))
    for i in range(nx+1): x=-w/2+w*i/nx; big=i in(0,nx); hh=h+(arch*(1-abs(x)/(w/2)) if arch and not big else 0); par(Q,box('mu',(frame if big else bar,depth if big else depth*.6,hh+(frame if big else 0)),(x,-.3,(hh-h)/2),fr,.12,2))
    for j in range(ny+1): z=-h/2+h*j/ny; big=j in(0,ny) and not(arch and j==ny); par(Q,box('mv',(w+(frame-.08 if big else 0),depth+.10 if big else depth*.6-.06,frame if big else bar),(0,-.3,z),fr,.12,2))   # a little deeper than the uprights: faces in one plane turn black where they cross
    if arch:
        for s in(-1,1): par(Q,beam((s*(w/2+.2),-.3,h/2),(0,-.3,h/2+arch+.6),depth,frame,fr))
        for j in range(1,3): z=h/2+arch*j/3; ww=w*(1-j/3); par(Q,box('mv',(ww,depth*.6,bar),(0,-.3,z),fr,.1,2))
    return Q
def church(glow_=0.0,statues=True):
    """footprint about 380 x 360, 330 tall, bottom at z=0. front gable towards -Y"""
    P=empty('CHURCH'); red=shmat('shred',(.285,.026,.016),(.205,.015,.011)); roof=shmat('shroof',(.075,.052,.045),(.045,.034,.032),.7,1/44,.45,.5); tr=paint('chtrim',(.035,.022,.018),.55,.2,.1,.1,.12); fr=paint('chfr',(.80,.76,.66),.45,.25,.1,.1,.1); gl=cached('chgl',lambda: pmat('chgl',(.012,.014,.018),.05,0,Coat_Weight=1.0,Emission_Color=(1,.52,.19,1),Emission_Strength=glow_)[0]); go=gold('chgo',rough=.2); A=lambda *o: par(P,*o)
    a,b=168,158; H0=36
    # base walls with corner posts and slanted buttresses
    for s,(p,q) in enumerate((((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b)))): A(face([(*p,0),(*q,0),(*q,H0),(*p,H0)],red,'wall'))
    A(box('sill',(2*a+6,2*b+6,4),(0,0,1),tr,.4))
    for (dx,dy,n) in ((0,-1,1),(1,0,0),(0,1,1),(-1,0,0)):
        for k in range(-3,4):
            if abs(k)<2: continue
            u=k*(a if n else b)*.31; c=(u,dy*b) if n else (dx*a,u); o=(dx*24,dy*24); A(beam((c[0]+o[0],c[1]+o[1],.5),(c[0]+dx*5,c[1]+dy*5,H0+14),5.5,5.5,tr))
    def skirt(x0,y0,z0,x1,y1,z1,m,t=3.0): 
        for V in ([(-x0,-y0,z0),(x0,-y0,z0),(x1,-y1,z1),(-x1,-y1,z1)],[(x0,-y0,z0),(x0,y0,z0),(x1,y1,z1),(x1,-y1,z1)],[(x0,y0,z0),(-x0,y0,z0),(-x1,y1,z1),(x1,y1,z1)],[(-x0,y0,z0),(-x0,-y0,z0),(-x1,-y1,z1),(-x1,y1,z1)]): A(face(V,m,'roof',t))
        for V in (((-x0,-y0),(x0,-y0)),((x0,-y0),(x0,y0)),((x0,y0),(-x0,y0)),((-x0,y0),(-x0,-y0))): A(beam((*V[0],z0-1.6),(*V[1],z0-1.6),3.0,4.2,tr))
        for sx in(-1,1):
            for sy in(-1,1): A(beam((sx*x0,sy*y0,z0+.6),(sx*x1,sy*y1,z1+.6),3.6,2.4,tr))
    skirt(186,176,H0-3,112,104,112,roof); skirt(118,110,111,42,64,238,roof)
    # gables on the four sides, lower and upper ring
    def gable(ang,dist,hw,z0,ze,za,back,win,over=9):
        G=empty('G',(0,0,0),P); G.rotation_euler=(0,0,ang); d=-dist; par(G,face([(-hw,d,z0),(hw,d,z0),(hw,d,ze),(0,d,za),(-hw,d,ze)],red,'gw')); sl=(za-ze)/hw; e=hw+over; ez=ze-over*sl
        for s in(-1,1):
            V=[(s*e,d-over*.8,ez),(0,d-over*.8,za+2),(0,back,za+2),(s*e,back,ez)]; V=V if s<0 else V[::-1]; par(G,face(V[::-1],roof,'gr',3.0)); par(G,beam((s*e,d-over*.8-.4,ez-1.2),(0,d-over*.8-.4,za+1.2),2.6,5.4,tr)); par(G,beam((s*e,d-over*.8-1.9,ez+.4),(0,d-over*.8-1.9,za+2.8),1.2,1.5,fr)); par(G,face([(s*hw,d,z0),(s*hw,back,z0),(s*hw,back,ze),(s*hw,d,ze)][::(1 if s>0 else -1)],red,'gs')); par(G,box('gp',(4.4,4.4,ze-z0),(s*hw,d,(z0+ze)/2),tr,.4))
        w,h,nx,ny,cz,ar=win; window(G,(0,d-.6,cz),w,h,nx,ny,0,fr,gl,ar)
        if za>140 and hw>50:
            for s in(-1,1): par(G,beam((s*hw*.62,d-1.5,z0+2),(s*hw*.62,d-1.5,ze+(za-ze)*.34),2.6,2.6,tr))
        return G
    for i,ang in enumerate((0,pi/2,pi,-pi/2)):
        dd=(b if i%2==0 else a)+7; G=gable(ang,dd,62,0,84,150,-70,(62,58,8,7,54,30)); dd2=(110 if i%2==0 else 118)-8
        gable(ang,dd2,27,118,158,186,-40,(28,24,4,4,146,12),6)
        for s in(-1,1):
            for k in(0,1): window(G,(s*(86+k*34),-dd+6.2,19),20,20,3,3,0,fr,gl,0,.5,1.8)
    # door in the front gable
    par(P,box('door',(26,2.4,20),(0,-b-8.2,10.5),paint('chdoor',(.20,.10,.045),.5,.3),.4)); [par(P,box('dp',(1.2,2.0,19),(x,-b-9.8,10.5),tr,.2)) for x in(-13,0,13)]
    # lantern with its band of windows and the ridge roof
    x1,y1=42,64; z0,z1=236,284
    for V in ([(-x1,-y1),(x1,-y1)],[(x1,-y1),(x1,y1)],[(x1,y1),(-x1,y1)],[(-x1,y1),(-x1,-y1)]): A(face([(*V[0],z0),(*V[1],z0),(*V[1],z1),(*V[0],z1)],red,'lw'))
    for s in(-1,1): 
        A(face([(-x1*s,-y1*-s,z1),(x1*s,-y1*-s,z1),(0,-y1*-s,z1+44)][::(1 if s<0 else 1)],red,'lg'))
        for k in range(4): window(P,(s*(x1+.6),-48+k*32,262),24,26,4,4,s*pi/2,fr,gl,0,.5,1.8)
        for k in(-1,1): window(P,(k*20,s*(y1+.6),262),24,26,4,4,0 if s<0 else pi,fr,gl,0,.5,1.8)
        V=[(s*54,-y1-12,z1-13),(0,-y1-12,z1+47),(0,y1+12,z1+47),(s*54,y1+12,z1-13)]; A(face(V if s<0 else V[::-1],roof,'lr',3.0))
        for e in(-1,1): A(beam((s*54,e*(y1+12.6),z1-14),(0,e*(y1+12.6),z1+46),2.6,5.0,tr)); A(beam((s*54,e*(y1+14.2),z1-12.4),(0,e*(y1+14.2),z1+47.6),1.2,1.4,fr))
    A(beam((0,-y1-14,z1+48.5),(0,y1+14,z1+48.5),4.4,3.2,tr))
    for e in(-1,0,1): A(turn('fin',[(0,0),(3.4 if e==0 else 1.6,0),(2.6 if e==0 else 1.2,6),(1.2,12),(.7,20 if e==0 else 15),(0,22 if e==0 else 17)],(0,e*(y1+10),z1+49),mat=go if e==0 else tr,seg=24,smooth_n=4)); 
    A(turn('ball',[(2.6*math.sin(t),-2.6*math.cos(t)) for t in np.linspace(0,pi,13)],(0,0,z1+73),mat=go,seg=24)); A(box('cr1',(1.0,1.0,12),(0,0,z1+81),go,.15),box('cr2',(7,1.0,1.0),(0,0,z1+83),go,.15))
    if statues:   # gilded figures along the lower eaves, seen only as small glints
        for i,ang in enumerate((0,pi/2,pi,-pi/2)):
            G=empty('S',(0,0,0),P); G.rotation_euler=(0,0,ang); dd=(176 if i%2==0 else 186)-7
            for x in(-104,104): par(G,turn('st',[(0,0),(2.6,0),(2.2,4),(1.6,9),(2.3,13),(2.5,16.5),(1.2,18.4),(1.0,19),(1.5,20.4),(1.5,21.8),(.8,23.2),(0,23.4)],(x,-dd,H0+4),mat=go,seg=20,smooth_n=3))
    return P
WR=4.3
def wheelp(name='SW',hi=False):
    """trailer wheel, axis along X, radius 4.3 (43 cm)"""
    P=empty(name); rb=rubber('swrb',(.020,.019,.018),.75,.8,dust=.55); rim=paint('swrim',(.42,.05,.03),.42,.3,.12,.15,.3,dust=.5); s=72 if hi else 26; par(P,turn('ty',[(2.3,-1.35),(3.6,-1.45),(4.05,-1.32),(4.27,-1.0),(4.3,-.5),(4.3,.5),(4.27,1.0),(4.05,1.32),(3.6,1.45),(2.3,1.35)],axis='X',mat=rb,seg=s,deg=30)); par(P,turn('rm',[(0,-.5),(1.0,-.6),(1.7,-.35),(2.0,-1.0),(2.42,-1.3),(2.42,1.3),(2.0,1.0),(1.7,.35),(1.0,.6),(0,.5)],axis='X',mat=rim,seg=s,deg=35))
    if hi:
        for i in range(8): a=2*pi*i/8; [par(P,cyl('nut',.20,.30,(sd*.72,1.32*math.cos(a),1.32*math.sin(a)),'X',steel('swst'),.04,6)) for sd in(-1,1)]
        lug=box('lugw',(.55,.30,.16),(0,0,0),rb,.04)
        for i in range(56):
            a=2*pi*i/56
            for k,x in enumerate((-.86,-.29,.29,.86)): dup(lug,(x,4.34*math.sin(a+.056*(k%2)),4.34*math.cos(a+.056*(k%2))),(-(a+.056*(k%2)),0,.32*(1 if k<2 else -1)),parent=P)
        D.objects.remove(lug)
    os=[c for c in P.children]; j=join(os,'swheel'); j.parent=P; return P
def trailer(n=28,sp=13.6,hi=False,spin=False):
    """one train of n axle lines (4 wheels each) running along Y, centred, deck top at z=15.5. returns parent, wheels"""
    P=empty('TRAILER'); yel=paint('tryel',(.60,.30,.012),.38,.4,.12,.15,.4,wear=(.35,.34,.33),dust=.4,dustc=(.42,.36,.29)); dk=paint('trdk',(.035,.036,.040),.5,.2,.12,.15,.4,dust=.5,dustc=(.40,.34,.28)); L=n*sp; par(P,box('deck',(27,L+6,4.6),(0,0,13.2),yel,.5)); par(P,box('deck2',(18,L+2,3.6),(0,0,9.6),dk,.4)); W=[]; w0=wheelp('SW0',hi); [par(P,box('rib',(27.6,.8,4.9),(0,-L/2+sp*i,13.2),yel,.15)) for i in range(n+1)]
    for i in range(n):
        y=-L/2+sp*(i+.5)
        for s in(-1,1):
            par(P,box('sus',(3.0,4.6,5.2),(s*8.6,y,7.4),dk,.4)); par(P,cyl('ax',.9,9.4,(s*8.6,y,WR),'X',dk,.1,16))
            for k in(-1,1):
                q=dup_tree(w0) if (hi or spin) else dup_tree(w0); q.location=(s*8.6+k*2.75,y,WR); q.parent=P; q.rotation_euler=(i*1.7+k,0,0); W.append(q)
    for o in kids(w0): o.hide_render=True
    w0.location=(0,0,-1e4); pk=box('pack',(26,20,16),(0,-L/2-15,16),yel,1.6,4); par(P,pk); par(P,box('grl',(20,.6,9),(0,-L/2-25.2,16),dk,.3)); [par(P,box('grs',(19,.5,.8),(0,-L/2-25.6,12.6+i*1.4),dk,.1)) for i in range(6)]; b=turn('bcn',[(0,0),(1.2,0),(1.2,2.0),(.8,2.7),(0,2.9)],(0,-L/2-15,24),mat=glow('bcn',(1,.45,.05),6),seg=20,smooth_n=3); b.lightgroup='amb'; par(P,b); return P,W
def kids(o):
    r=[o]
    for c in o.children: r+=kids(c)
    return r
def dup_tree(o,parent=None):
    q=D.objects.new(o.name,o.data); link(q); q.matrix_basis=o.matrix_basis.copy(); q.parent=parent; q.lightgroup=o.lightgroup
    for c in o.children:
        if not c.hide_render: dup_tree(c,q)
    return q
def convoy(glow_=0.0,hi=False,ch=True,spin=False):
    """church on two trailer trains. moves along -Y (front gable first). ground at z=0"""
    P=empty('CONVOY'); W=[]; stl=paint('frame',(.10,.11,.125),.45,.3,.1,.15,.2,dust=.4,dustc=(.40,.34,.28)); 
    for x in(-82,82): T,w=trailer(hi=hi,spin=spin); T.location=(x,0,0); T.parent=P; W+=w
    for y in np.linspace(-150,150,9): par(P,box('ibf',(330,7,1.2),(0,y,16.4),stl,.1),box('ibw',(330,1.0,8),(0,y,20.4),stl,.1),box('ibt',(330,7,1.2),(0,y,24.6),stl,.1))
    for x in(-150,-82,82,150): par(P,box('jbf',(8,330,1.4),(x,0,25.6),stl,.1))
    if ch: c=church(glow_); c.location=(0,0,26.4); c.parent=P
    return P,W
if __name__=='__main__':
    t0=time.time(); shingletex(); print('tex',round(time.time()-t0,1)); fresh(); hdri('sky_soft',.8,.6,cam=('sky_soft',1.0,.6)); P,W=convoy(); print('build',round(time.time()-t0,1),len(D.objects),'wheels',len(W)); box('gr',(6000,6000,2),(0,0,-1),pmat('gd',(.18,.15,.12),.9)[0],0); sun('sun',(.62,.55,-.42),7,(1,.80,.55),.6)
    look(R2+'test/ch1.jpg',(-430,-820,120),(0,0,150),40,scale=.42,spp=16,W=1300,H=1300); look(R2+'test/ch2.jpg',(-210,-420,20),(-60,-60,110),30,scale=.42,spp=16,W=1100,H=1300)
