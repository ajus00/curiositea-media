from kit import *
from gun import sup, loft
def leafmat(name,c1,c2,tr=.45,rough=.42,tip=None,zt=6):
    def f():
        m=D.materials.new(name); m.use_nodes=True; t=NT(m); b=t.n.get('Principled BSDF'); out=t.n.get('Material Output'); oi=t.add('ShaderNodeObjectInfo'); at=t.add('ShaderNodeAttribute',attribute_name='rnd'); r=t.add('ShaderNodeMath',operation='FRACT'); t.link(_math(t,'ADD',oi.outputs['Random'],at.outputs['Fac']),r.inputs[0]); c=_mix(t,r.outputs[0],c1,c2)
        if tip: sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':t.add('ShaderNodeTexCoord').outputs['Object']}); c=_mix(t,_map(t,sx.outputs['Z'],zt*.45,zt,0,.55),c,tip); c=_mix(t,_map(t,sx.outputs['Z'],0,zt*.4,.75,0),c,tuple(x*.25 for x in c1))
        t.link(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.4; tl=t.add('ShaderNodeBsdfTranslucent'); t.link(_mix(t,1.0,c,(1.15,1.25,.55),'MULTIPLY'),tl.inputs[0]); mx=t.add('ShaderNodeMixShader',inp={'Fac':tr}); t.link(b.outputs[0],mx.inputs[1]); t.link(tl.outputs[0],mx.inputs[2]); t.link(mx.outputs[0],out.inputs[0]); return m
    return cached(name,f)
def clump(name,n,rad,h,w,mat,seed,lean=.35):
    rng=np.random.default_rng(seed); V=[];F=[];R=[]
    for i in range(n):
        a=rng.random()*2*pi; r=rad*math.sqrt(rng.random()); x0,y0=r*math.cos(a),r*math.sin(a); d=rng.random()*2*pi; H=h*rng.uniform(.6,1.12); L=rng.normal(0,lean)*H; ww=w*rng.uniform(.7,1.2); fx,fy=math.cos(d),math.sin(d); b=len(V); rn=rng.random()
        for k,u in enumerate((0,.35,.7,1.0)):
            c=L*u*u; z=H*(u-.12*abs(L/H)*u*u); q=ww*(1-u**1.6)*.5; cx,cy=x0+fx*c,y0+fy*c; V+=[(cx-fy*q,cy+fx*q,z),(cx+fy*q,cy-fx*q,z)] if k<3 else [(cx,cy,z)]
        F+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4),(b+4,b+5,b+6)]; R+=[rn*.35]*7
    o=mesh_obj(name,V,F,mat,True); at=o.data.attributes.new('rnd','FLOAT','POINT'); at.data.foreach_set('value',np.array(R,np.float32)); return o
def scatter(protos,pts,scale=(.8,1.2),seed=0,par_=None,tilt=.0):
    rng=np.random.default_rng(seed); O=[]
    for (x,y,z) in pts:
        p=protos[rng.integers(len(protos))]; q=dup(p,(x,y,z),(rng.normal(0,tilt),rng.normal(0,tilt),rng.random()*2*pi),rng.uniform(*scale)); O.append(q)
        if par_: q.parent=par_
    for p in protos: p.location=(0,0,-1e4); p.hide_render=True
    return O
def lawn(x0,x1,y0,y1,step=3.2,h=5.2,seed=0,density=None,n=46,hole=None,daisies=0):
    g=leafmat('grass',(.050,.150,.012),(.115,.235,.022),.5,.38,(.21,.33,.05),h); P=[clump(f'gr{i}',n,step*.95,h,.34,g,seed+i) for i in range(7)]; rng=np.random.default_rng(seed+9); pts=[]
    y=y0
    while y<y1:
        x=x0
        while x<x1:
            px,py=x+rng.uniform(-.5,.5)*step,y+rng.uniform(-.5,.5)*step
            if not(hole and hole(px,py)): pts.append((px,py,0))
            x+=step
        y+=step
    O=scatter(P,pts,(.75,1.2),seed,tilt=.06); soil,t,b=pmat('soil',(.028,.030,.010),.95); s=mesh_obj('soil',[(x0-60,y0-60,0),(x1+60,y0-60,0),(x1+60,y1+60,0),(x0-60,y1+60,0)],[(0,1,2,3)],soil)
    if daisies:
        w=cached('petal',lambda: pmat('petal',(.90,.89,.86),.5,0,Subsurface_Weight=.2)[0]); ye=cached('disc',lambda: pmat('disc',(.80,.46,.02),.7)[0]); st=cached('dstem',lambda: pmat('dstem',(.08,.17,.03),.6)[0]); V=[];F=[]
        for i in range(17):
            a=2*pi*i/17; b=len(V); c,s_=math.cos(a),math.sin(a); 
            for u,q in((.28,.09),(.7,.15),(1.0,.05)): V+=[(u*c-q*s_,u*s_+q*c,h+.6+.10*u),(u*c+q*s_,u*s_-q*c,h+.6+.10*u)]
            F+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4)]
        d=join([mesh_obj('dp',V,F,w,True),turn('dd',[(0,h+.85),(.26,h+.80),(.34,h+.62),(0,h+.55)],mat=ye,seg=20,smooth_n=3),tube('ds',[(0,0,0),(.15,.1,h*.5),(0,0,h+.6)],.07,st,res=3)],'daisy'); pts=[(rng.uniform(x0,x1),rng.uniform(y0,y1),0) for _ in range(daisies)]; scatter([d],[p for p in pts if not(hole and hole(p[0],p[1]))],(.8,1.25),seed+4,tilt=.22)
    return O
