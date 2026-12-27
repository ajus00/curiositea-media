"""frames of a finished shot side by side. usage: fr.py k10 698,701,703 x0,y0,x1,y1 scale out.jpg [columns] [folder]"""
import sys,cv2,numpy as np
S=dict(k01=0,k02=76,k03=118,k04=223,k05=268,k06=324,k07=412,k08=516,k09=597,k10=668,k11=748,k12=808,k13=864,k14=909,k15=972,k16=1087)
sh,fs,box,sc,out=sys.argv[1:6]; col=int(sys.argv[6]) if len(sys.argv)>6 else 99; d=sys.argv[7] if len(sys.argv)>7 else '/home/claude/work/r2/out'
F=[f for v in fs.split(',') for f in (range(int(v.split('-')[0]),int(v.split('-')[1])+1) if '-' in v else [int(v)])]; x0,y0,x1,y1=[int(v) for v in box.split(',')]; c=cv2.VideoCapture(f'{d}/{sh}.mp4'); I={}; i=0
while True:
    ok,a=c.read()
    if not ok: break
    if i+S[sh] in F: q=a[y0:y1,x0:x1]; q=cv2.resize(q,None,fx=float(sc),fy=float(sc),interpolation=cv2.INTER_AREA if float(sc)<1 else cv2.INTER_CUBIC); cv2.putText(q,str(i+S[sh]),(6,22),0,.6,(0,255,255),2); I[i+S[sh]]=q
    i+=1
I=[I[f] for f in F if f in I]; R=[np.hstack(I[k:k+col]) for k in range(0,len(I),col)]; w=max(r.shape[1] for r in R); R=[np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in R]; o=np.vstack(R); cv2.imwrite(out,o,[1,92]); print(o.shape)
