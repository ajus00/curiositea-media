from kland import *; import stove, garden
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import husq, kland, mapplan
paper_noise,ink,sheet,stamp=husq.paper_noise,husq.ink,husq.sheet,husq.stamp; SER=husq.SER
F_=lambda s: int(round(s*30)); V20=26.0
def spin(W,P0,P,t,v=V20):
    a=v*t/church.WR
    for i,w in enumerate(W): w.rotation_euler=(a+i*.7,0,0)
# 1 hero: the church comes down the road, flag in front
def k01():
    c=(-330,-600); P,W=convoy(); roadside(c,far=(0,100),people=110); workers([(-196,-120,.6,'point'),(130,-150,2.2,'stand'),(-60,-215,-.2,'stand')]); fl=Flag((-310,-462,-26),3.6,.42,0,False); d=(.80,.42,-.36); daylight(d,8.5)
    softbox('ff',(-420,-640,90),(-260,-480,30),60,160000,(1,.86,.68))
    def anim(t): P.location=(0,150-V20*t,0); fl.set(t*5.5)
    return dict(clip=30000,cam=move(dict(pos=(-330,-600,24),tgt=(-6,140,176),lens=29.5,focus=(-150,-150,90),ap=.55,roll=.0),dict(pos=(-321,-577,22),tgt=(-8,112,170),lens=29.5,focus=(-150,-150,90),ap=.55)),anim=anim,ids=[P]+fl.ids,spp=30,bounces=4)
# 2 low by the wheels, church passing overhead
def k02():
    kland.DARKSTONES=True; c=(-150,-262); P,W=convoy(hi=True,spin=True); roadside(c,far=(-60,0),people=60,st=1500); d=(.80,.42,-.36); daylight(d,8.0); workers([(-176,40,.9,'stand')])
    def anim(t): P.location=(0,72-V20*1.5*t,0); spin(W,None,P,t,V20*1.5)
    return dict(cam=move(dict(pos=(-150,-262,7),tgt=(-86,-40,54),lens=22,focus=(-90,-110,16),ap=.16,roll=.07),dict(pos=(-138,-250,6),tgt=(-84,-40,66),lens=22,focus=(-90,-130,16),ap=.16,roll=.03)),anim=anim,ids=[P]+W,spp=30,bounces=4)
# 3 cut-away: town on top, mine below
def rockface(name,w,h,fn,mat,holes=(),nx=230,nz=330):
    V=[];F=[]; 
    for j in range(nz+1):
        for i in range(nx+1): x=-w/2+w*i/nx; z=-h+h*j/nz; V.append((x,fn(x,z),z))
    ins=lambda x,z: any(a<x<b and c<z<d for a,b,c,d in holes)
    for j in range(nz):
        for i in range(nx):
            x=-w/2+w*(i+.5)/nx; z=-h+h*(j+.5)/nz
            if not ins(x,z): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    return mesh_obj(name,V,F,mat,True)
ORE=lambda x,z: (x*.80+z*.60)   # the ore body leans: distance across the band
LV=[-58,-104,-150,-196,-242,-288,-334]
def rockmat():
    def f():
        m,t,b=pmat('rock',(.2,.2,.2),.82); v=_coord(t); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':v}); n=_noise(t,v,.05,8,.7); n2=_noise(t,v,.35,8,.75); w=_math(t,'ADD',_math(t,'MULTIPLY',sx.outputs[2],.055),_math(t,'MULTIPLY',n,2.2)); st=t.add('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z',inp={'Vector':_coord(t,(.3,.3,1),rot=(0,.22,0)),'Scale':.021,'Distortion':11,'Detail':6,'Detail Scale':.8,'Detail Roughness':.7}).outputs['Fac']; c=_mix(t,_map(t,st,.2,.8,0,1),(.120,.088,.068),(.185,.150,.125)); c=_mix(t,_map(t,n2,.38,.66,0,.85),c,(.060,.048,.043)); vo=t.add('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',inp={'Vector':_mix(t,.16,_coord(t,(1,1,1.4),rot=(.2,.35,0)),t.add('ShaderNodeTexNoise',inp={'Vector':v,'Scale':.06,'Detail':6.0}).outputs['Color'],'LINEAR_LIGHT') if False else _coord(t,(1,1,1.4),rot=(.2,.35,0)),'Scale':.030,'Randomness':1.0}).outputs['Distance']; ck=_math(t,'MULTIPLY',_map(t,vo,0,.030,1,0),_map(t,_noise(t,v,.045,5,.6),.44,.60,0,1)); c=_mix(t,_math(t,'MULTIPLY',ck,.6),c,(.022,.018,.017))
        q=_math(t,'ADD',_math(t,'ADD',_math(t,'MULTIPLY',sx.outputs[0],.80),_math(t,'MULTIPLY',sx.outputs[2],.60)),_math(t,'MULTIPLY',_math(t,'SUBTRACT',n,.5),34)); k=_math(t,'MULTIPLY',_map(t,q,-128,-120,0,1),_map(t,q,-62,-54,1,0)); ore=_mix(t,_map(t,n2,.45,.62,0,1),(.022,.025,.034),(.075,.085,.110)); t.link(_mix(t,k,c,ore),b.inputs['Base Color']); t.link(_math(t,'MULTIPLY',k,_map(t,n2,.45,.6,.2,.95)),b.inputs['Metallic']); t.link(_map(t,k,0,1,.88,.34),b.inputs['Roughness']); _bump(t,b,_math(t,'SUBTRACT',_math(t,'ADD',n2,_math(t,'MULTIPLY',n,1.2)),_math(t,'MULTIPLY',ck,.55)),4.4); return m
    return cached('rock',f)
def minitown(top,sc=.155,seed=3,glow_=0,hx=130,y0=-62,y1=70,rows=4):
    """little streets of houses, church and trees on a plate"""
    rng=np.random.default_rng(seed); H=[]; P=[house(rng.uniform(80,120),rng.uniform(64,80),42,i%6,i%3,glow_,1+(i%3==0),i) for i in range(8)]; k=0
    for r in range(rows):
        y=y0+16+(y1-y0-26)*r/(rows-1)
        for i in range(9):
            x=-hx+16+i*(2*hx-32)/8
            if abs(x-34)<26 and r>=rows-2: continue
            q=dup(P[(k*5+r)%8],(x+rng.normal(0,1.5),y+rng.normal(0,1.2),top(x,y)-.4),(0,0,rng.normal(0,.06)+(pi if rng.random()<.3 else 0)),sc*rng.uniform(.88,1.12)); H.append(q); k+=1
    for p in P: p.location=(0,0,-1e4); p.hide_render=True
    tr=[bush(f'tr{i}',30,1100,seed+i,(.040,.080,.014),(.105,.135,.025),4.2) for i in range(3)]; pts=[(x,y,top(x,y)+1.0) for x,y in zip(rng.uniform(-hx,hx,130),rng.uniform(y0,y1,130)) if all((x-h.location.x)**2+(y-h.location.y)**2>95 for h in H) and not(abs(x-34)<24 and y>10)]; garden.scatter(tr,pts,(.09,.20),seed+1,tilt=.1); return H