def mower():
    """robot mower driving towards +X, about 62 long. returns parent, wheels"""
    P=empty('ROBOT'); gr=paint('rmgry',(.050,.053,.058),.30,.5,.10,.12,.10,grain=.0016,grain_s=10); org=paint('rmorg',rgb('#e2500a'),.26,.6,.05,.08,.1); blk=rubber('rmblk',(.015,.015,.016),.6); gls=paint('rmgls',(.004,.004,.005),.04,1.0,.01,.02); O=[]; A=O.append
    hull=loft('hull',[(-30.5,11.5,3.6,15.5),(-29.4,12,6.3,19.6),(-25,12.6,7.9,22.2),(-14,13.4,9.0,23.2),(0,13.8,9.6,23.4),(12,13.2,9.2,22.8),(22,12.0,7.8,20.8),(28.4,10.8,5.9,17.4),(31.0,9.9,3.6,12.6),(31.6,9.6,1.6,8.8)],gr,sup(72,3.0),9,deg=60)
    c=box('under',(80,60,10),(0,0,.6),bev=0); hull=cut(hull,c); A(bevel(hull,.22,3,40))
    A(loft('top',[(-24.5,20.2,1.4,8),(-22.6,20.9,2.2,11.5),(-12,22.0,2.3,13.4),(2,22.45,2.3,13.6),(13,21.6,2.3,12.4),(20.4,19.2,2.4,9.6),(23.4,17.4,1.8,6.2)],org,sup(60,3.2),9,deg=60)); A(loft('hatch',[(-19,22.6,.8,6.4),(-17.6,23.1,1.3,8.0),(-8,24.0,1.0,8.6),(-3.0,24.2,.9,8.2),(-1.9,24.1,.5,7.0)],gls,sup(48,3.6),8,deg=60)); A(cyl('stop',2.6,1.4,(8.5,0,24.6),'Z',paint('stop',(.55,.012,.010),.25,.8),.5,48)); O[-1].rotation_euler=(0,.06,0)
    # bumper seam and lights
    seam=loft('seam',[(-30.9,8.2,.35,15.2),(-25,8.4,.35,22.6),(-12,8.6,.35,23.7),(6,8.6,.35,23.6),(20,8.3,.35,21.8),(28.6,8.0,.35,17.7),(31.9,7.8,.35,9.6)],blk,sup(60,3.0),9); A(seam)
    led=glow('led',(.75,.90,1.0),9)
    for s in(-1,1): q=tube('ledt',[(29.6,s*13.2,10.6),(31.0,s*9.6,10.3),(31.75,s*6.2,10.1)],.42,led,smooth_n=6); q.lightgroup='amb'; A(q)
    WH=[]
    for s in(-1,1):
        w=empty('RW',(-17.5,s*21.4,11.6),P); par(w,turn('rwt',[(0,-3.0),(7.2,-3.0),(8.4,-2.6),(10.4,-2.4),(10.9,-1.6),(10.9,1.6),(10.4,2.4),(8.4,2.6),(7.2,3.0),(0,3.0)],axis='Y',mat=blk,seg=90,deg=35))
        lug=box('lug',(1.5,5.0,1.1),(0,0,11.1),blk,.25)
        for i in range(20): a=2*pi*i/20; q=dup(lug,(11.1*math.sin(a),0,11.1*math.cos(a)),(0,a,.28*(1 if i%2 else -1)),parent=w)
        D.objects.remove(lug); par(w,turn('hubc',[(0,-.8*s*0-3.5),(3.8,-3.5),(5.6,-3.1),(6.4,-2.6)],axis='Y',mat=org,seg=60,smooth_n=3)); par(w,turn('hubd',[(0,3.5),(3.8,3.5),(5.6,3.1),(6.4,2.6)],axis='Y',mat=org,seg=60,smooth_n=3)); [par(w,box('sp_',(1.2,.5,3.6),(3.9*math.sin(a),sd*3.35,3.9*math.cos(a)),gr,.2,rot=(0,a,0))) for a in np.linspace(0,2*pi,7)[:-1] for sd in(-1,1)]; WH.append(w)
        f=empty('FW',(21.5,s*12.5,4.4),P); par(f,turn('fwt',[(0,-1.5),(3.4,-1.5),(4.3,-1.0),(4.4,0),(4.3,1.0),(3.4,1.5),(0,1.5)],axis='Y',mat=blk,seg=50,smooth_n=2)); par(f,cyl('fwh',1.5,3.4,(0,0,0),'Y',gr,.3,30)); WH.append(f); A(tube('fork_',[(21.5,s*12.5,4.4),(20,s*12.5,8),(19,s*12.5,10)],.9,gr))
    for o in O:
        if o: o.parent=P
    return P,WH
