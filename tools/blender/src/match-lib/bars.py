"""Thin straight bars (glass-case edges): taken out of the keyframes, then drawn back as 3D lines with the colour and lens blur they had in the render."""
import numpy as np, cv2, eng
def pr(M,f,cx,cy,X): d=np.asarray(M,float)[:3,:3].T@(np.asarray(X,float)-np.asarray(M,float)[:3,3]); z=-d[2]; return cx+f*d[0]/z,cy-f*d[1]/z,z
def cover(d,w,r):
    r=np.maximum(r,.6); a=np.maximum(0,np.minimum(d+r,w/2)-np.maximum(d-r,-w/2))/(2*r); return np.minimum(a,1)
def field(M,f,cx,cy,W,H,bar,th,fd,ap,pad=26):
    """box of pixels around the bar: slices, distance, place along the bar (3D), depth, width, blur"""
    (x0,y0,z0),(x1,y1,z1)=pr(M,f,cx,cy,bar[0]),pr(M,f,cx,cy,bar[1]); dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy; lo,hi=0.,1.   # clip to the frame
    for p,q,a,b in ((x0,dx,-40,W+40),(y0,dy,-40,H+40)):
        if abs(q)<1e-6:
            if p<a or p>b: return None
            continue
        t0,t1=sorted(((a-p)/q,(b-p)/q)); lo,hi=max(lo,t0),min(hi,t1)
    if hi<=lo: return None
    X=sorted((x0+dx*lo,x0+dx*hi)); Y=sorted((y0+dy*lo,y0+dy*hi)); a,b=max(0,int(X[0]-pad)),min(W,int(X[1]+pad)+1); c,e=max(0,int(Y[0]-pad)),min(H,int(Y[1]+pad)+1)
    if b<=a or e<=c: return None
    yy,xx=np.mgrid[c:e,a:b].astype(np.float32); xx+=.5; yy+=.5; u=np.clip(((xx-x0)*dx+(yy-y0)*dy)/L,0,1); d=np.hypot(xx-x0-u*dx,yy-y0-u*dy); iz=(1-u)/z0+u/z1; s=(u/z1)/iz; z=1/iz
    return (slice(c,e),slice(a,b)),d,s,z,th*f/z,np.abs(iz-1/fd)*ap*f,abs(dx)>abs(dy)
def fill(im,m,axis):
    """interpolate across the masked band along one axis, from a locally averaged neighbour"""
    if axis==1: im=np.swapaxes(im,0,1); m=m.T
    k=(~m).astype(np.float32); K=(1,9); n=cv2.blur(k,K); a=im if im.ndim==3 else im[...,None]; b=np.stack([cv2.blur(a[...,c]*k,K) for c in range(a.shape[2])],-1)/np.maximum(n,1e-4)[...,None]; o=a.copy(); r=np.arange(m.shape[0])
    for x in np.where(m.any(0))[0]:
        q=m[:,x]
        if q.all(): continue
        for c in range(a.shape[2]): o[q,x,c]=np.interp(r[q],r[~q],b[~q,x,c])
    o=o if im.ndim==3 else o[...,0]; return np.swapaxes(o,0,1) if axis==1 else o