def k03():
    hdri('interior_soft',.10,.9,cam=('interior_soft',.004,.9)); top=lambda x,y: 3.2*noise.noise(Vector((x*.012,y*.012,4)))+.7*noise.noise(Vector((x*.05,y*.05,2))); rm=rockmat(); L=[]
    fn=lambda x,z: -72+8*noise.noise(Vector((x*.02,z*.02,1)))+5.5*(abs(noise.noise(Vector((x*.05,z*.06,7))))-.2)+4.0*(noise.cell(Vector((x*.075+.4*noise.noise(Vector((x*.1,z*.1,0))),z*.095,3)))-.5)*.55+2.0*noise.noise(Vector((x*.22,z*.22,3))); holes=[]; 
    for i,z in enumerate(LV): xc=(-91-z*.60)/.80; holes+=[(xc-64+6*(i%2),xc+66-5*(i%3),z-8.5,z+8.5)]
    holes.append((98,109,-400,-14)); rockface('face',290,420,fn,rm,holes); 
    side=rockface('side',150,420,lambda x,z: 0+5*noise.noise(Vector((x*.02,z*.02,11)))+2.6*abs(noise.noise(Vector((x*.07,z*.07,5)))),rm,(),70,200)
    for s in(-1,1): q=dup(side,(s*145,3,0),(0,0,s*pi/2)); 
    side.location=(0,0,-1e4); nx,ny=120,70; V=[];F=[]
    for j in range(ny+1):
        for i in range(nx+1): x,y=-146+292*i/nx,-74+152*j/ny; V.append((x,y,top(x,y)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    gr=pmat('mgr',(.1,.1,.1),.95)[0]; t=NT(gr); b=t.n['Principled BSDF']; v=_coord(t); n1,n2=_noise(t,v,.03,7,.7),_noise(t,v,.4,8,.75); t.link(_mix(t,_map(t,n2,.4,.7,0,.7),_mix(t,_map(t,n1,.42,.6,0,1),(.075,.105,.022),(.14,.125,.040)),(.040,.050,.015)),b.inputs['Base Color']); _bump(t,b,n2,.8); mesh_obj('mtop',V,F,gr,True); rd=pmat('mroad',(.075,.072,.070),.8)[0]
    for r in range(3): y=-46+ (76/3)*(r+.5); 
    H=minitown(top); hi=[strip_road(top,[(-146,y),(146,y)],7,rd) for y in(-34.5,-3,28)]+[strip_road(top,[(-72,-74),(-72,78)],6,rd),strip_road(top,[(68,-74),(68,78)],6,rd)]
    C_=church.church(0); C_.scale=(.115,)*3; C_.location=(34,46,top(34,46)); C_.rotation_euler=(0,0,.25)
    wm=glow('mlamp',(1,.60,.26),46); stl=paint('msteel',(.40,.24,.03),.45,.3,wear=(.3,.3,.3),dust=.3); truck=minitruck(); T=[]
    for i,(a,bb,z0,z1) in enumerate(holes[:-1]):
        w=bb-a; xc=(a+bb)/2; bx=box('cav',(w+2,60,z1-z0+1.5),(xc,-41,(z0+z1)/2),rm,0); bm=bmesh.new(); bm.from_mesh(bx.data); bm.faces.ensure_lookup_table(); fr=[f for f in bm.faces if f.normal.y<-.9]; bmesh.ops.delete(bm,geom=fr,context='FACES'); bm.to_mesh(bx.data); bm.free()
        for k in range(int(w/15)): x=a+8+k*15; g=sphm(.85,(x,-50,z1-1.8),wm,12); g.lightgroup='mine'
        for k in range(int(w/34)): x=a+17+k*34; light_point(f'ml{i}{k}',(x,-54,z1-3.2),1.0,1900,(1,.55,.22),'mine')
        box('fl_',(w,40,.8),(xc,-46,z0+.5),pmat('mfl',(.10,.082,.07),.6)[0],0); q=dup_tree(truck); q.location=(a+w*(.3+.4*((i*37)%10)/10),-57,z0+.9); q.rotation_euler=(0,0,0 if i%2 else pi); T.append((q,q.location.x,1 if i%2 else -1))
    [setattr(o,'hide_render',True) for o in kids(truck)]; sh=box('shaft',(14,50,392),(103.5,-46,-206),rm,0); bm=bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.y<-.9],context='FACES'); bm.to_mesh(sh.data); bm.free(); [box('gd',(.7,.7,392),(103.5+s*4.6,-64,-206),stl,.1) for s in(-1,1)]; [box('gx',(9.2,.5,.5),(103.5,-64,-20-k*14),stl,.05) for k in range(27)]; cage=box('cage',(7.6,7,12),(103.5,-62,-60),stl,.4); lm=glow('clamp',(1,.86,.62),30); cl=box('cagel',(5.5,.4,3),(0,-3.7,2.6),lm,.1); cl.parent=cage; cl.lightgroup='mine'; tw=[beam((103.5+s*7,-52,2),(103.5+s*2.4,-52,44),1.4,1.4,stl) for s in(-1,1)]+[beam((103.5+s*2.4,-52,44),(103.5+s*2.4,-46,44),1,1,stl) for s in(-1,1)]; tw.append(cyl('whl',4.2,1.0,(103.5,-52,45),'Y',stl,.2,40)); tw.append(box('hh',(20,16,20),(103.5,-36,10),paint('hhm',(.24,.055,.03),.7,0),.4))
    bg=mesh_obj('bg',[(-1500,900,-900),(1500,900,-900),(1500,900,700),(-1500,900,700)],[(0,1,2,3)],None,False,[(0,0),(1,0),(1,1),(0,1)]); bm_=D.materials.new('bgm'); bm_.use_nodes=True; tt=NT(bm_); tt.n.clear(); gr_=tt.add('ShaderNodeTexGradient',gradient_type='SPHERICAL',inp={'Vector':_coord(tt,(1.5,1.9,1),'UV',loc=(-.78,-1.18,0))}); e_=tt.add('ShaderNodeEmission'); tt.link(_mix(tt,gr_.outputs['Fac'],(.0035,.0055,.011),(.050,.085,.150)),e_.inputs[0]); e_.inputs[1].default_value=1.0; o_=tt.add('ShaderNodeOutputMaterial'); tt.link(e_.outputs[0],o_.inputs[0]); bg.data.materials.append(bm_); bg.lightgroup='amb'
    d=(.62,.52,-.52); sun('sun',d,8.5,(1,.80,.56),1.0); softbox('sky',(-160,-260,260),(0,0,-10),200,900000,(.62,.78,1)); softbox('low',(-260,-330,-190),(0,-70,-220),150,700000,(.62,.74,1)); softbox('rim',(330,-120,-120),(100,-60,-200),120,900000,(.50,.66,1))
    def anim(t):
        cage.location.z=-60-46*t
        for q,x0,s in T: q.location.x=x0+s*7.0*t
    def cam(u): 
        a=dict(pos=(-104,-330,96),tgt=(-6,-20,-4),lens=36,focus=(0,-60,4),ap=.9,roll=0.0); m=dict(pos=(-56,-392,8),tgt=(2,-40,-66),lens=36,focus=(0,-70,-50),ap=.9,roll=0.0); b=dict(pos=(24,-440,-120),tgt=(6,-60,-168),lens=36,focus=(0,-72,-160),ap=.9,roll=0.0); v=u*u*(3-2*u); return lerpc(lerpc(a,m,v),lerpc(m,b,v),v)
    return dict(cam=cam,anim=anim,ids=[cage]+[q for q,_,_ in T],groups=('amb','mine'),spp=34,bounces=5,anchors=dict(town=(-40,-60,14),ore=(-22,-74,-104),**{f'l{i}':((holes[i][0]+holes[i][1])/2,-72,LV[i]) for i in range(7)}))
def strip_road(top,pts,w,mat):
    (x0,y0),(x1,y1)=pts; n=90; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L; V=[];F=[]
    for i in range(n+1): x,y=x0+dx*i/n,y0+dy*i/n; V+=[(x+s*nx*w/2,y+s*ny*w/2,max(top(x+s*nx*w/2,y+s*ny*w/2),top(x,y))+.22) for s in(-1,1)]
    for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
    return mesh_obj('mr',V,F,mat,True)
def minitruck():
    """small mine loader, 13 long, drives towards +X"""
    P=empty('TRUCK'); y=paint('ltyel',(.62,.33,.014),.4,.4,wear=(.3,.3,.3),dust=.4,dustc=(.25,.2,.16)); k=rubber('ltblk',(.02,.02,.02),.7,dust=.5); A=lambda *o: par(P,*o); A(box('b1',(6.4,4.2,2.6),(-2.8,0,3.0),y,.35),box('b2',(3.0,3.8,1.6),(1.6,0,2.4),y,.3),box('cab',(2.2,2.4,2.4),(-.6,-.6,4.9),k,.25)); A(plate('bk',[(3.2,.6),(6.4,.4),(6.9,1.0),(6.2,3.2),(3.6,2.8)],4.4,.2,y)); [A(cyl('wh',1.55,1.4,(x,s*2.2,1.55),'Y',k,.3,28)) for x in(-3.9,1.4) for s in(-1,1)]; g=glow('hl_',(1,.93,.78),90); h=[box('hl',(.25,.7,.5),(3.2,s*1.2,3.0),g,.05) for s in(-1,1)]; A(*h); [setattr(o,'lightgroup','mine') for o in h]; return P
# 4 inside the mine
def k04():
    hdri('interior_soft',.006,.9,cam=('interior_soft',0,.9)); cx=lambda y: 46*math.sin(y/330.0); cz=lambda y: -.085*y; prof=[]
    for i in range(11): prof.append((32-0*i,2+i*2.6))
    for a in np.linspace(0,pi,34): prof.append((32*math.cos(a),28+20*math.sin(a)))
    for i in range(11): prof.append((-32,28-i*2.6))
    m=len(prof); V=[];F=[]; Y=np.arange(-90,1500,5.0)
    for y in Y:
        for (a,b) in prof:
            q=Vector((a,y,b)); d=6.0*(abs(noise.noise(q*.035))-.22)+3.0*(abs(noise.noise(q*.10+Vector((5,5,5))))-.2)+1.1*noise.noise(q*.33); n=Vector((a,0,b-24)).normalized(); V.append((cx(y)+a+n.x*d,y,cz(y)+b+n.z*d))
    for j in range(len(Y)-1):
        for i in range(m-1): k_=j*m+i; F.append((k_,k_+1,k_+m+1,k_+m))
    def rk():
        mt,t,b=pmat('tunrock',(.1,.1,.1),.6); v=_coord(t); n=_noise(t,v,.10,9,.74); n2=_noise(t,v,.8,8,.75); c=_mix(t,_map(t,n,.36,.66,0,1),(.050,.050,.056),(.150,.135,.125)); c=_mix(t,_map(t,n2,.45,.7,0,.6),c,(.028,.029,.034)); t.link(c,b.inputs['Base Color']); t.link(_map(t,n,.35,.65,.30,.78),b.inputs['Roughness']); _bump(t,b,_math(t,'ADD',n,_math(t,'MULTIPLY',n2,.45)),3.4); return mt
    mesh_obj('tunnel',V,F,cached('tunrock',rk),True); V=[];F=[]
    for j,y in enumerate(Y):
        for i in range(41): x=-36+72*i/40; rut=1.1*(math.exp(-((x-12)/4.2)**2)+math.exp(-((x+12)/4.2)**2)); V.append((cx(y)+x,y,cz(y)+1.6+1.1*noise.noise(Vector((x*.06,y*.03,9)))+.35*noise.noise(Vector((x*.25,y*.2,2)))-rut))
    for j in range(len(Y)-1):
        for i in range(40): a=j*41+i; F.append((a,a+1,a+42,a+41))
    def wet(): mt,t,b=pmat('tunfl',(.1,.1,.1),.5); v=_coord(t); n=_noise(t,v,.055,6,.65); n2=_noise(t,v,1.2,7,.8); t.link(_mix(t,_map(t,n2,.4,.7,0,1),(.042,.038,.035),(.105,.092,.080)),b.inputs['Base Color']); t.link(_map(t,n,.44,.56,.035,.80,smooth=True),b.inputs['Roughness']); _bump(t,b,_math(t,'MULTIPLY',n2,_map(t,n,.46,.6,0,1)),1.0); return mt
    mesh_obj('floor',V,F,cached('tunfl',wet),True); lm=glow('tl',(1,.80,.52),34); bx=paint('tlb',(.05,.05,.05),.5,.1); S=lambda y,a,b: (cx(y)+a,y,cz(y)+b)
    for i in range(14):
        y=26+i*92; o=box('lamp',(3.0,15,1.2),S(y,-13,43),lm,.3); o.lightgroup='mine'; box('lampb',(4.4,17,1.2),S(y,-13,44.2),bx,.2); light_area(f'la{i}',S(y,-13,42),S(y,-9,0),9,33000 if i<9 else 14000,(1,.74,.44),'mine')
    du=paint('duct',(.62,.24,.020),.55,.15,dust=.4,dustc=(.2,.17,.15)); P_=[S(y,13.5,40) for y in np.arange(-90,1500,14)]; rd=[1.0 if i%2 else .93 for i in range(len(P_))]; tube('duct',P_,6.2,du,smooth_n=2,res=8,radii=rd)
    for a,b,rr,c in((29.5,22,.65,(.02,.02,.022)),(29.8,20,.5,(.02,.02,.022)),(29.6,17.5,.9,(.13,.13,.14))): tube('cab',[S(y,a,b+1.1*math.sin(y*.045)) for y in np.arange(-90,1400,24)],rr,paint(f'cb{b}',c,.5,.1),smooth_n=3,res=4)
    TR=loader(); wk=person(3,'point',True); wk.location=S(210,-20,1.2); wk.rotation_euler=(0,0,-1.9); hl=sphm(.45,S(210,-20.6,18.2),glow('hlw',(1,.95,.85),60),10); hl.lightgroup='mine'; light_point('hlp',S(208,-19,18),.6,2600,(1,.92,.80),'mine')
    def anim(t): y=330+95*t; TR.location=S(y,4,1.6); TR.rotation_euler=(math.atan(-.085),0,-math.atan(46/330*math.cos(y/330)))
    return dict(cam=move(dict(pos=S(-46,6,15),tgt=S(230,0,17),lens=30,focus=S(300,0,16),ap=.10,roll=.02),dict(pos=S(26,8,14),tgt=S(310,2,17),lens=30,focus=S(330,0,16),ap=.10,roll=-.01)),anim=anim,ids=[TR],groups=('amb','mine'),spp=34,bounces=5,anchors=dict(rl=(0,0,0)))
