"""kit.py: modelling + material helpers for the photoreal reels (Blender/Cycles from code)"""
import sys; sys.path[:0]=['/home/claude/work/match/lib','/home/claude/work/r2/lib','/home/claude/work/r2']
from bl import *; import bl
R2='/home/claude/work/r2/'; TX=R2+'tex/'; HD='/home/claude/work/match/hdri/'; OT='/home/claude/work/match/tex/'
C=bpy.context; pi=math.pi
def rgb(h): # '#rrggbb' -> linear
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
_m={}
def cached(k,f):
    if k not in _m or _m[k].name not in D.materials: _m[k]=f()
    return _m[k]
def fresh(): _m.clear(); reset(); return C.scene
# ------------------------------------------------------------------ geometry
def shade(o,deg=35):
    me=o.data
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(deg)); return o
def empty(name='E',loc=(0,0,0),parent=None): e=D.objects.new(name,None); link(e); e.location=loc; e.parent=parent; return e
def par(P,*os):
    for o in os:
        if o is not None: o.parent=P
    return P
def apply(o):
    """bake modifiers/curves to a plain mesh object with the same name and materials"""
    C.view_layer.update(); dg=C.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); n=o.name; p=o.parent; mw=o.matrix_local.copy(); mats=[s.material for s in o.material_slots]; D.objects.remove(o); q=D.objects.new(n,me); link(q); q.parent=p; q.matrix_local=mw
    if not me.materials:
        for m in mats: me.materials.append(m)
    return q
def mworld(o):
    """world matrix without asking the scene (parents set directly, no parent inverse)"""
    M=o.matrix_basis.copy(); p=o.parent
    while p: M=p.matrix_basis@M; p=p.parent
    return M
def curve2mesh(o):
    """plain curve/text object to mesh, no scene update"""
    me=D.meshes.new_from_object(o); n=o.name; p=o.parent; mw=o.matrix_basis.copy(); mats=list(o.data.materials); D.objects.remove(o); q=D.objects.new(n,me); link(q); q.parent=p; q.matrix_basis=mw
    if not me.materials:
        for m in mats: me.materials.append(m)
    return q
def _bev(me,w,seg,ang=32):
    bm=bmesh.new(); bm.from_mesh(me); bm.normal_update(); lim=math.radians(ang); E=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>lim]
    bmesh.ops.bevel(bm,geom=E,offset=w,offset_type='OFFSET',segments=seg,profile=.5,affect='EDGES',clamp_overlap=True); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
def bevel(o,w=.03,seg=3,ang=32,smoothdeg=None):
    if not o.modifiers and len(o.data.polygons)<200: _bev(o.data,w,seg,ang); return shade(o,smoothdeg or 40)
    m=add_mod(o,'BEVEL',width=w,segments=seg,limit_method='ANGLE',angle_limit=math.radians(ang),harden_normals=False,use_clamp_overlap=True); o=apply(o); return shade(o,smoothdeg or 40)
def box(name,size,loc=(0,0,0),mat=None,bev=.03,seg=3,rot=(0,0,0)):
    x,y,z=[s/2 for s in size]; V=[(a*x,b*y,c*z) for c in(-1,1) for b in(-1,1) for a in(-1,1)]; F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    o=mesh_obj(name,V,F,mat); 
    if bev: o=bevel(o,bev,seg)
    o.location=loc; o.rotation_euler=rot; return o
def cyl(name,r,h,loc=(0,0,0),axis='Z',mat=None,bev=.03,seg=64,r2=None,caps=True):
    """cylinder centred on loc; axis X/Y/Z"""
    r2=r if r2 is None else r2; b=min(bev,h*.45,r*.45,(r2 or r)*.45); k=3
    P=[(0,-h/2)] if caps else []
    P+=[(r-b+b*math.sin(a),-h/2+b-b*math.cos(a)) for a in [i*pi/2/k for i in range(k+1)]]+[(r2-b+b*math.cos(a),h/2-b+b*math.sin(a)) for a in [i*pi/2/k for i in range(k+1)]]
    if caps: P+=[(0,h/2)]
    o=lathe(name,P,seg,mat); shade(o,50); o.location=loc; o.rotation_euler={'Z':(0,0,0),'X':(0,pi/2,0),'Y':(-pi/2,0,0)}[axis]; return o
