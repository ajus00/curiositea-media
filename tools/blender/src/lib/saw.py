from kit import *
ORG=rgb('#e2500a'); GRY=(.030,.031,.034)
def chain_path(L,h,rn=None):
    """racetrack around a bar: from x=0 to nose at x=L, half height h (slightly belly shaped). returns list of (x,z) and cumulative length"""
    P=[]; n=60; nr=h*.80; f=lambda u: h*(1-.0)*(1-.20*(2*u-.9)**2*.35) if u<1 else h
    for i in range(n+1): u=i/n; P.append((u*(L-nr),h+(-(h-nr))*max(0,(u-.55)/.45)**2))
    for i in range(1,25): a=pi/2-pi*i/24; P.append((L-nr+nr*math.cos(a),nr*math.sin(a)))
    for i in range(n+1): u=1-i/n; P.append((u*(L-nr),-(h+(-(h-nr))*max(0,(u-.55)/.45)**2)))
    r=h; 
    for i in range(1,24): a=-pi/2-pi*i/24; P.append((r*.86*math.cos(a),r*math.sin(a)))
    P=np.array(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[P,P[:1]],axis=0).T))]; return P,d
def along(P,d,s):
    s=s%d[-1]; i=int(np.searchsorted(d,s,side='right')-1); i=min(i,len(P)-1); a=P[i]; b=P[(i+1)%len(P)]; f=(s-d[i])/max(d[i+1]-d[i],1e-9); return a+(b-a)*f
def saw_chain(parent,L,h,y,mat,mat2,pitch=.93,sc=1.0,offset=0.0):
    """links as linked duplicates; returns update(offset)"""
    P,d=chain_path(L,h); N=int(d[-1]/pitch/2)*2; pt=d[-1]/N; k=pt/.93
    eight=lambda l,r,w: [(-l/2+r*math.cos(a),r*math.sin(a)) for a in np.linspace(pi*.62,pi*1.38,9)]+[(0,-w)]+[(l/2+r*math.cos(a),r*math.sin(a)) for a in np.linspace(-pi*.38,pi*.38,9)]+[(0,w)]
    sm_=lambda o: [(x*k,z*k) for x,z in o]
    strap=plate('lk_strap',sm_(eight(.93,.40,.27)),.13*k,.03*k,mat); rv=[cyl('rv',.17*k,.62*k,(x*k,0,0),'Y',mat2,.04,20) for x in(-.465,.465)]
    a=dup(strap,(0,.24*k,0)); strap.location=(0,-.24*k,0); tie=join([strap,a]+rv,'lk_tie')
    drv=plate('lk_drive',sm_([(-.80,.16),(-.62,.34),(-.35,.30),(0,.20),(.35,.30),(.62,.34),(.80,.16),(.78,-.2),(.35,-.42),(.12,-.95),(-.12,-.95),(-.35,-.42),(-.78,-.2)]),.14*k,.03*k,mat)
    def cutter(side):
        base=plate('ct',sm_([(-.86,-.12),(-.72,-.38),(-.46,-.42),(-.2,-.3),(.2,-.3),(.46,-.42),(.76,-.34),(.88,-.05),(.86,.62),(.70,.80),(.52,.74),(.44,.30),(.20,.16),(-.02,.30),(-.06,1.02),(-.60,.92),(-.84,.55)]),.14*k,.03*k,mat); base.location=(0,side*.24*k,0)
        top=box('ctt',(.62*k,.55*k,.10*k),(-.34*k,side*.02*k,.97*k),mat2,.03*k,2,(0,.09,0)); o=plate('ct2',sm_(eight(.93,.40,.27)),.13*k,.03*k,mat); o.location=(0,-side*.24*k,0)
        return join([base,top,o]+[cyl('rv',.17*k,.62*k,(x*k,0,0),'Y',mat2,.04,20) for x in(-.465,.465)],'lk_cut')
    cl,cr=cutter(1),cutter(-1); K=[]; proto=[tie,drv,cl,cr]
    for i in range(N):
        t=drv if i%2 else (cl if i%8==2 else cr if i%8==6 else tie); q=dup(t,parent=parent,name=f'lk_{i}'); K.append(q)
    for p in proto: p.hide_render=True; p.hide_viewport=True; p.location=(0,0,-500)
    def update(off):
        for i,q in enumerate(K):
            s=-(i*pt)+off; p=along(P,d,s); a=along(P,d,s-pt*.5); b=along(P,d,s+pt*.5); an=math.atan2(b[1]-a[1],b[0]-a[0]); q.location=(p[0],y,p[1]); q.rotation_euler=(0,-an+0,0)
    update(offset); return update,d[-1]
