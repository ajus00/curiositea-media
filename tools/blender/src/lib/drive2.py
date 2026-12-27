"""render keyframes of one shot. usage: drive2.py <reel> <shot> final|prev|draft [frames|all] [scale]
patch all x0,y0,x1,y1: re-render only that area (pixels of the 1116x1968 plate) of finished keyframes
box f1-f2 x0,y0,x1,y1: render only that area for frames that are not keyframes -> p<frame>.npz, then lib/bake.py puts them into the computed frames"""
import sys,os,json,time,importlib; sys.path[:0]=['/home/claude/work/r2/lib','/home/claude/work/r2']
from kit import *; import post,exr,eng
OVER=(18,24)
def data_pass(path):
    s=C.scene; y=s.cycles; o=s.camera.data; keep=(y.samples,o.dof.use_dof,y.use_adaptive_sampling,y.max_bounces,y.pixel_filter_type,y.filter_width,s.render.use_motion_blur); hid=[q for q in D.objects if q.get('nodepth') and not q.hide_render]
    for q in hid: q.hide_render=True
    shw=[q for q in D.objects if q.get('onlydepth')]
    for q in shw: q.hide_render=False
    y.samples=1; o.dof.use_dof=False; y.use_adaptive_sampling=False; y.max_bounces=0; y.pixel_filter_type='BOX'; y.filter_width=.01; s.render.use_motion_blur=False; render_exr(path); y.samples,o.dof.use_dof,y.use_adaptive_sampling,y.max_bounces,y.pixel_filter_type,y.filter_width,s.render.use_motion_blur=keep
    for q in hid: q.hide_render=False
    for q in shw: q.hide_render=True
def tag(o,i):
    """give an object and everything under it a number. parts that move by themselves come later in the list and overwrite their parent's number"""
    o.pass_index=i
    for c in o.children: tag(c,i)