def loader():
    """underground loader seen from behind, about 90 long, drives towards +Y"""
    P=empty('LOADER'); y=paint('ldy',(.60,.31,.012),.36,.45,.12,.12,.3,wear=(.3,.3,.3),dust=.55,dustc=(.17,.14,.12)); k=paint('ldk',(.022,.022,.024),.55,.2,dust=.4,dustc=(.17,.14,.12)); rb=rubber('ldr',(.020,.019,.018),.7,dust=.6); A=lambda *o: par(P,*o)
    A(box('rear',(25,34,14),(0,-22,16),y,1.6,4),box('hood',(20,30,6),(0,-22,25),y,1.4,4),box('grl',(17,.8,8),(0,-39.4,17),k,.3),box('mid',(14,14,12),(0,2,13),k,1),box('front',(24,18,12),(0,16,14),y,1.4,4),box('cab',(10,12,12),(-8,-4,27),k,1.0,3),box('roof',(12,14,1.4),(-8,-4,34),y,.4)); [A(box('gr',(16.4,.5,.7),(0,-39.9,13.6+i*1.5),y,.1)) for i in range(5)]
    A(plate('bucket',[(24,2),(42,1),(48,2.4),(45,14),(38,20),(27,17)],28,.6,y,plane='YZ')); 
    for yy_ in(-24,17):
        for s in(-1,1): w=turn('w',[(0,-4.2),(5,-4.2),(5.6,-4.8),(9.2,-4.6),(10.2,-3.4),(10.4,0),(10.2,3.4),(9.2,4.6),(5.6,4.8),(5,4.2),(0,4.2)],(s*12.2,yy_,10.4),'X',rb,48); A(w); A(cyl('hub',4.6,8.9,(s*12.2,yy_,10.4),'X',y,.4,30)); [A(box('lg',(9.4,1.6,1.4),(s*12.2,yy_+10.2*math.sin(a),10.4+10.2*math.cos(a)),rb,.3,2,(-a,0,0))) for a in np.linspace(0,2*pi,19)[:-1]]
    for s in(-1,1): o=box('rl',(3.2,.8,2.0),(s*9.4,-39.9,23.2),glow('rl',(1,.02,.008),26),.3); o.lightgroup='mine'; A(o); w=box('wl',(3.0,.8,2.0),(s*5.4,-39.9,23.2),glow('wl',(1,.92,.75),20),.3); w.lightgroup='mine'; A(w); l=light_point('rlp',(s*9.4,-42,23),1.2,2600,(1,.05,.02),'mine'); l.parent=P
    for s in(-1,1): l=D.lights.new('fl','SPOT'); l.energy=420000; l.color=(1,.90,.72); l.spot_size=1.0; l.spot_blend=.8; l.shadow_soft_size=1.2; o=D.objects.new('fl',l); link(o); o.parent=P; o.location=(s*8,27,20); o.rotation_euler=(pi/2-.10,0,0); o.lightgroup='mine'
    b=turn('bc',[(0,0),(1.2,0),(1.2,1.8),(0,2.4)],(-8,-4,34.8),mat=glow('bcm',(1,.42,.04),30),seg=20); b.lightgroup='mine'; A(b); return P
# 5 the street cracks open (1 unit = 1 cm)
CE=lambda y: 16*noise.noise(Vector((y*.012,3.3,0)))+9*noise.noise(Vector((y*.035,7.1,0)))+3.4*noise.noise(Vector((y*.12,1.7,0)))+1.2*noise.noise(Vector((y*.4,5.2,0)))
def k05():
    d=(-.62,.52,-.40); daylight(d,8.0); asp=None
    def asph():
        m,t,b=pmat('asph',(.1,.1,.1),.85); v=_coord(t); n=_noise(t,v,1.6,5,.8); n2=_noise(t,v,.02,7,.7); vo=t.add('ShaderNodeTexVoronoi',inp={'Vector':v,'Scale':1.1}); c=_mix(t,_map(t,n2,.35,.65,0,1),(.060,.060,.062),(.095,.092,.090)); c=_mix(t,_map(t,vo.outputs['Color'] if False else n,.55,.75,0,.55),c,(.19,.185,.18)); at=t.add('ShaderNodeAttribute',attribute_name='edge').outputs['Fac']; w=t.add('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',inp={'Vector':_mix(t,.10,v,t.add('ShaderNodeTexNoise',inp={'Vector':v,'Scale':.05,'Detail':8.0,'Roughness':.75}).outputs['Color'],'ADD') if False else v,'Scale':.043}).outputs['Distance']; ck=_math(t,'MULTIPLY',_map(t,_math(t,'ADD',w,_math(t,'MULTIPLY',_math(t,'SUBTRACT',_noise(t,v,.35,7,.8),.5),.09)),0,.020,1,0),_map(t,at,.0,1.0,1.0,0)); c=_mix(t,ck,c,(.012,.011,.010)); ln=t.add('ShaderNodeAttribute',attribute_name='line').outputs['Fac']; c=_mix(t,_math(t,'MULTIPLY',ln,_map(t,n,.30,.52,.35,1)),c,(.62,.60,.56)); t.link(c,b.inputs['Base Color']); _bump(t,b,_math(t,'SUBTRACT',_math(t,'ADD',n,_math(t,'MULTIPLY',vo.outputs['Distance'],.7)),_math(t,'MULTIPLY',ck,1.5)),.35); return m
    def soil(): m,t,b=pmat('soilw',(.1,.1,.1),.95); v=_coord(t); n=_noise(t,v,.10,8,.75); n2=_noise(t,v,.7,8,.8); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':v}); k=_math(t,'ADD',sx.outputs[2],_math(t,'MULTIPLY',_math(t,'SUBTRACT',n,.5),12)); c=_mix(t,_map(t,k,-9,-7,1,0),(.060,.060,.062),(.20,.150,.105)); c=_mix(t,_map(t,k,-34,-27,1,0),c,(.115,.070,.042)); c=_mix(t,_map(t,n2,.45,.7,0,.65),c,(.040,.026,.018)); t.link(c,b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',n,_math(t,'MULTIPLY',n2,.8)),3.0); return m
    am,sm_=cached('asph',asph),cached('soilw',soil); Y=np.r_[np.arange(-90,300,2.2),np.arange(300,1100,6.0)]; U=np.r_[0,np.cumsum(1.10**np.arange(54))]; U=U/U[-1]; H=[]
    for s in(-1,1):
        P=empty('HALF'+str(s)); V=[];F=[];E=[];LN=[]; w=len(U)
        for y in Y:
            for u in U: x=CE(y)+s*(u*620); e=u*620; z=-2.8*math.exp(-e/9)+.8*noise.noise(Vector((x*.02,y*.02,s)))+1.1*math.exp(-e/30)*noise.noise(Vector((x*.09,y*.09,4))); V.append((x,y,z)); E.append(min(1,e/(26+16*noise.noise(Vector((x*.03,y*.03,8)))))); q=y-(150+.10*x); LN.append(1.0 if abs(q)<6.5 or abs(q-19)<0 else 0.0)
        for j in range(len(Y)-1):
            for i in range(w-1): a=j*w+i; F.append((a,a+1,a+w+1,a+w)[::s])
        o=mesh_obj('road',V,F,am,True); [o.data.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',np.array(q,np.float32)) for nm,q in(('edge',E),('line',LN))]; par(P,o); V=[];F=[]; Z=np.r_[0,-1.2,-3,-6,np.arange(-10,-190,-5)]; w=len(Z)
        for y in Y:
            for z in Z: k_=min(1,-z/8); q=Vector((s*3.0,y*.06,z*.06)); d_=5.5*(noise.noise(q)+.4)+2.6*noise.noise(q*3)+1.1*noise.noise(q*8); V.append((CE(y)-s*(k_*d_*.55+max(0,-z-20)*.075),y,z-2.6))
        for j in range(len(Y)-1):
            for i in range(w-1): a=j*w+i; F.append((a,a+1,a+w+1,a+w)[::-s])
        par(P,mesh_obj('wallc',V,F,sm_,True)); H.append(P)
    box('pit',(420,1300,6),(0,520,-150),sm_,0); rng=np.random.default_rng(6); C=[]
    for i in range(16):
        r_=rng.uniform(1.4,5.5); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r_); 
        for v in bm.verts: v.co=Vector((v.co.x*1.3,v.co.y,v.co.z*.6))*(1+.4*noise.noise(v.co*.4+Vector((i*3,0,0))))
        me=D.meshes.new('chunk'); bm.to_mesh(me); bm.free(); me.materials.append(am if i%3 else sm_); o=D.objects.new('chunk',me); link(o); y=rng.uniform(10,210); C.append((o,y,rng.uniform(.10,1.25),rng.choice([-1,1]),rng.normal(0,3,3),rng.uniform(.2,1)))
    gr=garden.leafmat('kgr',(.085,.115,.020),(.18,.165,.040),.5,.45,(.33,.29,.09),60); G=[garden.clump(f'kg{i}',50,60,rng.uniform(34,60),3.4,gr,i,.5) for i in range(4)]; garden.scatter(G,[(x,y,-4) for x,y in zip(rng.uniform(-900,900,900),1110+900*rng.random(900)**1.5)],(.7,1.4),3,tilt=.12); mesh_obj('gb',[(-3000,1090,-6),(3000,1090,-6),(3000,5000,60),(-3000,5000,60)],[(0,1,2,3)],pmat('gbm',(.10,.10,.03),.95)[0])
    hs=house(100,72,44,0,0,0,1,1); hs.scale=(10,)*3; hs.location=(-190,1900,-20); hs.rotation_euler=(.0,.045,.22); h2=house(88,70,44,1,1,0,2,2); h2.scale=(10,)*3; h2.location=(1020,2350,0); h2.rotation_euler=(0,-.02,-.2); wh=paint('fpost',(.74,.72,.67),.5,.1)
    for i in range(15): x=-820+i*112; b1=box('fp',(9,9,105),(x,1130,48),wh,1.0); b1.rotation_euler=(rng.normal(0,.05),rng.normal(0,.10)+(.16 if abs(x-20)<130 else 0),0)
    for z in(38,78): tube('rail',[(-820+i*112,1124,z+rng.normal(0,3)-(12 if abs(-820+i*112-20)<130 else 0)) for i in range(15)],4.2,wh,smooth_n=2,res=4)
    softbox('ff',(-300,-260,260),(0,150,0),200,900000,(.80,.88,1)); softbox('in',(20,-60,180),(0,120,-60),60,160000,(1,.88,.72))
    def op(t): u=min(1,max(0,(t+.10)/1.55)); return 1-(1-u)**2.6
    def anim(t):
        a=op(t); j=.5*math.sin(t*63)*math.exp(-t*1.8); H[0].location=(-9*a-1.0+j,0,.0); H[0].rotation_euler=(0,-.006*a,.010*a); H[1].location=(15*a+1.0-j,0,-9.5*a); H[1].rotation_euler=(-.004*a,.022*a,-.017*a)
        for i,(o,y,t0,s,w,k_) in enumerate(C):   # loose pieces lie on the edge of their own half and ride with it until they drop into the gap
            q=max(0,t-t0); a0=op(min(t,t0)); x0=CE(y)+s*(3+3*k_)+(15*a0+1.0 if s>0 else -9*a0-1.0); f=min(1,q/.10); o.location=(x0-s*f*(7+9*k_)*min(1,q/.3),y,1.2+(1.5 if i==12 else 0)-(9.5*a0 if s>0 else 0)-490*q*q); o.rotation_euler=(w[0]*q*2+(.50 if i==12 else 0),w[1]*q*2-s*2.2*min(q,.35)+(.34 if i==12 else 0),w[2]*q+(.9 if i==12 else 0))   # 12 lay so flat that it looked like a disc
    return dict(cam=move(dict(pos=(30,-120,66),tgt=(4,260,2),lens=27,focus=(4,90,0),ap=.55,roll=.02),dict(pos=(16,-78,52),tgt=(2,280,2),lens=27,focus=(4,120,0),ap=.55,roll=-.02)),anim=anim,ids=H+[c[0] for c in C],spp=30,bounces=4)
