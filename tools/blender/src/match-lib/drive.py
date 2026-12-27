import sys, json, os, time, importlib
sys.path.insert(0,'/home/claude/work/match/lib'); sys.path.insert(0,'/home/claude/work/match')
from props import *
def lerp(a,b,u): 
    return a+(b-a)*u if not isinstance(a,(tuple,list)) else tuple(x+(y-x)*u for x,y in zip(a,b))
def campar(cfg,u):
    A=cfg['cam'][0]; B=cfg['cam'][-1]; M=cfg['cam'][1] if len(cfg['cam'])==3 else None; o={}
    for k in ('pos','tgt','lens','focus','ap','roll'):
        a=A.get(k,0); b=B.get(k,a); 
        if M is not None and k in M: m=M[k]; o[k]=lerp(lerp(a,m,u),lerp(m,b,u),u)
        else: o[k]=lerp(a,b,u)
    return o
def quality(final,cfg):
    C=bpy.context.scene.cycles; C.use_light_tree=cfg.get('tree',False); C.max_bounces=cfg.get('bounces',5); C.diffuse_bounces=2; C.glossy_bounces=cfg.get('glossy',2); C.transmission_bounces=cfg.get('trans',6); C.use_adaptive_sampling=True
    C.samples=max(13,int(cfg.get('spp',22)*.74)) if final else 14; C.adaptive_threshold=.055 if final else .1; C.adaptive_min_samples=8 if final else 6
def dump_path(cam,cfg,name):
    P=[]
    for i in range(61): p=campar(cfg,i/60); q=cam.set(**p); P.append(dict(M=q['M'],f=q['f'],fd=q['fd'],ap=q['ap']))
    ks=[k/(cfg['K']-1) if cfg['K']>1 else 0 for k in range(cfg['K'])]
    a={k:(list(map(float,v)) if not isinstance(v,(int,float)) else v) for k,v in cfg.get('anchors',{}).items()}
    json.dump(dict(path=P,ks=ks,groups=cfg['groups'],variants=[v[0] for v in cfg.get('variants',[('main',None)])],anchors=a,W=1080,H=1920,over=cam.over),open(f'{ROOT}/plates/{name}.json','w'))
    return ks
def main():
    name,mode=sys.argv[1],sys.argv[2]; only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
    import scenes; importlib.reload(scenes); reset(); clear(); cfg=getattr(scenes,name)(); setup_layers(cfg['groups']); cam=Cam(); cfg['K']=int(os.environ.get('KF',cfg['K'])); final=mode in('final','depth'); quality(final,cfg)
    if cfg.get('hold_groups'): pass
    ks=dump_path(cam,cfg,name); os.makedirs(f'{ROOT}/plates/{name}',exist_ok=True); sc=1.0 if final else float(mode)
    vs=cfg.get('variants',[('main',None)]); idx=only if only is not None else (range(len(ks)) if final else sorted({0,len(ks)//2,len(ks)-1}))
    for vn,vf in vs:
        if vf: vf()
        for i in idx:
            u=ks[i]; q=cam.set(**campar(cfg,u),scale=sc); base=f'{ROOT}/plates/{name}/{vn}_{i}' if final else f'{ROOT}/test/{name}_{vn}_{i}'
            if mode=='depth': render_depth(base+'_d.exr'); print('depth',i,flush=True); continue
            if final and os.path.exists(base+'.ok'): continue
            t=render_exr(base+'.exr'); d=render_depth(base+'_d.exr'); json.dump(dict(u=u,scale=sc,**q),open(base+'.json','w'))
            print(f'{name} {vn} k{i} render {t:.0f}s depth {d:.0f}s',flush=True)
            if final: open(base+'.ok','w').write('1')
if __name__=='__main__': main()
