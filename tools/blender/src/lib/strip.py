"""side by side crops of consecutive frames. usage: strip.py shot first f1,f2,.. x0,y0,x1,y1 scale out.jpg [more groups of 'shot first frames box scale']"""
import sys,cv2,numpy as np
def seq(p,a,fr,box,sc):
    c=cv2.VideoCapture(p); L=[]; k=0; want={f-a for f in fr}; m=max(want)
    while k<=m:
        ok,i=c.read()
        if not ok: break
        if k in want: q=i[box[1]:box[3],box[0]:box[2]]; q=cv2.resize(q,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).copy(); cv2.putText(q,str(k+a),(4,14),0,.5,(255,255,255),1); L.append(q)
        k+=1
    return np.hstack(L)
A=sys.argv[1:]; out=A.pop(); R=[]
while A:
    sh,a,fr,box,sc=A[:5]; A=A[5:]; fr=[int(v) for v in fr.split(',')] if '-' not in fr else list(range(int(fr.split('-')[0]),int(fr.split('-')[1])+1)); R.append(seq(f'/home/claude/work/r2/out/{sh}.mp4',int(a),fr,[int(v) for v in box.split(',')],float(sc)))
w=max(r.shape[1] for r in R); cv2.imwrite(out,np.vstack([np.pad(r,((0,4),(0,w-r.shape[1]),(0,0))) for r in R]),[1,91]); print([r.shape for r in R])
