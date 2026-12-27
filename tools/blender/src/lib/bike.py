from kit import *
from gun import sup
def wheel(name,R=33,tr=1.75,spokes=36,hubw=6.0,tyre=None,rim=None,sp=None,hub=None,tread=True):
    """axle along Y, centred at origin; returns empty (spin with rotation_euler.y)"""
    W=empty(name); t=turn(name+'_ty',[(R-tr*1.05,-tr*.62),(R-tr*.55,-tr*.96),(R,-tr),(R+tr*.62,-tr*.72),(R+tr*.97,-tr*.25),(R+tr,0),(R+tr*.97,tr*.25),(R+tr*.62,tr*.72),(R,tr),(R-tr*.55,tr*.96),(R-tr*1.05,tr*.62)],axis='Y',mat=tyre,seg=160,smooth_n=3); par(W,t)
    r=turn(name+'_rim',[(R-tr*1.0,-tr*.70),(R-tr*1.75,-tr*.62),(R-tr*2.1,-tr*.3),(R-tr*2.1,tr*.3),(R-tr*1.75,tr*.62),(R-tr*1.0,tr*.70)],axis='Y',mat=rim,seg=160,smooth_n=3); par(W,r)
    h=turn(name+'_hub',[(0,-hubw*.75),(.55,-hubw*.75),(.6,-hubw*.55),(2.2,-hubw*.5),(2.3,-hubw*.42),(1.3,-hubw*.36),(1.15,0),(1.3,hubw*.36),(2.3,hubw*.42),(2.2,hubw*.5),(.6,hubw*.55),(.55,hubw*.75),(0,hubw*.75)],axis='Y',mat=hub,seg=40,deg=30); par(W,h)
    V=[];F=[]; n=6; Rr=R-tr*2.0
    for i in range(spokes):
        s=1 if i%2 else -1; a=2*pi*i/spokes; c=(1 if (i//2)%2 else -1)*.62; p=Vector((2.05*math.cos(a+c),s*hubw*.46,2.05*math.sin(a+c))); q=Vector((Rr*math.cos(a),s*.12,Rr*math.sin(a))); d=(q-p).normalized(); u=d.cross(Vector((0,1,0))).normalized(); v=d.cross(u); 
        for (pt,rr) in ((p,.10),(p+(q-p)*.93,.10),(p+(q-p)*.935,.19),(q,.19)):
            for k in range(n): V.append(tuple(pt+(u*math.cos(2*pi*k/n)+v*math.sin(2*pi*k/n))*rr))
        b=i*4*n
        for j in range(3):
            for k in range(n): F.append((b+j*n+k,b+j*n+(k+1)%n,b+(j+1)*n+(k+1)%n,b+(j+1)*n+k))
    o=mesh_obj(name+'_sp',V,F,sp,True); par(W,o); return W
def cycle(kind='bike',col=None):
    """side view: front wheel towards +X, camera at -Y. returns parent, (rear,front,crank)"""
    P=empty(kind.upper()); mot=kind=='moto'; blk=paint(kind+'fr',col or (.0075,.0075,.008),.14,.8,.05,.10,.3); ni=chrome(kind+'ni',color=(.70,.68,.64),rough=.14,stain=(.28,.20,.13),stain_amt=.035); st=dsteel(kind+'st',rough=.35,color=(.30,.30,.31)); lea=paint(kind+'lea',(.135,.050,.020),.42,.25,.2,.2,1.0,grain=.05,grain_s=3.2); br=brass(kind+'br',rough=.20,stain=(.3,.17,.05),stain_amt=.03); al=metal(kind+'al',(.42,.41,.40),.40,.15,.6,stain=(.10,.075,.05),stain_amt=.10,bump=.004)
    ty=rubber(kind+'ty',(.42,.37,.29) if not mot else (.38,.34,.27),.66,.3,.12); O=[]; A=O.append; R=33 if not mot else 32; tr=1.9 if not mot else 3.0; ax=R+tr
    B=(0,0,ax); Fh=(112 if not mot else 124,0,ax); bb=(45,0,29 if not mot else 30); sl=(27,0,82 if not mot else 74); ht=(91 if not mot else 97,0,92 if not mot else 84); hb=(94.5 if not mot else 101,0,76 if not mot else 66)
    rw=wheel(kind+'RW',R,tr,36,7 if not mot else 9,ty,blk if mot else ni,ni,ni); rw.location=B; rw.parent=P; fw=wheel(kind+'FW',R,tr,36,6 if not mot else 8,ty,blk if mot else ni,ni,ni); fw.location=Fh; fw.parent=P
    T=lambda n,p,r,m=blk,s=0: A(tube(kind+n,p,r,m,smooth_n=s,res=8))
    T('tt',[sl if mot else (28.5,0,78),(ht[0]+.6,0,ht[2]-3.5)],1.35); T('dt',[bb,(hb[0]-.3,0,hb[2]+2.5)],1.5); T('st',[bb,sl],1.4); T('ht',[(ht[0]-.8,0,ht[2]+2),(hb[0]+.8,0,hb[2]-2)],1.9)
    if mot: T('tt2',[(29,0,60),(hb[0]-1,0,hb[2]+5)],1.25)
    for s in(-1,1):
        T('cs',[(bb[0]-2,s*2.2,bb[2]),(20,s*4.6,bb[2]+(ax-bb[2])*.5),(0,s*(4.7 if not mot else 6),ax)],.95,blk,6); T('ss',[(sl[0]+1.9,s*.8,sl[2]-3.6),(sl[0]-1.2,s*1.7,sl[2]-7.6),(12,s*4.4,ax+22),(0,s*(4.7 if not mot else 6),ax)],.85,blk,6); w=3.6 if not mot else 5.2
        T('fk',[(hb[0]+1.2,s*w*.8,hb[2]-3.6),(hb[0]+4.6,s*w,hb[2]-(hb[2]-ax)*.40),(hb[0]+(Fh[0]-hb[0])*.52,s*w,hb[2]-(hb[2]-ax)*.74),(Fh[0],s*w,ax)],1.05,blk,8); A(cyl('fn',1.0,1.0,(Fh[0],s*(w+.9),ax),'Y',ni,.2,6)); A(cyl('rn',1.0,1.0,(0,s*(5.7 if not mot else 7),ax),'Y',ni,.2,6))
    A(cyl('crown',1.0,(3.6 if not mot else 5.2)*2+1.4,(hb[0]+1.0,0,hb[2]-3.4),'Y',ni,.4,30)); A(cyl('hs1',2.3,1.4,(ht[0]-1.0,0,ht[2]+2.4),'Z',ni,.3,40)); A(cyl('hs2',2.2,1.2,(hb[0]+1.0,0,hb[2]-2.2),'Z',ni,.3,40)); O[-1].rotation_euler=O[-2].rotation_euler=(0,-.21,0)
    # bars
    st0=(ht[0]-2.4,0,ht[2]+9); T('stem',[(ht[0]-1.2,0,ht[2]+2),st0],1.1,ni); 
    for s in(-1,1):
        T('hb',[st0,(st0[0]+3,s*9,st0[2]+3),(st0[0]-3,s*22,st0[2]+5),(st0[0]-15,s*26,st0[2]+3.5),(st0[0]-24,s*26,st0[2]+1.5)],1.1,ni,8); T('gr',[(st0[0]-13,s*26,st0[2]+3.8),(st0[0]-25,s*26,st0[2]+1.3)],1.75,woodm(kind+'grip','oak',(.24,.13,.07),scale=(.1,.3,.3),coat=.4)); T('lv',[(st0[0]-3,s*22.6,st0[2]+3.6),(st0[0]-12,s*26,st0[2]+.6),(st0[0]-20,s*26.4,st0[2]-1.4)],.42,ni,6)
    # saddle
    sz=sl[2]+(12 if not mot else 11); T('sp',[sl,(sl[0]-3.0,0,sz-4)],1.15,ni); sad=[(-16,.1,7.5),(-15,1.2,9.5),(-11,1.9,10.6),(-5,1.4,9.0),(1,.9,5.2),(7,1.0,3.0),(12,.9,2.4),(14,.1,1.6)]; V=[];F=[]; m=18; pts=spline([(a,b,c) for a,b,c in sad],7)
    for (x,z,w) in pts:
        for k in range(m+1): u=2*k/m-1; V.append((sl[0]-2+x,u*w,sz+z+1.0-2.6*abs(u)**2.6-(1.2*abs(u)**8)))
    for i in range(len(pts)-1):
        for k in range(m): q=i*(m+1)+k; F.append((q,q+1,q+m+2,q+m+1))
    sd=mesh_obj(kind+'sad',V,F,lea,True); add_mod(sd,'SOLIDIFY',thickness=.55,offset=-1); A(apply(sd)); 
    for s in(-1,1): A(tube(kind+'spr',[(sl[0]-13+1.5*math.cos(i*.55),s*6+1.5*math.sin(i*.55),sz-3.4+i*.062) for i in range(70)],.28,ni,smooth_n=0,res=4)); T('srl',[(sl[0]-13,s*6,sz-3.4),(sl[0]-6,s*3.6,sz-3.6),(sl[0]+4,s*1.6,sz-1.2),(sl[0]+10.5,s*.6,sz+.8)],.36,ni,6)
    # mudguards
    for (cx,a0,a1,rr) in ((0,-.35,2.75,R+tr+2.4),(Fh[0],.75,2.75,R+tr+2.4)):
        pth=[(cx+rr*math.cos(a),0,ax+rr*math.sin(a)) for a in np.linspace(a0,a1,60)]; g=sweep(kind+'mg',pth,[(x*(2.7 if not mot else 4.0),.9*(1-(x)**2)) for x in np.linspace(-1,1,13)]+[(x*(2.7 if not mot else 4.0)*.96,.9*(1-(x)**2)-.18) for x in np.linspace(1,-1,13)],blk,up=(0,1,0),deg=50) if False else None
        V=[];F=[]; hw=2.7 if not mot else 4.0; q=13
        for a in np.linspace(a0,a1,70):
            for x in np.linspace(-1,1,q): r_=rr+.95*(1-x*x); V.append((cx+r_*math.cos(a),x*hw,ax+r_*math.sin(a)))
        for i in range(69):
            for k in range(q-1): j=i*q+k; F.append((j,j+q,j+q+1,j+1))
        g=mesh_obj(kind+'mg',V,F,blk,True); add_mod(g,'SOLIDIFY',thickness=.16,offset=-1); A(apply(g))
    CR=empty(kind+'CRANK',(bb[0],0,bb[2]),P); cy=-5.6
    # chainwheel with cut-outs, cranks, pedals
    n=44; ow=[]; r0=9.6
    for i in range(n): 
        for da,dr in ((-.30,-.35),(-.14,.32),(.14,.32),(.30,-.35)): a=2*pi*(i+da)/n; ow.append(((r0+dr)*math.cos(a),(r0+dr)*math.sin(a)))
    hol=[sm([((r)*math.cos(2*pi*i/5+d),(r)*math.sin(2*pi*i/5+d)) for r,d in((3.4,-.30),(5.6,-.46),(7.9,-.42),(8.1,0),(7.9,.42),(5.6,.46),(3.4,.30))],5) for i in range(5)]; cw=plate(kind+'cw',ow,.42,.08,ni,holes=hol,loc=(0,cy,0)); par(CR,cw); par(CR,cyl('bbx',1.9,10.5,(0,0,0),'Y',ni,.3,40))
    for s in(-1,1): par(CR,tube(kind+'crk',[(0,s*6.6,0),(s*9,s*7.0,-s*0),(s*17,s*7.3,0)],.95,ni,smooth_n=4,radii=[1.35,1,1.15])); par(CR,box('ped',(6.4,8.6,1.1),(s*17,s*12.2,0),ni,.3)); par(CR,box('pedr',(7.2,7.2,1.9),(s*17,s*12.4,0),rubber('pedr',(.03,.028,.026),.8),.4))
    par(CR,cyl('cot',2.1,1.0,(0,-6.9,0),'Y',ni,.2,36))
    # chain: two straight runs + arcs as beads
    rb=3.4; cog=turn(kind+'cog',[(0,-.2),(rb+.3,-.2),(rb+.3,.2),(0,.2)],axis='Y',mat=st,seg=54); cog.location=(0,cy,ax); A(cog); c0=np.array([0,ax]); c1=np.array([bb[0],bb[2]]); d=c1-c0; L=np.hypot(*d); base=math.atan2(d[1],d[0]); al_=math.asin((r0-rb)/L); up_=base+pi/2+al_; dn=base-pi/2-al_
    pth=[tuple(c0+rb*np.array([math.cos(a),math.sin(a)])) for a in np.linspace(up_,dn+2*pi,20)]+[tuple(c1+r0*np.array([math.cos(a),math.sin(a)])) for a in np.linspace(dn,up_,34)]
    pth=np.array(pth+[pth[0]]); s_=np.r_[0,np.cumsum(np.hypot(*np.diff(pth,axis=0).T))]; N=int(s_[-1]/1.27/2)*2; lk=plate('blk',sm([(-.63-.34,0),(-.63,.42),(0,.26),(.63,.42),(.97,0),(.63,-.42),(0,-.26),(-.63,-.42)],4),.5,.06,st); LK=[]
    for i in range(N):
        a=s_[-1]*i/N; x0,z0=[np.interp(a,s_,pth[:,k]) for k in(0,1)]; x1,z1=[np.interp((a+1.27)%s_[-1],s_,pth[:,k]) for k in(0,1)]; q=dup(lk,((x0+x1)/2,cy,(z0+z1)/2),(0,-math.atan2(z1-z0,x1-x0),0),(1,1 if i%2 else 1.7,1)); LK.append(q)
    lk.location=(0,0,-900); A(join([dup(q) for q in LK],kind+'chain')); [D.objects.remove(q) for q in LK]; D.objects.remove(lk)
    # lamp
    lx,lz=(ht[0]+9.5,ht[2]+1) if not mot else (ht[0]+12,ht[2]-2); lmp=turn(kind+'lamp',[(0,-6.5),(2.2,-6.2),(3.4,-4.8),(4.2,-1.5),(5.6,1.2),(6.0,2.0),(6.2,2.2),(6.2,3.0),(5.8,3.1)],(lx,0,lz),'X',br,64,deg=40,smooth_n=4); A(lmp); A(turn(kind+'refl',[(0,-1.5),(2.6,-.9),(4.6,.8),(5.6,2.4)],(lx,0,lz),'X',chrome('refl',rough=.05,color=(.86,.80,.66)),48,smooth_n=4)); A(turn(kind+'lens',[(0,3.7),(3.2,3.4),(5.8,2.7)],(lx,0,lz),'X',glass('lens',(1,1,.98),.02),48,smooth_n=4)); A(cyl('lch',2.1,3.6,(lx-.5,0,lz+5.8),'Z',br,.5,40)); A(cyl('lch2',2.7,.6,(lx-.5,0,lz+7.6),'Z',br,.2,40)); A(tube('lbr',[(lx-3,0,lz-4),(lx-6,0,lz-5),(ht[0]+1.5,0,ht[2]-4)],.6,blk,smooth_n=5))
    A(sphere('bulb',1.0,(lx+.6,0,lz),glow('bulb',(1,.72,.38),14)))
    if mot:
        # flat tank between the tubes
        tk=sm([(31,72.4,1),(60,75.2),(93,79.2,1),(95.4,71.0,1),(62,65.6),(30.6,61.6,1)],8); tp=paint('mototank',(.115,.010,.010),.13,.9,.04,.08,.25); A(plate('tank',[(x,z) for x,z in tk],11.5,2.2,tp,deg=60,bres=6)); 
        for s in(-1,1): A(plate('tline',sm([(35,70.6,1),(60,73.0),(89.6,76.6,1),(91.0,72.4,1),(62,67.8),(34.6,64.2,1)],8),.05,.02,gold('tgold',rough=.2),holes=[sm([(35.7,70.1,1),(60,72.5),(89.2,76.0,1),(90.3,72.7,1),(62,68.35),(35.3,64.85,1)],8)],loc=(0,s*5.80,0)))
        A(cyl('tcap',2.6,1.6,(82,0,78.6),'Z',br,.4,40)); A(cyl('tcap2',1.9,1.4,(42,0,74.2),'Z',br,.35,40)); A(tube('fuel',[(56,-3.0,66),(55.4,-5.2,60.5),(54.9,-4.0,55.6),(54.85,-.6,53.2),(54.85,0,51.6)],.42,brass('cop',color=(.65,.28,.13)),smooth_n=6))
        # engine: crankcase, finned barrel, head, exhaust, magneto, belt
        ex,ez=60,27.5; A(cyl('case',10.6,9.2,(ex,0,ez),'Y',al,1.0,80)); A(cyl('case2',7.4,12.6,(ex,0,ez),'Y',al,.8,70)); A(cyl('case3',2.6,16.4,(ex,0,ez),'Y',st,.4,40)); [A(screw('cbs',.75,(ex+9.1*math.cos(a),-4.7,ez+9.1*math.sin(a)),'Y',st,a,dome=.6)) for a in np.linspace(0,2*pi,9)[:-1]]
        E=empty('CYL',(ex,0,ez),P); E.rotation_euler=(0,.10,0); par(E,cyl('barrel',4.6,17,(0,0,17),'Z',al,.3,60)); 
        for i in range(12): par(E,cyl('fin',7.6-.12*abs(i-5),.42,(0,0,11.2+i*1.22),'Z',al,.14,72))
        par(E,cyl('head',5.8,4.2,(0,0,27.0),'Z',al,1.0,60)); par(E,cyl('valve',2.0,7,(7.2,0,23.4),'Z',al,.4,40)); par(E,cyl('plug',.8,3.4,(0,0,30.4),'Z',cached('porc',lambda: pmat('porc',(.86,.84,.78),.12,0,Coat_Weight=1)[0]),.2,24)); par(E,cyl('plugn',1.2,.9,(0,0,29.2),'Z',br,.1,6)); par(E,tube('ht',[(0,0,31.6),(-3,-2,34),(-10,-4.6,30),(-14.6,-4.8,18),(-13.6,-2.4,10),(-13.0,-1.2,6.6)],.32,rubber('wire',(.02,.018,.016)),smooth_n=8)); par(E,tube('push',[(6.6,-3.0,6),(7.0,-2.6,20)],.35,st,smooth_n=0))
        par(E,tube('exh',[(7.4,-1.4,22),(12.5,-5,21),(14.5,-7.5,12),(12,-8.6,0),(4,-9.4,-10),(-22,-9.8,-12),(-46,-9.6,-9)],1.55,metal('exhm',(.40,.33,.27),.30,.2,1,stain=(.12,.08,.10),stain_amt=.12),smooth_n=10)); par(E,cyl('muff',3.2,20,(-52,-9.4,-8.4),'X',metal('exhm2',(.30,.27,.25),.38,.2,1,stain=(.10,.06,.04),stain_amt=.12),1.0,48))
        par(E,cyl('carb',2.6,5.4,(-7.6,0,20.5),'Z',br,.6,44)); par(E,cyl('carb2',1.6,6,(-5.2,0,21.4),'X',br,.3,36)); par(E,cyl('carbt',1.9,1.4,(-7.6,0,24),'Z',br,.3,36)); par(E,box('mag',(7,6,7.5),(-13,0,3.4),dsteel('mag',rough=.4),1.2)); 
        A(turn('pul',[(0,-1.1),(6.4,-1.1),(6.6,-.8),(5.4,0),(6.6,.8),(6.4,1.1),(0,1.1)],(ex,8.6,ez),'Y',al,60)); A(turn('pulr',[(24,-1.4),(25.4,-1.4),(25.6,-1.0),(24.4,0),(25.6,1.0),(25.4,1.4),(24,1.4)],(0,8.6,ax),'Y',blk,120)); 
        c0=np.array([0,ax]); c1=np.array([ex,ez]); r0_,r1_=25,6; d=c1-c0; L=np.hypot(*d); base=math.atan2(d[1],d[0]); al_=math.asin((r1_-r0_)/L); up_=base+pi/2+al_; dn=base-pi/2-al_
        pth=[(c0[0]+r0_*math.cos(a),8.6,c0[1]+r0_*math.sin(a)) for a in np.linspace(up_,dn+2*pi,50)]+[(c1[0]+r1_*math.cos(a),8.6,c1[1]+r1_*math.sin(a)) for a in np.linspace(dn,up_,24)]; A(tube('belt',pth,.95,paint('belt',(.12,.060,.030),.6,.1),closed=True,smooth_n=0))
    for o in O:
        if o and o.name in D.objects: o.parent=P
    return P,(rw,fw,CR)
def sphere(name,r,loc,mat): 
    o=turn(name,[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,pi,17)],mat=mat,seg=32,deg=180); o.location=loc; return o
if __name__=='__main__':
    fresh(); hdri('pm_workshop',.6,.9,cam=('workshop_soft',.22,.9)); P,W=cycle('bike'); M,W2=cycle('moto'); M.location=(0,-0,-0); M.location=(-10,120,0)
    box('floor',(900,600,4),(50,60,-2),woodm('bench','oak',(.45,.40,.36),(.5,.6,.7),(.008,.008,.008),coat=.1),0)
    softbox('key',(-120,-220,240),(50,0,50),120,420000,(1,.87,.72)); softbox('rim',(200,240,220),(50,60,60),140,700000,(.70,.82,1))
    look(R2+'test/bk1.jpg',(60,-330,90),(52,0,52),58,scale=.42,spp=20,W=1200,H=900); D.objects.remove(P); P=None
    for o in list(D.objects):
        if o.name.startswith('bike') or (o.parent is None and o.type=='MESH' and o.name.split('.')[0] not in('floor',) and False): D.objects.remove(o)
    look(R2+'test/bk2.jpg',(60,-130,72),(50,120,46),62,scale=.42,spp=20,W=1200,H=900); look(R2+'test/bk3.jpg',(76,40,62),(52,120,44),60,scale=.33,spp=20)