# 6 the plan: little houses move east across the map
def maptex():
    W,H=3000,2400; a=paper_noise(W,H,31,(226,217,192),.6); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.random.default_rng(8); h=np.zeros((H,W),np.float32)
    for s,am in((420,1.0),(190,.45),(80,.16)): h+=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(H//20,W//20)).astype(np.float32),(0,0),s/20),(W,H),interpolation=cv2.INTER_CUBIC)*am*s/20*3.4
    h+=2.2*np.exp(-(((xx-260)/420)**2+((yy-1250)/900)**2)); g=np.hypot(*np.gradient(h)); f=h*7; d=np.abs(f-np.round(f)); ln=np.clip(1.25-d/np.maximum(g*7,1e-5),0,1); thick=(np.round(f)%5==0); m=ln*np.where(thick,.62,.34); a=a*(1-m[...,None])+np.array((150,98,60),np.float32)*m[...,None]; gr=cv2.GaussianBlur((h<-.2).astype(np.float32),(0,0),6)[...,None]; a=a*(1-gr*.22)+np.array((150,182,120),np.float32)*gr*.22; lk=cv2.GaussianBlur((h<-1.5).astype(np.float32),(0,0),2)[...,None]; a=a*(1-lk*.75)+np.array((120,170,200),np.float32)*lk*.75
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    def road(p,w):
        P=[tuple(q) for q in spline([(x,y,0) for x,y in p],12)]; P=[(x,y) for x,y,_ in P]; d.line(P,fill=(110,92,80),width=w+8,joint='curve'); d.line(P,fill=(246,236,214),width=w,joint='curve')
    for q in ([(430,738),(860,726),(1290,734)],[(430,1655),(860,1660),(1290,1650)],[(621,560),(616,820),(575,1040),(575,1385),(612,1545),(621,1830)],[(832,560),(832,740),(834,945)],[(1043,560),(1043,880)],[(832,1480),(832,1830)],[(1043,1490),(1043,1830)],[(1290,560),(1292,1200),(1288,1830)]): road(q,22)
    for y in(870,1212,1555): road([(1595,y),(2000,y-2),(2406,y+2)],22)
    for x in(1595,2000,2406): road([(x,690),(x+2,1212),(x,1735)],22)
    road([(1290,1262),(1440,1200),(1595,1212)],34)
    for x,y,_ in mapplan.SLOT: d.rectangle((x-84,y-72,x+84,y+72),outline=(190,60,40),width=5)
    ps=[(180,700),(420,820),(400,1250),(440,1700),(200,1880),(60,1500),(70,980)]; ps=[(x,y) for x,y,_ in spline([(x,y,0) for x,y in ps+[ps[0]]],10)]; d.polygon(ps,fill=(196,186,176),outline=(90,70,60)); [d.line((ps[0][0],700+i*46,420,700+i*46+90),fill=(150,136,126),width=3) for i in range(0)]
    im.save(TX+'planmap.png')
def k06():
    maptex(); hdri('interior_soft',.34,.9,cam=('interior_soft',.02,.9)); bench(-.4,(900,900,10),(0,0),(.40,.27,.18),val=.6,coat=.4,sc=.014); sx,sy=300,240; m=imgmat('pm',TX+'planmap.png',.72); V=[];F=[];uv=[]
    for j in range(61):
        for i in range(76): u,v=i/75,j/60; e=max(0,max(abs(u-.5),abs(v-.5))-.42)/.08; V.append(((u-.5)*sx,(v-.5)*sy,.35+1.6*e*e*(abs(u-.5)*2)**3*(abs(v-.5)*2)**3+.18*noise.noise(Vector((u*4,v*4,2)))))
    for j in range(60):
        for i in range(75): a=j*76+i; F.append((a,a+1,a+77,a+76)); uv+=[(i/75,j/60),((i+1)/75,j/60),((i+1)/75,(j+1)/60),(i/75,(j+1)/60)]
    mesh_obj('map',V,F,m,True,uv); X=lambda px: (px/3000-.5)*sx; Yp=lambda py: (.5-py/2400)*sy; rng=np.random.default_rng(12); P=[house(rng.uniform(82,104),rng.uniform(62,72),42,i%6,i%3,0,1+(i%3==0),i,chim=True,porch=True) for i in range(8)]   # same numbers as in lib/mapplan.py
    PL=json.load(open(TX+'mapplan.json')); HS=[(dup(P[h['i']],(h['a'][0],h['a'][1],.45),(0,0,h['rz']),h['sc']),h) for h in PL['houses']]
    for p in P: p.location=(0,0,-1e4); p.hide_render=True
    C_=church.church(0); C_.scale=(.10,)*3; C_.location=(X(1010),Yp(1210),.45); C_.rotation_euler=(0,0,.3); tr=[bush(f'tr{i}',30,1000,i,(.040,.080,.014),(.105,.135,.025),4.2) for i in range(2)]; ok=lambda x,y: math.hypot(X(x)+66,Yp(y)+102)>20.5 and math.hypot(x-1010,y-1210)>290 and all(abs(x-a)>112 or abs(y-b)>106 for a,b,_ in mapplan.START+mapplan.SLOT) and min(abs(y-732),abs(y-1655),abs(x-1290))>34 and all(abs(x-a)>34 for a in((621,) if y<900 or y>1500 else (575,)))
    pts=[(x,y) for x,y in zip(rng.uniform(400,1420,900),rng.uniform(520,1960,900)) if ok(x,y)][:44]+[(x,y) for x,y in zip(rng.uniform(1560,2540,900),rng.uniform(540,1880,900)) if ok(x,y) and ((y<655 and x<2380) or y>1775 or x>2445)][:20]; TR=garden.scatter(tr,[(X(x),Yp(y),1.4) for x,y in pts],(.07,.13),2,tilt=.1)
    # compass and pins
    br=brass('cpb',rough=.18); cp=empty('CP',(-66,-102,.6)); par(cp,turn('cpr',[(0,0),(15,0),(15.6,.6),(15.6,4.2),(15,5),(13.8,5),(13.6,4.2),(13.4,1.4),(0,1.4)],mat=br,seg=120)); par(cp,turn('cpf',[(0,1.5),(13.3,1.5)],mat=paint('cpw',(.82,.78,.68),.5),seg=80)); bk=paint('cpk',(.02,.02,.022),.5); rd=paint('cprd',(.50,.02,.015),.35,.4)
    for i in range(72): a=2*pi*i/72; L=2.2 if i%18==0 else 1.4 if i%6==0 else .8; q=box('tk',(.22 if i%6 else .4,L,.05),((12.4-L/2)*math.sin(a),(12.4-L/2)*math.cos(a),1.56),bk,0); q.rotation_euler=(0,0,-a); par(cp,q)
    for ch,a in(('N',0),('E',pi/2),('S',pi),('W',-pi/2)): q=text('ct',ch,3.6,rd if ch=='E' else bk,.03); q.location=(8.2*math.sin(a),8.2*math.cos(a),1.58); par(cp,q)
    nd=empty('ND',(0,0,2.8),cp); par(nd,mesh_obj('n1',[(-1.0,0,0),(1.0,0,0),(0,10.2,0),(0,0,.35)],[(0,1,3),(1,2,3),(2,0,3),(0,2,1)],rd),mesh_obj('n2',[(-1.0,0,0),(1.0,0,0),(0,-10.2,0),(0,0,.35)],[(1,0,3),(2,1,3),(0,2,3),(0,1,2)],steel('ndst')),cyl('np',.9,1.2,(0,0,.2),'Z',br,.2,24))
    softbox('key',(-150,-60,190),(0,0,0),46,330000,(1,.82,.60)); softbox('rim',(190,150,120),(0,0,0),70,260000,(.55,.75,1)); softbox('fr',(40,-240,150),(0,0,0),60,70000,(1,.95,.88))
    def anim(t):
        nd.rotation_euler=(0,0,.10*math.sin(t*7)*math.exp(-t*.5)+.02*math.sin(t*3))
        for q,h in HS:
            u=min(1,max(0,(t-h['t0'])/PL['dur'])); x,y,z,v=mapplan.pose(u,h['a'],h['b'],h['c'],h['H']); w=min(1,max(0,(u-.09)/.82)); q.location=(x,y,.45+z); q.rotation_euler=(0,-.15*math.cos(pi*w)*mapplan.ss(u/.14)*mapplan.ss((1-u)/.14),h['rz']+.10*math.sin(v*pi))
    return dict(cam=move(dict(pos=(-118,-206,214),tgt=(-26,-14,0),lens=38,focus=(-30,-10,4),ap=.8,roll=.03),dict(pos=(-40,-240,258),tgt=(10,-14,0),lens=38,focus=(8,0,4),ap=.8,roll=-.02)),anim=anim,ids=[h[0] for h in HS]+[nd],spp=32,anchors=dict(old=(X(820),Yp(1180),14),new=(X(2000),Yp(700),12),comp=(-28,-88,6)))
# 7 golden hour round the church
def k07():
    c=(430,-690); P,W=convoy(); roadside(c,far=(0,100),people=150,st=700,seed=9); d=(-.78,.42,-.30); daylight(d,9.0,(1,.72,.43)); workers([(150,-150,2.3,'point'),(-120,-215,-.3,'stand'),(196,-40,1.9,'stand')]); fl=Flag((248,-420,-6),3.0,-.5,0,False); softbox('ff',(-200,-900,200),(0,-150,120),180,1500000,(.75,.86,1))
    def anim(t): P.location=(0,70-V20*.8*t,0); fl.set(t*5)
    return dict(clip=30000,cam=move(dict(pos=(470,-650,150),tgt=(-10,60,158),lens=33,focus=(0,-80,130),ap=.6,roll=.0),dict(pos=(250,-760,120),tgt=(-16,60,160),lens=33,focus=(0,-90,130),ap=.6)),anim=anim,ids=[P]+fl.ids,spp=30,bounces=4)
# 8 the red shingles, close (1 unit = 1 cm)
def k08():
    d=(.80,.20,-.62); daylight(d,13,(1,.77,.50),amb=.45); rng=np.random.default_rng(7)
    def sh():
        m,t,b=pmat('shing',(.3,.03,.02),.78,Specular_IOR_Level=.25); v=_coord(t); oi=t.add('ShaderNodeObjectInfo').outputs['Random']; g=_noise(t,_coord(t,(9,1.5,.55)),1.0,7,.72); n=_noise(t,v,.20,7,.7); c=_mix(t,oi,(.255,.021,.012),(.120,.010,.008)); c=_mix(t,_map(t,g,.46,.66,0,.85),c,(.060,.008,.007)); c=_mix(t,_map(t,n,.56,.74,0,.6),c,(.30,.085,.055)); c=_mix(t,_math(t,'MULTIPLY',_map(t,_noise(t,_coord(t,(3.2,1.2,.5)),1.0,8,.8),.58,.74,0,.55),_map(t,oi,.55,1,0,1)),c,(.21,.155,.135)); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':v}); c=_mix(t,_map(t,sx.outputs[2],-6.6,-4.6,.75,0),c,(.060,.012,.010)); t.link(c,b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',g,_math(t,'MULTIPLY',n,.3)),.42); return m
    m=cached('shing',sh); P=[]
    for k_ in range(12):
        w=rng.uniform(8.5,14.5); nx,nz=14,18; V=[];F=[]; f0=rng.uniform(0,9)
        for side in(0,1):
            for j in range(nz+1):
                for i in range(nx+1): u=i/nx-.5; z=-6.8+25*j/nz; th=2.3*(1-j/nz)+.35; e=(.55*noise.noise(Vector((u*4,f0,1)))+.18*noise.noise(Vector((u*14,f0,2)))) if j==0 else 0; V.append((u*w+.10*noise.noise(Vector((z*.4,f0,side)))*(1 if abs(u)>.45 else 0),(-th if side==0 else 0)+.10*noise.noise(Vector((u*5,z*.12,f0)))+.25*u*u*math.sin(f0),z+e))
        n=(nx+1)*(nz+1)
        for j in range(nz):
            for i in range(nx): a=j*(nx+1)+i; F+=[(a,a+1,a+nx+2,a+nx+1),(n+a+1,n+a,n+a+nx+1,n+a+nx+2)]
        for i in range(nx): F.append((i+1,i,n+i,n+i+1))
        for j in range(nz): a=j*(nx+1); F+=[(a,a+nx+1,n+a+nx+1,n+a),(a+nx+nx+1,a+nx,n+a+nx,n+a+nx+nx+1)]
        P.append((mesh_obj('shg',V,F,m,True),w)); P[-1][0].data.set_sharp_from_angle(angle=.6)
    for r_ in range(-6,24):
        x=-170+rng.uniform(0,8)
        while x<190:
            o,w=P[rng.integers(12)]; z=r_*13+rng.normal(0,.35); 
            if not(74<x+w/2<176 and 52<z+4<196): q=dup(o,(x+w/2,rng.normal(0,.12),z),(math.radians(4.4)+rng.normal(0,.014),rng.normal(0,.014),rng.normal(0,.022)))
            x+=w+rng.uniform(.35,1.1)
    for o,_ in P: o.location=(0,0,-1e4); o.hide_render=True
    box('back',(420,2,420),(0,3.0,120),pmat('bk',(.02,.006,.004),.95)[0],0); wh=paint('winw',(.78,.75,.68),.42,.25,.1,.1,.12,grain=.02,grain_s=3,wear=(.38,.30,.24),wear_lo=.53,wear_hi=.58); gl=paint('wing',(.012,.016,.022),.03,1.0,.01,.02); box('gl',(100,1,144),(125,-.4,124),gl,0)
    for x in(76,126,174): box('wv',(9 if x!=126 else 7,6 if x!=126 else 5,152),(x,-3,124),wh,.5,3)
    for z in(50,88,124,160,198): box('wh_',(108 if z in(50,198) else 100,6.5 if z in(50,198) else 4,9 if z in(50,198) else 3.4),(125,-3.2,z),wh,.5,3)
    for x in(100,151): box('wv2',(3.4,4,144),(x,-2.4,124),wh,.4,3)
    box('sill',(122,13,5),(125,-7,43),wh,.8,3); softbox('sky',(-60,-260,220),(0,0,90),150,110000,(.60,.76,1)); softbox('w',(-190,-26,190),(0,0,80),18,260000,(1,.74,.44))
    return dict(cam=move(dict(pos=(-58,-92,30),tgt=(-14,0,56),lens=42,focus=(-20,-1,52),ap=.55,roll=.05),dict(pos=(34,-172,86),tgt=(66,0,108),lens=38,focus=(60,-1,104),ap=.55,roll=-.01)),spp=30,bounces=4)
