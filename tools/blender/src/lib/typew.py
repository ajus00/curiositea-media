from kit import *
from gun import sup
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SER='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
def keytex():
    L=['234567890+´','QWERTYUIOPÅ','ASDFGHJKLÖÄ','ZXCVBNM,.?!']; S=256; im=Image.new('RGB',(S*11,S*4),(226,214,186)); d=ImageDraw.Draw(im); f=ImageFont.truetype(SER,150)
    rng=np.random.default_rng(3); a=np.array(im).astype(np.float32); n=cv2.GaussianBlur(rng.normal(0,1,(S*4,S*11)).astype(np.float32),(0,0),22); a+=n[...,None]*90; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for r,row in enumerate(L):
        for c,ch in enumerate(row):
            b=d.textbbox((0,0),ch,font=f); cx,cy=S*c+S/2,S*r+S/2; d.text((cx-(b[0]+b[2])/2,cy-(b[1]+b[3])/2),ch,font=f,fill=(26,22,20)); d.ellipse((cx-104,cy-104,cx+104,cy+104),outline=(40,34,30),width=5)
    im.save(TX+'keys.png')
def papertex(lines,out,W=1500,H=1900,size=58,top=700,fnt='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'):
    rng=np.random.default_rng(5); n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)*3+cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),60)*160; a=np.ones((H,W,3),np.float32)*np.array([238,229,206]); a+=n[...,None]; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); f=ImageFont.truetype(fnt,size); ink=Image.new('L',(W,H),0); d=ImageDraw.Draw(ink)
    for i,l in enumerate(lines):
        x=170
        for ch in l: d.text((x+rng.normal(0,.9),top+i*size*1.75+rng.normal(0,1.5)),ch,font=f,fill=int(rng.uniform(175,245))); x+=size*.66
    k=np.array(ink.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)/255; k*=np.clip(1+cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),3)*3.0,.45,1); a=np.array(im).astype(np.float32); a=a*(1-k[...,None])+np.array([24,22,30])*k[...,None]; Image.fromarray(a.astype(np.uint8)).save(TX+out)