def turn(name,prof,loc=(0,0,0),axis='Z',mat=None,seg=96,deg=38,smooth_n=0):
    """lathe from (r,z) profile"""
    p=spline([(a,b) for a,b in prof],smooth_n) if smooth_n else prof; p=[(max(r,0),z) for r,z in p]
    o=lathe(name,p,seg,mat); shade(o,deg); o.location=loc; o.rotation_euler={'Z':(0,0,0),'X':(0,pi/2,0),'Y':(-pi/2,0,0)}[axis]; return o
def crv(name,splines,bevel_d=0,extrude=0,mat=None,dim='2D',res=3,fill='BOTH',bev_res=3):
    c=D.curves.new(name,'CURVE'); c.dimensions=dim; c.resolution_u=res; c.bevel_depth=bevel_d; c.bevel_resolution=bev_res; c.extrude=extrude
    if dim=='2D': c.fill_mode=fill
    for pts,cyc in splines:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts): q.co=(p[0],p[1],p[2] if len(p)>2 else 0,1)
        s.use_cyclic_u=cyc
    o=D.objects.new(name,c); link(o)
    if mat: c.materials.append(mat)
    return o
def plate(name,outline,thick,bev=.03,mat=None,holes=(),plane='XZ',loc=(0,0,0),deg=35,bres=3):
    """flat part cut from a 2D outline (with holes), rounded edges. plane XZ: outline x->X, y->Z, thickness along Y"""
    o=crv(name,[(outline,True)]+[(h,True) for h in holes],bev,max(1e-4,thick/2-bev),mat,bev_res=bres); o=curve2mesh(o); weld(o); shade(o,deg)
    if plane=='XZ': o.data.transform(Matrix.Rotation(pi/2,4,'X'))
    elif plane=='YZ': o.data.transform(Matrix.Rotation(pi/2,4,'Z')@Matrix.Rotation(pi/2,4,'X'))
    o.location=loc; return o
def weld(o,d=1e-4):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=d); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def circ(r,n=48,c=(0,0),a0=0): return [(c[0]+r*math.cos(a0+2*pi*i/n),c[1]+r*math.sin(a0+2*pi*i/n)) for i in range(n)]
def rrect(w,h,r,n=6,c=(0,0)):
    P=[]
    for (cx,cy,a0) in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,pi/2),(-w/2+r,-h/2+r,pi),(w/2-r,-h/2+r,1.5*pi)):
        P+=[(c[0]+cx+r*math.cos(a0+pi/2*i/n),c[1]+cy+r*math.sin(a0+pi/2*i/n)) for i in range(n+1)]
    return P
def sm(pts,n=8,closed=True):
    """smooth closed outline through points; a point given as (x,y,1) stays a corner"""
    if not closed: return [tuple(p) for p in spline([(p[0],p[1],0) for p in pts],n)]
    N=len(pts); out=[]
    for i in range(N):
        a,b,c,d=[pts[(i+k)%N] for k in(-1,0,1,2)]
        if len(b)>2 and b[2]: a=(2*b[0]-c[0],2*b[1]-c[1])
        if len(c)>2 and c[2]: d=(2*c[0]-b[0],2*c[1]-b[1])
        for k in range(n):
            t=k/n; out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return out
def tube(name,pts,r,mat=None,closed=False,smooth_n=8,res=8,radii=None):
    P=[tuple(p) for p in (spline(pts,smooth_n) if smooth_n and not closed else pts)]
    if closed and smooth_n:
        N=len(pts); P=[]
        for i in range(N):
            a,b,c,d=[Vector(pts[(i+k)%N]) for k in(-1,0,1,2)]
            for k in range(smooth_n): t=k/smooth_n; P.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    o=crv(name,[(P,closed)],r,0,mat,'3D',1,bev_res=res); s=o.data.splines[0]; o.data.use_fill_caps=True
    if radii:
        for i,q in enumerate(s.points): x=i/(len(s.points)-1)*(len(radii)-1); k=min(int(x),len(radii)-2); q.radius=radii[k]+(radii[k+1]-radii[k])*(x-k)
    o=curve2mesh(o); return shade(o,45)
