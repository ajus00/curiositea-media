from kit import *
from gun import sup
from sew import decal_enamel
def flamecard(name,W,H,seed=0,strength=1.0,lg=None):
    """emissive, camera-facing sheet with a procedural flame; animate via object pass_index-free 'phase' value node"""
    m=D.materials.new(name); m.use_nodes=True; t=NT(m); t.n.clear(); tc=t.add('ShaderNodeTexCoord'); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':tc.outputs['Object']}); ph=t.add('ShaderNodeValue'); ph.name='phase'; ph.label='phase'
    u=_math(t,'DIVIDE',sx.outputs['X'],W/2); w=_math(t,'DIVIDE',sx.outputs['Z'],H)
    cb=t.add('ShaderNodeCombineXYZ',inp={'X':_math(t,'MULTIPLY',sx.outputs['X'],5.2/W),'Y':_math(t,'SUBTRACT',_math(t,'MULTIPLY',w,2.0),_math(t,'MULTIPLY',ph.outputs[0],2.3)),'Z':_math(t,'ADD',_math(t,'MULTIPLY',ph.outputs[0],.55),seed*7.3)})
    n=t.add('ShaderNodeTexNoise',inp={'Vector':cb.outputs[0],'Scale':1.0,'Detail':3.5,'Roughness':.52,'Distortion':.7}).outputs['Fac']
    d=_math(t,'ADD',_math(t,'MULTIPLY',_math(t,'SUBTRACT',n,.5),2.9),_math(t,'SUBTRACT',.92,_math(t,'MULTIPLY',w,1.55))); d=_math(t,'SUBTRACT',d,_math(t,'MULTIPLY',_math(t,'POWER',_math(t,'ABSOLUTE',u),3.0),1.3)); k=_map(t,d,.0,.75,0,1,True,True); k=_math(t,'MULTIPLY',k,_map(t,w,.0,.10,0,1))
    r=t.add('ShaderNodeValToRGB',inp={'Fac':k}); e=r.color_ramp.elements; e[0].position=0; e[0].color=(0,0,0,1); e[1].position=1; e[1].color=(1,.52,.13,1); x=e.new(.30); x.color=(.42,.035,.002,1); x=e.new(.62); x.color=(1,.20,.015,1)
    em=t.add('ShaderNodeEmission',inp={'Color':r.outputs[0]}); t.link(_math(t,'MULTIPLY',k,34*strength),em.inputs[1]); tr=t.add('ShaderNodeBsdfTransparent'); ad=t.add('ShaderNodeAddShader'); t.link(em.outputs[0],ad.inputs[0]); t.link(tr.outputs[0],ad.inputs[1]); o=t.add('ShaderNodeOutputMaterial'); t.link(ad.outputs[0],o.inputs[0])
    q=mesh_obj(name,[(-W/2,0,0),(W/2,0,0),(W/2,0,H),(-W/2,0,H)],[(0,1,2,3)],m); 
    if lg: q.lightgroup=lg
    return q,ph
