import ctypes, numpy as np, cv2, os
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libtex.so')); F=ctypes.c_float; P=ctypes.POINTER(F)
def _p(a): return a.ctypes.data_as(P)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=0.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-0.055)
def save_rgb(p,lin): cv2.imwrite(p,(srgb(lin)[...,::-1]*255+0.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96] if p.endswith('jpg') else [])
def save_g(p,g): cv2.imwrite(p,(np.clip(g,0,1)*65535).astype(np.uint16))
def wood(W,H,cw,ch,plank,ring,lt,dk,pore=1,gap=1,seed=1):
    c=np.zeros((H,W,3),np.float32); h=np.zeros((H,W),np.float32); r=np.zeros((H,W),np.float32)
    a=np.array(lt,np.float32); b=np.array(dk,np.float32)
    L.wood(W,H,F(cw),F(ch),F(plank),F(ring),_p(a),_p(b),F(pore),F(gap),seed,_p(c),_p(h),_p(r)); return c,h,r
def field(W,H,sx,sy,o,seed):
    f=np.zeros((H,W),np.float32); L.field(W,H,F(sx),F(sy),o,seed,_p(f)); return f
def denim(W,H,n,seed=1):
    c=np.zeros((H,W,3),np.float32); h=np.zeros((H,W),np.float32); L.denim(W,H,n,seed,_p(c),_p(h)); return c,h
