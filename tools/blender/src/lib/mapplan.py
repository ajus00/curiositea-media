"""plans the flights of the little houses on the map (k06): lift, fly round the church, set down on their own plot. no two boxes may touch at any time.
writes tex/mapplan.json. all positions in map pixels (3000x2400), sizes in scene units (10 px = 1 unit)"""
import numpy as np, math, json, sys
pi=math.pi; X=lambda px:(px/3000-.5)*300; Y=lambda py:(.5-py/2400)*240
COLS=(1700,1895,2105,2300); ROWS=((778,0),(962,1),(1120,0),(1304,1),(1463,0),(1647,1)); SLOT=[(x,y,s) for y,s in ROWS for x in COLS]
START=[(x,y,s) for y,s in((640,0),(820,1)) for x in(520,722,942,1144)]+[(x,y,s) for (y,s) in((1040,0),(1210,1),(1385,0)) for x in(474,676)]+[(x,y,s) for y,s in((1560,0),(1742,1)) for x in(520,722,942,1144)]
CH=(1010,1210); RC=((0,25.7),(4,23.1),(8,18.8),(14,18.5),(16,11.7),(24,9.6),(28,7.9),(34,7.0),(37.2,.5),(38,0),(99,0)); rc=lambda z: np.interp(z,[a for a,b in RC],[b for a,b in RC])
FR=88; DUR=.95; T=np.arange(0,FR,2)/30.
ss=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def pose(u,a,b,c,H):
    """u 0..1 -> x,y,z of the house. lift first, then travel, then set down"""
    u=np.clip(u,0,1); v=ss((u-.09)/.82); z=H*ss(u/.27)*ss((1-u)/.27); x=(1-v)**2*a[0]+2*(1-v)*v*c[0]+v*v*b[0]; y=(1-v)**2*a[1]+2*(1-v)*v*c[1]+v*v*b[1]; return x,y,z,v
def control(a,b,H,hw,hd):
    C=np.array([X(CH[0]),Y(CH[1])]); U=np.linspace(0,1,80); m=(a+b)/2; sg=1 if (a[1]+(b[1]-a[1])*np.clip((C[0]-a[0])/(b[0]-a[0]),0,1))>C[1] else -1
    for s in(sg,-sg):
        for K in range(0,130,4):
            c=m if K==0 else np.array([C[0]*.65+m[0]*.35,C[1]+s*K]); x,y,z,v=pose(U,a,b,c,H); d=np.hypot(np.maximum(abs(x-C[0])-hw,0),np.maximum(abs(y-C[1])-hd,0)); g=d-rc(z)
            if (g[v>0.004]>.8).all(): return c,K
    return None,999
