"""gold-leaf ornaments drawn in code (own designs)"""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
def stroke(im,P,w0,w1=None,wm=None):
    n=len(P)
    for i,(x,y) in enumerate(P):
        u=i/(n-1); w=(w0+(w1-w0)*u) if wm is None else (w0*(1-u)**2+2*wm*u*(1-u)*1.6+w1*u*u); cv2.circle(im,(int(x*16),int(y*16)),int(max(.4,w)*16),255,-1,cv2.LINE_AA,4)
def spiral(im,x,y,r,a,turns=1.5,dirn=1,w=6,leaf=True,s=1):
    n=int(260*turns); P=[]
    for i in range(n+1): u=i/n; rr=r*(1-u)**.85+r*.06; t=a+dirn*2*math.pi*turns*u; P.append((x+rr*math.cos(t),y+rr*math.sin(t)))
    stroke(im,P,w,w*.35); cv2.circle(im,(int(P[-1][0]),int(P[-1][1])),int(w*1.25),255,-1,cv2.LINE_AA)
    if leaf:
        for u in (.06,.17,.29):
            i=int(u*n); px,py=P[i]; q=P[i+3]; t=math.atan2(q[1]-py,q[0]-px)-dirn*.9; L=r*(.62-u*.8); lf(im,px,py,t,L,w*1.5)
    return P[0]
def lf(im,x,y,t,L,w):
    P=[]; 
    for i in range(61): u=i/60; b=.35*math.sin(u*math.pi)*L*.4; P.append((x+u*L*math.cos(t)-b*math.sin(t),y+u*L*math.sin(t)+b*math.cos(t)))
    n=len(P)
    for i,(a,b) in enumerate(P): u=i/(n-1); cv2.circle(im,(int(a*16),int(b*16)),int(max(.5,w*math.sin(math.pi*min(1,u*1.02))**.8)*16),255,-1,cv2.LINE_AA,4)
def arc(im,x0,y0,x1,y1,b,w):
    P=[]; 
    for i in range(161): u=i/160; h=4*b*u*(1-u); dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); P.append((x0+dx*u-dy/L*h,y0+dy*u+dx/L*h))
    stroke(im,P,w,w)
def scrollband(W,H,txt=None,m=1):
    im=np.zeros((H,W),np.uint8); cx,cy=W/2,H/2; k=H/400
    tw=0
    if txt:
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',int(150*k)); p=Image.new('L',(W,H)); d=ImageDraw.Draw(p); b=d.textbbox((0,0),txt,font=f); tw=b[2]-b[0]; d.text((cx-tw/2-b[0],cy-(b[3]+b[1])/2),txt,font=f,fill=255); im=np.maximum(im,np.array(p)); tw=tw/2+60*k
    for s in (-1,1):
        x=cx+s*(tw+110*k); a=math.pi if s>0 else 0
        spiral(im,x,cy-52*k,96*k,a+.4*s,1.6,s,9*k); spiral(im,x+s*170*k,cy+40*k,88*k,a-.5*s,1.5,-s,8*k); spiral(im,x+s*325*k,cy-34*k,70*k,a+.4*s,1.4,s,7*k); spiral(im,x+s*450*k,cy+22*k,50*k,a-.4*s,1.3,-s,6*k)
        arc(im,x-s*60*k,cy+70*k,x+s*560*k,cy+6*k,-34*k*s,5*k); arc(im,x-s*40*k,cy-120*k,x+s*560*k,cy-4*k,-46*k*s*-1,4*k)
        for i in range(7): lf(im,x+s*(80+i*70)*k,cy+(-1)**i*88*k*(1-i*.1),(-1)**i*-.9*s+(0 if s>0 else math.pi),46*k*(1-i*.07),8*k)
        for i in range(5): cv2.circle(im,(int(x+s*(585+i*26)*k),int(cy)),int((8-i*1.2)*k),255,-1,cv2.LINE_AA)
    return im
def border(W,H,r,m,w,corner=True):
    im=np.zeros((H,W),np.uint8)
    for d,ww in((m,w),(m+w*3.2,w*.45)):
        P=[]; R=r
        for (cx,cy,a0) in ((W-d-R,H-d-R,0),(d+R,H-d-R,math.pi/2),(d+R,d+R,math.pi),(W-d-R,d+R,1.5*math.pi)):
            P+=[(cx+R*math.cos(a0+i*math.pi/40),cy+R*math.sin(a0+i*math.pi/40)) for i in range(21)]
        P.append(P[0]); cv2.polylines(im,[(np.array(P)*16).astype(np.int32)],False,255,max(1,int(ww)),cv2.LINE_AA,4)
    if corner:
        for sx in(-1,1):
            for sy in(-1,1): x=W/2+sx*(W/2-m-w*3.2-70); y=H/2+sy*(H/2-m-w*3.2-70); spiral(im,x,y,58,math.pi*.25+(0 if sx>0 else math.pi/2),1.4,sx*sy,6); lf(im,x-sx*60,y+sy*20,0 if sx<0 else math.pi,90,9); lf(im,x+sx*20,y-sy*60,-sy*math.pi/2,90,9)
    return im
if __name__=='__main__':
    T='/home/claude/work/r2/tex/'; a=scrollband(2200,480,'1872'); cv2.imwrite(T+'dec_arm.png',a); b=np.maximum(border(2200,1000,80,34,9),0); c=scrollband(1500,360); y=int(1000*.76-180); b[y:y+360,350:1850]=np.maximum(b[y:y+360,350:1850],c); cv2.imwrite(T+'dec_bed.png',b)
    p=np.zeros((900,900),np.uint8); 
    for i in range(6): t=i*math.pi/3; spiral(p,450+190*math.cos(t),450+190*math.sin(t),110,t+1.2,1.5,1,10)
    for i in range(12): lf(p,450+330*math.cos(i*math.pi/6),450+330*math.sin(i*math.pi/6),i*math.pi/6,70,13)
    cv2.circle(p,(450,450),60,255,8,cv2.LINE_AA); cv2.circle(p,(450,450),425,255,10,cv2.LINE_AA); cv2.imwrite(T+'dec_round.png',p); cv2.imwrite('/home/claude/work/r2/test/dec.jpg',np.vstack([cv2.resize(a,(1100,240)),cv2.resize(b,(1100,500))]))
