"""frames between rendered keyframes: every pixel follows its own object (camera + rigid object motion known exactly)"""
import ctypes, numpy as np, cv2, os, json, sys, math
sys.path[:0]=['/home/claude/work/match/lib']; import eng
from eng import fp,camt,CamT,soft_depth,calm,soften,tone,project,FP
_L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libengine2.so')); U8=ctypes.POINTER(ctypes.c_uint8); DP=ctypes.POINTER(ctypes.c_double); cf=ctypes.c_float
u8=lambda a:a.ctypes.data_as(U8); dp=lambda a:a.ctypes.data_as(DP); ONE=np.ones(3,np.float32); K5=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)); K11=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
R='/home/claude/work/r2/plates/'
FAR=5e4
def soft_depth(z,fd,ap,f,lo=1.06,rng=.12,sig=2.0,rmin=1):
    """Sharp things keep their exact outline. Only where the blur of a NEARER out-of-focus object spills over a pixel does that pixel move with the nearer object."""
    z=np.minimum(z,FAR).astype(np.float32); d=1/z; coc=np.abs(d-1/fd)*ap*f; q=4; H,W=z.shape
    ds=cv2.resize(d,(W//q,H//q),interpolation=cv2.INTER_NEAREST); cs=cv2.resize(coc,(W//q,H//q),interpolation=cv2.INTER_NEAREST); far=float(d.min()); fg=np.zeros_like(ds); rad=np.zeros_like(ds)
    for r in (1,2,3,4,6,8,11,14,18,24):
        if r<rmin: continue
        m=(cs>=r*q*.85)&(ds>far*1.05)
        if not m.any(): continue
        rad=np.maximum(rad,cv2.dilate(m.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))*r); fg=np.maximum(fg,cv2.dilate(np.where(m,ds,0).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))))
    if fg.max()<=0: return z
    n=(fg>0).astype(np.float32); g=cv2.GaussianBlur(fg,(0,0),sig)/np.maximum(cv2.GaussianBlur(n,(0,0),sig),1e-3); g=np.where(fg>0,g,0).astype(np.float32); G=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    dt=cv2.distanceTransform((fg>0).astype(np.uint8),cv2.DIST_L2,3); rp=np.clip(dt/np.maximum(rad*1.3,1),0,1); rp=cv2.GaussianBlur((rp*rp*(3-2*rp)).astype(np.float32),(0,0),1.5); k=np.clip((G/np.maximum(d,1e-9)-lo)/rng,0,1)*cv2.resize(rp,(W,H),interpolation=cv2.INTER_LINEAR); k=np.where(coc<1.2,k*np.clip((G/np.maximum(d,1e-9)-1.15)/.9,0,1),k); return (1/(d*(1-k)+G*k)).astype(np.float32)
def soft_fine(z,ids,fd,ap,f,vm=None,big=1.0,lum=None,only=False):
    """the whole soft edge of a blurred nearer object (thin poles too) gets that object's depth and number, so it moves with the object as one piece.
    small blurs at full resolution, large ones at a quarter. vm: number that the soft edge of each object gets (the strips of a flag: their own, see Shot2.virt)"""
    zc=np.minimum(z,FAR); d=(1/zc).astype(np.float64); coc=np.abs(d-1/fd)*ap*f; far=float(d.min()); Q=2.0**24; I=2.0**34; Hh,Ww=z.shape
    v=np.floor(d*Q)/Q+ids.astype(np.float64)/I; ok=(d>far*1.05)&((lum>2.0) if only else True); ce=np.where(coc>6,6+big*(coc-6),coc); ce=ce if lum is None else np.where(lum>2.0,np.maximum(ce,3.0),ce)   # the rim of a lamp is far brighter than what is behind it
    el=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    c=np.round(ce).astype(np.int32); G=np.zeros_like(v)
    for r in range(1,13):
        m=(c==r)&ok
        if m.any(): G=np.maximum(G,cv2.dilate(np.where(m,v,0),el(r+1)))
    if (c>12).any():
        q=4; w,h=Ww//q,Hh//q; vs=cv2.resize(v,(w,h),interpolation=cv2.INTER_NEAREST); cs=cv2.resize(ce.astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST); os_=cv2.resize(ok.astype(np.uint8),(w,h),interpolation=cv2.INTER_NEAREST)>0; g_=np.zeros_like(vs); lo_=12.0
        for r in (4,5,6,7,8,10,12,14,17,20,24,29):
            m=(cs>lo_)&(cs<=r*q)&os_; lo_=r*q
            if m.any(): g_=np.maximum(g_,cv2.dilate(np.where(m,vs,0),el(r+1)))
        G=np.maximum(G,cv2.resize(g_,(Ww,Hh),interpolation=cv2.INTER_NEAREST))
    g=np.floor(G*Q)/Q; H=(g>d*1.05).astype(np.uint8)
    if not H.any(): return zc.astype(np.float32),ids
    Go=cv2.dilate(np.where(H>0,G,0),el(4)); G=np.where(H>0,G,Go); g=np.floor(G*Q)/Q; gi=np.round((G-g)*I).astype(np.int32); k=cv2.GaussianBlur(cv2.dilate(H,el(1)).astype(np.float32),(0,0),.9); k=np.where((g>d*1.02)&(d<g),k,0); out=1/(d*(1-k)+g*k); gi=gi.clip(0,255).astype(np.uint8); same=gi==ids; gi=gi if vm is None else vm[gi]; return np.minimum(out,FAR).astype(np.float32),np.where((k>.5)&~same,gi,ids).astype(np.uint8)