def sweep(name,path,prof,mat=None,scales=None,up=(0,0,1),closed=False,caps=True,deg=35,twist=None):
    """loft a 2D profile [(a,b)] along a 3D path; a = sideways, b = up. scales: list of (sa,sb) per path point (interpolated)"""
    P=[Vector(p) for p in path]; n=len(P); m=len(prof); V=[];F=[]; up=Vector(up)
    for i,p in enumerate(P):
        t=((P[(i+1)%n]-P[i-1]) if closed or 0<i<n-1 else (P[1]-P[0] if i==0 else P[-1]-P[-2])).normalized(); s=t.cross(up).normalized(); u=s.cross(t).normalized(); sa=sb=1
        if scales: x=i/(n-1)*(len(scales)-1); k=min(int(x),len(scales)-2); f=x-k; sa=scales[k][0]*(1-f)+scales[k+1][0]*f; sb=scales[k][1]*(1-f)+scales[k+1][1]*f
        tw=(twist*i/(n-1)) if twist else 0
        for a,b in prof: a,b=a*math.cos(tw)-b*math.sin(tw),a*math.sin(tw)+b*math.cos(tw); V.append(tuple(p+s*a*sa+u*b*sb))
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for k in range(m): k2=(k+1)%m; F.append((i*m+k,i*m+k2,j*m+k2,j*m+k))
    if caps and not closed: F.append(tuple(range(m-1,-1,-1))); F.append(tuple((n-1)*m+k for k in range(m)))
    o=mesh_obj(name,V,F,mat); weld(o); return shade(o,deg)
def cut(o,cutter,op='DIFFERENCE',keep=False):
    m=add_mod(o,'BOOLEAN',operation=op,object=cutter,solver='EXACT'); o=apply(o)
    if not keep: D.objects.remove(cutter)
    return o
def dup(o,loc=None,rot=None,scale=None,parent=None,name=None):
    q=D.objects.new(name or o.name,o.data); link(q); q.matrix_basis=o.matrix_basis.copy()
    if loc is not None: q.location=loc
    if rot is not None: q.rotation_euler=rot
    if scale is not None: q.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    q.parent=parent if parent else o.parent; return q
def subsurf(o,l=2): add_mod(o,'SUBSURF',levels=l,render_levels=l); return apply(o)
def join(os,name=None):
    """merge mesh objects into one (keeps materials)"""
    V=[];F=[];MI=[];S=[];mats=[]; UV=[]; has=False; os=[apply(o) if o and o.modifiers else o for o in os]
    os=[o for o in os if o]; off=0; base=os[0]
    for o in os:
        me=o.data; mw=o.matrix_world; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); M=np.array(mworld(o)); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; V.append(co); mp=[]
        for sl in (me.materials or [None]):
            if sl not in mats: mats.append(sl)
            mp.append(mats.index(sl))
        uv=me.uv_layers.active
        for p in me.polygons: F.append([off+i for i in p.vertices]); MI.append(mp[min(p.material_index,len(mp)-1)]); S.append(p.use_smooth)
        l=len(me.loops); u=np.zeros(l*2,np.float32)
        if uv: uv.data.foreach_get('uv',u); has=True
        UV.append(u); e=np.empty(len(me.edges),bool); off+=n
    me=D.meshes.new(name or base.name); me.from_pydata(np.concatenate(V).tolist(),[],F); me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',S)
    for m in mats: me.materials.append(m)
    if has: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.concatenate(UV))
    me.update(); q=D.objects.new(name or base.name,me); link(q)
    for o in os: D.objects.remove(o)
    me.set_sharp_from_angle(angle=math.radians(38)); return q
def screw(name,r,loc,axis='Y',mat=None,a=0,dome=.35,slot=.18):
    """slotted screw head, head points along -axis for Y (towards a camera at -Y), + for others"""
    h=r*dome; o=turn(name,[(0,h),(r*.5,h*.92),(r*.86,h*.6),(r,h*.12),(r,-r*.2),(0,-r*.2)],mat=mat,seg=40)
    c=box('slot',(r*2.4,r*slot,h*1.4),(0,0,h*.95),bev=0); o=cut(o,c); shade(o,40); o.data.transform(Matrix.Rotation(a,4,'Z'))
    o.location=loc; o.rotation_euler={'Y':(pi/2,0,0),'-Y':(-pi/2,0,0),'X':(0,pi/2,0),'-X':(0,-pi/2,0),'Z':(0,0,0)}[axis]; return o
