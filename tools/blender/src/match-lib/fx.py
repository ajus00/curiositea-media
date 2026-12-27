import ctypes, numpy as np, cv2, os
_F=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libfx.so')); f=ctypes.c_float; FP=ctypes.POINTER(f); 
def _p(a):
    assert a.dtype==np.float32 and a.flags['C_CONTIGUOUS'],a.dtype
    return a.ctypes.data_as(FP)
_F.sm_new.restype=ctypes.c_void_p; _F.sm_step.argtypes=[ctypes.c_void_p,f,FP,ctypes.c_int,f,f,f,f,f,ctypes.c_int]; _F.sm_get.argtypes=[ctypes.c_void_p,FP]
def flame(buf,x,y,h,w,t,power=16,turb=0,flare=0,blue=1.6,seed=1,mask=None):
    H,W=buf.shape[:2]; _F.flame(_p(buf),W,H,f(x),f(y),f(h),f(w),f(t),f(power),f(turb),f(flare),f(blue),seed,_p(mask) if mask is not None else None)
def streaks(buf,s): 
    if len(s): a=np.asarray(s,np.float32).reshape(-1,8).copy(); _F.streaks(_p(buf),buf.shape[1],buf.shape[0],_p(a),len(a))
def grains(buf,s,L=(-.45,.55,.70)):
    if len(s): a=np.ascontiguousarray(s,np.float32); l=np.array(L,np.float32); _F.grains(_p(buf),buf.shape[1],buf.shape[0],_p(a),len(a),_p(l))
class Smoke:
    def __init__(s,w=90,h=160,k=4): s.w,s.h,s.k=w,h,k; s.s=_F.sm_new(w,h,k); s.t=0
    def step(s,dt,src,buoy=60,vort=9,decay=.35,amb=10,seed=1,sub=2):
        a=np.asarray(src,np.float32).reshape(-1,6).copy()
        for _ in range(sub): _F.sm_step(s.s,dt/sub,_p(a),len(a),buoy,vort,decay,amb,s.t,seed); s.t+=dt/sub
        o=np.empty((s.h*s.k,s.w*s.k),np.float32); _F.sm_get(s.s,_p(o)); return o
def disc(img,r):
    """round lens blur"""
    if r<.7: return img
    R=int(np.ceil(r)); yy,xx=np.mgrid[-R:R+1,-R:R+1]; k=np.clip(r+.5-np.hypot(xx,yy),0,1).astype(np.float32); return cv2.filter2D(img,-1,k/k.sum(),borderType=cv2.BORDER_CONSTANT)
def bloom(x,thr=1.0,amt=.10,q=4):
    s=cv2.resize(x,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA); s=np.maximum(s-thr,0); s=np.minimum(s,30); o=np.zeros_like(s)
    for sg,w in ((3,.40),(9,.32),(26,.18),(64,.10)): o+=w*(cv2.GaussianBlur(s,(0,0),sg) if sg<20 else cv2.resize(cv2.GaussianBlur(cv2.resize(s,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),sg/4),(s.shape[1],s.shape[0]),interpolation=cv2.INTER_LINEAR))
    return x+amt*cv2.resize(o,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