def stove():
    """front towards -Y, 44 wide. returns parent, list of phase nodes"""
    P=empty('STOVE'); ir=castiron('stir',(.022,.021,.021),.44,.8,.010); pol=castiron('stpol',(.026,.025,.026),.26,.8,.004); ni=chrome('stni',rough=.17,color=(.66,.64,.60),stain=(.30,.22,.14),stain_amt=.03); O=[]; A=O.append
    A(box('bdy',(42,26,30),(0,2,23),ir,.5)); f=O[-1]
    fb=box('hole',(12.6,16,9.6),(-11.2,-8,25.4),bev=.6); O[0]=cut(f,fb); 
    A(box('top',(47,31,1.6),(0,1,39.4),pol,.6,4)); A(box('topl',(45,29,.9),(0,1,38.2),ir,.3)); A(box('plinth',(44.6,28.6,2.0),(0,2,8.2),ir,.6,4)); A(box('mid',(43.4,27.4,.9),(0,2,17.4),ir,.35))
    for x in(-11.5,11): A(cyl('ring',7.2,.35,(x,0,40.3),'Z',pol,.12,72)); A(cyl('ring2',4.6,.42,(x,0,40.4),'Z',ir,.12,60)); A(cyl('ring3',1.9,.48,(x,0,40.5),'Z',pol,.12,40))
    # rail
    A(cyl('rail',.62,46,(0,-17.6,37.0),'X',ni,.3,24)); [A(tube('rb',[(x,-14.4,37.4),(x,-16.4,37.6),(x,-17.6,37.0)],.42,ni)) for x in(-20,0,20)]; [A(sph(.95,(s*23,-17.6,37.0),ni)) for s in(-1,1)]
    # doors
    def door(x,z,w,h,orn,opening=None):
        hs=[rrect(*opening)] if opening else []; d=plate('door',rrect(w,h,1.0,6),1.1,.35,ir,holes=hs,loc=(x,-11.5,z)); A(d); A(plate('dfr',rrect(w-.9,h-.9,.8,6),.45,.2,pol,holes=[rrect(w-2.3,h-2.3,.6,6)],loc=(x,-12.1,z)))
        for s in(-1,1): A(cyl('hin',.62,1.9,(x-w/2-.4,-11.7,z+s*h*.33),'Z',ni,.2,24))
        A(tube('hnd',[(x+w/2-1.3,-12.1,z-1.4),(x+w/2-1.3,-13.7,z-1.2),(x+w/2-1.3,-13.9,z+.6),(x+w/2-1.3,-13.6,z+2.0)],.34,ni)); A(sph(.62,(x+w/2-1.3,-13.6,z+2.2),ni))
        if orn: # relief from the round ornament
            n=170; g=cv2.imread(TX+'dec_round.png',0); g=cv2.GaussianBlur(cv2.resize(g,(n,n),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),.8); r=orn/2; V=[(x+(i/(n-1)*2-1)*r,-12.02-.34*float(g[n-1-j,i])+(.5 if math.hypot(i-n/2,j-n/2)>n/2-1 else 0),z+(j/(n-1)*2-1)*r) for j in range(n) for i in range(n)]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]; A(mesh_obj('orn',V,F,pol,True))
    door(9.2,24.6,21.0,18.6,15.0); door(-11.2,25.4,14.6,11.6,0,(10.8,7.8,1.2,6)); door(-11.2,13.0,14.6,6.6,0); door(9.2,12.9,21.0,6.6,0)
    for i in range(5): A(cyl('bar',.36,8.4,(-11.2+(i-2)*2.05,-11.4,25.4),'Z',ir,.1,18))
    A(box('barx',(11.4,.7,.6),(-11.2,-11.35,25.4),ir,.15)); 
    for i in range(6): A(box('slot',(.7,.6,3.0),(-15+i*1.55,-12.2,13.0),rubber('dark',(.004,.004,.004),.9,dust=0),.2))
    A(text('mk','ANNO 1872',1.15,pol,.16,.05,'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')) if False else None
    for sx in(-1,1):
        for y in(-9,13): A(turn('leg',[(0,0),(1.5,0),(1.9,.6),(1.1,1.6),(.9,3.2),(1.5,5.2),(2.5,6.8),(2.7,7.6),(0,7.6)],(sx*18.6,y,0),mat=ni if y<0 else ir,seg=40,smooth_n=5))
    A(cyl('pipe',5.0,60,(-9,14,66),'Z',ir,.2,56)); A(cyl('pipr',5.7,2.2,(-9,14,42),'Z',pol,.5,56)); A(cyl('pipr2',5.5,1.4,(-9,14,60),'Z',pol,.4,56))
    # fire
    char=castiron('char',(.012,.010,.010),.9,1.4,.09); 
    def ember():
        m,t,b=pmat('ember',(.02,.012,.010),.9); v=_coord(t); n=_noise(t,v,1.5,8,.7,.6); k=_map(t,n,.50,.66,0,1); t.link(_ramp(t,k,.0,1.0,(.8,.035,.002),(1,.30,.03)),b.inputs['Emission Color']); t.link(_math(t,'MULTIPLY',k,16),b.inputs['Emission Strength']); _bump(t,b,n,.25); return m
    em=cached('ember',ember); logs=[]
    for i,(x,y,z,r,a,b) in enumerate(((-14,-4,21.7,1.5,.12,.05),(-10.4,-5.6,21.6,1.4,-.2,-.05),(-7.4,-3,21.9,1.6,.1,0),(-11.6,-3.5,24.0,1.35,1.2,.14))):
        o=cyl('log',r,12,(0,0,0),'X',em if i!=1 else char,.3,28); 
        for v in o.data.vertices: v.co*=1+.10*noise.noise(v.co*.9+Vector((i*9,0,0)))
        o.location=(x,y,z); o.rotation_euler=(b,pi/2,a+pi/2 if i<3 else a); o.lightgroup='fire'; logs.append(o); A(o)
    A(box('ash',(12.4,14,.7),(-11.2,-4,20.6),em,.1)); O[-1].lightgroup='fire'; ph=[]
    for i,(x,y,w,h) in enumerate(((-11.4,-3.0,11.5,8.6),(-10.6,-6.2,10.5,7.2),(-12.2,.4,11,8.4))): c,p=flamecard(f'fl{i}',w,h,i,1.0,'fire'); c.location=(x,y,20.9); ph.append(p); A(c)
    fl=light_point('fireL',(-11.2,-6.0,25.5),2.2,5200,(1,.36,.08),'fire'); A(fl)
    for o in O:
        if o: o.parent=P
    return P,ph
