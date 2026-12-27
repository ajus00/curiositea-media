"""Kiruna landscape, houses, people. 10 units = 1 m. The road runs along Y, the convoy drives towards -Y"""
from sets import *; import church, garden
from church import convoy, wheelp, trailer, face, beam, window, shmat, kids, dup_tree
RW=215   # half width of the gravel road
DARKSTONES=False   # greyer, rougher gravel (set by a shot before it builds its road)
def hgt(x,y,seed=0):
    d=max(0,abs(x)-RW-20); k=min(1,d/500); n=lambda s,o: noise.noise(Vector((x*s,y*s,seed+o))); return 7*n(.012,1)*min(1,d/60)+k*(60*n(.0016,3)+22*n(.006,7)+30*k)+.8*n(.05,5)-(3.5*math.exp(-((abs(x)-RW-34)/22)**2))
def ground(x0=-2600,x1=2600,y0=-1600,y1=4200,cam=(0,0),nx=230,ny=260,seed=0):
    f=lambda a,b,c,n: sorted({round(c+(b-c)*(i/n)**2.2,3) for i in range(n+1)}|{round(c+(a-c)*(i/n)**2.2,3) for i in range(n+1)}); X=f(x0,x1,cam[0],nx//2); Y=f(y0,y1,cam[1],ny//2); V=[(x,y,hgt(x,y,seed)) for y in Y for x in X]; w=len(X); F=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(Y)-1) for i in range(w-1)]
    def gm():
        m,t,b=pmat('kground',rough=.95,Specular_IOR_Level=.2); v=_coord(t); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':v}); ax=_math(t,'ABSOLUTE',sx.outputs[0]); e=_noise(t,v,.030,6,.7); edge=_map(t,_math(t,'ADD',ax,_math(t,'MULTIPLY',_math(t,'SUBTRACT',e,.5),46)),RW-6,RW+8,0,1,smooth=True)
        g1=_noise(t,v,.9,8,.8); g2=_noise(t,v,.045,6,.65); g3=_noise(t,v,6.0,4,.8); gr=_mix(t,_map(t,g1,.35,.7,0,1),(.150,.128,.108),(.285,.255,.225)); gr=_mix(t,_map(t,g2,.40,.66,0,.55),gr,(.115,.092,.074)); gr=_mix(t,_map(t,g3,.52,.72,0,.5),gr,(.36,.335,.31)); tk=_noise(t,_coord(t,(.055,.0016,1)),1.0,5,.6); gr=_mix(t,_map(t,tk,.50,.68,0,.42),gr,(.092,.077,.063)); gr=_mix(t,_map(t,_noise(t,_coord(t,(.09,.0022,1),loc=(7,3,0)),1.0,4,.6),.54,.70,0,.30),gr,(.30,.272,.24))
        s1=_noise(t,v,.02,7,.7); s2=_noise(t,v,.35,8,.8); so=_mix(t,_map(t,s1,.40,.62,0,1),(.085,.092,.026),(.150,.115,.036)); so=_mix(t,_map(t,s2,.42,.70,0,.7),so,(.040,.050,.012)); t.link(_mix(t,edge,gr,so),b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',g1,_math(t,'MULTIPLY',g3,.5)),1.1); return m
    o=mesh_obj('kground',V,F,cached('kground',gm),True); return o
def stones(cam,look_,n=2600,half=30,far=420,seed=3,size=(.12,.62),near=8,pw=1.7):
    """loose gravel near the camera"""
    rng=np.random.default_rng(seed); ms=[pmat(f'stn{i}',c,.85)[0] for i,c in enumerate(((.17,.148,.128),(.115,.10,.088),(.235,.21,.185)))] if not DARKSTONES else [paint(f'stnd{i}',c,.92,0,var=.1,scale=.55,grain=.22,grain_s=1.3,spec=.2) for i,c in enumerate(((.105,.092,.080),(.064,.057,.052),(.150,.134,.118)))]; P=[]
    for k in range(7):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.0); 
        for v in bm.verts: v.co*=1+.34*noise.noise(v.co*1.3+Vector((k*7,0,0))); v.co.z*=.62; v.co.x*=1.2
        me=D.meshes.new('stone'); bm.to_mesh(me); bm.free(); me.materials.append(ms[k%3]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.7); o=D.objects.new('stone',me); link(o); P.append(o)
    ax=math.atan2(look_[1]-cam[1],look_[0]-cam[0]); h2=math.radians(half); k=0
    while k<n:
        r=near+(far-near)*rng.random()**pw; a=ax+rng.uniform(-h2,h2); x,y=cam[0]+r*math.cos(a),cam[1]+r*math.sin(a)
        if abs(x)<RW+25: s=size[0]+(size[1]-size[0])*rng.random()**5; dup(P[rng.integers(7)],(x,y,hgt(x,y)+s*.15),(rng.normal(0,.3),rng.normal(0,.3),rng.random()*6.3),s); k+=1
        else: k+=.3
    for p in P: p.location=(0,0,-1e4); p.hide_render=True
def verge(y0,y1,sides=(-1,1),seed=1,dens=1.0,depth=900,cam=None,keep=None):
    """grass, dwarf birch and fireweed beside the road"""
    rng=np.random.default_rng(seed); g=garden.leafmat('kgr',(.085,.115,.020),(.18,.165,.040),.5,.45,(.33,.29,.09),9); P=[garden.clump(f'kg{i}',46,9,rng.uniform(5,9),.55,g,seed+i,.5) for i in range(5)]; bb=[bush(f'kb{i}',22,1500,seed+i,(.045,.075,.012),(.125,.140,.022),2.6) for i in range(3)]
    st=garden.leafmat('fws',(.10,.10,.03),(.15,.12,.04),.4,.5); fl=garden.leafmat('fwf',(.33,.045,.19),(.48,.10,.29),.5,.5); V=[];F=[];MI=[]
    for k in range(9):
        a=rng.random()*6.3; x,y=2.6*math.cos(a)*rng.random()**.5*2,2.6*math.sin(a)*rng.random()**.5*2; H=rng.uniform(8,13); lx,ly=rng.normal(0,.10,2)*H; b=len(V); V+=[(x-.09,y,0),(x+.09,y,0),(x+lx,y+ly,H)]; F.append((b,b+1,b+2)); MI.append(0)
        for i in range(12): u=.12+.45*i/12; c=(x+lx*u,y+ly*u,H*u); d=i*2.4; L=2.0*(1-u); b=len(V); V+=[c,(c[0]+L*.5*math.cos(d)-.18*math.sin(d),c[1]+L*.5*math.sin(d)+.18*math.cos(d),c[2]+.2),(c[0]+L*math.cos(d),c[1]+L*math.sin(d),c[2]+.1),(c[0]+L*.5*math.cos(d)+.18*math.sin(d),c[1]+L*.5*math.sin(d)-.18*math.cos(d),c[2]+.2)]; F.append((b,b+1,b+2,b+3)); MI.append(0)
        for i in range(34): u=.58+.40*i/34; c=(x+lx*u,y+ly*u,H*u); d=i*2.4; r=.95*(1.05-(u-.58)/.42*.8); b=len(V); q=rng.normal(0,.25); V+=[(c[0]+.1*math.cos(d),c[1]+.1*math.sin(d),c[2]),(c[0]+r*math.cos(d-.4),c[1]+r*math.sin(d-.4),c[2]+.3+q),(c[0]+r*1.2*math.cos(d),c[1]+r*1.2*math.sin(d),c[2]+.1),(c[0]+r*math.cos(d+.4),c[1]+r*math.sin(d+.4),c[2]-.3)]; F.append((b,b+1,b+2,b+3)); MI.append(1)
    fw=mesh_obj('fw',V,F,None,False); fw.data.materials.append(st); fw.data.materials.append(fl); fw.data.polygons.foreach_set('material_index',MI); A=[];B=[];Cc=[]
    for s in sides:
        n=int((y1-y0)*2.0*dens); 
        for _ in range(n): d=RW+6+depth*.5*rng.random()**2.4; x,y=s*d,rng.uniform(y0,y1); A.append((x,y,hgt(x,y)-.3))
        for _ in range(int((y1-y0)*.055*dens)): d=RW+60+depth*rng.random()**1.3; x,y=s*d,rng.uniform(y0,y1); (cam is None or math.hypot(x-cam[0],y-cam[1])>150) and B.append((x,y,hgt(x,y)-5))
        for _ in range(int((y1-y0)*.20*dens)): d=RW+14+130*rng.random()**1.4; x,y=s*d,rng.uniform(y0,y1); 
        c=[(rng.uniform(y0,y1),rng.uniform(16,120)) for _ in range(int((y1-y0)/90))]
        for yc,d0 in c:
            for _ in range(int(16*dens)): x,y=s*(RW+d0+rng.normal(0,16)),yc+rng.normal(0,30); (abs(x)>RW+8) and Cc.append((x,y,hgt(x,y)-.3))
    garden.scatter(P,A,(.7,1.5),seed+1,tilt=.12); garden.scatter(bb,B,(.5,1.5),seed+2,tilt=.12); garden.scatter([fw],Cc,(.75,1.35),seed+3,tilt=.12)
HC=((.285,.028,.016),(.50,.30,.055),(.62,.58,.50),(.12,.19,.13),(.10,.17,.27),(.42,.12,.03))
def house(w=90,d=70,h=46,col=0,roof=0,glow_=0,floors=1,seed=0,chim=True,porch=True):
    """small wooden house, front towards -Y, base at z=0. joined into few meshes"""
    m=paint(f'hs{col}',HC[col%len(HC)],.78,0,var=.1,scale=.10,grain=.12,grain_s=.8); wh=paint('hswh',(.74,.72,.67),.5,.15); rf=paint(f'hsrf{roof}',((.050,.040,.038),(.16,.045,.028),(.085,.09,.095))[roof%3],.65,.05,scale=.2); gl=cached(f'hsgl{glow_}',lambda: pmat(f'hsgl{glow_}',(.014,.018,.024),.05,0,Coat_Weight=1.0,Emission_Color=(1,.50,.17,1),Emission_Strength=glow_)[0]); st=paint('hsst',(.21,.20,.19),.9,0); O=[]; H=h*floors; r=.52*d
    O+=[box('b',(w,d,H),(0,0,H/2+5),m,.4,2),box('f',(w+2,d+2,6),(0,0,3),st,.4,2)]; sl=r/(d/2)
    for s in(-1,1): O+=[face([(s*w/2,-d/2,H+5),(s*w/2,d/2,H+5),(s*w/2,0,H+5+r)][::s],m,'g')]; O+=[face([(-w/2-6,s*(d/2+7),H+5-7*sl),(w/2+6,s*(d/2+7),H+5-7*sl),(w/2+6,0,H+6.5+r),(-w/2-6,0,H+6.5+r)][::-s],rf,'r',2.4)]; O+=[box('c',(3.4,3.4,H-3.4),(s*w/2,e*d/2,(H-3.4)/2+5),wh,.3,2) for e in(-1,1)]
    n=max(2,int(w/30))
    for f in range(floors):
        for i in range(n):
            x=-w/2+w*(i+.5)/n; z=5+f*h+h*.52
            for s in(-1,1):
                if porch and f==0 and s<0 and i==n//2: O+=[box('d',(12,1.6,26),(x,-d/2-.4,18),wh,.3,2),box('st',(18,12,3),(x,-d/2-6,3),st,.4,2),box('pr',(22,14,1.8),(x,-d/2-6,35),rf,.3,2)]+[box('pp',(1.6,1.6,30),(x+e*9,-d/2-12,19),wh,.2,2) for e in(-1,1)]; continue
                O+=[box('w',(14,1.4,18),(x,s*(d/2+.15),z),gl,.1,1),box('w1',(17,2.2,2),(x,s*(d/2+.4),z+10),wh,.2,2),box('w2',(17,2.2,2),(x,s*(d/2+.4),z-10),wh,.2,2),box('w3',(2,2.2,20),(x-8,s*(d/2+.4),z),wh,.2,2),box('w4',(2,2.2,20),(x+8,s*(d/2+.4),z),wh,.2,2),box('w5',(1.1,1.9,18),(x,s*(d/2+.4),z),wh,.1,1),box('w6',(14,1.9,1.1),(x,s*(d/2+.4),z+2),wh,.1,1)]
        for s in(-1,1): z=5+f*h+h*.52; O+=[box('w',(1.4,14,18),(s*(w/2+.15),0,z),gl,.1,1)]+[box('w1',(2.2,17,2),(s*(w/2+.4),0,z+e*10),wh,.2,2) for e in(-1,1)]+[box('w3',(2.2,2,20),(s*(w/2+.4),e*8,z),wh,.2,2) for e in(-1,1)]+[box('w5',(1.9,1.1,18),(s*(w/2+.4),0,z),wh,.1,1)]
    if chim: O+=[box('ch',(8,8,20),(w*.22,d*.10,H+r+4),paint('hsch',(.22,.085,.055),.85,0),.4,2),box('ch2',(10,10,2),(w*.22,d*.10,H+r+14),rf,.3,2)]
    return join(O,'house')
SK=((.62,.38,.27),(.48,.27,.18),(.70,.46,.35),(.25,.13,.08)); CLO=((.030,.045,.085),(.36,.030,.028),(.035,.095,.070),(.55,.34,.045),(.20,.20,.21),(.06,.055,.055),(.13,.24,.36),(.52,.50,.46),(.28,.10,.035),(.62,.17,.03)); 
def person(k=0,pose='stand',hv=False,hi=False):
    """standing figure, 17.5 units tall, faces -Y. pose: stand, flag, phone, point"""
    r=np.random.default_rng(100+k); cl=paint(f'cl{k%10}',CLO[k%10],.85,0,grain=.05,grain_s=5); tr=paint(f'tr{k%4}',((.022,.030,.055),(.028,.027,.028),(.10,.085,.065),(.055,.065,.085))[k%4],.88,0,grain=.03,grain_s=5); sk=paint(f'sk{k%4}',SK[int(r.integers(3))],.5,.1,var=.05); sh=rubber('shoe',(.03,.026,.024),.6); hr=paint(f'hr{k%4}',((.10,.055,.025),(.025,.018,.015),(.40,.27,.12),(.34,.33,.31))[k%4],.6,0); 
    if hv: cl=paint('hivis',(.75,.23,.012),.7,.1); tr=paint('hvtr',(.040,.045,.060),.85,0)
    n=36 if hi else 18; O=[]; ell=lambda rx,ry,z,y=0: [(rx*math.cos(a),y+ry*math.sin(a),z) for a in np.linspace(0,2*pi,n+1)[:-1]]
    def loftz(rows,m):
        V=[p for q in rows for p in ell(*q)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple((len(rows)-1)*n+j for j in range(n))]; return mesh_obj('pt',V,F,m,True)
    for s in(-1,1): O.append(tube('leg',[(s*.95,0,8.8),(s*1.08,-.10,5.0),(s*1.15,.12,.9)],.92,tr,res=4,smooth_n=5,radii=[1.12,.86,.66])); O.append(box('shoe',(1.05,2.7,.95),(s*1.18,-.45,.48),sh,.42,3))
    O.append(loftz([(1.78,1.22,7.4),(1.92,1.30,8.6),(1.80,1.22,10.2),(1.98,1.28,12.2),(2.16,1.22,13.4),(1.95,1.02,14.3),(1.25,.82,14.85),(.74,.72,15.1),(.70,.68,15.3)],cl))
    if hv: rf=glow('refl',(.75,.78,.75),.9); O.append(loftz([(1.96,1.31,9.9),(1.98,1.33,10.5)],paint('rfl',(.65,.68,.66),.3,.3)))
    arm={'stand':((2.55,.25,11.4),(2.45,-.5,8.7)),'flag':((3.0,-.9,12.6),(2.8,-1.9,15.6)),'phone':((2.6,-1.5,12.4),(.9,-3.0,15.2)),'point':((3.0,-2.0,13.6),(2.6,-4.6,14.4))}
    for s in(-1,1): pz=arm['stand'] if (s<0 and pose in('flag','point')) else arm[pose]; e,h=pz; O.append(tube('arm',[(s*1.85,0,13.9),(s*e[0],e[1],e[2]),(s*h[0],h[1],h[2])],.60,cl,res=4,smooth_n=6,radii=[1.15,.95,.72])); O.append(sphm(.46,(s*h[0],h[1]-.1,h[2]+.35*(1 if h[2]>12 else -1)),sk))
    O.append(cyl('nk',.50,1.0,(0,0,15.4),'Z',sk,.05,16)); hd=sphm(1,(0,-.08,16.75),sk,24); hd.scale=(.80,.95,1.14); O.append(hd); hat=k%3
    if hv: O.append(turn('hl',[(1.18,0),(1.22,.10),(1.02,.55),(.80,1.0),(.36,1.32),(0,1.38)],(0,-.05,16.95),mat=paint('helm',(.80,.78,.74),.3,.5),seg=30,smooth_n=3))
    elif hat==0: hh=sphm(1,(0,.10,16.95),hr,24); hh.scale=(.88,.98,1.10); O.append(hh)
    else: c2=paint(f'bn{k%5}',CLO[(k*3+1)%10],.9,0,grain=.10,grain_s=3.4); O.append(turn('bean',[(.93,-.35),(1.0,-.30),(1.02,.10),(.98,.35),(.86,.95),(.52,1.40),(0,1.56)],(0,.02,17.05),mat=c2,seg=30,smooth_n=3)); hat==2 and O.append(sphm(.34,(0,.02,18.75),c2))
    if pose=='phone': O.append(box('ph',(1.7,.12,.86),(0,-3.2,15.7),paint('phn',(.01,.01,.012),.15,.8),.05,2))
    if pose=='flag': 
        O.append(cyl('fs',.09,7.0,(2.8,-1.95,18.2),'Z',woodm('polew2','birch',(.9,.7,.45),scale=(.2,.2,.2)),.02,8)); b_=paint('fblue',(.0,.108,.32),.7,0); y_=paint('fyel',(.98,.60,0),.7,0); X0,Z0,w,h=2.9,18.6,4.8,3.0
        for a,b,c,d,m in((0,5/16,0,.4,b_),(0,5/16,.6,1,b_),(7/16,1,0,.4,b_),(7/16,1,.6,1,b_),(5/16,7/16,0,1,y_),(0,5/16,.4,.6,y_),(7/16,1,.4,.6,y_)):
            N=8; f=lambda u,v: (X0+u*w,-1.95+.35*math.sin(u*5+k)*u,Z0+v*h-.5*u*u); V=[f(a+(b-a)*i/N,q) for i in range(N+1) for q in(c,d)]; O.append(mesh_obj('ff',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],m,True))
    return join(O,'person')