def main():
    reel,shot,mode=sys.argv[1:4]; draft=mode=='draft'; crop=mode=='box'; box_=[int(v) for v in sys.argv[5].split(',')] if mode=='patch' or crop else None; only=mode=='ids'; mode='final' if draft or box_ or only else mode; mod=importlib.import_module(reel); fresh(); S=mod.SHOTS[shot]; f0,f1=S['f']; cfg=S['build'](); groups=cfg.get('groups',('amb',)); setup_layers(groups); vl=C.view_layer; vl.use_pass_object_index=True; s=C.scene; y=s.cycles
    if s.camera: D.objects.remove(s.camera)
    cam=Cam(over=OVER if mode=='final' else (0,0)); cam.o.data.clip_end=cfg.get('clip',5000); ids=cfg.get('ids',[]); 
    P_=lambda o: o.pose() if hasattr(o,'rest') else np.array(o.matrix_world)[:3]
    dep=lambda o: 0 if o is None else 1+dep(o.parent)
    for i,o in sorted(enumerate(ids),key=lambda q: dep(q[1].o if hasattr(q[1],'rest') else q[1])): tag(o.o if hasattr(o,'rest') else o,i+1)
    y.use_light_tree=cfg.get('tree',False); y.max_bounces=cfg.get('bounces',5); y.diffuse_bounces=cfg.get('diffuse',2); y.glossy_bounces=cfg.get('glossy',4); y.transmission_bounces=cfg.get('trans',6); y.transparent_max_bounces=16; y.sample_clamp_indirect=6; y.use_adaptive_sampling=True
    dur=(f1-f0)/30; t_=lambda f:(f-f0)/30; anim=cfg.get('anim') or (lambda t:None); sc=(.36 if draft else 1.0) if mode=='final' else float(sys.argv[5]) if len(sys.argv)>5 else .33
    if mode=='final': y.samples=int(cfg.get('spp',36)*(.36 if draft else float(os.environ.get('SPP','.45')))); y.adaptive_threshold=cfg.get('thr',.06); y.adaptive_min_samples=8
    else: y.samples=cfg.get('pspp',18); y.adaptive_threshold=.08; y.adaptive_min_samples=8
    out=f'{R2}plates/{shot if reel=="husq" else reel+"_"+shot}{"_d" if draft else ""}'; os.makedirs(out,exist_ok=True)
    if mode=='final':
        cams={};poses={}
        for h in range(2*f0,2*f1+1): t=h/2; t=(t-f0)/30; anim(t); q=cam.set(**cfg['cam'](t/dur if cfg.get('norm',True) else t)); C.view_layer.update(); cams[h]=dict(M=q['M'],f=q['f'],fd=q['fd'],ap=q['ap']); poses[h]=[P_(o).tolist() for o in ids]
        json.dump(dict(f0=f0,f1=f1,ids=[o.name for o in ids],cams=cams,poses=poses,groups=list(groups),anchors={k:list(v) for k,v in cfg.get('anchors',{}).items()}),open(out+'/path.json','w'))
        KF=S.get('kf') or sorted(set(list(range(f0,f1,S.get('step',5)))+[f1-1])); 
        if len(sys.argv)>4 and sys.argv[4]!='all': KF=sorted({f for v in sys.argv[4].split(',') for f in (range(int(v.split('-')[0]),int(v.split('-')[1])+1) if '-' in v else [int(v)])})
        PX=os.environ.get('PFX','p')   # second area of the same shot: PFX=q
        real=lambda f: os.path.exists(f'{out}/k{f}.npz') and 'syn' not in json.loads(str(np.load(f'{out}/k{f}.npz')['meta']))
        if crop: KF=[f for f in KF if not real(f) and not os.path.exists(f'{out}/{PX}{f}.npz')]
        # coarse to fine, so a stopped run is still usable
        order=[]; n=len(KF); 
        for st in (8,4,2,1): order+=[KF[i] for i in range(0,n,st) if KF[i] not in order]
    else: order=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4]!='all' else [f0,(f0+f1)//2,f1-1]
    for f in order:
        p=f'{out}/k{f}.npz'
        if mode=='final' and os.path.exists(p) and not box_ and not only: continue
        if box_:
            r=C.scene.render; W_,H_=1116,1968; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x=box_[0]/W_,box_[2]/W_; r.border_min_y,r.border_max_y=1-box_[3]/H_,1-box_[1]/H_
        t=t_(f); T0=time.time(); 
        if cfg.get('mb'): cfg['mb'](t)
        anim(t); q=cam.set(**cfg['cam'](t/dur if cfg.get('norm',True) else t),scale=sc); C.view_layer.update(); tmp=f'/tmp/{shot}_{f}{"d" if draft else ""}{"i" if only else ""}.exr'
        if only:
            if not os.path.exists(p): continue
            data_pass(tmp); e=exr.read(tmp); z=e['ViewLayer.Depth.Z'].astype(np.float32); ik=[k for k in e if 'Object Index' in k or 'IndexOB' in k][0]; o_=dict(np.load(p)); o_['depth']=np.minimum(z,5e4); o_['id']=np.round(e[ik]).astype(np.uint8); np.savez(p[:-4]+'.tmp.npz',**o_); os.replace(p[:-4]+'.tmp.npz',p); os.remove(tmp); print(f'{reel} {shot} f{f} ids {time.time()-T0:.0f}s',flush=True); continue
        a=render_exr(tmp); g=post.load(tmp,groups)
        if mode=='final':
            data_pass(tmp); e=exr.read(tmp); z=e['ViewLayer.Depth.Z'].astype(np.float32); ik=[k for k in e if 'Object Index' in k or 'IndexOB' in k][0]; idm=np.round(e[ik]).astype(np.uint8);
            if crop:
                x0,y0,x1,y1=box_; q_=np.s_[y0:y1,x0:x1]; pp=f'{out}/{PX}{f}'; np.savez(pp+'.tmp.npz',depth=np.minimum(z,5e4)[q_],id=idm[q_],box=np.array(box_),meta=json.dumps({k:q[k] for k in('M','f','fd','ap')}),**{'g_'+k:np.clip(np.nan_to_num(v),0,6e4).astype(np.float16)[q_] for k,v in g.items()}); os.replace(pp+'.tmp.npz',pp+'.npz'); os.remove(tmp); print(f'{reel} {shot} f{f} box {time.time()-T0:.0f}s',flush=True); continue
            if box_:
                o_=np.load(p); m=np.zeros(z.shape,np.float32); x0,y0,x1,y1=box_; m[y0+6:y1-6,x0+6:x1-6]=1; hard=m>0; m=cv2.GaussianBlur(cv2.erode(m,np.ones((13,13),np.uint8)),(0,0),4)[...,None]; z=np.where(hard,z,o_['depth']); idm=np.where(hard,idm,o_['id']).astype(np.uint8); g={k:o_['g_'+k].astype(np.float32)*(1-m)+np.nan_to_num(v)*m for k,v in g.items()}
            np.savez(p[:-4]+'.tmp.npz',depth=np.minimum(z,5e4),id=idm,meta=json.dumps({k:q[k] for k in('M','f','fd','ap')}),**{'g_'+k:np.clip(v,0,6e4).astype(np.float16) for k,v in g.items()}); os.replace(p[:-4]+'.tmp.npz',p)
        else:
            im=sum(g.values()); im=eng.tone(np.ascontiguousarray(im.astype(np.float32)),cfg.get('exp',1.0),cfg.get('con',1.18),cfg.get('sat',1.12),None,0); cv2.imwrite(f'{R2}test/{reel}_{shot}_{f}.jpg',im[...,::-1],[1,93])
        os.remove(tmp); print(f'{reel} {shot} f{f} render {a:.0f}s total {time.time()-T0:.0f}s',flush=True)
if __name__=='__main__': main()