# 9 the wheels
def k09():
    kland.DARKSTONES=True; c=(-114,-42); P,W=convoy(hi=True,spin=True); roadside(c,far=(-60,100),people=90,st=0,seed=4,pside=(1,)); stones(c,(-90,0),2400,42,300,3,(.05,.24),13,1.25); d=(.66,.48,-.40); daylight(d,8.5); softbox('ff',(-170,-130,18),(-92,-10,6),30,190000,(1,.80,.55)); softbox('sk',(-150,50,12),(-92,10,5),30,50000,(.60,.80,1))
    def anim(t): P.location=(0,150-10.0*t,0); spin(W,None,P,t,10.0)   # slow and heavy; fast wheels turn too far between two rendered frames
    return dict(cam=move(dict(pos=(-112,-40,3.4),tgt=(-91,2,6.4),lens=27,focus=(-94,-16,4.4),ap=.075,roll=.05),dict(pos=(-117,-50,4.4),tgt=(-90,0,7.4),lens=27,focus=(-94,-20,4.4),ap=.075,roll=.0)),anim=anim,ids=[P]+W,spp=32,bounces=5)
# 10 five kilometres, from the air
def k10():
    c=(-560,-1120); P,W=convoy(); roadside(c,y0=-900,y1=2600,far=(0,0),people=420,st=0,seed=12,dens=.8,py=(-800,1700),gk=dict(x0=-7000,x1=7000,y1=11000)); village([(420,420),(520,760),(640,300),(460,1050),(700,980),(860,560),(-460,520),(-560,900),(-480,1250),(-700,640),(620,1350),(900,1250)],9); d=(.86,.26,-.27); daylight(d,16.0,amb=.55); workers([(-196,-120,.6,'stand'),(130,-190,2.2,'stand'),(-60,-215,-.2,'stand')])
    def anim(t): P.location=(0,190-V20*2.6*t,0)
    return dict(clip=30000,cam=move(dict(pos=(-560,-1090,820),tgt=(-10,110,70),lens=37,focus=(0,0,60),ap=.5,roll=.03),dict(pos=(-400,-1180,760),tgt=(0,70,60),lens=37,focus=(0,0,60),ap=.5,roll=-.01)),anim=anim,ids=[P],spp=30,bounces=4,anchors=dict(r0=(0,1500,2),r1=(0,-900,2)))
