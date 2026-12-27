"""find short glitches: places where one frame does not fit between its neighbours. uses the text-free copies out/<shot>_g.npy
usage: midcheck.py shot[,shot..] [n per shot] [out.jpg]"""
import sys,cv2,numpy as np
shots=sys.argv[1].split(','); N=int(sys.argv[2]) if len(sys.argv)>2 else 9; o=sys.argv[3] if len(sys.argv)>3 else 'test/mid.jpg'; T=[]
for sh in shots:
    F=np.load(f'out/{sh}_g.npy'); G=[cv2.GaussianBlur(f,(0,0),.8).astype(np.float32) for f in F]; B=12; H,W=G[0].shape
    E=np.array([cv2.resize(np.abs(G[t]-.5*(G[t-1]+G[t+1]))[:H//B*B,:W//B*B],(W//B,H//B),interpolation=cv2.INTER_AREA) for t in range(1,len(G)-1)]); med=np.median(E,0)
    loc=np.stack([np.median(E[max(0,t-4):t+5],0) for t in range(len(E))]); S=E-np.maximum(loc,med)*1.5-.8; R=[]; S2=S.copy()
    for _ in range(N):
        k=np.unravel_index(np.argmax(S2),S2.shape); v=float(S2[k])
        if v<.9: break
        R.append((int(k[0])+1,int(k[2]*B+B//2),int(k[1]*B+B//2),float(E[k]),v)); a,b,d=k; S2[max(0,a-1):a+2,max(0,b-5):b+6,max(0,d-5):d+6]=-9
    print(sh,len(F),'events',[(t,2*x,2*y,round(e,1),round(v,1)) for t,x,y,e,v in R])
    for t,x,y,e,v in R:
        x0,y0=int(np.clip(x-75,0,W-150)),int(np.clip(y-55,0,H-110)); q=np.hstack([F[i][y0:y0+110,x0:x0+150] for i in(t-1,t,t+1)]); q=cv2.resize(q,None,fx=1.7,fy=1.7,interpolation=cv2.INTER_CUBIC); q=np.clip(q.astype(np.float32)*1.25,0,255).astype(np.uint8); cv2.putText(q,f'{sh} f{t} x{2*x} y{2*y} e{e:.0f}',(4,14),0,.45,255,1); T.append(q)
if T:
    while len(T)%3: T.append(np.zeros_like(T[0]))
    cv2.imwrite(o,np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]),[1,90])