def sph(r,loc,mat): o=turn('sph',[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,pi,15)],mat=mat,seg=30,deg=180); o.location=loc; return o
def crown():
    """royal crown, 20 wide, sits on z=0"""
    P=empty('CROWN'); g=gold('crg',rough=.16,edge=(1,.80,.42)); g2=gold('crg2',rough=.30,color=(.80,.52,.17)); O=[]; A=O.append; R=9.2
    gem=lambda n,c: glass('gem'+n,c,.0,1.75); red,blu,grn=gem('r',(.75,.01,.03)),gem('b',(.02,.07,.75)),gem('g',(.01,.55,.12)); prl=cached('pearl',lambda: pmat('pearl',(.88,.84,.78),.16,0,Coat_Weight=1,Subsurface_Weight=.25)[0]); erm=velvet('ermine',(.82,.80,.76),.6); vel=velvet('crv',(.030,.045,.30),1.0)
    A(turn('band',[(R-.45,.9),(R+.35,.9),(R+.55,1.2),(R+.30,1.55),(R+.22,3.9),(R+.5,4.2),(R+.36,4.6),(R-.45,4.6)],mat=g,seg=140,smooth_n=2,deg=45)); A(turn('capv',[(R-.5,2),(R-.7,5),(R-.2,8.0),(R-2.4,11.2),(4,12.6),(0,12.9)],mat=vel,seg=96,smooth_n=8))
    cut_=lambda r,h,m: turn('gem',[(0,-h*.6),(r*.55,-h*.45),(r,0),(r*.62,h*.42),(0,h*.46)],mat=m,seg=8,deg=1)
    for i in range(16):
        a=2*pi*(i+.5)/16; m=(red,blu,grn,blu)[i%4]; q=cut_(.92 if i%2==0 else .66,1.0,m); q.location=((R+.42)*math.cos(a),(R+.42)*math.sin(a),2.75); q.rotation_euler=(0,pi/2,a); q.rotation_euler=(Vector((math.cos(a),math.sin(a),0))).to_track_quat('Z','Y').to_euler(); A(q); s=turn('set',[(1.0,-.2),(1.25,0),(1.12,.28),(.92,.16)],mat=g2,seg=28,smooth_n=3); s.scale=(1 if i%2==0 else .72,)*3; s.location=q.location; s.rotation_euler=q.rotation_euler; A(s)
    pb=sph(.20,(0,0,0),prl)
    for i in range(110):
        a=2*pi*i/110
        for z in(1.22,4.42): q=dup(pb,((R+.56)*math.cos(a),(R+.56)*math.sin(a),z)); A(q)
    pb.location=(0,0,-900)
    fle=sm([(-.75,0,1),(.75,0,1),(.55,1.0),(1.9,1.5),(2.35,2.7),(1.5,3.1),(1.35,2.4),(.72,2.35),(1.05,3.7),(0,5.4,1),(-1.05,3.7),(-.72,2.35),(-1.35,2.4),(-1.5,3.1),(-2.35,2.7),(-1.9,1.5),(-.55,1.0)],7); pl=plate('fle',fle,.75,.28,g,deg=60,bres=4)
    for i in range(8):
        a=2*pi*i/8; q=dup(pl,((R+.12)*math.cos(a),(R+.12)*math.sin(a),4.3)); q.rotation_euler=(0,0,a+pi/2); q.scale=(1,1,1 if i%2==0 else .72); A(q); s=cut_(.55,.8,red if i%2 else blu); s.location=((R+.62)*math.cos(a),(R+.62)*math.sin(a),5.9 if i%2==0 else 5.5); s.rotation_euler=(Vector((math.cos(a),math.sin(a),0))).to_track_quat('Z','Y').to_euler(); A(s)
    pl.location=(0,0,-900)
    for i in range(4):
        a=pi*i/4+.0; arch=[]
        for s in(1,-1):
            pts=spline([(R+.2,0,4.4),(R+1.4,0,8.4),(R-.4,0,12.6),(4.6,0,14.3),(.6,0,13.4)],9); pt=[(s*x*math.cos(a),s*x*math.sin(a),z) for x,_,z in pts]; A(sweep('arch',pt,[(x*.72,y*.26) for x,y in sup(18,3)],g,[(1,1),(1.05,1),(1,1),(.8,1),(.6,1)],up=(-math.sin(a),math.cos(a),0) if False else (0,0,1),deg=60) if False else tube('arch',pt,.42,g,smooth_n=0))
            for k in range(3,len(pts)-4,3): x,_,z=pts[k]; nx=pts[k+1][0]-pts[k-1][0]; nz=pts[k+1][2]-pts[k-1][2]; l=math.hypot(nx,nz); ox,oz=nz/l,-nx/l; q=dup(pb,(s*(x+ox*.46)*math.cos(a),s*(x+ox*.46)*math.sin(a),z+oz*.46)); q.scale=(1.9,)*3; A(q)
    A(sph(1.75,(0,0,14.9),cached('orb',lambda: paint('orb',(.012,.035,.32),.10,1.0,.02)))); A(turn('orbb',[(1.72,-.24),(1.92,0),(1.72,.24)],(0,0,14.9),mat=g,seg=60,smooth_n=3)); A(tube('orba',[(1.8*math.sin(t),0,14.9+1.8*math.cos(t)) for t in np.linspace(-pi/2,pi/2,30)],.17,g,smooth_n=0)); 
    cr=sm([(-.34,0,1),(.34,0,1),(.24,1.05),(1.2,.85,1),(1.2,1.75,1),(.24,1.55),(.42,2.7,1),(-.42,2.7,1),(-.24,1.55),(-1.2,1.75,1),(-1.2,.85,1),(-.24,1.05)],4); A(plate('cross',cr,.42,.14,g,loc=(0,0,16.6)))
    for o in O:
        if o: o.parent=P
    return P
