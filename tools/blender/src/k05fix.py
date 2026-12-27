"""k05: the crack is open at its far end, so the bright sky shows through under the grass. Fill those holes with earth."""
import numpy as np, json, glob, cv2, os
rng=np.random.default_rng(4); N=cv2.GaussianBlur(rng.normal(0,1,(1968,1116)).astype(np.float32),(0,0),2.2); N/=N.std(); N2=cv2.GaussianBlur(rng.normal(0,1,(1968,1116)).astype(np.float32),(0,0),7); N2/=N2.std()
for p in sorted(glob.glob('plates/_bak_k05/k*.npz')):
    d=dict(np.load(p)); z=d['depth'].copy(); c=d['g_amb'].astype(np.float32); J=json.loads(str(d['meta'])); M=np.array(J['M']); f=J['f']; H,W=z.shape
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=(xx+.5-W/2)/f; Y=-(yy+.5-H/2)/f; w=(1096-M[1,3])/(M[1,0]*X+M[1,1]*Y-M[1,2]); zz=M[2,3]+w*(M[2,0]*X+M[2,1]*Y-M[2,2])
    m=(z>40000)&(zz<4)&(yy>600); k=np.clip((-zz-6)/38,0,1); base=np.array((.105,.076,.050),np.float32)*(1-k[...,None])**2.2+np.array((.006,.0045,.0035),np.float32); fill=base*np.clip(1+.16*N+.22*N2,.4,1.7)[...,None]
    c[m]=fill[m]; z[m]=np.clip(w,100,4000)[m]
    ring=(cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))>0)&~m; ok=(~ring&~m).astype(np.float32); s=2.0; num=cv2.GaussianBlur(c*ok[...,None],(0,0),s); den=cv2.GaussianBlur(ok,(0,0),s)[...,None]; near=num/np.maximum(den,1e-4); lum=c@np.array((.3,.6,.1),np.float32); ln=near@np.array((.3,.6,.1),np.float32); fix=ring&(lum>ln*1.05)&(yy>820); c[fix]=near[fix]
    d['g_amb']=c.astype(np.float16); d['depth']=z.astype(np.float32); q='plates/kiruna_k05/'+os.path.basename(p); np.savez(q+'.tmp.npz',**d); os.replace(q+'.tmp.npz',q); print(os.path.basename(p),int(m.sum()),int(fix.sum()))