# 11 half a kilometre an hour (1 unit = 1 cm)
def dialtex():
    S=2048; im=Image.new('RGB',(S,S),(13,14,16)); d=ImageDraw.Draw(im); c=S/2; an=lambda v: math.radians(225-27*v); f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',150); g=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',88); W_=(236,232,220)
    a0,a1=[-math.degrees(an(v)) for v in(4,6)]; d.arc((c-905,c-905,c+905,c+905),a0,a1,fill=(70,170,95),width=58)
    for i in range(0,51):
        v=i/5; a=an(v); L=130 if i%5==0 else 70; w=16 if i%5==0 else 7; r1,r0=850,850-L; d.line((c+r0*math.cos(a),c-r0*math.sin(a),c+r1*math.cos(a),c-r1*math.sin(a)),fill=W_,width=w)
    for v in range(0,11): a=an(v); d.text((c+590*math.cos(a),c-590*math.sin(a)),str(v),font=f,fill=W_,anchor='mm')
    d.text((c,c+330),'km/h',font=g,fill=(190,186,176),anchor='mm'); w=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',70); d.text((c,c-330),'walking',font=w,fill=(100,205,125),anchor='mm'); im.save(TX+'dial.png')
def k11():
    dialtex(); hdri('interior_soft',.30,.9,cam=('interior_soft',.012,.9)); R=9.0; P=empty('DIAL'); face_=mesh_obj('df',[(R*math.cos(a),0,R*math.sin(a)) for a in np.linspace(0,2*pi,97)[:-1]],[tuple(range(96))],imgmat('dialm',TX+'dial.png',.55),False,[(.5+.5*math.cos(a),.5+.5*math.sin(a)) for a in np.linspace(0,2*pi,97)[:-1]]); par(P,face_); ch=chrome('dch',rough=.09); par(P,turn('bez',[(9.0,-.05),(9.0,1.3),(9.3,1.9),(9.9,2.1),(10.5,1.8),(10.8,1.0),(10.8,-1.2),(9.0,-1.2)],axis='Y',mat=ch,seg=160,smooth_n=4)); [setattr(o,'rotation_euler',(pi/2,0,0)) for o in P.children if o.name.startswith('bez')]
    par(P,turn('ring',[(9.0,.02),(8.9,.9),(9.02,1.5)],axis='Y',mat=paint('dkr',(.01,.01,.011),.35,.3),seg=120)); [setattr(o,'rotation_euler',(pi/2,0,0)) for o in P.children if o.name.startswith('ring')]
    N=empty('NEEDLE',(0,-.62,0),P); rd=paint('ndr',(.70,.035,.008),.32,.4); nd=plate('nd',[(-1.9,-.26),(-1.9,.26),(0,.24),(7.3,.05),(7.3,-.05),(0,-.24)],.16,.04,rd); par(N,nd); hub=turn('nh',[(0,.55),(.75,.5),(1.0,.2),(1.0,-.3),(0,-.3)],mat=paint('nhb',(.012,.012,.013),.28,.5),seg=60,smooth_n=4); hub.rotation_euler=(pi/2,0,0); par(N,hub); pass
    lea=paint('dash',(.030,.026,.024),.62,.08,.15,.4,.25,grain=.07,grain_s=1.6); box('dash',(90,3,60),(0,1.9,0),lea,.5); wd=woodm('dashw','oak',(.36,.17,.08),(.5,1.1,.9),(.05,.05,.05),coat=.9,rmul=.6); box('dw',(90,2.0,9),(0,.2,-17.5),wd,.6); box('dt',(90,14,3),(0,-4,17.5),lea,1.4,5)
    for x in(-24.5,24.5): q=turn('b2',[(6.4,0),(6.4,1.0),(6.9,1.5),(7.5,1.4),(7.8,.8),(7.8,-.6),(6.4,-.6)],(x,0,-1),mat=ch,seg=120,smooth_n=4); q.rotation_euler=(pi/2,0,0); z=turn('b3',[(0,.05),(6.4,.05)],(x,0,-1),mat=paint('dkf',(.012,.013,.015),.5,.2),seg=80); z.rotation_euler=(pi/2,0,0); n=box('b4',(.3,.2,5),(x-.4,-.4,.8),rd,.05); n.rotation_euler=(0,.7,0)
    for x in(-12.6,12.6): screw('ds',.55,(x,.3,-10.4),'Y',steel('dsst'),.6); screw('ds',.55,(x,.3,10.4),'Y',steel('dsst'),1.4)
    softbox('key',(-22,-30,30),(0,0,0),11,9500,(1,.82,.60)); softbox('rim',(30,-14,18),(0,0,0),14,9000,(.52,.74,1)); softbox('fr',(3,-46,-6),(0,0,0),12,1500,(1,.95,.9)); light_point('ds_',(0,-2.6,8.4),1.0,240,(1,.72,.42),'amb')
    def anim(t): v=.5*min(1,max(0,(t-.10)/.5))**.6+.055*math.sin(t*31)*math.exp(-abs(t-.7))+.030*math.sin(t*47); N.rotation_euler=(0,-math.radians(225-27*max(0,v)),0)
    return dict(cam=move(dict(pos=(-9.5,-34,5.5),tgt=(-1.4,0,-.9),lens=46,focus=(-4,-.6,-3),ap=.10,roll=.05),dict(pos=(-4.0,-29.5,2.0),tgt=(-1.6,0,-1.2),lens=46,focus=(-4,-.6,-3),ap=.10,roll=.01)),anim=anim,ids=[N],spp=36,anchors=dict(tip=(7.3*math.cos(math.radians(211.5)),-.6,7.3*math.sin(math.radians(211.5)))))
# 12 the crowd
def k12():
    c=(-372,-250); P,W=convoy(); roadside(c,far=(0,60),people=150,st=0,seed=21,pside=(1,),py=(-300,900),dens=.6); d=(.58,.62,-.36); daylight(d,8.5); rng=np.random.default_rng(14); X=[]
    K=[person(i,('flag','phone','flag','stand','flag','flag','phone','stand','flag','point')[i%10],hi=True) for i in range(12)]; ang=math.atan2(60-c[1],0-c[0]); u=(math.cos(ang),math.sin(ang)); v=(-u[1],u[0])
    for row,(dist,n,wd) in enumerate(((58,4,30),(86,6,52),(118,8,80),(140,9,104))):
        for i in range(n):
            s=(-.5+(i+.5)/n)*wd*1.25+rng.normal(0,2.2); x,y=c[0]+u[0]*(dist+rng.normal(0,5))+v[0]*s,c[1]+u[1]*dist+v[1]*s
            if x>-RW-14: continue
            q=dup(K[rng.integers(12)],(x,y,hgt(x,y)),(0,0,ang+pi/2+rng.normal(0,.16)),rng.uniform(.88,1.04)*(1 if rng.random()>.14 else .70)); X.append((q,q.rotation_euler.z,rng.uniform(0,6),rng.uniform(1.6,3.2)))
    for dist,sd,ki,tw in((25,-6.6,3,.10),(30,8.2,0,-.12),(41,-15.5,6,.05),(44,17.0,7,.0)):      # heads and shoulders right in front of the camera, far out of focus
        x,y=c[0]+u[0]*dist+v[0]*(-sd),c[1]+u[1]*dist+v[1]*(-sd); q=dup(K[ki],(x,y,hgt(x,y)),(0,0,ang+pi/2+tw),1.02); X.append((q,q.rotation_euler.z,rng.uniform(0,6),1.7))
    for o in K: o.location=(0,0,-1e4); o.hide_render=True
    softbox('ff',(-520,-420,120),(-300,-180,20),90,420000,(1,.86,.66))
    def anim(t):
        P.location=(0,140-V20*1.6*t,0)
        for q,a,ph,w in X: q.rotation_euler=(.018*math.sin(t*w*1.4+ph),.05*math.sin(t*w*1.9+ph),a+.05*math.sin(t*w+ph))
    return dict(cam=move(dict(pos=(c[0],c[1],hgt(*c)+19.5),tgt=(-40,50,96),lens=30,focus=(-120,-30,60),ap=.85,roll=.02),dict(pos=(c[0]+7,c[1]-15,hgt(*c)+20.5),tgt=(-40,40,98),lens=30,focus=(-120,-30,60),ap=.85,roll=-.01)),anim=anim,ids=[P]+[x[0] for x in X],spp=30,bounces=4)