def cushion(col=(.24,.006,.012)):
    P=empty('CUSH'); v=velvet('cushv',col,1.0); n=60; V=[];F=[]; g=gold('cug',rough=.32)
    f=lambda u,w: (1-abs(u)**5)**.5*(1-abs(w)**5)**.5
    for s in(1,-1):
        for j in range(n+1):
            for i in range(n+1): u,w=i/n*2-1,j/n*2-1; k=1-.10*(1-abs(w)**2)*abs(u)**6-.0; x=u*17*(1-.07*(1-w*w)*abs(u)**3); y=w*17*(1-.07*(1-u*u)*abs(w)**3); d=math.hypot(u,w); V.append((x,y,s*(5.0*max(0,1-u**4)**.62*max(0,1-w**4)**.62)-(1.5*math.exp(-(d/.42)**2) if s>0 else 0)+(.10*noise.noise(Vector((x*.4,y*.4,s))) )))
        o=(0 if s>0 else (n+1)**2)
        for j in range(n):
            for i in range(n): a=o+j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1) if s>0 else (a,a+n+1,a+n+2,a+1))
    c=mesh_obj('cush',V,F,v,True); weld(c,.02); shade(c,180); par(P,c)
    ed=[]; 
    for (sx,sy,ex,ey) in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        for i in range(30): u=sx+(ex-sx)*i/30; w=sy+(ey-sy)*i/30; ed.append((u*17*(1-.07*(1-w*w)*abs(u)**3),w*17*(1-.07*(1-u*u)*abs(w)**3),0))
    par(P,tube('cord',ed,.42,g,closed=True,smooth_n=0))
    for sx in(-1,1):
        for sy in(-1,1): 
            t=turn('tas',[(0,1.4),(.5,1.3),(.75,.6),(.45,.0),(.8,-.5),(1.1,-3.4),(0,-3.4)],(sx*17.4,sy*17.4,-1.0),mat=g,seg=30,smooth_n=4); par(P,t)
    return P
