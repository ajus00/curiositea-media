import ctypes, numpy as np, cv2, os, json
_L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libengine.so')); FP=ctypes.POINTER(ctypes.c_float)
class CamT(ctypes.Structure): _fields_=[('M',ctypes.c_double*12),('f',ctypes.c_double),('cx',ctypes.c_double),('cy',ctypes.c_double)]
def fp(a): return a.ctypes.data_as(FP)
def camt(M,f,cx,cy): c=CamT(); m=np.asarray(M,float)[:3,:4].ravel(); c.M[:]=list(m); c.f,c.cx,c.cy=f,cx,cy; return c
def soft_depth(z,fd,ap,f):
    """Sharp things keep their exact outline. Only where the blur of a NEARER out-of-focus object spills over a pixel does that pixel move with the nearer object."""
    z=np.minimum(z,2e3).astype(np.float32); d=1/z; coc=np.abs(d-1/fd)*ap*f; q=4; H,W=z.shape
    ds=cv2.resize(d,(W//q,H//q),interpolation=cv2.INTER_NEAREST); cs=cv2.resize(coc,(W//q,H//q),interpolation=cv2.INTER_NEAREST); far=float(d.min()); fg=np.zeros_like(ds); rad=np.zeros_like(ds)
    for r in (1,2,3,4,6,8,11,14,18,24):
        m=(cs>=r*q*.85)&(ds>far*1.05)
        if not m.any(): continue
        rad=np.maximum(rad,cv2.dilate(m.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))*r); fg=np.maximum(fg,cv2.dilate(np.where(m,ds,0).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))))
    if fg.max()<=0: return z
    n=(fg>0).astype(np.float32); g=cv2.GaussianBlur(fg,(0,0),2.0)/np.maximum(cv2.GaussianBlur(n,(0,0),2.0),1e-3); g=np.where(fg>0,g,0).astype(np.float32); G=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    dt=cv2.distanceTransform((fg>0).astype(np.uint8),cv2.DIST_L2,3); rp=np.clip(dt/np.maximum(rad*1.3,1),0,1); rp=cv2.GaussianBlur((rp*rp*(3-2*rp)).astype(np.float32),(0,0),1.5); k=np.clip((G/np.maximum(d,1e-9)-1.06)/.12,0,1)*cv2.resize(rp,(W,H),interpolation=cv2.INTER_LINEAR); k=np.where(coc<1.2,k*(G>d*1.25),k); return (1/(d*(1-k)+G*k)).astype(np.float32)
def calm(z,fd,ap,f):
    """inside out-of-focus areas replace the raw depth by a smooth one built from out-of-focus pixels only"""
    H,W=z.shape; q=4; d=1/np.maximum(z,1e-3); d4=cv2.resize(d,(W//q,H//q),interpolation=cv2.INTER_NEAREST).astype(np.float32); c4=np.abs(d4-1/fd)*ap*f
    m4=cv2.medianBlur(d4,5); w=np.clip((c4-3)/4,0,1).astype(np.float32); out=m4.copy(); 
    for sg,lo in ((3,6),(7,16)):
        n=cv2.GaussianBlur(w,(0,0),sg); b=cv2.GaussianBlur(m4*w,(0,0),sg)/np.maximum(n,1e-3); k=np.clip((c4-lo)/lo,0,1)*np.clip(n*4,0,1); out=out*(1-k)+b*k
    c=np.abs(d-1/fd)*ap*f; k=np.clip((c-4)/4,0,1); D=cv2.resize(out.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); return (1/(d*(1-k)+D*k)).astype(np.float32)
def soften(x,z,fd,ap,f,rims=False):
    """antialias the outlines of in-focus objects (the depth test is per pixel, so they come out stepped)"""
    d=1/z; g=cv2.morphologyEx(d,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); hi=cv2.dilate(d,np.ones((3,3),np.uint8)); c=np.abs(hi-1/fd)*ap*f; m=((g>.025*hi)&(c<6)).astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((2,2),np.uint8)),(0,0),.8)
    far=((g>.025*hi)&(c>=4)).astype(np.float32)   # rim of a blurred nearer object: a hairline can stay just outside it
    if rims and far.any(): far=np.clip(cv2.GaussianBlur(cv2.dilate(far,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),(0,0),1.8),0,1); x=x+(cv2.GaussianBlur(x,(0,0),2.8)-x)*far[...,None]
    ys,xs=np.where(m>.02)
    if len(ys)==0: return x
    b=cv2.GaussianBlur(x,(0,0),.85); return x+(b-x)*np.minimum(m,1)[...,None]
