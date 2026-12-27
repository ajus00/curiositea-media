"""temporal check: full-size crops around the largest frame-to-frame error after motion compensation. usage: tcheck.py clip.mp4 out.jpg"""
import sys,cv2,numpy as np
cap=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
g=[cv2.cvtColor(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32) for f in F]; R=[]
for i in range(1,len(g)-1):   # a frame that differs from the mean of its neighbours = flicker / pop
    d=np.abs(g[i]-(g[i-1]+g[i+1])/2); R.append((d.mean(),np.percentile(d,99.7),i))
print('frames',len(F),'mean second difference %.2f'%np.mean([r[0] for r in R]),'worst',[(r[2],round(r[0],2),round(float(r[1]),1)) for r in sorted(R,reverse=True)[:6]])
n=min(8,len(F)); idx=[int(i*(len(F)-1)/(n-1)) for i in range(n)]; cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(F[i],(324,576),interpolation=cv2.INTER_AREA) for i in idx]),[1,90])