if __name__=='__main__':
    fresh(); setup_layers(('amb','fire')); hdri('pm_workshop',.30,.9,cam=('workshop_soft',.15,.9)); P,ph=stove(); 
    for i,p in enumerate(ph): p.outputs[0].default_value=.4+i*.3
    box('floor',(300,300,4),(0,20,-2),woodm('bench','oak',(.45,.36,.30),(.5,.8,.7),(.015,.015,.015),coat=.15),0); box('wall',(300,4,200),(0,34,100),paint('plaster',(.40,.33,.26),.85,0,var=.1,scale=.05,grain=.10,grain_s=.8),0)
    softbox('key',(-80,-60,90),(0,0,25),30,45000,(1,.87,.72)); softbox('rim',(70,-10,80),(0,0,25),30,45000,(.66,.80,1))
    import post,eng
    def lk(path,pos,tgt,lens,**k):
        o=post.load; post.load=lambda p,g: {'amb':(lambda d:d['amb']+d['fire'])(o(p,('amb','fire')))}; look(path,pos,tgt,lens,**k); post.load=o
    lk(R2+'test/st1.jpg',(22,-105,44),(0,0,26),58,scale=.36,spp=24,W=1100,H=1200)
    fresh(); hdri('interior_soft',.35,.9,cam=('interior_soft',.12,.9)); K=crown(); c=cushion(); K.location=(0,0,3.3); K.rotation_euler=(.03,-.05,.2); box('table',(200,160,4),(0,30,-7.2),paint('tb',(.03,.02,.018),.2,.6),.2)
    softbox('key',(-35,-40,45),(0,0,9),18,15000,(1,.88,.72)); softbox('rim',(30,38,36),(0,0,9),22,26000,(.72,.84,1)); softbox('st',(28,-40,14),(0,0,8),5,2600,(1,.97,.92),40)
    look(R2+'test/cr1.jpg',(8,-62,24),(0,0,9.5),66,scale=.36,spp=28,bounces=8)