# ------------------------------------------------------------------ log
def ringtex(N=270,S=3072,seed=4):
    """end grain with exactly N growth rings; returns colour, height maps and radius of each ring (fraction)"""
    rng=np.random.default_rng(seed); w=rng.gamma(6,1/6,N); y=np.arange(N); w*=1.0+.75*np.exp(-y/38)+.30*np.sin(y/11+1)+.22*np.sin(y/29); w=np.clip(w,.35,None); R=np.cumsum(w); R=R/R[-1]*.925
    yy,xx=np.mgrid[0:S,0:S].astype(np.float32); u=(xx/S*2-1); v=(yy/S*2-1); cx,cy=.035,-.03; du,dv=u-cx*(1-np.hypot(u,v)),v-cy*(1-np.hypot(u,v)); r=np.hypot(du,dv); th=np.arctan2(dv,du)
    def ns(s,sc,a): return cv2.resize(cv2.GaussianBlur(np.random.default_rng(s).normal(0,1,(S//sc,S//sc)).astype(np.float32),(0,0),6),(S,S),interpolation=cv2.INTER_CUBIC)*6*a
    wob=1+.018*np.sin(3*th+.6)+.012*np.sin(5*th+2)+.007*np.sin(9*th); rr=r/wob*1.0+ns(1,16,.0045)+ns(2,4,.0010); idx=np.clip(np.searchsorted(R,rr.ravel()).reshape(rr.shape),0,N-1); lo=np.r_[0,R[:-1]][idx]; f=np.clip((rr-lo)/(R[idx]-lo),0,1)
    late=np.clip((f-.55)/.40,0,1)**2*np.clip((1-f)/.07,0,1); heart=np.clip((.60-rr)/.10,0,1); sap=np.array([.80,.62,.40]); hw=np.array([.66,.40,.20]); lt=np.array([.40,.20,.085]); c=sap*(1-heart[...,None])+hw*heart[...,None]; yr=rng.uniform(.88,1.08,N)[idx]; c=c*yr[...,None]*(1+ns(3,8,.05)[...,None]); c=c*(1-late[...,None]*.78)+lt*late[...,None]*.78
    rays=np.sin(th*900+ns(5,8,2.0))*.5+.5; c*=(1-.05*rays*(rr>.05))[...,None]; h=.5-.26*late+ns(6,2,.018)
    # saw marks: gentle arcs
    sawm=np.sin((np.hypot(u+2.6,v-.4)-2.6)*210+ns(7,16,.8))*.5+.5; h+=.030*sawm; c*=(1-.035*sawm)[...,None]
    # radial checks (cracks)
    ck=np.zeros((S,S),np.float32)
    for a,l0,l1,wd in((.55,.0,.62,.0060),(2.35,.05,.40,.0042),(3.9,.0,.80,.0085),(5.2,.3,.70,.0036),(1.5,.5,.9,.0045)):
        d=np.angle(np.exp(1j*(th-a-ns(11+int(a*10),16,.02)-.05*np.sin(rr*14+a)))); e=np.clip(np.minimum(rr-l0,l1-rr)/.18,0,1)*(rr>l0)*(rr<l1); ck=np.maximum(ck,np.clip(1.3-np.abs(d)*rr/np.maximum(wd*e,1e-5),0,1)*(e>0))
    c=c*(1-ck[...,None]*.93); h-=ck*.5; bark=np.clip((rr-.925)/.006,0,1); bn=ns(21,2,.10)+ns(22,8,.12); c=c*(1-bark[...,None])+np.array([.13,.075,.045])*(1+bn[...,None]*1.6)*bark[...,None]; h=h*(1-bark)+(.42+bn*.4)*bark; ph=np.clip((np.abs(rr-.9255)-.0030)/.002,0,1); c*=(.45+.55*ph)[...,None]
    c=np.clip(c,0,1)**(1/2.2)*.98; cv2.imwrite(TX+'rings.jpg',(c[...,::-1]*255).astype(np.uint8),[1,95]); cv2.imwrite(TX+'rings_h.png',(np.clip(h,0,1)*65535).astype(np.uint16)); np.save(TX+'rings_R.npy',R); return R
def log(R=24,L=90,name='LOG',cutface=True):
    """axis along Y, cut face towards -Y at y=0"""
    P=empty(name); n=240; m=60; V=[];F=[]; rng=np.random.default_rng(2)
    def rad(a,y): 
        w=1+.018*math.sin(3*-a+.6)+.012*math.sin(5*-a+2)+.007*math.sin(9*-a); q=Vector((math.cos(a)*3.2,math.sin(a)*3.2,y*.05)); f=noise.noise(Vector((a*7.0,y*.035,1.3))); rd=1-abs(noise.noise(Vector((math.cos(a)*6.5,math.sin(a)*6.5,y*.055)))); return R*w*(1+.020*f)+1.35*(rd**3-.45)+.30*noise.noise(Vector((math.cos(a)*24,math.sin(a)*24,y*.35)))
    for j in range(m+1):
        y=L*(j/m)**1.25
        for i in range(n): a=2*pi*i/n; r=rad(a,y); V.append((r*math.cos(a),y,r*math.sin(a)))
    for j in range(m):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; F.append((a,b,b+n,a+n))
    def bark():
        mt,t,b=pmat('bark',(.10,.06,.04),.95); v=_coord(t,(1,.28,1)); n1=_noise(t,v,.62,9,.72,.8); n2=_noise(t,_coord(t),2.6,8,.75); c=_ramp(t,n1,.36,.66,(.030,.018,.012),(.21,.135,.092)); c=_mix(t,_map(t,n2,.56,.72,0,.55),c,(.17,.19,.13)); t.link(c,b.inputs['Base Color']); _bump(t,b,_math(t,'ADD',n1,_math(t,'MULTIPLY',n2,.35)),1.1); return mt
    o=mesh_obj('logbark',V,F,cached('bark',bark),True); par(P,o); fv=[(0,0,0)]; k=40; fu=[(.5,.5)]; Fc=[]
    for q in range(1,k+1):
        for i in range(n):
            a=2*pi*i/n; r=rad(a,0)*q/k; x,z=r*math.cos(a),r*math.sin(a); fv.append((x,0,z)); s=1.0/(R*1.075*2); fu.append((.5+x*s,.5+z*s))
    for i in range(n): Fc.append((0,1+(i+1)%n,1+i))
    for q in range(k-1):
        for i in range(n): a=1+q*n+i; b=1+q*n+(i+1)%n; Fc.append((a,b,b+n,a+n)[::-1] if False else (a,b,b+n,a+n))
    fm=imgmat('ringsm',TX+'rings.jpg',.72,TX+'rings_h.png',.28); f=mesh_obj('logface',fv,Fc,fm,True,[fu[i] for c in Fc for i in c]); par(P,f); bm=bmesh.new(); bm.from_mesh(f.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(f.data); bm.free(); return P
if __name__=='__main__':
    t0=time.time(); R=ringtex(); print('rings',round(time.time()-t0,1),len(R))
    fresh(); hdri('pm_park',.8,1.0,cam=('forest',.7,1.0)); L=log(); L.location=(0,0,24)
    box('gr',(300,300,2),(0,0,-1),pmat('gd',(.05,.04,.02),.9)[0],0); softbox('key',(-60,-70,70),(0,0,24),16,42000,(1,.84,.62)); softbox('rim',(60,40,70),(0,0,30),30,40000,(.75,.86,1))
    look(R2+'test/log1.jpg',(10,-95,34),(0,0,24),62,scale=.40,spp=20,W=1100,H=1200)
    fresh(); hdri('pm_park',.55,2.0,cam=('pm_park',.6,2.0)); M,W=mower(); lawn(-70,120,-70,150,3.0,5.2,daisies=60,hole=lambda x,y: abs(x)<27 and abs(y)<22); sun('sun',(-.62,-.75,-.42),6.5,(1,.80,.55),1.2); softbox('fill',(60,-90,50),(0,0,10),60,26000,(1,.95,.9))
    look(R2+'test/mow1.jpg',(78,-62,26),(4,0,11),52,focus=(26,-10,12),ap=.5,scale=.40,spp=24,W=1200,H=1100)