def near_wide(z,fd,ap,f):
    """nearest depth within reach of the lens blur (plus a margin)"""
    H,W=z.shape; q=4; d=1/np.maximum(z,1e-3); ds=cv2.resize(d,(W//q,H//q),interpolation=cv2.INTER_NEAREST).astype(np.float32); cs=np.abs(ds-1/fd)*ap*f; E=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); out=cv2.dilate(ds,E(2))
    for r in (2,3,4,6,8,11,14,18):
        m=cs>=r*q*.8
        if m.any(): out=np.maximum(out,cv2.dilate(np.where(m,ds,0).astype(np.float32),E(r+2)))
    return np.ascontiguousarray(1/cv2.resize(out,(W,H),interpolation=cv2.INTER_LINEAR)).astype(np.float32)
def patch_diff(A,B,va,vb,coc,q=8):
    """smooth map of (A-B), filled in where only one keyframe sees the surface; sharp and blurred areas are kept apart"""
    H,W=va.shape; h,w=H//q,W//q; both=np.where((va>.9)&(vb>.9),1,0).astype(np.float32); out=np.zeros((H,W,3),np.float32); d=cv2.subtract(A,B); bg=(coc>6).astype(np.float32)
    for mk in (bg,):   # near the focus plane a shiny object next to the gap would tint it; matte surfaces need no correction
        m=both*mk; n=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
        if n.max()<.05: continue
        s=cv2.resize(d*m[...,None],(w,h),interpolation=cv2.INTER_AREA); n=np.where(n>.35,n,0); s=np.where(n[...,None]>0,s,0); D=np.zeros((h,w,3),np.float32); got=np.zeros((h,w),np.float32)
        for sg in (.8,1.6,3.2,6.4,12.8,25.6):
            nn=cv2.GaussianBlur(n,(0,0),sg); ss_=cv2.GaussianBlur(s,(0,0),sg); k=np.clip((nn-.05)/.25,0,1)*(1-got); D+=ss_/np.maximum(nn,1e-4)[...,None]*k[...,None]; got+=k
        D/=np.maximum(got,1e-3)[...,None]; out+=cv2.resize(D,(W,H),interpolation=cv2.INTER_LINEAR)*mk[...,None]
    return out
ONE=np.ones(3,np.float32)
class Shot:
    """keyframes: list of dict(cam=M,f,W,H,ox,oy,groups={name:img}, depth)"""
    def __init__(s,kfs,times,TW=1080,TH=1920): s.k=kfs; s.t=times; s.TW,s.TH=TW,TH
    def frame(s,t,M,f,gains,fd=1e3,ap=0.0,want_z=False):
        T=s.t; n=len(T); i=max(0,min(n-2,int(np.searchsorted(T,t,side='right')-1))) if n>1 else 0
        ids=[i,i+1] if n>1 else [0]; a=np.clip((t-T[i])/(T[i+1]-T[i]),0,1) if n>1 else 0; a=a*a*(3-2*a)*.5+a*.5; w=np.array([1-a,a] if n>1 else [1],np.float32)
        ids=[q for q,x in zip(ids,w) if x>1e-3]; w=np.array([x for x in w if x>1e-3],np.float32); tc=camt(M,f,s.TW/2,s.TH/2); names=list(gains); sc=(CamT*len(ids))(); zt=[];im=[];zs=[];zn=[]
        for q,id_ in enumerate(ids):
            k=s.k[id_]; sc[q]=camt(k['M'],k['f'],k['W']/2,k['H']/2); z=np.zeros((s.TH,s.TW),np.float32); _L.splat(ctypes.byref(sc[q]),k['W'],k['H'],fp(k['depth']),ctypes.byref(tc),s.TW,s.TH,fp(z)); zt.append(z); zs.append(k['depth']); zn.append(k.setdefault('near',cv2.erode(k['depth'],np.ones((9,9),np.uint8)))); im+= [k['groups'][g] for g in names]
        o=np.argsort(-w); z=zt[o[0]].copy()
        for q in o[1:]:
            z2=zt[q]; e=cv2.erode((z>0).astype(np.uint8),np.ones((3,3),np.uint8)); z=np.where(z>0,z,z2)
        _L.fillfar(fp(z),s.TW,s.TH,120); _L.fillz(fp(z),s.TW,s.TH,60); z[z<=0]=2e3; z=calm(z,fd,ap,f) if ap>0 else z; zt=[z]*len(ids)
        mk=lambda L:(FP*len(L))(*[fp(x) for x in L]); G=np.array([gains[g] if np.ndim(gains[g]) else [gains[g]]*3 for g in names],np.float32); z=zt[0]; C=[];V=[];VS=[]; ng=len(names); k=s.k[ids[0]]; buf=np.empty((k['H'],k['W'],3),np.float32)
        for q,id_ in enumerate(ids):
            k=s.k[id_]; c=np.empty((s.TH,s.TW,3),np.float32); v=np.empty((s.TH,s.TW),np.float32); v2=np.empty((s.TH,s.TW),np.float32)
            if 'wide' not in k: k['wide']=near_wide(k['depth'],fd,ap,k['f'])
            _L.combine(ng,mk(im[q*ng:q*ng+ng]),fp(G),k['W']*k['H'],fp(buf)); _L.warp1(1,ctypes.byref(sc[q]),k['W'],k['H'],mk([buf]),fp(zs[q]),fp(zn[q]),fp(k['wide']),ctypes.byref(tc),s.TW,s.TH,fp(z),fp(ONE),ctypes.c_float(fd),ctypes.c_float(ap),fp(c),fp(v),fp(v2)); C.append(c); V.append(v); VS.append(v2)
        if len(C)==1: C.append(C[0]); V.append(V[0]); w=np.array([1,0],np.float32); D=np.zeros_like(C[0])
        else: _L.prefer(fp(V[0]),fp(V[1]),fp(VS[0]),fp(VS[1]),s.TH*s.TW); D=patch_diff(C[0],C[1],V[0],V[1],np.abs(1/z-1/fd)*ap*f)
        out=np.empty((s.TH,s.TW,3),np.float32); tr=np.empty((s.TH,s.TW),np.float32); _L.mix2(fp(C[0]),fp(C[1]),fp(V[0]),fp(V[1]),fp(D),ctypes.c_float(w[0]),ctypes.c_float(w[1]),s.TH*s.TW,fp(out),fp(tr)); _L.inpaint(fp(out),fp(tr),fp(z),s.TW,s.TH,90)
        h=(tr<.12).astype(np.float32)
        if h.sum()>30 and getattr(s,'soft_fill',True):   # filled-in corners: make them as soft as the background they continue
            ys,xs=np.where(h>0); y0,y1,x0,x1=max(0,ys.min()-40),min(s.TH,ys.max()+41),max(0,xs.min()-40),min(s.TW,xs.max()+41); sl=(slice(y0,y1),slice(x0,x1)); c_=np.abs(1/z[sl]-1/fd)*ap*f; m=((c_>5)|(h[sl]>0)).astype(np.float32); g=lambda q,sg: cv2.GaussianBlur(q,(0,0),sg); b=g(out[sl]*m[...,None],9.0)/np.maximum(g(m,9.0),1e-3)[...,None]; k=np.clip(g(cv2.dilate(h[sl],np.ones((5,5),np.uint8)),2.0),0,1)*np.clip((c_-3)/4,0,1); out[sl]+=((b-out[sl])*k[...,None]).astype(np.float32)
        out=soften(out,z,fd,ap,f,getattr(s,'soft_rims',False)); s.trust=tr; return (out,z) if want_z else out
class Front:
    """foreground layer: premultiplied colour + alpha, so its lens-blurred edges stay soft over a background that is fully known"""
    def __init__(s,kfs,times,TW=1080,TH=1920):
        s.k=kfs; s.t=times; s.TW,s.TH=TW,TH
        for k in kfs:   # carry the depth a little past the outline, as far as the blur reaches
            d=k['depth']; m=d>0; dist,lab=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(int(lab.max())+1,np.int64); idx[lab[m]]=np.flatnonzero(m); e=d.ravel()[idx[lab]]; r=np.abs(1/np.maximum(e,1e-3)-1/k['fd'])*k['ap']*k['f']*1.15+4; k['ext']=np.ascontiguousarray(np.where(dist<=r,e,0).astype(np.float32))
    def over(s,bg,t,M,f,gains,fd,ap):
        T=s.t; n=len(T); i=max(0,min(n-2,int(np.searchsorted(T,t,side='right')-1))); a=np.clip((t-T[i])/(T[i+1]-T[i]),0,1); a=a*a*(3-2*a)*.5+a*.5; ids=[q for q,x in ((i,1-a),(i+1,a)) if x>1e-3]; w=np.array([x for x in (1-a,a) if x>1e-3],np.float32); tc=camt(M,f,s.TW/2,s.TH/2); sc=(CamT*len(ids))(); im=[];zr=np.zeros((s.TH,s.TW),np.float32); ze=zr.copy(); names=list(gains); G=np.array([gains[g] if np.ndim(gains[g]) else [gains[g]]*3 for g in names],np.float32); mk=lambda L:(FP*len(L))(*[fp(x) for x in L])
        for q,id_ in enumerate(ids):
            k=s.k[id_]; sc[q]=camt(k['M'],k['f'],k['W']/2,k['H']/2); _L.splatf(ctypes.byref(sc[q]),k['W'],k['H'],fp(k['depth']),ctypes.byref(tc),s.TW,s.TH,fp(zr)); _L.splatf(ctypes.byref(sc[q]),k['W'],k['H'],fp(k['ext']),ctypes.byref(tc),s.TW,s.TH,fp(ze)); c=np.empty((k['H'],k['W'],3),np.float32); _L.combine(len(names),mk([k['groups'][g] for g in names]),fp(G),k['W']*k['H'],fp(c)); im.append(np.ascontiguousarray(np.dstack([c,k['alpha']]).astype(np.float32)))
        z=np.where(zr>0,zr,ze); h=(z==0)&(cv2.dilate(z,np.ones((3,3),np.uint8))>0); z=np.where(h,cv2.dilate(z,np.ones((3,3),np.uint8)),z).astype(np.float32); z=np.ascontiguousarray(z)
        k=s.k[ids[0]]; bg=np.ascontiguousarray(bg,np.float32); al=np.empty((s.TH,s.TW),np.float32); _L.over(len(ids),sc,k['W'],k['H'],mk(im),mk([s.k[q]['ext'] for q in ids]),fp(w),ctypes.byref(tc),s.TW,s.TH,fp(z),ctypes.c_float(fd),ctypes.c_float(ap),fp(bg),fp(al)); return bg,al,z
def project(M,f,X,TW=1080,TH=1920):
    M=np.asarray(M,float); d=M[:3,:3].T@(np.asarray(X,float)-M[:3,3]); z=-d[2]; return TW/2+f*d[0]/z, TH/2-f*d[1]/z, z
def tone(x,exp=(1,1,1),con=1.18,sat=1.22,vig=None,seed=0):
    H,W=x.shape[:2]; o=np.empty((H,W,3),np.uint8); e=np.array(exp if np.ndim(exp) else [exp]*3,np.float32); x=np.ascontiguousarray(x,np.float32)
    _L.tone(fp(x),W,H,fp(e),ctypes.c_float(con),ctypes.c_float(sat),fp(vig) if vig is not None else None,seed,o.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))); return o