# 13 the king: a crown, the church far behind it (1 unit = 1 cm, small model church)
def k13():
    d=(.70,.50,-.46); daylight(d,7.0,(1,.78,.52)); K=stove.crown(); stove.cushion((.012,.030,.14)); K.location=(0,0,3.2); K.rotation_euler=(.02,-.03,-.25); st=paint('stonep',(.30,.285,.265),.85,0,var=.1,scale=.4,grain=.10,grain_s=2.0); box('ped',(46,38,30),(0,4,-15),st,1.2,4); C_=church.church(0); C_.scale=(.20,)*3; C_.location=(26,190,-16); C_.rotation_euler=(0,0,-.35); box('gr',(900,900,2),(0,300,-17),pmat('g13',(.16,.14,.115),.95)[0],0)
    f1=Flag((-24,34,-20),3.3,-.15,0,False); f2=Flag((34,66,-26),3.6,-.35,1.7,False); g=garden.leafmat('kgr',(.085,.115,.020),(.18,.165,.040),.5,.45,(.33,.29,.09),16); G=[garden.clump(f'kg{i}',40,14,rng_u,1.0,g,i,.5) for i,rng_u in enumerate((14,18,22))]; rng=np.random.default_rng(3); garden.scatter(G,[(x,y,-17) for x,y in zip(rng.uniform(-90,90,260),rng.uniform(50,170,260))],(.6,1.3),4,tilt=.12)
    softbox('key',(-40,-30,46),(0,0,9),13,22000,(1,.84,.62)); softbox('fr',(10,-60,20),(0,0,9),16,5200,(.80,.90,1)); gl=softbox('glint',(-40,-46,12),(0,0,8),4,6000,(1,.95,.88),46)
    def anim(t): x=-44+t*62; gl.location=(x,-46,14); gl.rotation_euler=(Vector((0,0,8))-Vector((x,-46,14))).to_track_quat('-Z','Y').to_euler(); f1.set(t*5); f2.set(t*5+1.7)
    return dict(cam=move(dict(pos=(9,-78,17),tgt=(1,0,13.5),lens=50,focus=(0,-9,8),ap=.55,roll=.0),dict(pos=(-6,-72,15),tgt=(1,0,13.5),lens=50,focus=(0,-9,8),ap=.55)),anim=anim,ids=f1.ids+f2.ids,spp=36,bounces=7,trans=7)
# 14 the bill
PAID=942   # frame where the stamp lands: on the word "pays"
def billtex():
    W,H=1500,2000; a=paper_noise(W,H,14,(240,236,226),.45); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',190); g=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',62); h=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',74)
    d.text((150,330),'THE BILL',font=f,fill=235); d.line((150,560,W-150,560),fill=235,width=10); d.text((150,592),'For: moving a town',font=g,fill=215); d.text((150,674),'To: LKAB, the mining company',font=g,fill=215)
    for i,(p,q) in enumerate((('1 church','672 tonnes'),('1 trip','5 km'),('1 town centre','moving east'))): y=800+i*118; d.text((150,y),p,font=h,fill=230); d.text((745,y),q,font=h,fill=230); d.line((150,y+96,W-150,y+96),fill=120,width=4)
    a=ink(a,L,(30,32,40),2); cv2.imwrite(TX+'bill.png',a[...,::-1].clip(0,255).astype(np.uint8)); S=Image.new('L',(1200,420),0); e=ImageDraw.Draw(S); e.rounded_rectangle((20,20,1180,400),34,outline=255,width=22); e.rounded_rectangle((56,56,1144,364),20,outline=255,width=7); q=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',182); w=e.textlength('LKAB PAYS',font=q); b=e.textbbox((0,0),'LKAB PAYS',font=q); e.text((600-w/2,210-(b[1]+b[3])/2),'LKAB PAYS',font=q,fill=255); S=S.resize((740,259),Image.LANCZOS).rotate(9,expand=True,resample=Image.BICUBIC); L=Image.new('L',(W,H),0); L.paste(S,(377,1220)); m=np.array(L).astype(np.float32)/255; n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32),(0,0),5)*7; m*=np.clip(.93+n*.55+cv2.GaussianBlur(np.random.default_rng(6).normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)*.5,.10,1); b=a*(1-m[...,None]*.93)+np.array((20,120,62),np.float32)*m[...,None]*.93; cv2.imwrite(TX+'bill2.png',b[...,::-1].clip(0,255).astype(np.uint8))
def orelump(r,loc,seed=1):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1.0); 
    for v in bm.verts: c=v.co.copy(); q=noise.cell(c*1.9+Vector((seed,0,0))); v.co=c*(1+.30*noise.noise(c*1.1+Vector((seed,1,2)))+.16*(abs(noise.noise(c*2.6+Vector((3,seed,1))))-.2)+.05*noise.noise(c*8)); v.co.z*=.78; v.co.x*=1.18
    me=D.meshes.new('ore'); bm.to_mesh(me); bm.free(); o=D.objects.new('ore',me); link(o); shade(o,30)
    def om(): m,t,b=pmat('orem',(.05,.05,.06),.4,.8); v=_coord(t); n=_noise(t,v,1.6,8,.75); n2=_noise(t,v,7,6,.8); vo=t.add('ShaderNodeTexVoronoi',inp={'Vector':v,'Scale':9.0}); c=_mix(t,_map(t,n,.4,.65,0,1),(.030,.033,.042),(.110,.118,.140)); c=_mix(t,_map(t,n2,.62,.74,0,.8),c,(.20,.085,.040)); t.link(c,b.inputs['Base Color']); t.link(_map(t,vo.outputs['Distance'],.1,.6,.10,.55),b.inputs['Roughness']); _bump(t,b,_math(t,'ADD',n,_math(t,'MULTIPLY',vo.outputs['Distance'],.7)),.35); return m
    o.data.materials.append(cached('orem',om)); o.scale=(r,)*3; o.location=loc; return o
def hide(o,v):
    o.hide_render=v
    for c in o.children: hide(c,v)
def k14():
    billtex(); hdri('interior_soft',.32,.9,cam=('interior_soft',.02,.9)); bench(0,(320,240,6),(0,20),(.40,.26,.17),val=.55,coat=.45,sc=.03); A=sheet('ord','bill.png',30,40,(0,0,.1),.10,1.0,2); B=sheet('ord2','bill2.png',30,40,(0,0,.1),.10,1.0,2); S=stamp(); S.scale=(1.2,)*3; orelump(4.6,(-12.6,20.8,3.4),3); orelump(2.0,(-4.6,21.4,1.5),7); orelump(1.3,(-17.4,13.2,1.0),11)
    hh=empty('HH',(14.5,28.5,0)); ym=paint('hhy',(.72,.40,.015),.22,.7,.06,.10,.15,dust=.25,dustc=(.2,.17,.15)); par(hh,turn('dome',[(10.6,0),(10.9,.5),(10.6,3.2),(9.4,6.8),(6.6,10.0),(3,11.6),(0,12.0)],mat=ym,seg=100,smooth_n=6)); brm=turn('brim',[(8.8,.45),(10.4,.2),(13.2,-.3),(13.5,0),(13.2,.35),(10.9,1.0),(8.8,1.5)],mat=ym,seg=100,smooth_n=3); brm.scale=(1.0,1.12,1); par(hh,brm); [par(hh,tube('rg',[(s*2.6,-10.0,4.4),(s*2.7,-6.6,10.4),(s*2.7,0,12.5),(s*2.7,6.6,10.4),(s*2.6,10,4.4)],.55,ym)) for s in(-1,0,1)]; hh.rotation_euler=(0,0,.5)
    softbox('key',(-36,8,44),(0,0,0),16,17000,(1,.84,.63)); softbox('cool',(38,30,34),(0,0,2),24,14000,(.60,.78,1)); softbox('fr',(6,-50,34),(0,0,4),20,3600,(1,.94,.88)); c,s_=math.cos(.10),math.sin(.10); px,py=(.24,-8.12); hx,hy=px*c-py*s_,px*s_+py*c
    def anim(t):
        f=t*30+909; A.hide_render=f>=PAID; B.hide_render=not A.hide_render
        if f<PAID: u=max(0,min(1,(f-(PAID-15))/15)); z=34*(1-u**2.4)
        elif f<PAID+4: z=0
        else: u=min(1.5,(f-PAID-4)/10); z=36*u**1.7
        y=0 if f<PAID+4 else -9*min(1.5,(f-PAID-4)/10)**1.5; hide(S,f>PAID+17); S.location=(hx+.25*z*.35,hy+y,.42+z); S.rotation_euler=(0,.010*z,.10+math.radians(9)+.004*z)
    return dict(cam=move(dict(pos=(5,-49,52),tgt=(-.4,.4,1),lens=46,focus=(-1,-5,1),ap=.20,roll=-.02),dict(pos=(0,-46,49),tgt=(-.6,-1.6,1),lens=46,focus=(-1,-8,1),ap=.20,roll=.01)),anim=anim,ids=[S],spp=34)
