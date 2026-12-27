"""frames that were rendered only in one area (drive2 box -> p<frame>.npz): compute the rest of the frame from the real keyframes and store all of it as a keyframe.
usage: bake.py kiruna_k02"""
import sys,os,json; sys.path[:0]=['/home/claude/work/r2/lib','/home/claude/work/r2']; import numpy as np,cv2; from eng2 import *
def snap(z):
    """computed frames mix the depth of hill and sky along the ridge; that gives a light double line once haze and sky are added. choose one of the two"""
    k=np.ones((7,7),np.uint8); lo=cv2.erode(z,k); hi=cv2.dilate(z,k); m=(hi>4.0e4)&(z>lo*1.10)&(z<hi*.97); return np.where(m,np.where(z<lo*1.18,lo,hi),z).astype(np.float32)
def bake(name,**opt):
    D=R+name+'/'; S=Shot2(name,1116,1968)
    for k,v in opt.items(): setattr(S,k,v)
    real=[k for k in S.kf if 'syn' not in json.loads(str(np.load(f'{D}k{k}.npz')['meta']))]; S.kf=real; P=sorted({int(q[1:-4]) for q in os.listdir(D) if q[0] in 'pq' and q.endswith('.npz') and q[1:-4].isdigit()}); P=[f for f in P if f not in real]; print(name,'real',real,'to bake',P,flush=True); W=[]
    lt=np.arange(256).astype(np.uint8); n=len(S.at(S.f0)[4])
    if S.fine: lt[n:n+len(S.virt()[0])]=S.virt()[0]
    for f in P:
        out,z,d,_=S.frame(float(f),None,True,soft=False); out=np.array(out); z=np.array(z); d=lt[d]
        for pre in 'pq':
            if not os.path.exists(f'{D}{pre}{f}.npz'): continue
            p=np.load(f'{D}{pre}{f}.npz'); x0,y0,x1,y1=p['box']; g=sum(p[q].astype(np.float32) for q in p.files if q.startswith('g_')); m=np.zeros(z.shape,np.float32); a=6; X0,Y0,X1,Y1=(x0+a if x0>0 else 0),(y0+a if y0>0 else 0),(x1-a if x1<1116 else 1116),(y1-a if y1<1968 else 1968); m[Y0:Y1,X0:X1]=1; hard=m>0; pad=cv2.copyMakeBorder(m,20,20,20,20,cv2.BORDER_REPLICATE); m=cv2.GaussianBlur(cv2.erode(pad,np.ones((13,13),np.uint8)),(0,0),4)[20:-20,20:-20][...,None]
            G=np.zeros_like(out); Z=np.zeros_like(z); I=np.zeros_like(d); q=np.s_[y0:y1,x0:x1]; G[q]=g; Z[q]=p['depth']; I[q]=p['id']; out=out*(1-m)+G*m; z=np.where(hard,Z,z); d=np.where(hard,I,d).astype(np.uint8); me=json.loads(str(p['meta']))
        z=snap(z.astype(np.float32))
        me['syn']=1; np.savez(f'{D}b{f}.npz',depth=np.minimum(z,5e4).astype(np.float32),id=d,meta=json.dumps(me),g_amb=np.clip(out,0,6e4).astype(np.float16)); W.append(f)
    for f in W: os.replace(f'{D}b{f}.npz',f'{D}k{f}.npz')
    print(name,'baked',len(W),flush=True)
if __name__=='__main__':
    import kiruna_comp as K
    c=getattr(K,sys.argv[1].split('_')[1].upper()); bake(sys.argv[1],clean=c.clean,softkeep=c.softkeep,fine=c.fine,big=c.big,far=c.far,lamps=c.lamps)
