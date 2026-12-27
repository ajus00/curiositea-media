import bpy, bmesh, math, numpy as np, os, json, time, sys
from mathutils import Vector, Matrix, Euler, noise
ROOT='/home/claude/work/match'; T=ROOT+'/tex/'
D=bpy.data
def reset(seed=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; s.render.threads_mode='AUTO'
    c.use_adaptive_sampling=True; c.adaptive_threshold=0.02; c.adaptive_min_samples=12; c.samples=48; c.seed=seed
    c.max_bounces=8; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=7; c.transparent_max_bounces=12; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=0; c.blur_glossy=0.5
    c.use_denoising=False; s.render.use_persistent_data=True; s.render.film_transparent=False
    s.view_settings.view_transform='Raw' if 'Raw' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else s.view_settings.view_transform
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh_obj(name,verts,faces,mat=None,smooth=False,uvs=None,mats=None,fm=None):
    me=D.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if uvs is not None:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uvs,np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=D.objects.new(name,me); link(o)
    for m in (mats or ([mat] if mat else [])): me.materials.append(m)
    if fm is not None: me.polygons.foreach_set('material_index',fm)
    return o
class NT:
    """tiny node-tree helper"""
    def __init__(s,m): s.m=m; s.t=m.node_tree; s.n=s.t.nodes; s.l=s.t.links
    def add(s,typ,**kw):
        n=s.n.new(typ)
        for k,v in kw.items():
            if k=='inp':
                for a,b in v.items():
                    sock=n.inputs[a]
                    if hasattr(b,'is_output'): s.l.new(b,sock)
                    else: sock.default_value=b
            else: setattr(n,k,v)
        return n
    def link(s,a,b): s.l.new(a,b)
def pmat(name,color=(.8,.8,.8),rough=.5,metal=0,**kw):
    m=D.materials.new(name); m.use_nodes=True; t=NT(m); b=t.n.get('Principled BSDF') or t.add('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m,t,b
def img(path,cs='sRGB'):
    i=D.images.load(path,check_existing=True); i.colorspace_settings.name=cs; return i
def tex_mat(name,col,h=None,r=None,bump=0.02,strength=1.0,scale=(1,1,1),rough=None,coord='UV',rot=0,loc=(0,0,0),spec=0.5,coat=0,box=False,hue=None):
    m,t,b=pmat(name); tc=t.add('ShaderNodeTexCoord'); mp=t.add('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; mp.inputs['Rotation'].default_value=(0,0,rot); mp.inputs['Location'].default_value=loc
    t.link(tc.outputs[coord],mp.inputs['Vector']); v=mp.outputs['Vector']
    def I(p,cs): return t.add('ShaderNodeTexImage',image=img(T+p,cs),interpolation='Cubic',extension='MIRROR' if not box else 'REPEAT',inp={'Vector':v})
    c=I(col,'sRGB').outputs['Color']
    if hue: c=t.add('ShaderNodeHueSaturation',inp={'Hue':hue[0],'Saturation':hue[1],'Value':hue[2],'Color':c}).outputs['Color']
    t.link(c,b.inputs['Base Color'])
    if r: t.link(I(r,'Non-Color').outputs['Color'],b.inputs['Roughness'])
    if rough is not None: b.inputs['Roughness'].default_value=rough
    if h:
        bn=t.add('ShaderNodeBump',inp={'Height':I(h,'Non-Color').outputs['Color']}); bn.inputs['Strength'].default_value=strength; bn.inputs['Distance'].default_value=bump; t.link(bn.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat
    return m,t,b
def lathe(name,prof,seg=96,mat=None,smooth=True,close=False):
    """prof: list of (r,z)"""
    V=[];F=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: V.append((r*math.cos(a),r*math.sin(a),z))
    m=n if close else n-1
    for i in range(seg):
        j=(i+1)%seg
        for k in range(m): k2=(k+1)%n; F.append((i*n+k,j*n+k,j*n+k2,i*n+k2))
    o=mesh_obj(name,V,F,mat,smooth); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def spline(pts,n=12):
    """Catmull-Rom through profile points"""
    P=[Vector(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(tuple(0.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t)))
    out.append(tuple(P[-2])); return out
def light_area(name,loc,target,size,power,color=(1,1,1),lg=None,size_y=None,spread=None):
    l=D.lights.new(name,'AREA'); l.energy=power; l.color=color; l.size=size
    if size_y: l.shape='RECTANGLE'; l.size_y=size_y
    if spread: l.spread=spread
    o=D.objects.new(name,l); link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if lg: o.lightgroup=lg
    return o
def light_point(name,loc,radius,power,color,lg=None):
    l=D.lights.new(name,'POINT'); l.energy=power; l.color=color; l.shadow_soft_size=radius; o=D.objects.new(name,l); link(o); o.location=loc
    if lg: o.lightgroup=lg
    return o
def world_hdri(path,strength=1,rot=0,cam=None,blur=None,lg='amb',tint=(1,1,1),sat=1.0):
    """cam: separate (path,strength,rot) picture seen by camera rays only (pre-blurred, so no noise)"""
    s=bpy.context.scene; w=D.worlds.new('W'); s.world=w; w.use_nodes=True; t=NT(w); t.n.clear(); out=t.add('ShaderNodeOutputWorld')
    def env(p,st,rt,ti,sa):
        tc=t.add('ShaderNodeTexCoord'); mp=t.add('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rt); t.link(tc.outputs['Generated'],mp.inputs['Vector'])
        e=t.add('ShaderNodeTexEnvironment',image=img(p,'Linear Rec.709'),inp={'Vector':mp.outputs['Vector']}); c=e.outputs['Color']
        h=t.add('ShaderNodeHueSaturation',inp={'Saturation':sa,'Color':c}); mx=t.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs['Factor'].default_value=1; t.link(h.outputs['Color'],mx.inputs[6]); mx.inputs[7].default_value=(*ti,1)
        b=t.add('ShaderNodeBackground'); b.inputs['Strength'].default_value=st; t.link(mx.outputs[2],b.inputs['Color']); return b
    a=env(path,strength,rot,tint,sat)
    if cam:
        b=env(cam[0],cam[1],cam[2],cam[3] if len(cam)>3 else (1,1,1),cam[4] if len(cam)>4 else 1); lp=t.add('ShaderNodeLightPath'); mx=t.add('ShaderNodeMixShader'); t.link(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.link(a.outputs[0],mx.inputs[1]); t.link(b.outputs[0],mx.inputs[2]); t.link(mx.outputs[0],out.inputs[0])
    else: t.link(a.outputs[0],out.inputs[0])
    w.lightgroup=lg; return w
def world_flat(color,strength=1,lg='amb'):
    s=bpy.context.scene; w=D.worlds.new('W'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(*color,1); b.inputs[1].default_value=strength; w.lightgroup=lg; return w
# ---------------------------------------------------------------- camera + output
class Cam:
    """camera described by position, target, roll, vertical fov lens (mm on 36mm-high sensor), focus distance point, aperture radius (cm)"""
    def __init__(s,W=1080,H=1920,over=(40,60)):
        s.W,s.H,s.over=W,H,over; c=D.cameras.new('Cam'); s.o=D.objects.new('Cam',c); link(s.o); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.sensor_width=36; c.clip_start=0.05; c.clip_end=5000; bpy.context.scene.camera=s.o
    def set(s,pos,tgt,lens,focus,ap,roll=0,scale=1.0):
        sc=bpy.context.scene; o=s.o; ox,oy=s.over; PW,PH=s.W+2*ox,s.H+2*oy
        sc.render.resolution_x=int(round(PW*scale)); sc.render.resolution_y=int(round(PH*scale)); sc.render.resolution_percentage=100
        d=Vector(tgt)-Vector(pos); o.location=pos; q=d.to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion()
        o.data.lens=lens*s.H/PH   # same angular scale, bigger frame
        dof=o.data.dof; dof.use_dof=ap>0; bpy.context.view_layer.update()
        R=o.matrix_world.to_3x3(); fwd=-(R@Vector((0,0,1))); fd=(Vector(focus)-Vector(pos)).dot(fwd) if not isinstance(focus,(int,float)) else focus
        dof.focus_distance=fd
        if ap>0: dof.aperture_fstop=o.data.lens*1e-3/(2*ap); dof.aperture_blades=9; dof.aperture_ratio=1.0
        M=np.array(o.matrix_world); f=lens/36*s.H   # focal in output pixels
        return dict(M=M.tolist(),f=f,W=PW,H=PH,ox=ox,oy=oy,fd=fd,ap=ap)
def setup_layers(groups=('amb','flame')):
    vl=bpy.context.view_layer
    for g in groups: 
        a=vl.lightgroups.add(); a.name=g
    vl.cycles.denoising_store_passes=True; vl.use_pass_z=True; vl.use_pass_combined=True
def render_exr(path):
    s=bpy.context.scene; im=s.render.image_settings
    if hasattr(im,'media_type'): im.media_type='MULTI_LAYER_IMAGE'
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'; s.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
def render_depth(path):
    """pinhole depth, one sample"""
    s=bpy.context.scene; c=s.cycles; o=s.camera.data; keep=(c.samples,o.dof.use_dof,c.use_adaptive_sampling,c.max_bounces,s.render.filter_size,c.pixel_filter_type)
    hid=[q for q in D.objects if q.name.startswith(('case','ln')) and not q.hide_render]
    for q in hid: q.hide_render=True   # see through thin panes: depth must be that of what is visible behind them
    c.samples=1; o.dof.use_dof=False; c.use_adaptive_sampling=False; c.max_bounces=0; c.pixel_filter_type='BOX'; c.filter_width=0.01; t=render_exr(path)
    c.samples,o.dof.use_dof,c.use_adaptive_sampling,c.max_bounces,s.render.filter_size,c.pixel_filter_type=keep; c.filter_width=1.5
    for q in hid: q.hide_render=False
    return t
def smooth(o): o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def add_mod(o,typ,**kw):
    m=o.modifiers.new(typ,typ)
    for k,v in kw.items(): setattr(m,k,v)
    return m