class Bars:
    N=80
    def __init__(s,scene,bars,th=.09,gains=None,free=0):
        # the first `free` bars are never hidden by anything
        s.b=bars; s.th=th; s.us=scene.us; s.C=[]   # colour per keyframe, bar, place
        for k,P in zip(scene.kf,[None]*len(scene.kf)):
            fd,ap=k['fd'],k['ap']; cx,cy=k['W']/2,k['H']/2; z=k['depth']; M=[field(k['M'],k['f'],cx,cy,k['W'],k['H'],b,th,fd,ap) for b in bars]; hv=[np.zeros(z.shape,bool),np.zeros(z.shape,bool)]
            for j,q in enumerate(M):
                if q is None: continue
                sl,d,u,zb,w,r,hor=q; hv[0 if hor else 1][sl]|=(d<w/2+r+(4.5 if hor else 11))&((z[sl]>zb*.96)|(j<free))
            old={g:v.copy() for g,v in k['groups'].items()}; iz=(1/z).astype(np.float32)
            for ax in (1,0):   # posts first, so that the top bar is filled from clean pixels
                m=hv[ax]
                if not m.any(): continue
                ys,xs=np.where(m); sl=(slice(max(0,ys.min()-30),min(z.shape[0],ys.max()+31)),slice(max(0,xs.min()-30),min(z.shape[1],xs.max()+31)))
                for g in k['groups']: k['groups'][g][sl]=fill(k['groups'][g][sl],m[sl],ax)
                iz[sl]=fill(iz[sl],m[sl],ax)
            for X in {tuple(e) for q in bars[:free] for e in q}:   # where two edges meet, each was filled from pixels next to the other one: do that spot again from above and below
                px,py,pz=pr(k['M'],k['f'],cx,cy,X)
                if not(-20<px<z.shape[1]+20 and 60<py<z.shape[0]-60): continue
                x0,x1,y0,y1=int(max(0,px-44)),int(min(z.shape[1],px+75)),int(py-34),int(py+35)
                if x1-x0<8: continue
                sl=(slice(y0-24,y1+24),slice(x0,x1)); m=np.zeros((y1-y0+48,x1-x0),bool); m[24:-24]=True; e=np.arange(x0,x1); w=np.minimum(np.clip((e-x0)/16,0,1) if x0>0 else 1,np.clip((x1-1-e)/16,0,1) if x1<z.shape[1] else 1)[None,:].astype(np.float32)
                for g in k['groups']: o=k['groups'][g][sl]; k['groups'][g][sl]=o+(fill(o,m,0)-o)*w[...,None]
                iz[sl]=fill(iz[sl],m,0)
            k['depth']=np.ascontiguousarray((1/iz).astype(np.float32)); k.pop('near',None); C=[]
            for j,q in enumerate(M):
                c=np.zeros((s.N,3)); n=np.zeros(s.N)
                if q is not None:
                    sl,d,u,zb,w,r,hor=q; a=cover(d,w,r); ok=(d<1.0)&((z[sl]>zb*.96)|(j<free)); i=np.clip((u*s.N).astype(int),0,s.N-1)[ok]; v=sum(old[g][sl][ok]*(gains or {}).get(g,1.) for g in old); bg=sum(k['groups'][g][sl][ok]*(gains or {}).get(g,1.) for g in old); aa=a[ok][:,None]; col=np.maximum(0,(v-(1-aa)*bg)/np.maximum(aa,.15)); 
                    for ch in range(3): c[:,ch]=np.bincount(i,col[:,ch],s.N)
                    n=np.bincount(i,minlength=s.N).astype(float)
                C.append((c,n))
            s.C.append(C)
        out=[]
        for j in range(len(bars)):   # fill places that no keyframe shows from the neighbours, then smooth
            c=np.stack([q[j][0] for q in s.C]); n=np.stack([q[j][1] for q in s.C]); g=lambda a,sg: cv2.GaussianBlur(a.astype(np.float32),(0,0),sigmaX=sg,sigmaY=.01,borderType=cv2.BORDER_CONSTANT)
            num=sum(np.stack([g(c[...,ch],sg) for ch in range(3)],-1)*wt for sg,wt in((1.5,1),(8,.02),(40,.0005))); den=sum(g(n,sg)*wt for sg,wt in((1.5,1),(8,.02),(40,.0005))); al=c.sum((0,1))/max(n.sum(),1); out.append(np.where(den[...,None]>1e-6,num/np.maximum(den,1e-6)[...,None],al))
        s.c=out
    def draw(s,x,z,M,f,fd,ap,u):
        i=max(0,min(len(s.us)-2,int(np.searchsorted(s.us,u,side='right')-1))); a=np.clip((u-s.us[i])/(s.us[i+1]-s.us[i]),0,1); H,W=x.shape[:2]
        for j,b in enumerate(s.b):
            q=field(M,f,W/2,H/2,W,H,b,s.th,fd,ap)
            if q is None: continue
            sl,d,p,zb,w,r,hor=q; C=s.c[j][i]*(1-a)+s.c[j][i+1]*a; al=cover(d,w,r)*np.clip((z[sl]/zb-.93)/.04,0,1); k=np.clip(p*s.N-.5,0,s.N-1.001); i0=k.astype(int); fr=(k-i0)[...,None]; col=C[i0]*(1-fr)+C[i0+1]*fr; x[sl]=x[sl]*(1-al[...,None])+(col*al[...,None]).astype(np.float32)