def bar(L,h,y,mat,thick=.5,label=True):
    o=[(-6,h*.55),(-6,-h*.55),(0,-h*.93)]; nr=h*.80-.42
    top=[(u*(L-h*.8),(h-.42)-(h*.2)*max(0,(u-.55)/.45)**2) for u in np.linspace(0,1,30)]; nose=[(L-h*.8+nr*math.cos(a),nr*math.sin(a)) for a in np.linspace(pi/2,-pi/2,24)[1:-1]]
    out=[(-6,(h-.42)*.8)]+top+nose+[(x,-z) for x,z in reversed(top)]+[(-6,-(h-.42)*.8)]
    ns=L-h*.8; b=plate('bar',out,thick,.06,mat,holes=[circ(.55,24,(ns,0))]+[circ(.32,16,(ns+1.55*math.cos(a),1.55*math.sin(a))) for a in np.linspace(0,2*pi,9)[:-1]]+[rrect(5,.9,.44,5,(-2.6,0))],loc=(0,y,0)); return b
def modern():
    """orange saw, bar along +X, clutch side towards -Y. origin under the body"""
    P=empty('SAW'); org=paint('saworg',ORG,.30,.35,.10,.10,grain=.0016,grain_s=14); gry=paint('sawgry',GRY,.52,0,.2,.12,grain=.0030,grain_s=16,spec=.42); blk=rubber('sawblk',(.016,.016,.017),.55); st=steel('sawst',color=(.60,.61,.62),rough=.22,scratches=.6); ds=dsteel('sawds',rough=.38); brs=steel('sawbar',color=(.62,.63,.64),rough=.30,brushed=(.6,60,60),scratches=1.0,bump=.0009); lite=paint('sawlite',(.45,.46,.47),.45,.1); O=[]
    A=O.append
    # dark core and tank
    A(plate('core',sm([(-12.5,1.2),(-6,.4),(4,.4),(11,1.2),(12.4,4),(11.4,9.5),(8.4,14),(-9,14.6),(-12.6,10.6)],6),12.4,1.1,gry,deg=45)); A(plate('tank',sm([(-11,.2,1),(9,.2,1),(10.4,2.2),(9.6,6),(-10,6),(-12,3)],5),15.4,.8,gry,loc=(0,0,0)))
    # orange hood: loft of rounded sections front to back
    def sec(w,h,r): return rrect(w,h,r,6)
    path=[(12.2,0,11.0),(11.0,0,12.6),(7.5,0,14.6),(2,0,15.6),(-4,0,15.4),(-9,0,14.6),(-12.2,0,13.4),(-13.2,0,12.8)]
    sc=[(.93,.42),(.97,.74),(.99,.95),(1,1.02),(1,1),(.95,.94),(.82,.78),(.66,.55)]
    hood=sweep('hood',spline(path,8),sec(14.6,9.4,2.5),org,[sc[min(7,int(i/8))] if i%8==0 else tuple(sc[min(7,i//8)][j]*(1-(i%8)/8)+sc[min(7,i//8+1)][j]*(i%8)/8 for j in(0,1)) for i in range(57)],up=(0,0,1))
    for i in range(5): hood=cut(hood,box('v',(6.5,.62,3),( -4.2+0*i,-3.2+i*1.6,20.2),bev=.25,rot=(0,.04,0)))
    for i in range(4): hood=cut(hood,box('v',(.85,3,4.2),(8.6-i*1.7,-7.2,14.2-.05*i),bev=.35,rot=(0,.32,0)))
    A(bevel(hood,.10,2,40)); A(box('ventin',(8,8.4,1.2),(-4.2,0,19.0),blk,.2)); A(box('ventin2',(7.4,1.2,4),(6,-6.4,14),blk,.2))
    A(box('strip',(9.5,15.0,.55),(0,0,10.4),gry,.2)); 
    # clutch cover
    cc=plate('cc',sm([(-10.8,3.2),(-9.6,1.2),(-2,.6),(8,.8),(13.2,2.0),(14.6,4.8),(13.8,8.6),(10.6,10.6),(2,11.2),(-7,10.6),(-10.6,8)],7),3.2,1.0,org,loc=(0,-8.2,0),deg=50,bres=5); cc=cut(cc,plate('gv',sm([(-8.6,3.9),(-7.8,2.6),(-1.5,2.3),(-1.0,3.2),(-1.8,8.6),(-6.6,8.9),(-8.6,7.4)],6),1.0,.2,loc=(0,-9.8,0)))
    for i in range(4): cc=cut(cc,box('v',(.8,3,4.4),(-7.0+i*1.7,-9.2,5.9),bev=.34,rot=(0,.18,0)))
    A(bevel(cc,.07,2,40)); A(box('ccin',(8,.6,6),(-4.4,-8.3,5.6),blk,.1))
    for x in(4.2,8.6):
        A(cyl('nutw',1.15,.35,(x,-9.95,5.4),'Y',st,.08,32)); n=plate('nut',[(.86*math.cos(a),.86*math.sin(a)) for a in np.linspace(0,2*pi,7)[:-1]],1.0,.10,st,loc=(x,-10.4,5.4)); A(n); A(cyl('stud',.42,1.7,(x,-10.5,5.4),'Y',ds,.1,24))
    A(plate('ccrib',sm([(1.2,2.0),(12.2,3.0),(12.8,5),(12.0,8.4),(9.6,9.5),(1.6,10.0),(.9,6)],7),.5,.2,org,holes=[sm([(1.9,2.8),(11.6,3.7),(12.0,5.2),(11.3,7.8),(9.3,8.7),(2.2,9.2),(1.6,6)],7)],loc=(0,-9.9,0)))
    A(screw('cs1',.45,(-9.6,-9.75,9.2),'Y',ds,.6)); A(screw('cs2',.45,(12.6,-9.72,2.9),'Y',ds,1.2))
    # muffler + spikes
    A(box('muf',(3.2,8.5,6.6),(13.2,.8,8.6),metal('sawmuf',(.16,.145,.13),.42,.2,stain=(.10,.05,.025),stain_amt=.1),.5)); 
    for i in range(5): A(box('mfs',(.3,5.2,.35),(14.85,.8,6.9+i*.85),blk,.05))
    A(plate('spk',[(11.4,1.2),(13.6,1.0),(16.4,2.0),(14.6,2.9),(16.8,4.4),(14.8,5.2),(16.9,6.9),(14.8,7.5),(16.0,9.2),(13.4,9.6),(11.4,9.2)],.35,.05,ds,loc=(0,-6.35,0)))
    # bar and chain
    B=empty('BAR',(11.2,-7.25,5.2),P); b=bar(41,3.75,0,brs); par(B,b); upd,ln=saw_chain(B,41,3.75,0,ds,st)
    tx=text('btx','.325"  ·  1.3 mm  ·  38 cm',1.35,paint('ink',(.02,.02,.022),.5,0),.004); tx.data.transform(Matrix.Rotation(pi/2,4,'X')); tx.location=(17.5,-.262,.15); tx.parent=B
    # rear handle + trigger
    hp=[(-9,0,15.2),(-15,0,16.4),(-21,0,15.8),(-26,0,13.2),(-28.4,0,8.6),(-27,0,3.8),(-21,0,1.6),(-14,0,1.4),(-9,0,2.4)]
    A(sweep('rh',spline(hp,8),[(1.75*math.cos(a)*abs(math.cos(a))**-.25 if abs(math.cos(a))>.01 else 0,1.95*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],gry,[(1.35,1.5),(1.05,1.05),(1,1),(1,1),(1.05,1.0),(1.2,1),(1.6,.8),(2.0,.8),(2.4,1.1)],up=(0,1,0) if False else (0,0,1),deg=60) if False else tube('rh',hp,1.9,gry,res=8,radii=[1.35,1.05,1.0,.98,1.0,.95,.95,1.0,1.3]))
    A(sweep('grip',spline([(-14.2,0,17.0),(-18.5,0,17.4),(-23,0,16.2),(-26.5,0,13.6)],10),[(1.35*math.cos(a),1.0*math.sin(a)+.45) for a in np.linspace(0,2*pi,25)[:-1]],blk,deg=60))
    A(plate('trig',sm([(-17.6,13.9,1),(-16.0,13.7),(-15.6,11.6),(-16.6,10.6),(-17.3,12.0)],6),1.3,.3,org)); A(plate('lock',sm([(-20.5,18.0),(-17,18.9),(-15.4,18.4),(-17.5,17.4)],6),1.2,.3,gry)); A(plate('foot',sm([(-28,.0,1),(-13,.0,1),(-12,1.3),(-20,1.5),(-27.4,1.6)],5),9,.4,gry))
    # front handle (tube) and hand guard
    A(tube('fh',[(1.0,8.6,2.2),(1.5,11.2,6),(2.4,11.8,13),(3.2,11.0,20.0),(4.0,7.6,24.6),(4.6,1,26.0),(4.9,-6,25.0),(5.0,-10.0,21.6),(4.4,-11.0,16.5),(2.6,-9.6,12.2),(1.0,-7.8,10.6)],1.05,blk,res=8))
    A(tube('fhg',[(3.25,10.9,20.3),(4.0,7.6,24.6),(4.6,1,26.0),(4.9,-6,25.0),(4.98,-9.7,22.0)],1.32,rubber('sawgrip',(.020,.020,.021),.7),res=8))
    hg=plate('hg',sm([(-8.6,16.0),(-9.6,22),(-8.8,28.4),(-5,30.2),(3,30.4),(8.2,29.0),(9.4,24),(8.4,18.0),(6.6,17.4),(6.2,22.6),(3,24.4),(-4,24.2),(-6.2,22.0),(-6.6,16.2)],7),.75,.28,gry,plane='YZ',loc=(9.4,0,0),deg=45); hg.rotation_euler=(0,.16,0); hg.location=(5.2,0,-.2); A(hg)
    for i in range(4): A(box('hgr',(.5,8.5-i*.8,.35),(10.1+.13*i-.28,0,26.0+i*.85),gry,.12,rot=(0,.16,0)))
    # caps, starter side
    for x,m in((-6.4,blk),(5.6,org)): A(cyl('cap',1.9,1.6,(x,-7.9,2.4),'Y',m,.25,40)) if False else None
    A(cyl('fcap',1.8,1.2,(-9.8,-7.3,12.6),'Y',blk,.25,40)); A(box('fcapk',(2.6,.7,.7),(-9.8,-8.1,12.6),blk,.2,rot=(0,.6,0)))
    A(cyl('start',7.6,3.4,(0,8.4,8.4),'Y',org,1.0,64)); A(tube('pull',[(-2.0,9.6,16.5),(-2,11,17.2),(-2,12.2,17.6)],.7,blk)); 
    A(cyl('knob',.9,1.6,(-12.6,-4.2,15.0),'Y',org,.3,28)); A(box('switch',(1.6,2.2,1.0),(-13.2,-1,16.6),org,.3))
    for o in O: o.parent=P
    return P,upd,ln
def vintage():
    """bare-metal 1950s style saw (generic). same bar position as modern(). returns P, bar empty"""
    P=empty('VSAW'); O=[]; A=O.append
    al=metal('val',(.56,.56,.545),.36,.20,.35,scratches=.8,stain=(.17,.12,.075),stain_amt=.10,edge=(.86,.86,.84),bump=.0012); red=paint('vred',(.36,.040,.006),.30,.40,.12,.18,.3,wear=(.62,.62,.60),wear_lo=.515,wear_hi=.57,dust=.12); blk=rubber('vblk',(.017,.016,.016),.5); st=steel('vst',rough=.22,scratches=.8); ds=dsteel('vds',rough=.40); ch=chrome('vch',rough=.12); br=brass('vbr',rough=.28); bk=paint('vbk',(.012,.011,.010),.30,.5)
    def bolt(x,y,z,r=.55,ax='Y',m=st):
        n=plate('bt',[(r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*pi,7)[:-1]],r*.9,.06,m); w=cyl('bw',r*1.45,.14,(0,r*.5,0),'Y',m,.04,28); q=join([n,w],'bolt'); q.location=(x,y,z)
        if ax=='X': q.rotation_euler=(0,0,pi/2)
        if ax=='Z': q.rotation_euler=(-pi/2,0,0)
        A(q)
    # crankcase with ribs, cast in two halves
    out=sm([(-7.5,.6),(4,.4),(10.5,1.4),(12.0,4.6),(11.0,9.6),(7.5,12.4),(-3,12.8),(-8.2,10.6),(-9.4,5)],8); A(plate('case',out,11.6,1.1,al,deg=50,bres=4)); fl=plate('flange',[(x*1.045,z*1.04-.2) for x,z in out],.55,.12,al); A(fl)
    for x,z in((-8.6,2.0),(-9.0,8.6),(-4,12.9),(4,12.7),(10.6,10.2),(11.7,2.4)): b=cyl('lug',.85,2.2,(x,0,z),'Y',al,.2,24); A(b); bolt(x,-1.35,z,.42)
    for i in range(5): A(box('rib',(.35,1.3,6.4-abs(i-2)*.7),(-5.4+i*2.6,-6.05,8.4),al,.12))
    # cylinder with cooling fins, leaning forward
    Cc=empty('CYL',(4.4,0,12.0),P); Cc.rotation_euler=(0,.20,0); par(Cc,cyl('bore',3.4,9,(0,0,4),'Z',al,.2,48))
    for i in range(9): w=9.4-.12*abs(i-4)*1.2; q=plate('fin',rrect(w,10.6-.1*i,2.4,7),.26,.09,al,plane='XY'); q.location=(0,0,1.0+i*.92); par(Cc,q)
    hd=plate('head',rrect(7.6,8.6,2.2,7),1.2,.3,al,plane='XY'); hd.location=(0,0,9.5); par(Cc,hd); par(Cc,turn('plug',[(0,3.6),(.3,3.6),(.34,2.9),(.62,2.8),(.66,1.2),(.95,1.1),(.95,.4),(1.05,.35),(1.05,0),(0,0)],(0,0,10.0),mat=paint('cera',(.75,.72,.66),.15,.6),seg=36)); par(Cc,cyl('phex',1.05,.8,(0,0,10.4),'Z',ds,.06,6))
    A(tube('lead',[(6.7,0,25.0),(6.9,-1.4,26.0),(4.4,-3.6,25.2),(-.5,-5.6,20),(-3.4,-6.1,14.5),(-4,-6.0,11)],.42,blk)); A(cyl('cap_',.95,1.9,(6.55,0,24.6),'Z',blk,.3,30))
    # exhaust: round can with slots
    Mx=turn('can',[(0,-3.6),(3.2,-3.6),(3.7,-3.2),(3.7,3.2),(3.2,3.6),(0,3.6)],(13.2,1.6,14.6),'Y',metal('vexh',(.20,.165,.14),.46,.2,.6,stain=(.13,.05,.02),stain_amt=.22),64); 
    for k in range(4):
        for a in(-.5,.0,.5): c=box('sl',(1.6,.5,1.1),(13.2+3.6*math.cos(a),1.6-2.1+k*1.4,14.6+3.6*math.sin(a)),bev=0,rot=(0,-a,0)); Mx=cut(Mx,c)
    A(Mx)
    # fuel tank behind, painted, with seam and cap
    T=box('tank',(14.6,14.2,9.4),(-15.0,0,9.2),red,2.3,8); A(T); A(plate('seam',[(x,z) for x,z in rrect(15.2,10.0,2.6,8,(-15.0,9.2))],.34,.10,red,holes=[rrect(14.0,8.8,2.1,8,(-15.0,9.2))])); A(cyl('neck',1.9,1.0,(-16.6,-7.3,10.6),'Y',br,.12,48)); A(cyl('fcap',2.3,1.5,(-16.6,-8.3,10.6),'Y',br,.3,18)); 
    for z in(6.1,12.0): A(box('strap',(1.2,14.9,.32),(-10.6,0,z) if False else (-19.6,0,z),st,.08)) if False else None
    # drum air cleaner on top
    A(turn('airc',[(0,0),(4.9,0),(5.1,.3),(5.1,1.0),(4.6,1.2),(4.6,4.2),(5.1,4.4),(5.1,5.3),(4.7,5.8),(2.0,6.3),(0,6.35)],(-4.0,0,13.0),mat=bk,seg=80)); 
    for i in range(30): a=2*pi*i/30; A(box('louv',(.18,.62,2.6),(-4.0+4.62*math.cos(a),4.62*math.sin(a),15.7),ch,.05,rot=(0,0,a+.35)))
    A(cyl('wing',.9,.5,(-4.0,0,19.5),'Z',br,.1,28)); A(box('wing2',(2.6,.3,1.1),(-4.0,0,20.0),br,.12))
    # starter side
    A(turn('fanh',[(0,0),(8.6,0),(9.0,.5),(9.0,3.4),(8.2,4.4),(3,5.0),(0,5.0)],(-.4,5.4,8.0),'Y',al,96)); A(tube('pulh',[(-2,10.4,17.2),(0,10.6,17.6),(2,10.4,17.2)],.75,bk))
    # drive side: drum, plate, nuts, bumper
    A(turn('drum',[(0,-1.2),(3.6,-1.2),(4.2,-.9),(4.3,.9),(3.9,1.0),(3.9,-.2),(0,-.2)],(5.4,-6.8,5.2),'Y',st,80)); cv_=plate('cov',sm([(2.6,1.4),(15.8,1.9),(17.4,5.2),(15.8,8.5),(2.6,9.0),(.6,5.2)],8),.36,.10,al,loc=(0,-8.35,0)); 
    for x in(5.0,7.6): cv_=cut(cv_,plate('h',rrect(.9,4.2,.44,6,(x-1.0,5.2)),2,.02,loc=(0,-8.35,0)))
    A(cv_); bolt(10.6,-8.95,5.2,.95); bolt(14.4,-8.95,5.2,.95); A(plate('spk',[(11.4,1.0),(14.6,.6),(17.9,1.4),(15.6,2.8),(18.3,4.3),(15.8,5.6),(18.3,7.2),(15.6,8.4),(17.6,10.2),(13.6,10.2),(11.4,9.4)],.40,.06,ds,loc=(0,-6.2,0)))
    B=empty('BAR',(11.2,-7.25,5.2),P); b=bar(41,3.75,0,steel('vbar',color=(.50,.50,.50),rough=.34,brushed=(.6,60,60),scratches=1.0,stain=(.13,.09,.06),stain_amt=.08)); par(B,b)
    # handles: bent tube over the top, D-grip behind
    A(tube('vfh',[(2,8.8,1.4),(2.6,11.6,5),(3.6,12.4,14),(4.4,11.0,24),(4.8,6.5,28.4),(4.8,-1,29.4),(4.8,-8,28.2),(4.6,-11.6,23.5),(3.8,-11.6,15),(2.6,-10.2,10.6),(1.6,-7,9.6)],1.0,ch,res=8)); A(tube('vfg',[(4.75,6.8,28.25),(4.8,3,29.1),(4.8,-1,29.4),(4.8,-5,28.95),(4.78,-8.2,28.1)],1.36,blk,res=8)); 
    for i in range(9): q=turn('gr',[(1.36,-.16),(1.52,-.05),(1.52,.05),(1.36,.16)],(4.8,-5.6+i*1.4,29.25-.032*((-5.6+i*1.4)+.8)**2*.55),'Y',blk,30); A(q)
    A(tube('vrh',[(-9.5,0,14.2),(-14,0,17.8),(-19.5,0,19.2),(-25.2,0,17.2),(-27.6,0,12.0),(-26.2,0,7.0),(-22.4,0,5.4)],1.55,bk,res=8,radii=[1.3,1.05,1.0,1.0,1.0,1.05,1.3])); A(plate('vtr',sm([(-17.6,17.6,1),(-15.8,17.0),(-15.4,14.8),(-16.4,14.0),(-17.2,15.4)],6),.9,.2,st)); A(tube('vcab',[(-15.6,-.4,15.2),(-12,-2.2,14.2),(-8.0,-3.4,14.6)],.16,ds))
    A(box('plq',(6.4,.16,2.0),(-15.6,-7.16,6.9),br,.06)); 
    for x in(-18.4,-12.8): A(screw('ps',.24,(x,-7.24,6.9),'Y',br,.5))
    for x,z in((-6.4,3.0),(8.8,3.2)): bolt(x,-6.1,z,.5)
    for o in O: o.parent=P if o.parent is None else o.parent
    return P,B
if __name__=='__main__':
    fresh(); hdri('pm_workshop',.7,2.2,cam=('workshop_soft',.35,2.2)); P,u,l=modern(); print('chain',l)
    box('bench',(300,140,4),(0,20,-2),woodm('bench','oak',(.62,.52,.42),(.5,.9,.7),(.022,.022,.022),coat=.15),.2)
    softbox('key',(40,-55,70),(5,0,8),40,42000,(1,.86,.70)); softbox('rim',(-50,45,50),(0,0,12),30,45000,(.62,.78,1)); softbox('fill',(-40,-70,20),(0,0,8),60,6000,(1,.95,.9))
    look(R2+'test/saw1.jpg',(38,-78,34),(12,0,11),52,ap=0,scale=.42,spp=20,W=1500,H=1000); look(R2+'test/saw2.jpg',(66,-46,26),(14,-2,10),60,ap=0,scale=.33,spp=20)
