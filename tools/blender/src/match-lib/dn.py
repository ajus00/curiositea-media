import sys,json,glob,os,numpy as np,time; sys.path.insert(0,'/home/claude/work/match/lib'); import post,exr,eng
R='/home/claude/work/match/plates/'
def run(n):
    J=json.load(open(R+n+'.json'))
    for f in sorted(glob.glob(R+n+'/*.ok')):
        b=f[:-3]; 
        if os.path.exists(b+'.npz') : continue
        t=time.time(); k=json.load(open(b+'.json')); g=post.load(b+'.exr',J['groups']); d=exr.read(b+'_d.exr')['ViewLayer.Depth.Z'].astype(np.float32); sd=eng.soft_depth(d,k['fd'],k['ap'],k['f'])
        np.savez(b+'.npz',depth=sd,**{'g_'+q:np.minimum(v,6e4).astype(np.float16) for q,v in g.items()}); os.remove(b+'.exr'); print('denoised',os.path.basename(b),round(time.time()-t,1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: run(n)