num=lambda k: int(k[1:]) if isinstance(k,str) else k   # 'e330': extra picture without the moving things
def h4(m): o=np.eye(4); o[:3,:4]=np.asarray(m,float)[:3,:4]; return o
class Shot2:
    """plates/<name>/k<frame>.npz + path.json. cache of a few keyframes only"""
    def __init__(s,name,TW=1080,TH=1920):
        s.n=name; s.J=json.load(open(f'{R}{name}/path.json')); s.f0=s.J['f0']; s.f1=s.J['f1']; s.TW,s.TH=TW,TH; s.C={}; s.kf=sorted(int(p[1:-4]) for p in os.listdir(f'{R}{name}') if p.startswith('k') and p.endswith('.npz')); s.ids=s.J['ids']; s.P={int(k):v for k,v in s.J['cams'].items()}; s.A={int(k):np.array([np.eye(4)[:3].ravel()]+[np.asarray(m,float)[:3].ravel() for m in v]).reshape(-1,3,4) for k,v in s.J['poses'].items()}
    def at(s,x):
        """camera + poses at half-frame accuracy (x in frames, may be fractional)"""
        h=x*2; i=int(np.floor(h)); a=h-i; lo,hi=2*s.f0,2*s.f1; i=max(lo,min(hi-1,i)); a=max(0,min(1,h-i)); A,B=s.P[i],s.P[i+1]; M=h4(A['M'])*(1-a)+h4(B['M'])*a; M[:3,:3]=orth(M[:3,:3]); po=s.A[i]*(1-a)+s.A[i+1]*a
        for k in range(1,len(po)): sc=np.linalg.norm(s.A[i][k][:,0]); po[k][:,:3]=orth(po[k][:,:3])*sc
        l=lambda q:A[q]*(1-a)+B[q]*a; return M,l('f'),l('fd'),l('ap'),po
    def key(s,k):
        if k not in s.C:
            z=np.load(f'{R}{s.n}/{k if isinstance(k,str) else "k"+str(k)}.npz'); g={q[2:]:z[q].astype(np.float32) for q in z.files if q.startswith('g_')}; m=json.loads(str(z['meta'])); d=z['depth'].astype(np.float32); idk=z['id'].astype(np.uint8); sdk,idk=soft_fine(d if s.fine!='lamps' else soft_depth(d,m['fd'],m['ap'],m['f'],*s.soft),idk,m['fd'],m['ap'],m['f'],s.virt()[1],s.big,sum(g.values()).mean(2) if s.lamps else None,s.fine=='lamps') if (s.fine(num(k)) if callable(s.fine) else s.fine) else (soft_depth(d,m['fd'],m['ap'],m['f'],*s.soft),idk); s.C[k]=dict(M=np.array(m['M']),f=m['f']*(d.shape[1]/1116 if d.shape[1]<900 else 1),W=d.shape[1],H=d.shape[0],fd=m['fd'],ap=m['ap'],g=g,sd=np.ascontiguousarray(sdk),d=np.ascontiguousarray(d),id=np.ascontiguousarray(idk),A=s.at(num(k))[4]); s.C[k]['near']=np.ascontiguousarray(cv2.erode(s.C[k]['sd'],K5)); q_=s.C[k]; raw=z['id']; q_['mid']=[]; q_['farm']=np.ascontiguousarray(cv2.dilate(q_['sd'],K11))
            for i in (s.virt()[0] if s.fine else []):
                yy,xx=np.nonzero(raw==i)
                if len(yy)<8: q_['mid'].append(q_['A'][i][:,3].copy()); continue
                w_=d[yy,xx].astype(np.float64); P_=np.stack([(xx+.5-q_['W']/2)/q_['f']*w_,-(yy+.5-q_['H']/2)/q_['f']*w_,-w_],-1); q_['mid'].append((P_@q_['M'][:3,:3].T+q_['M'][:3,3]).mean(0))
            s.C[k]['ramp']=np.ascontiguousarray(cv2.dilate((np.abs(s.C[k]['sd']-d)>.01*d).astype(np.uint8),np.ones((3,3),np.uint8)))
            for q in sorted(s.C,key=lambda q:-abs(num(q)-num(k)))[:max(0,len(s.C)-(5 if s.empty is None else 7))]: del s.C[q]
        return s.C[k]
    soft=(1.06,.12)   # how much nearer (ratio) a blurred thing must be before its soft edge moves with it, and the width of that step
    def virt(s):
        """the cloth strips of a flag turn a lot. their soft edges only shift with them: they get numbers of their own after the real ones"""
        if not hasattr(s,'_vt'):
            fl=[i+1 for i,q in enumerate(s.ids) if q.split('.')[0].startswith('flagstrip')]; nb=len(s.ids)+1; vm=np.arange(256).astype(np.uint8)
            for j,i in enumerate(fl): vm[i]=nb+j
            s._vt=(fl,vm)
        return s._vt
    def shifts(s,k,po,inv):
        """matrices for those extra numbers: pure shift of the strip's middle between keyframe k and the target"""
        O=[]
        for i,X in zip(s.virt()[0],k['mid']):
            T=h4(po[i])@np.linalg.inv(h4(k['A'][i])); D=(T@np.append(X,1.0))[:3]-X; m=np.eye(4)[:3].copy(); m[:,3]=-D if inv else D; O.append(m.ravel())
        return O
    big=1.0     # share of a large blur (over 6 px) that moves with the object. smaller where a busy background shows through it
    fine=False   # soft edges move with their object as one piece (True, a function of the keyframe, or 'lamps': only the glow of light sources)
    logmix=False   # cross-fade in log light: bright glints on a wet floor fade instead of popping
    lamps=True   # very bright pixels take a rim of 3 px with them (off where gold glints in the sun)
    far=False   # drop samples that sat next to a far bright background in the keyframe but do not any more (light lines under a ridge)
    softkeep=False   # trust the soft edge of a blurred foreground object instead of filling it from the sides
    clean=0   # radius in px: remove the other thing's colour from borders between things that move against each other
    def moving(s):
        if not hasattr(s,'_mv'):
            n=len(s.at(s.f0)[4]); mv=np.zeros((n,n),np.uint8); F=np.linspace(s.f0,s.f1,24)
            for a,b in zip(F[:-1],F[1:]):
                A,B=s.at(a)[4],s.at(b)[4]; R=[h4(q)@np.linalg.inv(h4(p)) for p,q in zip(A,B)]; c=[p[:,3] for p in A]
                for i in range(n):
                    for j in range(i+1,n):
                        D=R[i]-R[j]; at=np.append(c[i] if i else c[j],1.0); at2=np.append(c[j] if j else c[i],1.0); m=max(np.linalg.norm((D@at)[:3]),np.linalg.norm((D@at2)[:3])); r=np.linalg.norm(D[:3,:3])
                        if m>.02*(b-a) or r>.002*(b-a): mv[i,j]=mv[j,i]=1
            fl=[i+1 for i,q in enumerate(s.ids) if q.split('.')[0].startswith('flagstrip')]; mv[np.ix_(fl,fl)]=0   # the strips of a flag are one cloth
            if s.fine and fl: e=len(fl); m2=np.zeros((n+e,n+e),np.uint8); m2[:n,:n]=mv; m2[n:,:n]=mv[fl]; m2[:n,n:]=mv[:,fl]; mv=m2
            s._mv=np.ascontiguousarray(mv)
        return s._mv
    def frame(s,x,gains=None,want=False,shake=None,mb=0.0,zoom=1.0,soft=True):
        """x = frame number (float). mb = shutter (frames) for motion blur"""
        M,f,fd,ap,po=s.at(x); f=f*zoom
        if shake is not None: M=M@shake
        ks=s.kf; i=max(0,min(len(ks)-2,int(np.searchsorted(ks,x,side='right')-1))); a=np.clip((x-ks[i])/(ks[i+1]-ks[i]),0,1); w=[(q,u) for q,u in((ks[i],1-a),(ks[i+1],a)) if u>1e-3]; tc=camt(M,f,s.TW/2,s.TH/2); Z=[];I=[];K=[]
        for q,u in w:
            k=s.key(q); T=np.stack([(h4(p)@np.linalg.inv(h4(b)))[:3].ravel() for p,b in zip(po,k['A'])]+(s.shifts(k,po,False) if s.fine else [])).astype(np.float64); z=np.zeros((s.TH,s.TW),np.float32); d=np.zeros((s.TH,s.TW),np.uint8); sc=camt(k['M'],k['f'],k['W']/2,k['H']/2); _L.splat_id(ctypes.byref(sc),k['W'],k['H'],fp(k['sd']),u8(k['id']),u8(k['ramp']),dp(np.ascontiguousarray(T)),ctypes.byref(tc),s.TW,s.TH,fp(z),u8(d)); Z.append(z); I.append(d); K.append((k,sc,u))
        o=0 if len(w)<2 or w[0][1]>=w[1][1] else 1; z=Z[o]; d=I[o]
        if len(Z)>1: e=1-o; m=(z==0)&(Z[e]>0); z=np.where(m,Z[e],z); d=np.where(m,I[e],d)
        z,d=s.mend(z,d); z=np.array(z,np.float32,order='C'); d=np.array(d,np.uint8,order='C'); _L.cracks(fp(z),u8(d),s.TW,s.TH,3); hole=z==0; _L.fillfar(fp(z),s.TW,s.TH,60); _L.fillz(fp(z),s.TW,s.TH,60); z[z<=0]=FAR; d=np.ascontiguousarray(np.where(hole,0,d).astype(np.uint8)); C=[];V=[];XY=[]; zn=np.ascontiguousarray(cv2.erode(z,K5).astype(np.float32)); zfar=np.ascontiguousarray(cv2.dilate(z,K11).astype(np.float32)) if s.far else None
        for k,sc,u in K:
            T=np.stack([(h4(b)@np.linalg.inv(h4(p)))[:3].ravel() for p,b in zip(po,k['A'])]+(s.shifts(k,po,True) if s.fine else [])).astype(np.float64); im=None
            for n,g in k['g'].items(): G=1.0 if gains is None else gains.get(n,1.0); im=(g*np.float32(G) if im is None else im+g*np.float32(G))
            im=np.ascontiguousarray(im.astype(np.float32))
            if s.clean:
                ck=(id(k),None if gains is None else tuple(sorted(gains.items())))
                if k.get('ck')!=ck: mv=s.moving(); o2=np.empty_like(im); _L.clean_edges(fp(im),u8(k['id']),k['W'],k['H'],u8(mv),len(mv),int(s.clean),fp(o2)); k['ck']=ck; k['cim']=o2
                im=k['cim']
            c=np.empty((s.TH,s.TW,3),np.float32); v=np.empty((s.TH,s.TW),np.float32); xy=np.empty((s.TH,s.TW,2),np.float32); _L.warp_id(ctypes.byref(sc),k['W'],k['H'],fp(im),fp(k['sd']),u8(k['id']),dp(np.ascontiguousarray(T)),ctypes.byref(tc),s.TW,s.TH,fp(z),u8(d),fp(k['near']),fp(zn),cf(fd),cf(ap),fp(c),fp(v),fp(xy),u8(s.moving()) if s.clean else None,len(s.moving()) if s.clean else len(po),u8(k['ramp']) if s.softkeep else None,fp(k['farm']) if zfar is not None else None,fp(zfar) if zfar is not None else None); C.append(c); V.append(v); XY.append(xy)
        if getattr(s,'keepdbg',False): s.dbg=(C,V,XY,K,z.copy(),d.copy(),zn)
        if len(C)==1: out=C[0]; tr=V[0]
        else:
            u0,u1=K[0][2],K[1][2]; a0=V[0]*u0; a1=V[1]*u1; n=a0+a1; tr=V[0]+V[1]-V[0]*V[1]; b=np.clip(tr/.15,0,1); w0=np.where(n>1e-5,a0/np.maximum(n,1e-5),u0)*b+u0*(1-b); g0,g1=(cv2.log(np.maximum(q,0)+.35) for q in C[:2]) if s.logmix else C[:2]; out=cv2.add(cv2.multiply(g0,cv2.merge([w0]*3).astype(np.float32),dtype=cv2.CV_32F),cv2.multiply(g1,cv2.merge([1-w0]*3).astype(np.float32),dtype=cv2.CV_32F)); out=np.maximum(cv2.exp(out)-.35,0) if s.logmix else out
        bg=None if s.empty is None else s.backdrop(x,M,f,fd,ap,po,gains)
        if bg is not None:   # same light on it as in this frame (the shadow of the thing), then it fills what the thing hid in both keyframes
            st=((d==0)&(tr>.5)).astype(np.float32); q4=lambda a: cv2.GaussianBlur(cv2.resize(a,(s.TW//4,s.TH//4),interpolation=cv2.INTER_AREA),(0,0),9); a=q4(out.mean(2)*st); b=q4(bg.mean(2)*st); r_=cv2.resize(np.clip((a+1e-3)/(b+1e-3),.45,1.6).astype(np.float32),(s.TW,s.TH),interpolation=cv2.INTER_LINEAR); bg=np.ascontiguousarray((bg*r_[...,None]).astype(np.float32))
            s._fast=s.fast(x,s.empty(x)[1],M,f); ring=cv2.dilate(np.isin(d,s._fast).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); u=np.where(d==0,np.maximum(np.clip(1-tr/.35,0,1),ring),0).astype(np.float32)[...,None]; out=(out*(1-u)+bg*u).astype(np.float32); tr=np.maximum(tr,u[...,0])
        out=np.ascontiguousarray(out); tr=np.ascontiguousarray(tr.astype(np.float32)); _L.inpaint(fp(out),fp(tr),fp(z),s.TW,s.TH,40); exact=len(w)==1 and shake is None and zoom==1.0
        if not exact and soft: out=soften(out,z,fd,ap,f)
        pre=np.array(out) if s.clean and mb>0 and s.rawedge else None
        if s.clean: out=np.ascontiguousarray(out); mv=s.moving(); _L.edge_aa(fp(out),u8(d),s.TW,s.TH,u8(mv),len(mv))
        s.trust=tr; s.z=z; s.id=d
        if mb>0: out=s.mblur(out,x,z,d,M,f,mb,bg,pre)
        return (out,z,d,(M,f,fd,ap)) if want else out
    def mend(s,z,d):
        """close hairline cracks between neighbouring strips of the flag cloth"""
        G=[[i+1 for i,n in enumerate(s.ids) if n.split('.')[0].startswith('flagstrip')]]
        if not G[0]: return z,d
        lut=np.zeros(256,np.uint8); lut[G[0]]=1; m=cv2.LUT(d,lut)
        if not m.any(): return z,d
        y0,x0=max(0,np.nonzero(m.any(1))[0][0]-8),max(0,np.nonzero(m.any(0))[0][0]-8); y1,x1=np.nonzero(m.any(1))[0][-1]+9,np.nonzero(m.any(0))[0][-1]+9; q=np.s_[y0:y1,x0:x1]; mm=m[q]; H=np.ones((1,5),np.uint8); c=(cv2.morphologyEx(mm,cv2.MORPH_CLOSE,H)>0)&(mm==0)
        if c.any(): D=cv2.dilate(d[q]*mm,H); Z=cv2.dilate((z[q]*mm).astype(np.float32),H); z=z.copy(); d=d.copy(); z[q]=np.where(c,Z,z[q]); d[q]=np.where(c,D,d[q])
        return z,d
    empty=None   # function of the frame -> (keyframes without the fast things, numbers of those things). keeps print behind a blurred stamp in place
    def fast(s,x,ids,M,f,lim=1.5):
        """which of these things move more than lim px per frame at x"""
        a,b=s.at(max(s.f0,x-.5))[4],s.at(min(s.f1,x+.5))[4]; p=lambda q: (lambda c: np.array([f*c[0]/max(-c[2],1e-3),f*c[1]/max(-c[2],1e-3)]))((q-M[:3,3])@M[:3,:3]); return [i for i in ids if np.linalg.norm(p(a[i][:,3])-p(b[i][:,3]))>lim]
    def backdrop(s,x,M,f,fd,ap,po,gains):
        """the picture at x without the fast thing, from keyframes where it is somewhere else"""
        q=s.empty(x)
        if q is None: return None
        ks,drop=q; tc=camt(M,f,s.TW/2,s.TH/2); A=None
        for kf in ks:
            k=s.key(kf); m=cv2.dilate(np.isin(k['id'],drop).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))); sd=np.where(m>0,0,k['sd']).astype(np.float32); sc=camt(k['M'],k['f'],k['W']/2,k['H']/2); n=len(k['A'])+(len(s.virt()[0]) if s.fine else 0); T=np.tile(np.eye(4)[:3].ravel(),(max(n,256),1)).astype(np.float64); z=np.zeros((s.TH,s.TW),np.float32); d=np.zeros((s.TH,s.TW),np.uint8)
            _L.splat_id(ctypes.byref(sc),k['W'],k['H'],fp(np.ascontiguousarray(sd)),u8(k['id']),u8(k['ramp']),dp(T),ctypes.byref(tc),s.TW,s.TH,fp(z),u8(d)); _L.cracks(fp(z),u8(d),s.TW,s.TH,3); _L.fillfar(fp(z),s.TW,s.TH,60); _L.fillz(fp(z),s.TW,s.TH,60); z[z<=0]=FAR; d[:]=0; zn=np.ascontiguousarray(cv2.erode(z,K5).astype(np.float32)); im=None
            for nm,g in k['g'].items(): G=1.0 if gains is None else gains.get(nm,1.0); im=(g*np.float32(G) if im is None else im+g*np.float32(G))
            c=np.empty((s.TH,s.TW,3),np.float32); v=np.empty((s.TH,s.TW),np.float32); xy=np.empty((s.TH,s.TW,2),np.float32); _L.warp_id(ctypes.byref(sc),k['W'],k['H'],fp(np.ascontiguousarray(im.astype(np.float32))),fp(k['sd']),u8(k['id']),dp(T),ctypes.byref(tc),s.TW,s.TH,fp(z),u8(d),fp(k['near']),fp(zn),cf(fd),cf(ap),fp(c),fp(v),fp(xy),None,n,None,None,None)
            ok=np.clip(v*cv2.remap(1-m.astype(np.float32),xy[...,0]-.5,xy[...,1]-.5,cv2.INTER_LINEAR,borderValue=0)/.3,0,1)
            if A is None: A=c; V=ok
            else: w=V[...,None]; A=A*w+c*(1-w); V=np.maximum(V,ok)
        return np.ascontiguousarray(A.astype(np.float32))
    rawedge=False
    uni=()   # names of small tumbling things that are blurred as a whole, in the direction they travel
    smoothdom=True   # no block edges in the blur of turning things
    # soft borders carry a depth between the thing and what is behind it. turning such a point with the thing would send it far away (thin dotted outlines), so moving things use the nearest depth around
    def owndepth(s,z,d,n=7):
        """depth of moving things without the ramp at their soft borders: nearest depth of the same thing within a few pixels"""
        o=z.astype(np.float32).copy()
        for k in np.unique(d):
            if k==0: continue
            m=d==k; ys=np.nonzero(m.any(1))[0]; xs=np.nonzero(m.any(0))[0]; q=np.s_[max(0,ys[0]-n):ys[-1]+n+1,max(0,xs[0]-n):xs[-1]+n+1]; mm=m[q]; e=cv2.erode(np.where(mm,z[q],1e9).astype(np.float32),np.ones((n,n),np.uint8)); o[q]=np.where(mm,e,o[q])
        return o
    def mblur(s,out,x,z,d,M,f,mb,bg=None,pre=None):
        M0,f0,_,_,p0=s.at(max(s.f0,x-mb/2)); M1,f1,_,_,p1=s.at(min(s.f1,x+mb/2)); Mx,fx_,_,_,po=s.at(x); K=np.linalg.inv(Mx)@M; M0=M0@K; M1=M1@K; f0*=f/fx_; f1*=f/fx_; z=s.owndepth(z,d); yy,xx=np.mgrid[0:s.TH,0:s.TW].astype(np.float32); X=np.stack([(xx+.5-s.TW/2)/f*z,-(yy+.5-s.TH/2)/f*z,-z],-1).reshape(-1,3)@M[:3,:3].T.astype(np.float32)+M[:3,3].astype(np.float32); r=[]
        for Mq,fq,pq in((M0,f0,p0),(M1,f1,p1)):
            Y=X.copy(); dd=d.ravel()
            if s.fine and s.virt()[0]: lt=np.arange(256).astype(np.uint8); lt[len(po):len(po)+len(s.virt()[0])]=s.virt()[0]; dd=lt[dd]
            for k in range(1,len(po)):
                m=dd==k
                if m.any(): T=(h4(pq[k])@np.linalg.inv(h4(po[k]))).astype(np.float32); Y[m]=X[m]@T[:3,:3].T+T[:3,3]
            q=(Y-Mq[:3,3].astype(np.float32))@Mq[:3,:3].astype(np.float32); w=np.maximum(-q[:,2],1e-3); r.append(np.stack([fq*q[:,0]/w,-fq*q[:,1]/w],-1))
        v=(r[1]-r[0]).reshape(s.TH,s.TW,2)
        for k in np.unique(d):
            if 0<k<=len(s.ids) and s.uni and s.ids[k-1].startswith(s.uni): m=d==k; v[m]=np.median(v[m],axis=0)
        m=np.linalg.norm(v,axis=2); v=v*np.minimum(1,110/np.maximum(m,1e-3))[...,None]; m=np.minimum(m,110); mx=float(np.percentile(m,99.9))
        if mx<.7: return out
        B=8; H,W=s.TH//B,s.TW//B; q=v[:H*B,:W*B].reshape(H,B,W,B,2).transpose(0,2,1,3,4).reshape(H,W,B*B,2); a=np.argmax((q**2).sum(-1),2); D=np.take_along_axis(q,a[...,None,None],2)[:,:,0]; n=int(math.ceil(float(m.max())/2/B))+1
        for _ in range(n):
            E=np.pad(D,((1,1),(1,1),(0,0)),mode='edge'); S=[D]+[E[1+dy:H+1+dy,1+dx:W+1+dx] for dy in(-1,0,1) for dx in(-1,0,1) if dy or dx]; S=np.stack(S,2); a=np.argmax((S**2).sum(-1),2); D=np.take_along_axis(S,a[...,None,None],2)[:,:,0]
        dom=np.ascontiguousarray(cv2.resize(cv2.GaussianBlur(D.astype(np.float32),(0,0),1.2) if s.smoothdom else D.astype(np.float32),(s.TW,s.TH),interpolation=cv2.INTER_LINEAR if s.smoothdom else cv2.INTER_NEAREST)); own=np.ascontiguousarray(v.astype(np.float32)); o=np.empty_like(out)
        if pre is not None: w_=np.clip((np.hypot(dom[...,0],dom[...,1])-2)/4,0,1).astype(np.float32)[...,None]; out=(out*(1-w_)+pre*w_).astype(np.float32)
        if bg is not None:   # the softened outline would stay behind as a thin line: fast parts take the clean background right next to the thing
            rg=((d==0)&(cv2.dilate(np.isin(d,s._fast).astype(np.uint8),np.ones((7,7),np.uint8))>0)).astype(np.float32)*np.clip((np.hypot(dom[...,0],dom[...,1])-3)/6,0,1); out=(out*(1-rg[...,None])+bg*rg[...,None]).astype(np.float32)
        _L.vblur2(fp(np.ascontiguousarray(out)),fp(own),fp(dom),s.TW,s.TH,64,fp(o),fp(bg) if bg is not None else None,u8(np.ascontiguousarray(d)) if bg is not None else None); return o
def orth(R3): q,_=np.linalg.qr(R3); q*=np.sign(np.sum(q*R3,0)); return q