def typewriter(paper='tpaper.png'):
    """keyboard towards -Y. returns parent, keys dict[(row,col)] -> (key object, rest z), bars list (pivot empties)"""
    P=empty('TYPE'); blk=paint('tyblk',(.0075,.0075,.0085),.13,.75,.05,.12); ni=chrome('tyni',rough=.15,color=(.68,.66,.62),stain=(.32,.24,.15),stain_amt=.03); st=dsteel('tyst',rough=.34,color=(.26,.26,.265)); rub=rubber('tyrub',(.014,.014,.014),.42,dust=.05); O=[]; A=O.append
    keyt=imgmat('tykeys',TX+'keys.png',.42,coat=1.0); keyt.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.01; gl=glass('tygl',(1,1,1),0,1.5)
    # frame
    side=sm([(-15,0,1),(15.5,0,1),(16.0,4),(15.6,12.2),(12,13.6),(3.5,13.2),(-1.5,9.6),(-6,6.0),(-13.5,3.6),(-15.6,2.4)],9)
    for s in(-1,1): A(plate('side',side,1.6,.5,blk,plane='YZ',loc=(s*15.0,0,0),deg=50)); A(plate('sideg',side,.08,.03,brass('tybr'),holes=[[(y*.985+.0,z*.965+.12) for y,z in side]],plane='YZ',loc=(s*15.84,0,.05))) if False else None
    A(box('front',(30,1.6,3.0),(0,-14.6,1.7),blk,.55,4)); A(box('floor',(29,30,.8),(0,0,.4),blk,.2)); A(box('back',(30,1.4,11.4),(0,14.6,6.2),blk,.5)); A(box('shelf',(30,2.4,1.0),(0,2.2,11.2),blk,.35,3))
    for i,(x,w) in enumerate(((0,17),)): A(cyl('space',.62,w,(x,-13.9,4.2),'X',woodm('tysp','oak',(.30,.17,.10),(.5,1,1),(.1,.3,.3),coat=.6,bump=.008),.25,32)); [A(tube('spa',[(s*7.6,-13.6,4.1),(s*7.6,-11,3.2),(s*7.6,-6,2.4)],.18,ni)) for s in(-1,1)]
    # keys
    K={}; cap=turn('cap',[(0,.20),(.58,.20),(.62,.24),(.70,.26),(.76,.20),(.78,.05),(.74,-.10),(.5,-.20),(.22,-.28),(.16,-.6),(0,-.6)],mat=ni,seg=36); 
    for r in range(4):
        for c in range(11):
            x=(c-5)*2.42+(.0,.55,.95,1.5)[r]-.75; y=-11.6+(3-r)*2.35; z=5.0+(3-r)*1.35; k=empty(f'KEY{r}_{c}',(x,y,z),P); q=dup(cap,(0,0,0),parent=k); q.rotation_euler=(.10,0,0)
            n=28; V=[(0,0,.262)]+[(.60*q*math.cos(2*pi*i/n),.60*q*math.sin(2*pi*i/n),.262-.040*q*q) for q in(.55,1) for i in range(n)]; F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]; uv=[]
            for f in F:
                for v in f: uv.append(((c+.5+V[v][0]/.60*.415)/11,1-(r+.5-V[v][1]/.60*.415)/4))
            fc=mesh_obj('kface',V,F,keyt,True,uv); fc.parent=k; fc.rotation_euler=(.10,0,0)
            s=tube('stem',[(0,0,-.4),(0,.05,-1.4),(0,1.0,-2.6),(0,4.5,-3.0-(3-r)*.9)],.13,st,smooth_n=4,res=3); s.parent=k; K[(r,c)]=(k,z)
    cap.location=(0,0,-900); cap.hide_render=True
    # type basket: bars resting in a half ring, heads together near the front of the platen when they swing
    R=8.4; cy,cz=5.4,8.6; A(sweep('seg',[(R*.62*math.cos(a),cy-2.6-R*.36*math.sin(a),cz-2.0-.5*math.sin(a)) for a in np.linspace(-.12,pi+.12,60)],[(a*1.25,b*.55) for a,b in sup(20,4)],ni,up=(0,0,1),deg=50)); B=[]
    bar_=plate('tbar',sm([(0,-.20,1),(5.9,-.13,1),(6.0,.16,1),(3,.22),(0,.22,1)],4),.16,.03,st); slug=box('slug',(.30,.44,.95),(6.05,0,.18),ni,.05); proto=join([bar_,slug],'tbarp')
    for i in range(40):
        a=pi*(i+.5)/40; px,py,pz=R*.60*math.cos(a),cy-2.6-R*.34*math.sin(a),cz-1.6-.5*math.sin(a); e=empty(f'TB{i}',(px,py,pz),P); out=Vector((math.cos(a)*1.0,-math.sin(a)*.80,-.16)); q=dup(proto,(0,0,0),parent=e); q.rotation_mode='QUATERNION'; q.rotation_quaternion=out.to_track_quat('X','Z'); B.append((e,q,out))
    proto.location=(0,0,-900); proto.hide_render=True
    # ribbon spools, ribbon, vibrator
    for s in(-1,1):
        A(cyl('spb',3.0,.5,(s*10.6,2.6,12.1),'Z',blk,.2,64)); A(cyl('sp',2.55,1.3,(s*10.6,2.6,12.95),'Z',rubber('ink',(.012,.010,.022),.5,dust=.02),.1,64)); A(turn('spt',[(0,.62),(.7,.62),(.9,.35),(2.6,.22),(2.95,.12),(2.95,0),(0,0)],(s*10.6,2.6,13.6),mat=ni,seg=64,deg=30)); A(cyl('spk',.5,.9,(s*10.6,2.6,14.4),'Z',ni,.15,24))
    A(sweep('ribbon',[(-8.4,3.6,12.9),(-5,5.8,12.9),(-1.6,7.35,13.1),(1.6,7.35,13.1),(5,5.8,12.9),(8.4,3.6,12.9)],[(-.02,-.62),(.02,-.62),(.02,.62),(-.02,.62)],rubber('ink2',(.012,.010,.022),.6,dust=.02),deg=20))
    A(box('guide',(1.9,.12,2.0),(0,7.6,13.1),ni,.05)) if False else None
    for s in(-1,1): A(box('vib',(.18,.3,2.2),(s*1.15,7.5,13.0),ni,.05))
    # carriage and platen
    py,pz=10.2,14.6; A(cyl('platen',2.05,27.6,(0,py,pz),'X',rub,.15,72)); 
    for s in(-1,1): A(cyl('plk',1.95,1.3,(s*17.0,py,pz),'X',rub,.35,48)); A(cyl('pla',.5,3.2,(s*15.2,py,pz),'X',ni,.1,24)); A(plate('cend',sm([(7.6,11.2,1),(13.2,11.2,1),(13.2,15),(11.8,17.2),(9.2,17.0),(7.8,14.6)],8),.6,.2,blk,plane='YZ',loc=(s*14.2,0,0)))
    A(box('crail',(31,1.0,.9),(0,13.4,12.2),ni,.2)); A(box('crail2',(31,.8,.7),(0,8.6,11.6),ni,.2)); A(cyl('bail',.16,27,(0,8.0,16.3),'X',ni,.05,16)); 
    for x in(-7.5,7.5): A(cyl('broll',.42,1.6,(x,8.0,16.3),'X',rub,.12,28))
    for s in(-1,1): A(tube('baila',[(s*13.4,8.0,16.3),(s*13.4,9.4,16.2),(s*13.6,11.6,14.8)],.16,ni))
    A(tube('lever',[(-14.6,9.6,16.6),(-16.4,8.2,17.6),(-18.0,5.6,18.0),(-18.6,3.6,17.7)],.28,ni,radii=[1,1,1.1,1.7]))
    # paper: up from behind, around the platen front, standing up
    pp=[]; r=2.09
    for a in np.linspace(-pi*.60,pi*.42,30): pp.append((py-r*math.cos(a),pz+r*math.sin(a)))
    a=pi*.42; tx,tz=math.sin(a),math.cos(a); x0,z0=pp[-1]
    for i in range(1,40): q=i*.45; pp.append((x0+tx*q*.62+.0016*q*q,z0+max(.05,tz)*q*.4+q*.86))
    W_=20.5; L=[0]
    for i in range(1,len(pp)): L.append(L[-1]+math.dist(pp[i],pp[i-1]))
    V=[];F=[];uv=[]; nx=14; T_=L[-1]
    for (y,z),l in zip(pp,L):
        for i in range(nx+1): u=i/nx; V.append(((u-.5)*W_,y+.12*math.sin(u*pi)*max(0,(l-8)/12)**1.5,z)); 
    for j in range(len(pp)-1):
        for i in range(nx): k=j*(nx+1)+i; F.append((k,k+1,k+nx+2,k+nx+1)); uv+=[(i/nx,L[j]/T_),((i+1)/nx,L[j]/T_),((i+1)/nx,L[j+1]/T_),(i/nx,L[j+1]/T_)]
    pm=imgmat('typaper',TX+paper,.78); o=mesh_obj('paper',V,F,pm,True,uv); A(o)
    A(box('plateg',(8.6,.1,1.5),(0,-15.42,2.0),brass('tybr2',rough=.25),.04))
    for o in O:
        if o: o.parent=P
    return P,K,B,T_
if __name__=='__main__':
    keytex(); papertex(['','1689  rifles','1872  sewing machines','then  stoves','1895  typewriters','189'],'tpaper.png',top=690)
    fresh(); hdri('pm_workshop',.45,.9,cam=('workshop_soft',.22,.9)); P,K,B,_=typewriter()
    box('table',(260,160,4),(0,30,-2),woodm('bench','oak',(.55,.42,.32),(.5,.95,.7),(.022,.022,.022),coat=.2),.2)
    softbox('key',(-55,-20,60),(0,0,8),26,26000,(1,.87,.72)); softbox('rim',(40,48,55),(0,0,10),30,52000,(.70,.82,1)); softbox('top',(6,-30,60),(0,-6,6),20,9000,(1,.96,.9))
    look(R2+'test/ty1.jpg',(26,-48,40),(0,1,9),46,scale=.40,spp=20,W=1200,H=1100); look(R2+'test/ty2.jpg',(9,-27,24),(.5,1,9.6),40,focus=(0,-3,8),ap=.12,scale=.36,spp=24)
