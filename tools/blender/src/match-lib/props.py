from bl import *
_m={}
def cached(k,f):
    if k not in _m or _m[k].name not in D.materials: _m[k]=f()
    return _m[k]
def clear(): _m.clear()
def wood_match_mat(soak=(0.62,0.40,0.18),name='matchwood',sss=0.0,L=4.3):
    def f():
        m,t,b=pmat(name,rough=.62); tc=t.add('ShaderNodeTexCoord'); oi=t.add('ShaderNodeObjectInfo')
        mp=t.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,26,1.1); t.link(tc.outputs['Object'],mp.inputs['Vector'])
        add=t.add('ShaderNodeVectorMath',operation='ADD'); t.link(mp.outputs['Vector'],add.inputs[0]); cb=t.add('ShaderNodeCombineXYZ'); mu=t.add('ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=57; t.link(oi.outputs['Random'],mu.inputs[0]); t.link(mu.outputs[0],cb.inputs[0]); t.link(mu.outputs[0],cb.inputs[2]); t.link(cb.outputs[0],add.inputs[1])
        n1=t.add('ShaderNodeTexNoise',inp={'Vector':add.outputs[0],'Scale':1.0,'Detail':5.0,'Roughness':0.62}); mp2=t.add('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(5,5,0.5); t.link(add.outputs[0],mp2.inputs['Vector']); n2=t.add('ShaderNodeTexNoise',inp={'Vector':mp2.outputs['Vector'],'Scale':1.0,'Detail':3.0})
        r=t.add('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=(.50,.335,.175,1); e[1].position=.68; e[1].color=(.80,.635,.415,1); t.link(n1.outputs['Fac'],r.inputs[0])
        tint=t.add('ShaderNodeHueSaturation',inp={'Color':r.outputs[0]}); mr=t.add('ShaderNodeMapRange',inp={'Value':oi.outputs['Random']}); mr.inputs['To Min'].default_value=.86; mr.inputs['To Max'].default_value=1.08; t.link(mr.outputs[0],tint.inputs['Value'])
        sx=t.add('ShaderNodeSeparateXYZ'); t.link(tc.outputs['Object'],sx.inputs[0]); s1=t.add('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP',inp={'Value':sx.outputs['Z']}); s1.inputs['From Min'].default_value=L-1.05; s1.inputs['From Max'].default_value=L-.15; s1.inputs['To Max'].default_value=0.55
        mx=t.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); t.link(s1.outputs[0],mx.inputs['Factor']); t.link(tint.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*soak,1); t.link(mx.outputs[2],b.inputs['Base Color'])
        bp=t.add('ShaderNodeBump',inp={'Height':n1.outputs['Fac']}); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.012; t.link(bp.outputs[0],b.inputs['Normal'])
        if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.55,.3); b.inputs['Subsurface Scale'].default_value=.06
        return m
    return cached(name,f)
def head_mat(kind):
    C=dict(red=((.46,.030,.018),.68),white=((.80,.755,.60),.42),brown=((.105,.042,.022),.72),burnt=((.018,.016,.015),.85),bare=((.70,.55,.36),.6))[kind]
    def f():
        m,t,b=pmat('head_'+kind,C[0],C[1]); tc=t.add('ShaderNodeTexCoord')
        n=t.add('ShaderNodeTexNoise',inp={'Vector':tc.outputs['Object'],'Scale':42.0,'Detail':6.0,'Roughness':.7}); n2=t.add('ShaderNodeTexNoise',inp={'Vector':tc.outputs['Object'],'Scale':9.0,'Detail':3.0}); vo=t.add('ShaderNodeTexVoronoi',inp={'Vector':tc.outputs['Object'],'Scale':55.0})
        r=t.add('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.33; e[0].color=(*[c*.62 for c in C[0]],1); e[1].position=.66; e[1].color=(*[min(1,c*1.25+.012) for c in C[0]],1); t.link(n.outputs['Fac'],r.inputs[0]); t.link(r.outputs[0],b.inputs['Base Color'])
        if kind=='burnt': e[1].color=(.10,.095,.09,1); e[0].position=.45; e[1].position=.78
        ad=t.add('ShaderNodeMath',operation='ADD'); t.link(n.outputs['Fac'],ad.inputs[0]); mu=t.add('ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=.35; t.link(vo.outputs['Distance'],mu.inputs[0]); t.link(mu.outputs[0],ad.inputs[1])
        bp=t.add('ShaderNodeBump',inp={'Height':ad.outputs[0]}); bp.inputs['Strength'].default_value=.8 if kind!='white' else .45; bp.inputs['Distance'].default_value=.018 if kind!='white' else .010; t.link(bp.outputs[0],b.inputs['Normal'])
        if kind=='white': b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(1,.8,.45); b.inputs['Subsurface Scale'].default_value=.05; b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.35
        return m
    return cached('head_'+kind,f)
def match_mesh(head='red',seed=0,L=4.3,w=.215,hs=1.0,burn=0):
    rng=np.random.default_rng(seed); V=[];F=[];mi=[]; ns=20; nz=46; sd=float(rng.random()*50)
    tw=rng.normal(0,.05); bx,by=rng.normal(0,.012,2)
    def ring(z,r,sq,ox=0,oy=0,amp=.004):
        out=[]
        for k in range(ns):
            a=2*math.pi*(k+.5)/ns; c,s=math.cos(a),math.sin(a); p=sq; q=(abs(c)**p+abs(s)**p)**(-1/p); n=noise.noise(Vector((c*2+sd,s*2,z*2.3)))*amp
            x,y=(r*q+n)*c,(r*q+n)*s; t=tw*z; out.append((x*math.cos(t)-y*math.sin(t)+ox,x*math.sin(t)+y*math.cos(t)+oy,z))
        return out
    for i in range(nz+1): z=L*i/nz; V+=ring(z,w/2,7,bx*(z/L)**2,by*(z/L)**2)
    for i in range(nz):
        for k in range(ns): F.append((i*ns+k,i*ns+(k+1)%ns,(i+1)*ns+(k+1)%ns,(i+1)*ns+k)); mi.append(0)
    F.append(tuple(range(ns-1,-1,-1))); mi.append(0); F.append(tuple(nz*ns+k for k in range(ns))); mi.append(0)
    if head!='none':
        b0=len(V); pr=[(-.30,.108),(-.27,.120),(-.21,.137),(-.13,.155),(-.04,.166),(.05,.166),(.12,.153),(.18,.128),(.225,.092),(.252,.048),(.262,.004)]; pr=spline(pr,3); m=len(pr)
        for j,(z,r) in enumerate(pr): r=max(r,.0005); V+=[(x,y,zz) for x,y,zz in ring(L+z*hs,r*hs*(.96+.08*rng.random()),2.3,bx,by,.016)]
        for j in range(m-1):
            for k in range(ns): F.append((b0+j*ns+k,b0+j*ns+(k+1)%ns,b0+(j+1)*ns+(k+1)%ns,b0+(j+1)*ns+k)); mi.append(1)
        F.append(tuple(b0+(m-1)*ns+k for k in range(ns))); mi.append(1)
    return V,F,mi
def match(head='red',seed=0,name='match',sss=0.0,L=4.3,hs=1.0,woodname='matchwood'):
    V,F,mi=match_mesh(head,seed,L,hs=hs); o=mesh_obj(name,V,F,mats=[wood_match_mat(name=woodname if L==4.3 else woodname+str(L),sss=sss,L=L),head_mat(head if head!='none' else 'bare')],fm=mi,smooth=True)
    return o
def place(o,base,tip,spin=0):
    """put the match so its bottom is at base and it points to tip"""
    d=Vector(tip)-Vector(base); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')@Euler((0,0,spin)).to_quaternion(); o.location=base; return o
def card_mat(name='card',c=(.52,.43,.31)):
    def f():
        m,t,b=pmat(name,c,.85); tc=t.add('ShaderNodeTexCoord'); n=t.add('ShaderNodeTexNoise',inp={'Vector':tc.outputs['Object'],'Scale':28.0,'Detail':8.0,'Roughness':.75}); r=t.add('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[0].color=(*[x*.75 for x in c],1); e[1].position=.7; e[1].color=(*[min(1,x*1.18) for x in c],1); t.link(n.outputs['Fac'],r.inputs[0]); t.link(r.outputs[0],b.inputs['Base Color']); bp=t.add('ShaderNodeBump',inp={'Height':n.outputs['Fac']}); bp.inputs['Strength'].default_value=.3; bp.inputs['Distance'].default_value=.01; t.link(bp.outputs[0],b.inputs['Normal']); return m
    return cached(name,f)
BX,BY,BZ=5.3,3.6,1.45
def matchbox(name='box',label='label.jpg',back='label_back.jpg',striker=True,open_=0.0,seed=0,matches=0,head='red',bow=.022):
    """sleeve centred on origin, long axis X, label on +Z, striking strips on +-Y; returns (parent, tray parent)"""
    P=D.objects.new(name,None); link(P); rc=.055; nc=5; th=.05; nx=28
    # outer profile (y,z) with rounded corners, counter-clockwise from bottom-left
    def prof(hy,hz,r):
        pts=[]; 
        for (cy,cz,a0) in ((-hy+r,-hz+r,math.pi),(hy-r,-hz+r,1.5*math.pi),(hy-r,hz-r,0),(-hy+r,hz-r,.5*math.pi)):
            for k in range(nc): a=a0+.5*math.pi*k/(nc-1); pts.append((cy+r*math.cos(a),cz+r*math.sin(a)))
        return pts
    def dens(p,n=10):
        out=[]; N=len(p)
        for i in range(N):
            a,b=p[i],p[(i+1)%N]; L=math.dist(a,b); k=n if L>.5 else 1
            for j in range(k): out.append((a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k))
        return out
    po=dens(prof(BY/2,BZ/2,rc)); pi_=dens(prof(BY/2-th,BZ/2-th,.02)); n=len(po); V=[];F=[];uv=[];mi=[]
    def bend(x,y,z,s=1):
        k=(1-(2*x/BX)**2)*(1-(2*y/BY)**2); wob=noise.noise(Vector((x*.6+seed*9,y*.6,z*.6)))*.02
        return z+(bow*k*(1 if z>0 else -.6) if abs(z)>BZ/2-.12 else 0)+wob*.5, y+(.018*(1-(2*x/BX)**2)*(1 if y>0 else -1)*max(0,1-abs(2*z/BZ)) if abs(y)>BY/2-.12 else 0)
    for q in (po,pi_):
        for i in range(nx+1):
            x=-BX/2+BX*i/nx
            for y,z in q: z2,y2=bend(x,y,z); V.append((x,y2,z2))
    N1=(nx+1)*n
    def matof(y0,z0,y1,z1):
        ny,nz=(z1-z0),-(y1-y0)  # outward normal for ccw profile
        l=math.hypot(ny,nz)+1e-9; ny/=l; nz/=l
        if nz>.8: return 0
        if nz<-.8: return 1
        if abs(ny)>.8: return 2
        return 0 if nz>0 else 1
    for i in range(nx):
        for k in range(n):
            k2=(k+1)%n; y0,z0=po[k]; y1,z1=po[k2]; m=matof(y0,z0,y1,z1); F.append((i*n+k,i*n+k2,(i+1)*n+k2,(i+1)*n+k)); mi.append(m if (m!=2 or striker) else 4)
            for (xi,(y,z)) in ((i,(y0,z0)),(i,(y1,z1)),(i+1,(y1,z1)),(i+1,(y0,z0))):
                u=xi/nx; 
                if m==0: uv.append((u,(y+BY/2)/BY))
                elif m==1: uv.append((u,(BY/2-y)/BY))
                else: uv.append((u,(z+BZ/2)/BZ))
    for i in range(nx):
        for k in range(n): k2=(k+1)%n; F.append((N1+i*n+k,N1+(i+1)*n+k,N1+(i+1)*n+k2,N1+i*n+k2)); mi.append(3); uv+=[(0,0)]*4
    for e,i in ((0,0),(1,nx)):
        for k in range(n):
            k2=(k+1)%n; a,b=i*n+k,i*n+k2; c,d=N1+i*n+k2,N1+i*n+k; F.append((a,d,c,b) if e==0 else (a,b,c,d)); mi.append(3); uv+=[(0,0)]*4
    lab,_,_=tex_mat('label_'+label,label,rough=.46,spec=.45); 
    bk,_,_=tex_mat('label_'+back,back,rough=.6,spec=.4)
    st,_,_=tex_mat('striker','striker.jpg','striker_h.png',bump=.012,strength=.9,rough=.78,spec=.35)
    pl,_,_=pmat('plainside',(.80,.74,.60),.6)
    o=mesh_obj(name+'_sleeve',V,F,uvs=uv,mats=[lab,bk,st,card_mat(),pl],fm=mi,smooth=True); o.parent=P; add_mod(o,'EDGE_SPLIT',split_angle=math.radians(50))
    # tray
    TP=D.objects.new(name+'_tray',None); link(TP); TP.parent=P; TP.location=(open_*BX,0,0); a,b,h=BX/2-.03,BY/2-th-.02,BZ/2-th-.03; t_=.035; bmv=[];f=[]
    def boxm(x0,x1,y0,y1,z0,z1):
        i=len(bmv); bmv.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]); f.extend([(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)])
    boxm(-a,a,-b,b,-h,-h+t_); boxm(-a,a,-b,-b+t_,-h,h); boxm(-a,a,b-t_,b,-h,h); boxm(-a,-a+t_,-b,b,-h,h); boxm(a-t_,a,-b,b,-h,h)
    tr=mesh_obj(name+'_traym',bmv,f,card_mat('traycard',(.60,.53,.42))); tr.parent=TP; add_mod(tr,'BEVEL',width=.012,segments=2)
    if matches:
        rng=np.random.default_rng(seed+5); prot=[match(head,s,f'{name}_mp{s}') for s in range(5)]
        for p in prot: p.hide_render=True; p.hide_viewport=True
        per=13; i=0; lay=0
        while i<matches:
            for k in range(per):
                if i>=matches: break
                q=D.objects.new(f'{name}_m{i}',prot[int(rng.integers(5))].data); link(q); q.parent=TP; lim=b-t_-.215; cl=lambda v:max(-lim,min(lim,v)); y=-lim+2*lim*k/(per-1)+rng.normal(0,.02); z=-h+.19+lay*.235+rng.random()*.05
                place(q,(-a+.02+rng.random()*.06,cl(y+rng.normal(0,.05)),z+rng.normal(0,.02)),(a-.36,cl(y+rng.normal(0,.05)),z+rng.normal(0,.03)),rng.random()*6); i+=1
            lay+=1
    return P,TP
def table(tex='oak',size=140,z=0,rot=0,loc=(0,0),scale=None,rmul=None,bump=.05,cm=28.0,coat=0,hue=None):
    """big top with a sharp texture tile (cm wide) around the origin; UV in tiles"""
    s=size/2; o=mesh_obj('table',[(-s,-s,z),(s,-s,z),(s,s,z),(-s,s,z)],[(0,1,2,3)],uvs=[((x/cm)+.5,(y/cm)+.5) for x,y in ((-s,-s),(s,-s),(s,s),(-s,s))])
    m,t,b=tex_mat('table_'+tex,tex+'.jpg',tex+'_h.png',tex+'_r.png',bump=bump,strength=.8,rot=rot,loc=(*loc,0),coat=coat,hue=hue); b.inputs['Coat Roughness'].default_value=.18; o.data.materials.append(m); return o
def flame_proxy(name,pos,h=1.6,w=.42,lg='flame',power=60,col=(1.0,.50,.16),strength=26,camera=False):
    """small emissive teardrop seen only in reflections + the light it casts"""
    pr=[(0,0),(.55,.10),(.92,.28),(1.0,.42),(.78,.62),(.42,.82),(.12,.96),(0,1)]; pr=[(r*w/2,z*h) for r,z in spline(pr,4)]; pr=[(max(r,0.0001),z) for r,z in pr]
    m=D.materials.new(name+'_e'); m.use_nodes=True; t=NT(m); t.n.clear(); e=t.add('ShaderNodeEmission'); e.inputs[0].default_value=(1.0,.60,.22,1); e.inputs[1].default_value=strength; ou=t.add('ShaderNodeOutputMaterial'); t.link(e.outputs[0],ou.inputs[0])
    o=lathe(name,pr,20,m); o.location=pos; o.lightgroup=lg; o.visible_camera=camera; o.visible_diffuse=False; o.visible_shadow=False
    l=light_point(name+'_l',(pos[0],pos[1],pos[2]+h*.42),w*.45,power,col,lg); l.visible_glossy=False; return o,l
def flag(name='flag',w=9.0,h=5.6,seed=0,t=0.0,amp=.55,pole=17.0,wood=True):
    """Swedish table flag on a pole. proportions 16:10, bands 5:2:9 and 4:2:4"""
    nx,ny=96,60; V=[];F=[];uv=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny; k=u**.8; ph=u*7.4+v*.9-t; y=amp*k*(math.sin(ph)+.35*math.sin(ph*1.9+v*2.2+seed)); x=u*w-(.10*w)*k*k*.6; z=(v-.5)*h-(.075*h)*u*u-(.03*h)*math.sin(ph*.8)*u; V.append((x,y,z)); uv_=(u,v)
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1)); uv+=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]
    def fm():
        m,t_,b=pmat('flagcloth',rough=.82); tc=t_.add('ShaderNodeTexCoord'); sx=t_.add('ShaderNodeSeparateXYZ'); t_.link(tc.outputs['UV'],sx.inputs[0])
        def band(o,a,b_):
            g=t_.add('ShaderNodeMath',operation='GREATER_THAN'); g.inputs[1].default_value=a; l=t_.add('ShaderNodeMath',operation='LESS_THAN'); l.inputs[1].default_value=b_; t_.link(o,g.inputs[0]); t_.link(o,l.inputs[0]); mu=t_.add('ShaderNodeMath',operation='MULTIPLY'); t_.link(g.outputs[0],mu.inputs[0]); t_.link(l.outputs[0],mu.inputs[1]); return mu.outputs[0]
        mxm=t_.add('ShaderNodeMath',operation='MAXIMUM'); t_.link(band(sx.outputs[0],5/16,7/16),mxm.inputs[0]); t_.link(band(sx.outputs[1],.4,.6),mxm.inputs[1])
        mx=t_.add('ShaderNodeMix',data_type='RGBA'); t_.link(mxm.outputs[0],mx.inputs['Factor']); mx.inputs[6].default_value=(.0,.108,.32,1); mx.inputs[7].default_value=(.98,.60,.0,1); t_.link(mx.outputs[2],b.inputs['Base Color'])
        w1=t_.add('ShaderNodeTexWave',bands_direction='X',inp={'Vector':tc.outputs['UV'],'Scale':90.0}); w2=t_.add('ShaderNodeTexWave',bands_direction='Y',inp={'Vector':tc.outputs['UV'],'Scale':56.0}); ad=t_.add('ShaderNodeMath',operation='ADD'); t_.link(w1.outputs['Fac'],ad.inputs[0]); t_.link(w2.outputs['Fac'],ad.inputs[1]); bp=t_.add('ShaderNodeBump',inp={'Height':ad.outputs[0]}); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.02; t_.link(bp.outputs[0],b.inputs['Normal']); b.inputs['Sheen Weight'].default_value=.3
        tr=t_.add('ShaderNodeBsdfTranslucent'); t_.link(mx.outputs[2],tr.inputs[0]); ms=t_.add('ShaderNodeMixShader'); ms.inputs[0].default_value=.38; t_.link(b.outputs[0],ms.inputs[1]); t_.link(tr.outputs[0],ms.inputs[2]); t_.link(ms.outputs[0],t_.n['Material Output'].inputs[0]); return m
    P=D.objects.new(name,None); link(P); o=mesh_obj(name+'_c',V,F,cached('flagcloth',fm),True,uv); o.parent=P; o.location=(.12,0,pole-h/2-.4)
    po,_,pb=pmat('pole',(.72,.55,.34) if wood else (.8,.6,.25),.35,0 if wood else 1); c=lathe(name+'_p',[(.0001,0),(.11,0),(.11,pole),(.0001,pole)],24,po); c.parent=P
    br,_,_=pmat('brass',(.83,.56,.19),.22,1); k=lathe(name+'_k',[(max(.0001,.24*math.sin(a)),pole+.18-.24*math.cos(a)) for a in np.linspace(0,math.pi,20)],32,br); k.parent=P
    bs=lathe(name+'_b',[(.0001,0),(1.5,0),(1.55,.06),(1.5,.22),(1.1,.36),(.35,.5),(.16,.8),(.0001,.8)],48,po); bs.parent=P; return P