def sphm(r,loc,mat,seg=16): o=turn('sp',[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,pi,seg//2+3)],mat=mat,seg=seg,deg=180); o.location=loc; return o
def crowd(pts,faces,seed=1,kinds=('stand','flag','phone','flag','stand','point'),n=14,hi=False):
    """pts: (x,y), faces: angle each looks towards"""
    rng=np.random.default_rng(seed); P=[person(i,kinds[i%len(kinds)],hi=hi) for i in range(n)]; O=[]
    for (x,y),a in zip(pts,faces): s=rng.uniform(.90,1.08)*(1 if rng.random()>.12 else .68); O.append(dup(P[rng.integers(n)],(x,y,hgt(x,y)),(0,0,a+pi/2+rng.normal(0,.22)),s))
    for p in P: p.location=(0,0,-1e4); p.hide_render=True
    return O
def mountain(y=3900,x0=-3400,x1=3400,h=430,seed=2,terr=True):
    """the iron mountain with its mined steps, plus low fells"""
    nx,ny=230,46; V=[];F=[]
    for j in range(ny+1):
        v=j/ny
        for i in range(nx+1):
            u=i/nx; x=x0+(x1-x0)*u; n=lambda s,o: noise.noise(Vector((x*s,v*3.0,seed+o))); top=h*(.30+.95*math.exp(-((x-500)/900)**2)+.45*math.exp(-((x+1700)/800)**2)+.10*n(.002,1)+.05*n(.008,3)); z=top*math.sin(v*pi/2)**1.2
            if terr and abs(x-560)<760: k=max(0,1-((x-560)/760)**4); st=top/6; q=z/st+.35*n(.003,21); zz=(math.floor(q)+min(1,max(0,(q-math.floor(q)-.45)/.55))**.9)*st; z=z*(1-k*.60)+zz*k*.60
            V.append((x,y+v*900+60*n(.004,8),z-6+8*n(.02,9)*v))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    def mm(): m,t,b=pmat('mtn',(.1,.1,.1),.95); v=_coord(t); g=t.add('ShaderNodeNewGeometry'); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':g.outputs['Normal']}); n1=_noise(t,v,.004,8,.7); n2=_noise(t,v,.03,8,.75); veg=_mix(t,_map(t,n1,.4,.65,0,1),(.070,.082,.036),(.125,.105,.050)); rock=_mix(t,_map(t,n2,.35,.7,0,1),(.135,.128,.128),(.235,.220,.210)); t.link(_mix(t,_map(t,sx.outputs['Z'],.80,.93,0,1),rock,veg),b.inputs['Base Color']); _bump(t,b,n2,9); return m
    return mesh_obj('mtn',V,F,cached('mtn',mm),True)
def village(pts,seed=4,glow_=0,scale=1.0):
    rng=np.random.default_rng(seed); P=[house(rng.uniform(80,120),rng.uniform(64,80),42,i%6,int(rng.integers(3)),glow_,1+(i%3==0),i) for i in range(7)]; O=[]
    for i,(x,y) in enumerate(pts): O.append(dup(P[i%7],(x,y,hgt(x,y)-3),(0,0,rng.choice([0,pi/2,pi])+rng.normal(0,.12)),scale*rng.uniform(.9,1.15)))
    for p in P: p.location=(0,0,-1e4); p.hide_render=True
    return O
def skyrot(sun_dir,az=2.2): return -az-math.atan2(-sun_dir[1],-sun_dir[0])
def daylight(d,strength=7.5,col=(1,.78,.52),sky='sky_gold',amb=.85,cam=1.0,angle=.6,sat=1.0): r=skyrot(d); hdri(sky,amb,r,cam=(sky,cam,r,(.98,1.0,1.06),1.45),sat=sat); return sun('sun',d,strength,col,angle)
def roadside(cam,y0=-700,y1=1700,people=120,seed=2,dens=.8,vil=True,mt=True,st=1800,far=(0,0),worker=True,py=(-400,1300),pside=(-1,1),kinds=('stand','flag','phone','flag','stand','point'),gk={}):
    ground(cam=cam,**gk); st and stones(cam,far,st); verge(y0,y1,dens=dens,seed=seed,cam=cam); mt and mountain(); vil and village([(-700,900),(-900,1300),(-620,1500),(760,1100),(980,800),(1100,1500),(-1200,700),(700,1700),(-1400,1500),(1500,1900),(-500,2100),(900,2300),(-1000,2300)]); rng=np.random.default_rng(seed+5)
    if people: pts=[(s*(RW+16+44*rng.random()**1.5),y) for s in pside for y in rng.uniform(*py,people)]; crowd(pts,[0 if x<0 else pi for x,y in pts],seed+3,kinds)
def workers(L):
    for i,(x,y,a,p) in enumerate(L): h=person(3+i,p,True); h.location=(x,y,hgt(x,y)); h.rotation_euler=(0,0,a)
__all__=[n for n in list(globals()) if not n.startswith('__')]