def text(name,s,size,mat=None,ext=.01,bev=.0,font='/usr/share/fonts/opentype/inter/Inter-Bold.otf',align='CENTER',space=1.0):
    c=D.curves.new(name,'FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x=align; c.align_y='CENTER'; c.space_character=space
    try: c.font=D.fonts.load(font,check_existing=True)
    except Exception as e: print('font',e)
    o=D.objects.new(name,c); link(o)
    if mat: c.materials.append(mat)
    return curve2mesh(o)
# ------------------------------------------------------------------ materials
def _noise(t,v,scale,detail=4,rough=.6,dist=0): return t.add('ShaderNodeTexNoise',inp={'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs['Fac']
def _ramp(t,f,a,b,ca,cb): r=t.add('ShaderNodeValToRGB',inp={'Fac':f}); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=(*ca,1) if len(ca)==3 else ca; e[1].color=(*cb,1) if len(cb)==3 else cb; return r.outputs[0]
def _map(t,f,a,b,c,d,clamp=True,smooth=False): r=t.add('ShaderNodeMapRange',inp={'Value':f,'From Min':a,'From Max':b,'To Min':c,'To Max':d}); r.clamp=clamp; r.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'; return r.outputs[0]
def _mix(t,fac,a,b,mode='MIX'):
    m=t.add('ShaderNodeMix',data_type='RGBA',blend_type=mode)
    for i,v in ((0,fac),(6,a),(7,b)):
        if hasattr(v,'is_output'): t.link(v,m.inputs[i])
        else: m.inputs[i].default_value=v if i==0 else ((*v,1) if len(v)==3 else v)
    return m.outputs[2]
def _math(t,op,a,b=0):
    m=t.add('ShaderNodeMath',operation=op)
    for i,v in((0,a),(1,b)):
        if hasattr(v,'is_output'): t.link(v,m.inputs[i])
        else: m.inputs[i].default_value=v
    return m.outputs[0]
def _coord(t,scale=(1,1,1),kind='Object',rot=(0,0,0),loc=(0,0,0)):
    tc=t.add('ShaderNodeTexCoord'); mp=t.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; mp.inputs['Rotation'].default_value=rot; mp.inputs['Location'].default_value=loc; t.link(tc.outputs[kind],mp.inputs['Vector']); return mp.outputs['Vector']
def _bump(t,b,h,dist,strength=1.0,prev=None):
    n=t.add('ShaderNodeBump',inp={'Height':h}); n.inputs['Distance'].default_value=dist; n.inputs['Strength'].default_value=strength
    if prev: t.link(prev,n.inputs['Normal'])
    if b: t.link(n.outputs[0],b.inputs['Normal'])
    return n.outputs[0]
def _edge(t,lo=.52,hi=.60): g=t.add('ShaderNodeNewGeometry'); return _map(t,g.outputs['Pointiness'],lo,hi,0,1,smooth=True)
def metal(name,color=(.56,.57,.58),rough=.28,var=.14,scale=1.0,brushed=None,scratches=.5,stain=None,stain_amt=.0,edge=None,aniso=0,bump=.0006):
    """bare metal with smudges, fine scratches, optional brushed direction (axis scale tuple) and stains/patina"""
    def f():
        m,t,b=pmat(name,color,rough,1.0); v=_coord(t); s=scale
        n=_noise(t,v,2.2*s,5,.62); n2=_noise(t,v,9*s,4,.7); r=_math(t,'ADD',_map(t,n,.3,.7,rough-var*.5,rough+var*.7),_map(t,n2,.35,.65,-var*.2,var*.25))
        prev=None
        if scratches:
            w=_coord(t,(1,1,1)); a=_noise(t,_coord(t,(60*s,3*s,40*s),rot=(.3,.7,.2)),1.0,3,.6); a2=_noise(t,_coord(t,(4*s,70*s,50*s),rot=(.9,.1,1.1)),1.0,3,.6); sc=_math(t,'MAXIMUM',_map(t,a,.66,.72,0,1),_map(t,a2,.67,.73,0,1)); r=_math(t,'ADD',r,_math(t,'MULTIPLY',sc,.10*scratches)); prev=_bump(t,None,sc,-bump*scratches,1)
        if brushed: g=_noise(t,_coord(t,brushed),1.0,6,.75); r=_math(t,'ADD',r,_map(t,g,.35,.65,-.05,.08)); prev=_bump(t,None,g,bump*2.2,1,prev)
        if prev: t.link(prev,b.inputs['Normal'])
        c=_mix(t,_map(t,n,.35,.7,0,.35),color,tuple(x*.72 for x in color))
        if stain: k=_map(t,_noise(t,v,3.4*s,8,.7,.4),.62-stain_amt,.70-stain_amt*.6,0,1); c=_mix(t,k,c,stain); t.link(_map(t,k,0,1,1,.55),b.inputs['Metallic']); r=_math(t,'ADD',r,_math(t,'MULTIPLY',k,.28))
        if edge: k=_edge(t); c=_mix(t,k,c,edge); r=_math(t,'SUBTRACT',r,_math(t,'MULTIPLY',k,.08))
        t.link(c,b.inputs['Base Color']); t.link(_math(t,'MAXIMUM',r,.03),b.inputs['Roughness'])
        if aniso: b.inputs['Anisotropic'].default_value=aniso
        return m
    return cached(name,f)
def paint(name,color,rough=.32,coat=.6,coat_r=.06,var=.12,scale=1.0,grain=0,grain_s=60,wear=None,wear_lo=.55,wear_hi=.62,dust=0,dustc=(.55,.48,.40),metallic=0,spec=.5):
    """painted / lacquered / plastic surface. grain = moulded texture depth. wear = colour showing at edges (bare metal)"""
    def f():
        m,t,b=pmat(name,color,rough,metallic,Specular_IOR_Level=spec); v=_coord(t); n=_noise(t,v,1.7*scale,6,.65); n2=_noise(t,v,11*scale,5,.7); r=_math(t,'ADD',_map(t,n,.3,.7,rough-var*.4,rough+var*.6),_map(t,n2,.35,.65,-var*.15,var*.2)); c=_mix(t,_map(t,n,.3,.75,0,.22),color,tuple(x*.7 for x in color))
        if wear:
            k=_math(t,'MULTIPLY',_edge(t,wear_lo,wear_hi),_map(t,_noise(t,v,7*scale,6,.7),.38,.56,0,1)); c=_mix(t,k,c,wear); t.link(k,b.inputs['Metallic']); r=_mix(t,k,_mix(t,0,(0,0,0),(0,0,0)),(.3,.3,.3)) if False else _math(t,'ADD',_math(t,'MULTIPLY',r,_math(t,'SUBTRACT',1,k)),_math(t,'MULTIPLY',k,.34)); t.link(_math(t,'MULTIPLY',_math(t,'SUBTRACT',1,k),coat),b.inputs['Coat Weight'])
        else: b.inputs['Coat Weight'].default_value=coat
        if dust:
            g=t.add('ShaderNodeNewGeometry'); sx=t.add('ShaderNodeSeparateXYZ',inp={'Vector':g.outputs['Normal']}); k=_math(t,'MULTIPLY',_map(t,sx.outputs['Z'],.2,1,0,1),_math(t,'MULTIPLY',_map(t,_noise(t,v,5*scale,8,.75),.35,.7,.15,1),dust)); c=_mix(t,k,c,dustc); r=_math(t,'ADD',r,_math(t,'MULTIPLY',k,.5))
        b.inputs['Coat Roughness'].default_value=coat_r; t.link(c,b.inputs['Base Color']); t.link(_math(t,'MAXIMUM',r,.04),b.inputs['Roughness'])
        if grain: vo=t.add('ShaderNodeTexVoronoi',inp={'Vector':v,'Scale':grain_s}); _bump(t,b,_math(t,'ADD',vo.outputs['Distance'],_math(t,'MULTIPLY',_noise(t,v,grain_s*1.5,3),.6)),grain)
        return m
    return cached(name,f)
def castiron(name='castiron',color=(.030,.029,.029),rough=.52,scale=1.0,bump=.006,rust=0):
    def f():
        m,t,b=pmat(name,color,rough,.55); v=_coord(t); n=_noise(t,v,38*scale,6,.72); n1=_noise(t,v,6*scale,5,.65); _bump(t,b,_math(t,'ADD',n,_math(t,'MULTIPLY',n1,.7)),bump)
        c=_mix(t,_map(t,n1,.35,.7,0,1),color,tuple(x*1.9 for x in color)); 
        if rust: c=_mix(t,_map(t,_noise(t,v,4*scale,9,.75),.60-rust*.2,.72-rust*.2,0,.8),c,(.16,.055,.022))
        t.link(c,b.inputs['Base Color']); t.link(_map(t,n1,.3,.7,rough-.12,rough+.14),b.inputs['Roughness']); return m
    return cached(name,f)
def rubber(name='rubber',color=(.018,.018,.019),rough=.62,scale=1.0,dust=.25):
    def f():
        m,t,b=pmat(name,color,rough,0,Specular_IOR_Level=.35); v=_coord(t); n=_noise(t,v,5*scale,8,.7); t.link(_mix(t,_map(t,n,.4,.75,0,dust),color,(.17,.15,.13)),b.inputs['Base Color']); t.link(_map(t,n,.3,.7,rough-.1,rough+.12),b.inputs['Roughness']); _bump(t,b,_noise(t,v,60*scale,4),.0015); return m
    return cached(name,f)
def woodm(name,tex='oak',tint=(1,1,1),hue=(.5,1,1),scale=(1,1,1),rot=0,bump=.02,coat=.25,rough=None,coord='Object',box=True,dirt=0,rmul=1.0,rotv=None):
    """wood from the oak/birch texture sets, object-space box mapping. scale = repeats per unit"""
    def f():
        m,t,b=pmat(name,rough=.5); v=_coord(t,scale,coord,rotv or (0,0,rot)); I=lambda p,cs: t.add('ShaderNodeTexImage',image=img(OT+p,cs),interpolation='Cubic',extension='REPEAT',projection='BOX' if box else 'FLAT',projection_blend=.15 if box else 0,inp={'Vector':v}).outputs['Color']
        c=t.add('ShaderNodeHueSaturation',inp={'Hue':hue[0],'Saturation':hue[1],'Value':hue[2],'Color':I(tex+'.jpg','sRGB')}).outputs[0]; c=_mix(t,1.0,c,tint,'MULTIPLY')
        if dirt: c=_mix(t,_map(t,_noise(t,_coord(t),1.3,8,.7),.45,.75,0,dirt),c,(.03,.022,.015))
        t.link(c,b.inputs['Base Color']); r=_math(t,'MULTIPLY',I(tex+'_r.png','Non-Color'),rmul); t.link(r if rough is None else _math(t,'ADD',_math(t,'MULTIPLY',r,.4),rough-.2),b.inputs['Roughness']); _bump(t,b,I(tex+'_h.png','Non-Color'),bump); b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.18; return m
    return cached(name,f)
def imgmat(name,path,rough=.5,h=None,bump=.01,coat=0,uv='UV',metallic=0,var=.08,ext='EXTEND',alpha=False,sss=0,scale=(1,1,1),emit=0):
    def f():
        m,t,b=pmat(name,rough=rough,metal=metallic); v=_coord(t,scale,uv); n=t.add('ShaderNodeTexImage',image=img(path,'sRGB'),interpolation='Cubic',extension=ext,inp={'Vector':v}); t.link(n.outputs['Color'],b.inputs['Base Color']); t.link(_map(t,_noise(t,_coord(t),3,6,.7),.3,.7,rough-var,rough+var),b.inputs['Roughness'])
        if h: _bump(t,b,t.add('ShaderNodeTexImage',image=img(h,'Non-Color'),interpolation='Cubic',extension=ext,inp={'Vector':v}).outputs['Color'],bump)
        if alpha: t.link(n.outputs['Alpha'],b.inputs['Alpha'])
        if emit: t.link(n.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
        b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; return m
    return cached(name,f)
def glass(name='glass',color=(1,1,1),rough=0,ior=1.45): return cached(name,lambda: pmat(name,color,rough,0,Transmission_Weight=1.0,IOR=ior)[0])
def glow(name,color,strength):
    def f():
        m=D.materials.new(name); m.use_nodes=True; t=NT(m); t.n.clear(); e=t.add('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); e.inputs[1].default_value=strength; o=t.add('ShaderNodeOutputMaterial'); t.link(e.outputs[0],o.inputs[0]); return m
    return cached(name,f)
def velvet(name,color,sheen=1.0):
    def f():
        m,t,b=pmat(name,color,.85,0,Sheen_Weight=sheen,Sheen_Roughness=.35); b.inputs['Sheen Tint'].default_value=(*[min(1,x*2.2+.15) for x in color],1); v=_coord(t); _bump(t,b,_noise(t,v,90,3),.004); t.link(_mix(t,_map(t,_noise(t,v,2.5,5),.3,.7,0,.5),color,tuple(x*.45 for x in color)),b.inputs['Base Color']); return m
    return cached(name,f)
# ready-made
steel=lambda n='steel',**k: metal(n,**{**dict(color=(.55,.56,.57),rough=.26),**k})
dsteel=lambda n='dsteel',**k: metal(n,**{**dict(color=(.20,.20,.21),rough=.36,edge=(.5,.5,.5)),**k})
chrome=lambda n='chrome',**k: metal(n,**{**dict(color=(.72,.73,.75),rough=.07,var=.06,scratches=.25),**k})
brass=lambda n='brass',**k: metal(n,**{**dict(color=(.72,.48,.17),rough=.22),**k})
gold=lambda n='gold',**k: metal(n,**{**dict(color=(.90,.62,.22),rough=.14,var=.08,scratches=.3),**k})
# ------------------------------------------------------------------ light + world
def softbox(name,loc,target,size,power,color=(1,1,1),sy=None,spread=None,lg='amb',cam=False):
    o=light_area(name,loc,target,size,power,color,lg,sy,spread); o.visible_camera=cam; return o
def spot(name,loc,target,power,color=(1,1,1),size=40,blend=.5,r=.3,lg='amb'):
    l=D.lights.new(name,'SPOT'); l.energy=power; l.color=color; l.spot_size=math.radians(size); l.spot_blend=blend; l.shadow_soft_size=r; o=D.objects.new(name,l); link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.lightgroup=lg; return o
def sun(name,direction,strength,color=(1,1,1),angle=.6,lg='amb'):
    l=D.lights.new(name,'SUN'); l.energy=strength; l.color=color; l.angle=math.radians(angle); o=D.objects.new(name,l); link(o); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); o.lightgroup=lg; return o
def hdri(name,strength=1,rot=0,cam=None,tint=(1,1,1),sat=1.0): return world_hdri(HD+name+'.exr',strength,rot,cam and ((HD+cam[0]+'.exr',)+tuple(cam[1:])),lg='amb',tint=tint,sat=sat)
# ------------------------------------------------------------------ quick look
def look(path,pos,tgt,lens,focus=None,ap=0,scale=.33,spp=24,exp=1.0,con=1.18,sat=1.15,roll=0,W=1080,H=1920,bounces=6,crop=None,vig=.0):
    import post,eng,time
    s=C.scene
    if not s.camera: Cam(over=(0,0))
    if not C.view_layer.lightgroups: setup_layers(('amb',))
    c=Cam.__new__(Cam); c.W,c.H,c.over,c.o=W,H,(0,0),s.camera; q=c.set(pos,tgt,lens,focus if focus is not None else tgt,ap,roll,scale); y=s.cycles; y.samples=spp; y.use_adaptive_sampling=False; y.max_bounces=bounces; y.transmission_bounces=max(6,bounces); y.glossy_bounces=4; y.diffuse_bounces=3; s.render.use_border=False
    t=time.time(); render_exr('/tmp/look.exr'); g=post.load('/tmp/look.exr',('amb',))['amb']; im=eng.tone(np.ascontiguousarray(g),exp,con,sat,None,0); cv2.imwrite(path,im[...,::-1],[1,93]); print(os.path.basename(path),im.shape,round(time.time()-t,1),'s',flush=True); return q
import cv2
__all__=[n for n in list(globals()) if not n.startswith('__')]