def main(seed=0,it=60000):
    r=np.random.default_rng(seed); w=np.load('/home/claude/work/r2/tex/houses.npy') # per prototype: half width, back, front, height (unscaled)
    n=len(START); proto=np.array([(i*5+2)%len(w) for i in range(n)]); r.shuffle(proto); sc=.145*r.uniform(.95,1.05,n); rz=r.normal(0,.035,n); A=[np.array([X(x),Y(y)]) for x,y,_ in START]; B=[np.array([X(x),Y(y)]) for x,y,_ in SLOT]
    HW=w[proto,0]*sc+.6; HB=w[proto,1]*sc+.35; HF=w[proto,2]*sc+.35; HH=w[proto,3]*sc+.6
    cls=[s for *_,s in START]; s0=[j for j in range(24) if SLOT[j][2]==0]; s1=[j for j in range(24) if SLOT[j][2]==1]; r.shuffle(s0); r.shuffle(s1); as_=[]; 
    for c in cls: as_.append((s0 if c==0 else s1).pop())
    free=s0+s1; order=list(np.argsort([-SLOT[j][0]+r.normal(0,150) for j in as_])); rank=[0]*n
    for k,i in enumerate(order): rank[i]=k
    Hs=[24.0]*n; HL=(21.,26.,31.); cache={}
    def ctl(i,j,H):
        k=(i,j,H)
        if k not in cache: cache[k]=control(A[i],B[j],H,HW[i]+1.0,max(HB[i],HF[i])+1.0)
        return cache[k]
    t0=lambda k: .08+k*(1.62/(n-1))
    def track(i):
        c,K=ctl(i,as_[i],Hs[i])
        if c is None: return None
        x,y,z,v=pose((T-t0(rank[i]))/DUR,A[i],B[as_[i]],c,Hs[i]); g=1.7*np.sin(np.pi*v)**.5; up=HB[i] if cls[i]==0 else HF[i]; dn=HF[i] if cls[i]==0 else HB[i]
        return np.stack([x-HW[i]-g,x+HW[i]+g,y-dn-g,y+up+g,z,z+HH[i]])
    def pen(P,Q):
        ox=np.minimum(P[1],Q[1])-np.maximum(P[0],Q[0]); oy=np.minimum(P[3],Q[3])-np.maximum(P[2],Q[2]); oz=np.minimum(P[5],Q[5])-np.maximum(P[4],Q[4]); m=np.minimum(np.minimum(ox,oy),oz); return np.maximum(m,0).sum(-1)
    TR=[track(i) for i in range(n)]
    def cost_i(i,ex=()):
        if TR[i] is None: return 1e4
        o=[k for k in range(n) if k!=i and k not in ex and TR[k] is not None]; return float(pen(TR[i][:,None],np.stack([TR[k] for k in o],1)).sum())+.02*ctl(i,as_[i],Hs[i])[1]+.05*(Hs[i]-21)
    def total(): return sum(cost_i(i) for i in range(n))
    cur=total(); best=(cur,None); T0=6.0
    for q in range(it):
        te=T0*(1-q/it)**2+.02; m=r.random(); i=int(r.integers(n)); bak=(list(as_),list(rank),list(Hs),list(free)); ch=[i]
        if m<.35:   # swap departure times
            j=int(r.integers(n)); 
            if i==j: continue
            rank[i],rank[j]=rank[j],rank[i]; ch=[i,j]
        elif m<.75:  # swap plots
            J=[k for k in range(n) if k!=i and cls[k]==cls[i]]; j=J[int(r.integers(len(J)))]; as_[i],as_[j]=as_[j],as_[i]; ch=[i,j]
        elif m<.83:
            F=[k for k in range(len(free)) if SLOT[free[k]][2]==cls[i]]
            if not F: continue
            k=F[int(r.integers(len(F)))]; as_[i],free[k]=free[k],as_[i]
        else: Hs[i]=HL[int(r.integers(3))]
        tb=[TR[k] for k in ch]; a=cost_i(ch[0])+(cost_i(ch[1],(ch[0],)) if len(ch)>1 else 0)
        for k in ch: TR[k]=track(k)
        b=cost_i(ch[0])+(cost_i(ch[1],(ch[0],)) if len(ch)>1 else 0)
        if b<=a or r.random()<math.exp(-(b-a)/te): cur+=b-a
        else:
            as_[:],rank[:],Hs[:],free[:]=bak
            for k,v in zip(ch,tb): TR[k]=v
        if q%2000==0 or q==it-1:
            cur=sum(cost_i(i) for i in range(n)); ov=sum(float(pen(TR[i][:,None],np.stack([TR[k] for k in range(i+1,n)],1)).sum()) for i in range(n-1)); 
            if q%10000==0 or q==it-1: print(seed,q,round(cur,1),'overlap',round(ov,2),flush=True)
            if (round(ov,3),cur)<(round(best[0],3),best[3] if len(best)>3 else 1e9): best=(ov,[dict(i=int(proto[i]),sc=float(sc[i]),rz=float(rz[i]+(pi if cls[i] else 0)),a=A[i].tolist(),b=B[as_[i]].tolist(),c=ctl(i,as_[i],Hs[i])[0].tolist(),H=Hs[i],t0=float(t0(rank[i])),K=int(ctl(i,as_[i],Hs[i])[1])) for i in range(n)],[list(SLOT[k]) for k in free],cur)
    return best
if __name__=='__main__':
    R=[]
    for sd in range(int(sys.argv[1]),int(sys.argv[2])):
        b=main(sd,int(sys.argv[3])); R.append(b); print('seed',sd,'best overlap',b[0],'cost',round(b[3],2),flush=True)
        if (b[0],b[3])==min((q[0],q[3]) for q in R): json.dump(dict(overlap=b[0],houses=b[1],empty=b[2],dur=DUR),open('/home/claude/work/r2/tex/mapplan.json','w'))
