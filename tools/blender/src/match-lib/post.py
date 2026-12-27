import ctypes, numpy as np, cv2, os, sys, glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import exr
_BL='/usr/local/lib/python3.13/site-packages/bpy/lib/'
_o=None;_dev=None
def _oidn():
    global _o,_dev
    if _o is None:
        for f in glob.glob(_BL+'libtbb.so*'):
            try: ctypes.CDLL(f,ctypes.RTLD_GLOBAL)
            except OSError: pass
        _o=ctypes.CDLL(_BL+'libOpenImageDenoise.so.2'); v=ctypes.c_void_p
        _o.oidnNewDevice.restype=v; _o.oidnNewFilter.restype=v; _o.oidnNewFilter.argtypes=[v,ctypes.c_char_p]
        _o.oidnSetSharedFilterImage.argtypes=[v,ctypes.c_char_p,v,ctypes.c_int]+[ctypes.c_size_t]*5
        for n in('oidnCommitDevice','oidnCommitFilter','oidnExecuteFilter','oidnReleaseFilter'): getattr(_o,n).argtypes=[v]
        _o.oidnSetFilterBool.argtypes=[v,ctypes.c_char_p,ctypes.c_bool]; _o.oidnSetFilterInt.argtypes=[v,ctypes.c_char_p,ctypes.c_int]; _o.oidnGetDeviceError.argtypes=[v,ctypes.POINTER(ctypes.c_char_p)]; _o.oidnGetDeviceError.restype=ctypes.c_int
        _dev=_o.oidnNewDevice(1); _o.oidnCommitDevice(_dev)
    return _o
QUAL=5
def _flt(imgs,flags,q=None):
    o=_oidn(); f=o.oidnNewFilter(_dev,b'RT')
    for n,a in imgs.items(): o.oidnSetSharedFilterImage(f,n.encode(),a.ctypes.data_as(ctypes.c_void_p),3,a.shape[1],a.shape[0],0,0,0)
    for n,b in flags.items(): o.oidnSetFilterBool(f,n.encode(),b)
    o.oidnSetFilterInt(f,b'quality',q or QUAL); o.oidnCommitFilter(f); o.oidnExecuteFilter(f); m=ctypes.c_char_p(); e=o.oidnGetDeviceError(_dev,ctypes.byref(m)); o.oidnReleaseFilter(f)
    if e: raise RuntimeError(m.value)
def denoise(col,alb=None,nrm=None,prefilter=True):
    c=np.ascontiguousarray(col,np.float32).copy(); out=np.empty_like(c); im={'color':c,'output':out}; fl={'hdr':True}
    if alb is not None:
        a=np.ascontiguousarray(np.clip(alb,0,1),np.float32).copy(); n=np.ascontiguousarray(nrm,np.float32).copy()
        if prefilter:
            a2=np.empty_like(a); _flt({'albedo':a,'output':a2},{},4); n2=np.empty_like(n); _flt({'normal':n,'output':n2},{},4); a,n=a2,n2; fl['cleanAux']=True
        im['albedo']=a; im['normal']=n
    _flt(im,fl); return out
def guides(alb,nrm):
    a=np.ascontiguousarray(np.clip(alb,0,1),np.float32).copy(); n=np.ascontiguousarray(nrm,np.float32).copy(); a2=np.empty_like(a); _flt({'albedo':a,'output':a2},{},4); n2=np.empty_like(n); _flt({'normal':n,'output':n2},{},4); return a2,n2
def denoise2(col,a,n):
    c=np.ascontiguousarray(col,np.float32).copy(); out=np.empty_like(c); _flt({'color':c,'output':out,'albedo':a,'normal':n},{'hdr':True,'cleanAux':True}); return out
def load(path,groups=('amb','flame'),dn=True):
    d=exr.read(path); g=lambda p,c='RGB': np.stack([d[f'ViewLayer.{p}.{x}'].astype(np.float32) for x in c],-1)
    alb=g('Denoising Albedo'); nrm=g('Denoising Normal','XYZ'); out={}
    if dn: A,N=guides(alb,nrm)
    for k in groups:
        x=np.nan_to_num(g('Combined_'+k)); out[k]=denoise2(x,A,N) if dn else x
    return out
# ----- tone: AgX (Troy Sobotka's curve, polynomial fit) with a photographic look
_A=np.array([[0.842479062253094,0.0784335999999992,0.0792237451477643],[0.0423282422610123,0.878468636469772,0.0791661274605434],[0.0423756549057051,0.0784336,0.879142973793104]],np.float32)
_Ai=np.array([[1.19687900512017,-0.0980208811401368,-0.0990297440797205],[-0.0528968517574562,1.15190312990417,-0.0989611768448433],[-0.0529716355144438,-0.0980434501171241,1.15107367264116]],np.float32)
def agx(x,exp=1.0,contrast=1.18,sat=1.22):
    v=np.maximum(x*exp,0)@_A.T; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); v2=v*v; v4=v2*v2
    v=15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+0.4298*v2+0.1191*v-0.00232
    v=np.maximum(v,0)**contrast; l=(v@np.array([.2126,.7152,.0722],np.float32))[...,None]; v=l+(v-l)*sat
    v=v@_Ai.T; return np.clip(v,0,1)   # display-referred (gamma 2.2)
def show(x,path,exp=1.0,w=None,**k):
    y=(agx(x,exp,**k)[...,::-1]*255+.5).astype(np.uint8)
    if w: y=cv2.resize(y,(w,int(y.shape[0]*w/y.shape[1])),interpolation=cv2.INTER_AREA if w<y.shape[1] else cv2.INTER_CUBIC)
    cv2.imwrite(path,y,[cv2.IMWRITE_JPEG_QUALITY,93]); return y
