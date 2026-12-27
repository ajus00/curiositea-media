from kit import *
from gun import sup, loft
def decal_enamel(name,path,axis,x0,x1,z0,z1,base=(.0065,.0065,.0072),side=-1,rough=.10):
    """black stove enamel with a gold transfer projected along Y (axis 'XZ') or Z ('XY') in object space"""
    def f():
        m,t,b=pmat(name,base,rough,0); tc=t.add('ShaderNodeTexCoord'); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':tc.outputs['Object']}); u=_map(t,sx.outputs['X'],x0,x1,0,1,False); w=_map(t,sx.outputs['Z' if axis=='XZ' else 'Y'],z0,z1,0,1,False); cb=t.add('ShaderNodeCombineXYZ',inp={'X':u,'Y':w}); g=t.add('ShaderNodeTexImage',image=img(path,'Non-Color'),interpolation='Cubic',extension='CLIP',inp={'Vector':cb.outputs[0]}).outputs['Color']
        n=t.add('ShaderNodeSeparateXYZ',inp={'Vector':tc.outputs['Normal']}); face=_map(t,_math(t,'MULTIPLY',n.outputs['Y' if axis=='XZ' else 'Z'],side),.35,.6,0,1); v=_coord(t); wear=_map(t,_noise(t,v,1.6,8,.72),.30,.44,0,1); k=_math(t,'MULTIPLY',_math(t,'MULTIPLY',g,face),wear)
        c=_mix(t,k,base,(.83,.55,.17)); t.link(c,b.inputs['Base Color']); t.link(k,b.inputs['Metallic']); no=_noise(t,v,1.1,6,.65); t.link(_math(t,'ADD',_map(t,no,.3,.7,rough-.05,rough+.10),_math(t,'MULTIPLY',k,.12)),b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.05; _bump(t,b,_math(t,'ADD',k,_math(t,'MULTIPLY',_noise(t,v,.9,2),2.2)),.006); return m
    return cached(name,f)
def machine():
    """front towards -Y, head at -X, handwheel at +X. returns parent + moving parts dict"""
    P=empty('SEW'); arm=decal_enamel('sewarm',TX+'dec_arm.png','XZ',-12.5,13.5,19.4,25.1); bedm=decal_enamel('sewbed',TX+'dec_bed.png','XY',-19.4,20.4,-9.4,8.6,side=1); blk=paint('sewblk',(.0065,.0065,.0072),.10,.8,.05,.10); ni=chrome('sewni',rough=.13,color=(.70,.69,.66),stain=(.30,.24,.17),stain_amt=.02); st=steel('sewst',rough=.22); wal=woodm('sewwal','oak',(.36,.20,.115),(.497,1.1,1.0),(.05,.12,.12),coat=.5,rmul=.7,bump=.012); O=[]; A=O.append
    A(plate('arm',sm([(19.2,1.0),(18.8,6),(18.0,12),(18.2,18),(17.6,22.4),(14.6,25.4),(8,26.1),(-2,25.0),(-9,24.7),(-13.2,25.4),(-16.0,24.8),(-17.0,22),(-16.9,14.2),(-16.0,12.0),(-12.4,12.0),(-11.6,14.2),(-11.3,17.4),(-8.6,19.2),(0,19.4),(7,18.2),(10.2,14.6),(10.9,8.6),(9.9,3.4),(8.2,1.0)],10),6.6,2.7,arm,deg=70,bres=8))
    A(turn('foot',[(0,1.0),(8.2,1.0),(8.0,1.7),(6.6,2.5),(5.6,4.2),(5.2,6),(0,6)],(13.9,0,0),mat=blk,smooth_n=5)); O[-1].scale=(1,.72,1)
    b=box('bed',(41,19,1.5),(.5,0,.35),bedm,.35,4); A(b); A(box('base',(44,22,4.6),(.5,0,-2.9),wal,.35,3)); A(box('basel',(45.4,23.4,1.0),(.5,0,-5.4),wal,.3,3))
    A(box('slide',(7.4,8.6,.12),(-15.4,-1.2,1.10),st,.05)); tp=plate('throat',rrect(6.4,5.0,1.2,8),.14,.05,st,holes=[rrect(1.5,.34,.16,5,(0,-.2))],plane='XY',loc=(-14.0,3.4,1.16)); tp.location=(-14,0,1.14); A(tp)
    for i in(-1,0,1): A(box('fd',(.12,1.6,.14),(-14+i*.32,.0,1.26),st,.03)) if i else None
    # head: face plate, take-up slot, bars
    fp=plate('face',sm([(-2.35,12.6),(-2.6,16),(-2.55,21),(-1.6,24.0),(0,24.7),(1.6,24.0),(2.55,21),(2.6,16),(2.35,12.6),(0,12.0)],8),.35,.12,ni,plane='YZ',loc=(-16.95,0,0)); A(fp)
    for z in(14,22.6): A(screw('fs',.42,(-17.15,0,z),'-X',st,z))
    N=empty('NEEDLE',(-14.0,0,0),P); par(N,cyl('nb',.42,15,(0,0,14.6),'Z',ni,.08,28)); par(N,box('nc',(1.3,1.1,1.0),(0,0,7.3),ni,.15)); par(N,cyl('ncs',.26,1.0,(.9,0,7.3),'X',st,.06,18)); nd=turn('nd',[(0,1.2),(.02,1.35),(.06,2.4),(.075,4.2),(.12,5.0),(.13,7.0),(0,7.0)],mat=chrome('needle',rough=.05),seg=20); par(N,nd)
    A(cyl('pb',.36,11.4,(-12.75,0,8.6),'Z',ni,.08,24)); A(cyl('pbs',.52,2.2,(-12.75,0,13.4),'Z',ni,.1,24)); A(box('pfb',(1.6,.9,.9),(-13.1,0,3.2),ni,.18)); 
    for s in(-1,1):
        pf=[(0,.95,2.9),(0,.5,2.2),(0,.15,1.62),(0,-.5,1.40),(0,-1.6,1.42),(0,-2.3,1.62),(0,-2.6,1.95)]; A(sweep('pf',[(-14+s*.42,y,z) for _,y,z in spline(pf,6)],[(a*.24,b*.07) for a,b in sup(16,4)],ni,up=(0,0,1),deg=50))
    A(box('pfx',(1.5,.5,.2),(-14,.45,2.35),ni,.08))
    # tension discs, thread guides, spool
    for y,r in((-3.45,1.15),(-3.7,1.15)): A(turn('td',[(0,0),(r*.6,.02),(r,.16),(r,.2),(r*.55,.08),(0,.06)],(-9.2,y,21.8),'Y',ni,40))
    A(cyl('tk',.55,.9,(-9.2,-4.5,21.8),'Y',ni,.15,30)); A(tube('tsp',[(-9.2+.45*math.cos(i*.7),-3.8-.012*i,21.8+.45*math.sin(i*.7)) for i in range(50)],.05,st,smooth_n=0,res=3)); A(cyl('sp',.16,5.4,(3.4,0,28.2),'Z',ni,.05,16))
    thr=(.80,.50,.02); yl=cached('thread',lambda: (lambda q:(_bump(q[1],q[2],q[1].add('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z',inp={'Vector':_coord(q[1]),'Scale':7.0,'Distortion':.5}).outputs['Fac'],.03),q[0])[1])(pmat('thread',thr,.55,0,Sheen_Weight=.5)))
    A(cyl('spool',1.05,2.9,(3.4,0,28.0),'Z',yl,.1,40)); [A(cyl('spw',1.35,.34,(3.4,0,z),'Z',woodm('spwood','birch',(.8,.6,.4),scale=(.2,.2,.2)),.1,40)) for z in(26.4,29.6)]
    tak=empty('TAKE',(-14.6,-3.5,19.0),P); par(tak,tube('tk1',[(0,0,0),(-.7,-.25,1.4),(-1.0,-.3,2.8)],.16,ni)); 
    thp=[(2.5,-.6,28),(-2,-2.2,26.0),(-8.4,-3.6,24.0),(-9.9,-3.62,22.2),(-9.2,-3.62,20.9),(-8.2,-3.62,21.9),(-12.5,-3.6,23.2),(-15.6,-3.8,21.8),(-15.0,-3.4,14.0),(-14.1,-.9,8.2),(-14.0,-.22,5.2),(-14.0,-.1,2.1)]; A(tube('thr',thp,.055,yl,smooth_n=5,res=3))
    # handwheel
    H=empty('WHEEL',(21.6,0,19.6),P); par(H,turn('hwr',[(5.6,-.75),(6.6,-1.0),(7.3,-.85),(7.5,-.35),(7.0,-.1),(7.0,.15),(7.5,.4),(7.3,.95),(6.5,1.1),(5.6,.8),(5.3,0),(5.6,-.75)],axis='X',mat=ni,seg=96,deg=50,smooth_n=3)); par(H,turn('hwh',[(0,-1.6),(1.6,-1.5),(1.9,-.8),(1.9,.9),(1.4,1.8),(.8,2.1),(0,2.2)],axis='X',mat=ni,seg=48,smooth_n=4))
    for i in range(5):
        a=2*pi*i/5; s=tube('hws',[(0,1.6*math.cos(a),1.6*math.sin(a)),(.15,3.6*math.cos(a+.16),3.6*math.sin(a+.16)),(0,5.7*math.cos(a),5.7*math.sin(a))],.46,blk,res=6); par(H,s)
    par(H,turn('knob',[(0,0),(.35,0),(.3,.7),(.75,1.4),(.85,2.3),(.6,3.2),(0,3.5)],(1.0,4.6,3.6),'X',wal,36,smooth_n=5)); A(cyl('shaft',1.3,3.2,(19.2,0,19.6),'X',ni,.2,40))
    A(turn('bob',[(0,-.4),(1.6,-.4),(1.75,0),(1.6,.4),(0,.4)],(19.2,-3.2,12.6),'Y',ni,48)); A(tube('bobl',[(19.0,-2.6,12.6),(18.4,-3,15.4),(18.2,-2.6,17.4)],.3,ni))
    for o in O:
        if o: o.parent=P
    return P,dict(needle=N,wheel=H,take=tak)
STITCH=.62
def cloth(P,seed=1):
    """blue cloth on the bed, yellow seam behind the needle. returns empty that slides in +Y"""
    F=empty('CLOTH',(0,0,0),P); nx,ny=90,150; rng=np.random.default_rng(seed); V=[];uv=[]; Ff=[]
    for j in range(ny):
        for i in range(nx):
            x=-29+i*22/(nx-1); y=-44+j*88/(ny-1); d=math.hypot(x+14,0); z=1.30+.45*noise.noise(Vector((x*.13,y*.10,seed)))*min(1,max(0,d-2.0)/4)+.9*max(0,noise.noise(Vector((x*.09+4,y*.05,seed*3))))*min(1,max(0,d-3)/5); 
            if x<-20.6: z-=(-20.6-x)**2*.16
            V.append((x,y,max(z,1.34) if x>-20 else z)); uv.append((x/5.5,y/5.5))
    for j in range(ny-1):
        for i in range(nx-1): k=j*nx+i; Ff.append((k,k+1,k+nx+1,k+nx))
    def cl():
        m,t,b=pmat('sewcloth',(.03,.10,.30),.82,0,Sheen_Weight=.35,Sheen_Roughness=.4,Specular_IOR_Level=.2); v=_coord(t); wv=lambda d: t.add('ShaderNodeTexWave',wave_type='BANDS',bands_direction=d,wave_profile='SIN',inp={'Vector':v,'Scale':5.2,'Distortion':.55,'Detail':2.0,'Detail Scale':1.4}).outputs['Fac']
        a,c=wv('X'),wv('Y'); h=_math(t,'MAXIMUM',a,_math(t,'MULTIPLY',c,.96)); n=_noise(t,v,.35,6,.7); sl=_noise(t,_coord(t,(1.0,14,1)),1.0,4,.7); k=_mix(t,_map(t,h,.55,1.0,0,1),(.008,.030,.105),(.040,.145,.42)); k=_mix(t,_map(t,sl,.5,.72,0,.45),k,(.085,.22,.52)); k=_mix(t,_map(t,n,.35,.7,0,.35),k,(.016,.06,.20)); t.link(k,b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',h,_math(t,'MULTIPLY',sl,.4)),.035); return m
    m=cached('sewcloth',cl)
    o=mesh_obj('cloth',V,Ff,m,True,[uv[i] for f in Ff for i in f]); add_mod(o,'SOLIDIFY',thickness=.07,offset=-1); par(F,o)
    yl=D.materials['thread']; proto=tube('stitch',[(0,-.26,0),(0,-.2,.045),(0,0,.075),(0,.2,.045),(0,.26,0)],.055,yl,res=5)
    for i in range(72): q=dup(proto,(-14.0+.02*math.sin(i*1.7),i*STITCH+.31,1.40),parent=F)   # local y: seam only exists behind the needle; hidden ones enter as cloth moves
    proto.location=(0,0,-900); return F
if __name__=='__main__':
    fresh(); hdri('pm_workshop',.45,.6,cam=('workshop_soft',.22,.6)); P,M=machine(); F=cloth(P); P.location=(0,0,5.9)
    box('table',(260,160,4),(0,30,-2),woodm('bench','oak',(.55,.42,.32),(.5,.95,.7),(.022,.022,.022),coat=.2),.2)
    softbox('key',(-55,-50,62),(0,0,18),26,30000,(1,.87,.72)); softbox('rim',(40,48,55),(0,0,16),30,52000,(.70,.82,1)); softbox('strip',(10,-70,40),(0,0,16),8,6000,(1,.95,.9),60)
    look(R2+'test/sew1.jpg',(-8,-92,40),(2,0,18),50,scale=.42,spp=20,W=1300,H=1000); look(R2+'test/sew2.jpg',(-31,-24,17),(-13.5,0,10.5),60,focus=(-14,0,8),ap=.10,scale=.33,spp=20)