# 15 dusk: which building would you keep?
def k15():
    c=(-300,-640); P,W=convoy(1.25); d=(.80,-.35,-.16); hdri('sky_dusk',.62,skyrot(d),cam=('sky_dusk',1.15,skyrot(d))); ground(cam=c,x0=-6000,x1=6000,y1=8000); verge(-1000,1500,dens=.6,seed=5,cam=c); mountain(); rng=np.random.default_rng(3); H=[house(rng.uniform(84,122),rng.uniform(64,80),42,i%6,i%3,.8+rng.random()*1.0,1+(i%3==0),i) for i in range(8)]; pt=[(-300,-420,1.35),(-318,-210,1.40),(-330,10,1.35),(-330,230,1.30),(-345,460,1.4),(298,-400,-1.35),(315,-190,-1.3),(325,40,-1.4),(330,260,-1.3),(-470,120,1.3),(480,130,-1.3),(-500,420,1.2),(500,430,-1.3),(-420,700,1.4),(420,700,-1.4),(-620,650,1.2),(620,640,-1.2)]
    for i,(x,y,a) in enumerate(pt): q=dup(H[i%8],(x,y,hgt(x,y)-3),(0,0,a),1.15*rng.uniform(.95,1.1)); (i<9) and light_point(f'hl{i}',(x+(50 if x<0 else -50),y,hgt(x,y)+22),6,130000,(1,.55,.22),'win')
    for h in H: h.location=(0,0,-1e4); h.hide_render=True
    pm=paint('lpole',(.03,.03,.032),.5,.2)
    for i,(x,y) in enumerate(((-236,-560),(-236,-260),(-236,40),(-236,340),(236,-420),(236,-120),(236,180),(236,480))): z=hgt(x,y); s=1 if x<0 else -1; tube('lp',[(x,y,z),(x,y,z+58),(x+s*4,y,z+64),(x+s*14,y,z+66)],1.0,pm); g=sphm(2.4,(x+s*15,y,z+63.5),glow('lpg',(1,.70,.36),40),16); g.scale=(1.3,1.3,.6); g.lightgroup='win'; light_point('lpl',(x+s*15,y,z+60),3,260000,(1,.66,.32),'win')
    [spot('chf',(x,-395,2.5),(x*.45,-150,170),1500000,(1,.62,.30),58,1.0,4,'win') for x in(-125,125)]; pts=[(s*(RW+14+30*rng.random()),y) for s in(-1,1) for y in rng.uniform(-420,500,34)]; crowd(pts,[0 if x<0 else pi for x,y in pts],7)
    for o in D.objects:
        if o.type=='MESH' and any(m_ and m_.name.startswith(('chgl','hsgl')) for m_ in o.data.materials): o.lightgroup='win'
    fl=Flag((-150,-540,-8),3.0,.20,0,False); hide(fl.root,True)
    def anim(t): P.location=(0,60-V20*.35*t,0); fl.set(t*4.2)
    return dict(clip=30000,cam=move(dict(pos=(-150,-760,46),tgt=(-4,40,140),lens=33,focus=(0,-120,110),ap=.5,roll=.0),dict(pos=(-60,-1250,250),tgt=(2,0,104),lens=33,focus=(0,-120,110),ap=.5)),anim=anim,ids=[P]+fl.ids,groups=('amb','win'),spp=34,bounces=4)
# 16 tea in a birch cup, outdoors in the north (1 unit = 1 cm)
def kuksa(loc=(0,0,0),rz=0):
    P=empty('KUKSA',loc); P.rotation_euler=(0,0,rz); w=woodm('burl','birch',(.78,.42,.19),(.5,1.25,.80),(.055,.055,.055),rot=.5,bump=.03,coat=.55,dirt=.45); w2=woodm('burl2','birch',(.60,.30,.13),(.5,1.2,.62),(.055,.055,.055),rot=.5,bump=.03,coat=.35,dirt=.6)
    par(P,turn('bowl',[(0,0),(1.8,.02),(3.0,.35),(4.3,1.6),(4.95,3.4),(5.05,4.9),(4.95,5.55),(4.72,5.72),(4.45,5.60),(4.38,4.9),(4.25,3.6),(3.6,1.9),(2.2,1.0),(0,.85)],mat=w,seg=140,smooth_n=6)); hd=plate('hdl',sm([(3.9,-1.6),(6.4,-1.75),(9.0,-1.55),(10.7,-.75),(11.0,.35),(10.2,1.25),(8.0,1.55),(5.8,1.65),(3.9,1.7)],9),1.5,.52,w,holes=[circ(.74,34,(6.55,0)),circ(.74,34,(8.75,0))],plane='XY',deg=60,bres=5); hd.location=(0,0,4.75); hd.rotation_euler=(0,-.05,0); par(P,hd)
    par(P,turn('tie',[(4.5,4.75),(4.42,4.70),(0,4.70)],mat=cached('teav',lambda: pmat('teav',(.40,.105,.014),.02,0,Transmission_Weight=.75,IOR=1.33,Coat_Weight=.3)[0]),seg=120)); par(P,tube('cord',[(10.0,.2,4.6),(11.3,.9,3.0),(11.9,.4,1.0),(11.2,-1.2,.35),(9.2,-2.0,.3)],.17,paint('lcord',(.10,.045,.02),.7,.1),res=6)); return P
def k16():
    d=(.72,.34,-.36); daylight(d,6.5,(1,.76,.48)); wd=woodm('plank','oak',(.62,.55,.48),(.5,.55,.70),(.030,.030,.030),coat=0,bump=.12,dirt=.7,rot=0)
    for i in range(-5,9): box('pl',(260,12.6,4),(rng16(i)*3,i*13.0,-2+.12*rng16(i+3)),wd,.5)
    kuksa((0,0,0),-.42); fl=Flag((-6.8,17.0,0),.66,-.10,0); rng=np.random.default_rng(5); bl=turn('bl',[(0,0),(.35,.04),(.52,.35),(.50,.62),(.30,.86),(.16,.84),(.14,.74),(0,.72)],mat=pmat('blue',(.028,.040,.115),.45,Coat_Weight=.15)[0],seg=28,smooth_n=3); lb=pmat('ling',(.50,.018,.016),.18,Coat_Weight=.7)[0]; li=sphm(.42,(0,0,0),lb,20)
    pl=turn('pl_',[(0,.3),(5.2,.3),(6.2,1.6),(6.6,2.2),(6.4,2.25),(5.0,.75),(0,.7)],(10.2,17,0),mat=woodm('burl','birch'),seg=100,smooth_n=5)
    for i in range(190): r_=4.6*math.sqrt(rng.random()); a=rng.random()*6.3; o=bl if rng.random()<.62 else li; dup(o,(10.2+r_*math.cos(a),17+r_*math.sin(a),1.0+(1-(r_/4.8)**2)*2.2*rng.random()+.3),(rng.random()*2,rng.random()*2,rng.random()*6),rng.uniform(.85,1.2))
    for x,y,o in((5.4,-5.8,bl),(6.6,-6.9,li),(-6.8,-4.4,li),(4.6,-7.4,li),(-7.8,-5.6,bl),(8.4,6.0,bl)): dup(o,(x,y,.42 if o is li else 0),(rng.random(),rng.random(),0),1.05)
    bl.location=li.location=(0,0,-1e3); lf=garden.leafmat('bleaf',(.30,.23,.020),(.42,.24,.020),.45,.5); V=[(-1.6,0,0),(-.5,.95,.12),(.7,.75,.10),(1.9,0,.02),(.7,-.75,.12),(-.5,-.95,.14),(0,0,-.05)]; l=mesh_obj('bl_f',V,[(0,6,1),(1,6,2),(2,6,3),(3,6,4),(4,6,5),(5,6,0)],lf,True); add_mod(l,'SUBSURF',levels=2,render_levels=2); l=apply(l); [dup(l,(x,y,.12),(.1,-.1,a),s) for x,y,a,s in((-5.6,-7.0,.6,1.1),(11.5,-2.6,2.2,.95),(-10.5,3.0,4.0,1.2))]; l.location=(0,0,-1e3)
    # fells far away
    for y0,h,c in((900,95,(.055,.075,.085)),(1500,190,(.085,.105,.135)),(2300,330,(.15,.175,.22))):
        nx=160; V=[];F=[]
        for i in range(nx+1): x=-2600+5200*i/nx; z=-60+h*(.55+.7*noise.noise(Vector((x*.0011,y0*.01,2)))+.25*noise.noise(Vector((x*.004,y0*.01,5)))+.06*noise.noise(Vector((x*.02,1,5)))); V+=[(x,y0,-400),(x,y0,z)]
        for i in range(nx): F.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh_obj('fell',V,F,pmat(f'fell{y0}',c,1.0)[0],True)
    softbox('win',(-24,14,24),(0,0,2),14,7000,(1,.90,.74)); softbox('rim',(18,22,14),(0,0,3),8,5200,(1,.86,.62)); softbox('fr',(4,-34,22),(0,0,3),14,3200,(.90,.95,1))
    def anim(t): fl.set(t*4.4)
    return dict(cam=move(dict(pos=(-4.0,-34,13.6),tgt=(2.0,0,.7),lens=38,focus=(0,-4.2,5),ap=.30,roll=.0),dict(pos=(1.0,-31.0,11.8),tgt=(2.2,0,.9),lens=38,focus=(0,-4.2,5),ap=.30)),anim=anim,ids=fl.ids,spp=34,bounces=6,anchors=dict(tea=(0,0,4.7)))
rng16=lambda i: math.sin(i*12.9898)*.5
G_=husq.geo
SHOTS={'k01':dict(f=(0,76),build=k01,kf=G_(0,76,11)),'k02':dict(f=(76,118),build=k02,kf=G_(76,118,9)),'k03':dict(f=(118,223),build=k03,kf=G_(118,223,13)),'k04':dict(f=(223,268),build=k04,kf=G_(223,268,8)),'k05':dict(f=(268,324),build=k05,kf=G_(268,324,12)),'k06':dict(f=(324,412),build=k06,kf=sorted(set(range(324,412,4))|{411})),'k07':dict(f=(412,516),build=k07,kf=G_(412,516,12)),
 'k08':dict(f=(516,597),build=k08,kf=G_(516,597,9)),'k09':dict(f=(597,668),build=k09,kf=G_(597,668,12)),'k10':dict(f=(668,748),build=k10,kf=G_(668,748,9)),'k11':dict(f=(748,808),build=k11,kf=G_(748,808,9)),'k12':dict(f=(808,864),build=k12,kf=sorted(set(G_(808,864,9))|{810,813,817,820,824,827,831,834,838,840,844,847,851,854,858,861})),'k13':dict(f=(864,909),build=k13,kf=sorted(set(G_(864,909,8))|{867,873,880,886,892,898,905})),
 'k14':dict(f=(909,972),build=k14,kf=[909,918,928,931,933,935,937,939,941,942,944,946,948,950,952,954,956,959,965,971]),'k15':dict(f=(972,1087),build=k15,kf=G_(972,1087,12)),'k16':dict(f=(1087,1161),build=k16,kf=G_(1087,1161,9))}
