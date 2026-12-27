import json,glob,os,numpy as np,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import eng
R='/home/claude/work/match/plates/'
class Scene:
    """full-size keyframes of one scene + its continuous camera path"""
    def __init__(s,n,variant='main',half=False):
        s.n=n; s.J=json.load(open(R+n+'.json')); s.half=half; s.kf=[]; s.us=[]
        for i,u in enumerate(s.J['ks']): s.add(f'{R}{n}/{variant}_{i}',u)
        if not s.kf and os.environ.get('PROXY'): s.proxy(variant)
        s.path=s.J['path']
    def add(s,b,u):
        if not os.path.exists(b+'.npz'): return
        z=np.load(b+'.npz'); k=json.load(open(b+'.json')); g={q[2:]:z[q].astype(np.float32) for q in z.files if q.startswith('g_')}; d=s.depth(b,k); s.kf.append(dict(M=k['M'],f=k['f'],W=d.shape[1],H=d.shape[0],groups=g,depth=d,fd=k['fd'],ap=k['ap'])); s.us.append(u)
    def proxy(s,variant):
        import post,exr,cv2
        for i,u in enumerate(s.J['ks']):
            b=f'/home/claude/work/match/test/{s.n}_{variant}_{i}'
            if not os.path.exists(b+'.exr'): continue
            k=json.load(open(b+'.json')); up=lambda a:cv2.resize(a.astype(np.float32),(k['W'],k['H']),interpolation=cv2.INTER_CUBIC if a.ndim==3 else cv2.INTER_NEAREST)
            g={q:np.maximum(up(v),0) for q,v in post.load(b+'.exr',s.J['groups']).items()}; d=eng.soft_depth(up(exr.read(b+'_d.exr')['ViewLayer.Depth.Z']),k['fd'],k['ap'],k['f']); s.kf.append(dict(M=k['M'],f=k['f'],W=k['W'],H=k['H'],groups=g,depth=np.ascontiguousarray(d))); s.us.append(k['u'])
    def depth(s,b,k):
        import exr
        return eng.soft_depth(exr.read(b+'_d.exr')['ViewLayer.Depth.Z'].astype(np.float32),k['fd'],k['ap'],k['f'])
    def cam(s,u):
        P=s.path; x=max(0,min(1,u))*(len(P)-1); i=min(len(P)-2,int(x)); a=x-i; A,B=P[i],P[i+1]; M=np.array(A['M'])*(1-a)+np.array(B['M'])*a
        Rm=M[:3,:3]; q,_=np.linalg.qr(Rm); q*=np.sign(np.sum(q*Rm,0)); M[:3,:3]=q; return M,A['f']*(1-a)+B['f']*a,A['fd']*(1-a)+B['fd']*a,A['ap']*(1-a)+B['ap']*a
    def shot(s): return eng.Shot(s.kf,s.us)
def front(n):
    """foreground layer of a scene, if it was rendered in layers"""
    J=json.load(open(R+n+'.json')); K=[];U=[]
    for i,u in enumerate(J['ks']):
        b=f'{R}{n}/fg_{i}'
        if not os.path.exists(b+'.npz'): continue
        z=np.load(b+'.npz'); k=json.load(open(b+'.json')); K.append(dict(M=k['M'],f=k['f'],W=z['depth'].shape[1],H=z['depth'].shape[0],fd=k['fd'],ap=k['ap'],depth=np.ascontiguousarray(z['depth'].astype(np.float32)),alpha=z['alpha'].astype(np.float32),groups={q[2:]:z[q].astype(np.float32) for q in z.files if q.startswith('g_')})); U.append(u)
    return eng.Front(K,U) if len(K)>1 else None
def shake(M,yaw,pitch,roll):
    """small camera rotation (hand held), radians"""
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); Rz=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]]); N=np.array(M).copy(); N[:3,:3]=N[:3,:3]@(Ry@Rx@Rz); return N
