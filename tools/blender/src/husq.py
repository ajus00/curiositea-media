from sets import *
import saw, gun, sew, typew, stove, bike, garden, orn
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SER='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
F_=lambda s: int(round(s*30))
# ---------------------------------------------------------------- 1 the saw, running
def s01():
    hdri('interior_soft',.42,.9,cam=('interior_soft',.02,.9)); workshop(175,winx=96,winz=96,wp=2.6,wash=((-40,74),70000)); bokeh([(-46,120,62),(-30,146,88),(34,138,84),(2,150,70),(52,120,60),(-66,138,96)],2.0,(1,.50,.18),30); bench(0,(420,190,7),(0,40),(.50,.36,.25),val=.70,sc=.030,rot=pi/2); shavings(420,(8,-10),46,seed=3)
    P=empty('RIG'); S,upd,_=saw.modern(); S.parent=P; S.rotation_euler=(0,0,math.radians(-47)); S.location=(-9,8,.1); 
    for o in allkids(S):
        if o.name.startswith('lk_'): o.hide_render=True
    B=[o for o in allkids(S) if o.name.startswith('BAR')][0]; running_chain(B,41,3.75,0)
    fl=Flag((-20,46,0),2.75,-.12,0)
    softbox('key',(-62,-34,62),(0,0,10),24,78000,(1,.80,.58)); softbox('rim',(64,58,58),(0,4,12),24,96000,(.50,.73,1)); softbox('strip',(34,-70,30),(4,0,8),7,8000,(1,.95,.9),70); spot('flagl',(-60,-10,90),(-10,46,36),60000,(1,.93,.82),30,.6,6)
    def anim(t): S.location=(-9+.05*math.sin(t*71),8+.04*math.sin(t*83+1),.1+.05*abs(math.sin(t*97))); S.rotation_euler=(.0025*math.sin(t*88),.003*math.sin(t*76+2),math.radians(-47)); fl.set(t*5.2)
    return dict(cam=move(dict(pos=(12,-128,46),tgt=(1,0,21.5),lens=46.5,focus=(10,-16,8),ap=.36,roll=.0),dict(pos=(26,-110,36),tgt=(3.5,-2,20.5),lens=46.5,focus=(11,-17,7),ap=.36,roll=-.012)),anim=anim,ids=[S]+fl.ids,exp=1.0,spp=40,trans=4,anchors=dict(saw=(0,0,20)))
# ---------------------------------------------------------------- 2 the flintlock fires
SNAP=F_(3.02)
def s02():
    hdri('interior_soft',.30,2.2,cam=('interior_soft',.015,.9)); workshop(150,winx=92,winz=70,wp=2.0,lamps=False,wash=((-6,34),36000)); bokeh([(-20,96,44),(-6,112,60),(16,100,40),(30,118,66),(-34,118,66),(5,126,82),(22,120,90)],1.9,(1,.48,.16),26); bench(0,(420,190,7),(0,40),(.42,.29,.20),val=.6,sc=.030,rot=pi/2)
    G,K,Z=gun.musket(); G.location=(-1,0,12.5); G.rotation_euler=(0,0,.10)
    for x in(-34,26,66): 
        q=box('rest',(3.2,9,8.6),(x,0,4.3),woodm('restw','oak',(.45,.30,.20),(.5,1,.8),(.05,.1,.1),coat=.2),.5); q.rotation_euler=(0,0,.10); q.location=(x*math.cos(.10),x*math.sin(.10),4.3)
    softbox('key',(-26,-44,48),(0,0,13),16,17500,(1,.80,.58)); softbox('rim',(34,36,42),(0,0,14),20,42000,(.55,.75,1)); softbox('strip',(26,-46,8),(2,0,13),4,2600,(1,.93,.85),50)
    fire=light_point('flash',(5.2,-6.5,17),1.4,0,(1,.55,.20),'flash')
    def anim(t):
        f=t*30+60-SNAP; H=gun.HALF+.10; a=0 if f<0 else min(1,(f/2.2)**1.6); K.rotation_euler=(0,-(H*(1-a)-.16*a),0); z=0 if f<.9 else min(1,(f-.9)/1.5); Z.rotation_euler=(0,.92*z-(.10*math.exp(-(f-2.4)*.8)*math.sin((f-2.4)*2.4) if f>2.4 else 0),0)
        fire.data.energy=0 if f<1 else 9000*math.exp(-max(0,f-2)/2.0)*(1+.3*math.sin(f*9))
    return dict(cam=move(dict(pos=(17,-62,27),tgt=(.8,0,15.2),lens=66,focus=(1,-4,14.5),ap=.16,roll=.02),dict(pos=(8,-53,22.5),tgt=(1.2,0,15.4),lens=66,focus=(1.5,-4,14.8),ap=.16,roll=-.01)),anim=anim,ids=[K,Z],groups=('amb','flash'),spp=40)
# ---------------------------------------------------------------- 3 the rifle rack
def s03():
    hdri('interior_soft',.22,.4,cam=('interior_soft',.02,.4)); wall=box('wall',(900,6,420),(100,46,150),paint('plasterw',(.33,.265,.20),.92,0,var=.1,scale=.03,grain=.16,grain_s=.5),0); box('floor',(900,400,6),(100,-60,-3),woodm('floor','oak',(.42,.31,.23),(.5,.85,.62),(.010,.010,.010),coat=.18,bump=.06,dirt=.5),0)
    G,K,Z=gun.musket(); K.rotation_euler=(0,-gun.HALF,0); wd=woodm('rack','oak',(.36,.22,.135),(.5,1,.8),(.016,.05,.05),coat=.25,bump=.03,dirt=.4)
    n=17; 
    for i in range(n):
        q=G if i==0 else duptree(G); q.rotation_euler=(0,-pi/2,0); H=empty('H',(-70+i*17.5,3+.0*i,46.8)); H.rotation_euler=(math.radians(-5.2),0,0); q.location=(0,0,0); q.parent=H
    for z,y,h in((106,2.5,7),(6,6,12)): box('rail',(620,7,h),(150,y+9,z),wd,.6)
    for i in range(n+1): 
        if i%4==0: box('post',(9,9,150),(-78.7+i*17.5,17,75),wd,.8)
    for i in range(n): box('peg',(2.2,11,3.4),(-70+i*17.5-5.4,3.5,107),wd,.4); box('peg',(2.2,11,3.4),(-70+i*17.5+5.4,3.5,107),wd,.4)
    # slanted daylight through an unseen window, warm bounce
    for i in range(3): spot('sun%d'%i,(-250+i*70,-330,300),(-60+i*105,0,84),4.2e6,(1,.76,.50),14,.25,4)
    softbox('sky',(-160,-150,170),(20,0,70),120,150000,(.52,.72,1)); softbox('rim',(260,-40,150),(60,0,90),60,150000,(1,.72,.45))
    return dict(cam=move(dict(pos=(-84,-92,92),tgt=(-16,2,80),lens=40,focus=(-34,-2,80),ap=.55,roll=.0),dict(pos=(-22,-84,86),tgt=(48,2,80),lens=40,focus=(26,-2,80),ap=.55)),spp=36,exp=1.05)
# ---------------------------------------------------------------- 4 the crown
def s04():
    hdri('interior_soft',.24,.9,cam=('interior_soft',.012,.9)); K=stove.crown(); c=stove.cushion((.16,.004,.010)); K.location=(0,0,3.2); K.rotation_euler=(.02,-.03,.2); bench(-5.6,(300,180,6),(0,30),(.35,.22,.15),val=.5,coat=.6); 
    box('drape',(300,3,200),(0,70,60),velvet('drape',(.010,.018,.085),.8),0); softbox('key',(-40,-22,46),(0,0,9),11,21000,(1,.84,.62)); softbox('rim',(32,34,34),(0,0,10),18,30000,(.70,.83,1)); g=softbox('glint',(-40,-46,12),(0,0,8),4,5200,(1,.95,.88),46); bokeh([(-26,64,34),(24,66,40),(33,64,22),(-36,66,14)],1.0,(1,.55,.22),60)
    def anim(t): x=-44+t*62; g.location=(x,-46,14); g.rotation_euler=(Vector((0,0,8))-Vector((x,-46,14))).to_track_quat('-Z','Y').to_euler()
    return dict(cam=move(dict(pos=(-10,-82,33),tgt=(0,0,9.6),lens=60,focus=(-1,-9,7),ap=.20),dict(pos=(8,-74,27),tgt=(0,0,9.8),lens=60,focus=(1,-9,7),ap=.20)),anim=anim,spp=44,bounces=8,trans=8)
# ---------------------------------------------------------------- 5 orders end
def paper_noise(W,H,seed,base=(233,218,184),stain=1.0):
    rng=np.random.default_rng(seed); G=lambda s,a: cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(H//8+8,W//8+8)).astype(np.float32),(0,0),s),(W,H),interpolation=cv2.INTER_CUBIC)*a*s*1.8
    a=np.ones((H,W,3),np.float32)*np.array(base,np.float32); a+=(G(2,4)+G(14,9)+G(40,14)+rng.normal(0,2.2,(H,W)).astype(np.float32))[...,None]*np.array([1,1.05,1.25],np.float32)*stain
    y,x=np.mgrid[0:H,0:W]; e=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y)).astype(np.float32); a-=(np.exp(-e/70)*46*stain)[...,None]*np.array([.7,1,1.5],np.float32); return a
def ink(a,L,col=(38,28,30),seed=0,k=1.0):
    m=np.array(L.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)/255; n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,m.shape).astype(np.float32),(0,0),2.2)*2.6; m*=np.clip(.92+n*.35,.35,1)*k; return a*(1-m[...,None])+np.array(col,np.float32)*m[...,None]
def ordertex():
    W,H=1500,2000; a=paper_noise(W,H,4); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); f=ImageFont.truetype(SER,128); g=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',58); rng=np.random.default_rng(8)
    s='RIFLE ORDERS'; w=d.textlength(s,font=f); d.text(((W-w)/2,190),s,font=f,fill=235); s='Swedish Crown'; w=d.textlength(s,font=g); d.text(((W-w)/2,350),s,font=g,fill=220); d.line((170,470,W-170,470),fill=230,width=8); d.line((170,486,W-170,486),fill=200,width=3)
    for i,n in enumerate((23,19,14,8,3,0,0)):
        y=610+i*178; d.line((170,y+92,W-170,y+92),fill=130,width=3); x=215
        for k in range(n):
            j=rng.normal(0,3.0,4)
            if k%5==4: d.line((x-128+j[0],y+66+j[1],x-6+j[2],y+8+j[3]),fill=230,width=9); x+=30
            else: d.line((x+j[0],y+j[1],x+6+j[2],y+76+j[3]),fill=230,width=9); x+=30
    a=ink(a,L,seed=1); cv2.imwrite(TX+'orders.png',a[...,::-1].clip(0,255).astype(np.uint8))
    S=Image.new('L',(1200,420),0); e=ImageDraw.Draw(S); e.rounded_rectangle((20,20,1180,400),34,outline=255,width=22); e.rounded_rectangle((56,56,1144,364),20,outline=255,width=7); q=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',250); w=e.textlength('ENDED',font=q); b=e.textbbox((0,0),'ENDED',font=q); e.text((600-w/2,210-(b[1]+b[3])/2),'ENDED',font=q,fill=255); S=S.resize((740,259),Image.LANCZOS).rotate(9,expand=True,resample=Image.BICUBIC); L=Image.new('L',(W,H),0); L.paste(S,(377,1185)); m=np.array(L).astype(np.float32)/255; n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32),(0,0),5)*7; n2=np.random.default_rng(6).normal(0,1,(H,W)).astype(np.float32); m*=np.clip(.93+n*.55+cv2.GaussianBlur(n2,(0,0),1.2)*.5,.10,1); b=a*(1-m[...,None]*.93)+np.array((176,18,22),np.float32)*m[...,None]*.93; cv2.imwrite(TX+'orders2.png',b[...,::-1].clip(0,255).astype(np.uint8))
def sheet(name,tex,w,h,loc,rz=0,curl=.9,seed=0,rough=.8):
    nx,ny=50,66; V=[];F=[];uv=[]
    for j in range(ny+1):
        for i in range(nx+1): u,v=i/nx*2-1,j/ny*2-1; c=curl*(max(0,abs(u)-.55)/.45)**2*(max(0,abs(v)-.55)/.45)**2*2.2+curl*.25*(max(0,u*v)**3)+.10*noise.noise(Vector((u*2,v*2.4,seed))); V.append((u*w/2,v*h/2,max(.03,.06+c)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1)); uv+=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]
    m=imgmat('pap_'+tex,TX+tex,rough); o=mesh_obj(name,V,F,m,True,uv); add_mod(o,'SOLIDIFY',thickness=.03,offset=-1); o.location=loc; o.rotation_euler=(0,0,rz); return o
def stamp():
    P=empty('STAMP'); w=woodm('stw','oak',(.36,.17,.09),(.5,1.1,.95),(.12,.35,.35),coat=.8,rmul=.6,bump=.008); br=brass('stbr',rough=.2); par(P,box('stb',(12.4,4.6,1.0),(0,0,.95),br,.18)); par(P,box('str',(12.0,4.2,.5),(0,0,.25),rubber('strb',(.10,.012,.012),.6,dust=0),.1)); par(P,box('stw1',(11.4,4.0,1.4),(0,0,2.1),w,.5,4)); par(P,turn('sth',[(0,2.6),(1.5,2.6),(1.7,3.1),(1.1,3.7),(.95,5.0),(1.15,6.6),(1.8,8.3),(2.15,9.7),(1.9,11.1),(1.0,11.9),(0,12.05)],mat=w,seg=64,smooth_n=6)); par(P,turn('stf',[(1.55,2.5),(1.85,2.7),(1.85,3.1),(1.55,3.3)],mat=br,seg=50,smooth_n=3)); return P
HIT=F_(8.80)
def s05():
    ordertex(); hdri('interior_soft',.30,.9,cam=('interior_soft',.02,.9)); bench(0,(320,240,6),(0,20),(.40,.26,.17),val=.55,coat=.45,sc=.03); A=sheet('ord','orders.png',30,40,(0,0,0),.10,1.0,2); B=sheet('ord2','orders2.png',30,40,(0,0,0),.10,1.0,2)
    for i,(x,y,r) in enumerate(((-9,9,-.35),(13,5,.5))): sheet(f'u{i}','orders.png',30,40,(x,y,0),r,.0,5+i).location.z=.0+.03*i
    A.location.z=B.location.z=.34; S=stamp(); S.scale=(1.2,)*3; 
    ink_=turn('well',[(0,0),(3.2,0),(3.5,.4),(3.5,3.0),(2.6,4.2),(1.5,4.6),(1.6,5.3),(1.2,5.3),(1.0,4.7),(0,4.7)],(-16,15,0),mat=glass('inkg',(.10,.16,.20),.0,1.5),seg=60,smooth_n=5); cyl('inkl',2.9,2.4,(-16,15,1.6),'Z',paint('inkl',(.004,.005,.012),.1,.5),.3,40)
    q=tube('quill',[(-15.6,15,4),(-13.5,17.5,13),(-9.5,21,23)],.20,cached('qs',lambda: pmat('qs',(.80,.76,.66),.4)[0]),smooth_n=6,radii=[.5,1,.5]); V=[];F=[]
    for i in range(41):
        u=i/40; p=Vector((-15.6,15,4)).lerp(Vector((-13.5,17.5,13)),min(1,u*1.0)*1.0) if False else Vector((-14.3+5.2*u**1.2,16.4+5*u,9.0+15*u)); w=2.3*math.sin(min(1,u*1.05)*pi)**.6*(.6+.4*u)+.02
        for s in(-1,1): V.append((p.x+s*w*.62,p.y+.0,p.z-s*w*.42+.4*u))
    for i in range(40): F.append((2*i,2*i+1,2*i+3,2*i+2))
    f=mesh_obj('feather',V,F,cached('fea',lambda: pmat('fea',(.86,.83,.76),.7,0,Subsurface_Weight=.2,Sheen_Weight=.4)[0]),True)
    softbox('key',(-36,8,44),(0,0,0),16,17000,(1,.84,.63)); softbox('cool',(38,30,34),(0,0,2),24,14000,(.60,.78,1)); softbox('fr',(6,-50,34),(0,0,4),20,3600,(1,.94,.88))
    c,s_=math.cos(.10),math.sin(.10); px,py=(.24,-7.42); hx,hy=px*c-py*s_,px*s_+py*c
    def anim(t):
        f=t*30+S5[0]; A.hide_render=f>=HIT; B.hide_render=not A.hide_render
        if f<HIT: u=max(0,min(1,(f-(HIT-15))/15)); z=34*(1-u**2.4)
        elif f<HIT+5: z=0
        else: u=min(1,(f-HIT-5)/11); z=36*u**1.7
        y=0 if f<HIT+5 else -9*min(1,(f-HIT-5)/11)**1.5; S.location=(hx+.25*z*.35,hy+y,.42+z); S.rotation_euler=(0,.0+.010*z,.10+math.radians(9)+.004*z)
    return dict(cam=move(dict(pos=(5,-50,54),tgt=(-.4,-1.2,1),lens=48,focus=(-1,-7,1),ap=.20,roll=.02),dict(pos=(0,-45,49),tgt=(-.6,-2.8,1),lens=48,focus=(-1,-9,1),ap=.20,roll=-.01)),anim=anim,ids=[S],spp=36)
# ---------------------------------------------------------------- 6 the drawing board
def s06():
    a=paper_noise(1700,2100,11,(226,214,186),.8); L=Image.new('L',(1700,2100),0); d=ImageDraw.Draw(L)
    for i in range(1,17): d.line((i*100,0,i*100,2100),fill=26,width=2)
    for i in range(1,21): d.line((0,i*100,1700,i*100),fill=26,width=2)
    cv2.imwrite(TX+'board.png',ink(a,L,(60,80,110))[...,::-1].clip(0,255).astype(np.uint8))
    hdri('interior_soft',.30,.9,cam=('interior_soft',.02,.9)); bench(0,(320,240,6),(0,20),(.40,.26,.17),val=.55,coat=.45,sc=.03); sheet('board','board.png',34,42,(0,0,.05),0,1.1,3)
    st=steel('rl',rough=.25,brushed=(40,1,1)); br=brass('cbr',rough=.18); box('ruler',(21,2.6,.16),(-.4,-17.7,.34),st,.05).rotation_euler=(0,0,.05); pn=paint('pencil',(.55,.28,.02),.25,.8); pc=cyl('pc',.40,15,(12.6,-8,.62),'Y',pn,.02,6); pc.rotation_euler=(pi/2,0,.5); tp=turn('pct',[(0,1.6),(.05,1.5),(.40,.0)],mat=woodm('pctw','birch',(.9,.7,.5),scale=(.2,.2,.2)),seg=24); tp.location=(12.6-7.5*math.sin(.5)*-1,-8+7.5*math.cos(.5)*-1,.62); tp.rotation_euler=(pi/2,0,.5); tp.location=(12.6+7.5*math.sin(.5),-8-7.5*math.cos(.5),.62)
    C_=empty('COMP',(-4.6,17.2,.52)); C_.rotation_euler=(0,0,pi/2-.10)
    for s in(-1,1): par(C_,tube('leg',[(0,9,0),(s*1.9,1,0),(s*2.7,-5.4,0)],.36,br,smooth_n=5,radii=[1.2,1,.35])); 
    par(C_,cyl('cj',.95,.9,(0,9,0),'Z',br,.2,40)); par(C_,cyl('ck',.35,2.2,(0,10.8,0),'Y',br,.1,24)); par(C_,tube('carc',[(-2.0,.4,0),(0,-.6,0),(2.0,.4,0)],.15,br))
    lm=turn('lamp',[(0,20.6),(1.2,20.5),(1.5,19.6),(4.2,17.2),(6.2,13.2),(6.0,13.2),(4.0,17.0),(1.3,19.3),(0,19.4)],(-19,20,0),mat=paint('lampg',(.010,.055,.030),.12,1.0),seg=80,smooth_n=5); cyl('lst',.5,20,(-19,20,10),'Z',br,.1,24); cyl('lb',4.4,1.0,(-19,20,.5),'Z',br,.3,60); g=light_point('lampl',(-17,17,15.0),1.8,9000,(1,.62,.28),'amb')
    softbox('key',(-34,20,30),(0,0,0),9,9000,(1,.80,.56)); softbox('cool',(38,24,34),(0,0,2),22,15000,(.56,.76,1)); softbox('fr',(6,-50,34),(0,0,4),20,2400,(1,.94,.88))
    return dict(cam=move(dict(pos=(7,-44,54),tgt=(0,-1.0,0),lens=46,focus=(0,-2,0),ap=.20,roll=-.03),dict(pos=(-3,-38,46),tgt=(0,-.5,0),lens=46,focus=(0,-1,0),ap=.20,roll=.02)),spp=36,anchors=dict(p00=(-17,-21,.08),p10=(17,-21,.08),p11=(17,21,.08),p01=(-17,21,.08)))
S5=(226,284)
# ---------------------------------------------------------------- 7 needle and seam, close
CYC=9.0
def sewpose(M,F,f):
    p=f/CYC; M['needle'].location.z=1.55*math.cos(2*pi*p)+.35; M['take'].rotation_euler=(0,.35*math.sin(2*pi*p+.8),0); M['wheel'].rotation_euler=(-2*pi*p,0,0)
    k=math.floor(p); q=p-k; adv=min(1,max(0,(1-abs(q*2-1)*0-0) if False else (max(0,min(1,(abs(((q+.5)%1)-.5)*-2+1-.35)/.55)) if False else 0))); u=(q-.72)/.56; u=u if u>0 else u+1/.56; s=min(1,max(0,((q+.28)%1)/.56)); base=math.floor(p+.28); F.location.y=(base+ (s*s*(3-2*s)))*sew.STITCH-40*sew.STITCH
def s07():
    hdri('interior_soft',.30,.6,cam=('interior_soft',.02,.6)); workshop(150,winx=60,winz=60,wp=2.4,lamps=False); bokeh([(-60,90,30),(-34,110,46),(-8,100,34),(16,116,52),(-46,120,62),(-22,104,20)],2.0,(1,.50,.18),24); P,M=sew.machine(); F=sew.cloth(P); P.location=(0,0,5.9); bench(0,(420,190,7),(0,40),(.42,.29,.20),val=.6,sc=.030,rot=pi/2)
    softbox('key',(-44,-26,34),(-14,0,10),9,9500,(1,.82,.60)); softbox('rim',(12,40,30),(-14,0,10),14,17000,(.52,.74,1)); softbox('st',(-6,-44,22),(-14,0,10),4,1700,(1,.95,.9),40)
    def anim(t): sewpose(M,F,t*30)
    N=empty('SEAM'); 
    return dict(cam=move(dict(pos=(-35,-31,21.5),tgt=(-13.6,.6,9.6),lens=62,focus=(-14,-.6,8.6),ap=.085,roll=.03),dict(pos=(-25.5,-32,18),tgt=(-13.7,.2,9.2),lens=62,focus=(-14,-.6,8.2),ap=.085,roll=-.01)),anim=anim,ids=[M['needle'],F,M['take'],M['wheel']],spp=34)
# ---------------------------------------------------------------- 8 the machine
def s08():
    hdri('interior_soft',.32,.6,cam=('interior_soft',.02,.6)); workshop(170,winx=66,winz=92,wp=2.6); P,M=sew.machine(); F=sew.cloth(P); P.location=(0,0,5.9); P.rotation_euler=(0,0,.42); bench(0,(420,190,7),(0,40),(.42,.29,.20),val=.6,sc=.030,rot=pi/2)
    softbox('key',(-50,-44,58),(0,0,18),20,30000,(1,.82,.60)); softbox('rim',(44,44,52),(0,0,16),24,60000,(.50,.73,1)); softbox('st',(16,-60,34),(0,0,16),6,6500,(1,.95,.9),64)
    for i,(x,y,c) in enumerate(((26,-17,(.45,.02,.02)),(31,-12,(.02,.10,.34)),(-30,-20,(.80,.50,.02)))):
        m=pmat(f'sp{i}',c,.6,0,Sheen_Weight=.4)[0]; cyl('spool',1.5,3.2,(x,y,2.4),'Z',m,.15,40); [cyl('spw',2.0,.5,(x,y,z),'Z',woodm('spwood','birch',(.8,.6,.4),scale=(.2,.2,.2)),.14,40) for z in(.4,4.3)]
    dsk=turn('dsk',[(0,-.2),(6.0,-.2),(6.0,.2),(0,.2)],(21.6,0,19.6),'X',D.materials['thread'],64); dsk.parent=P; dsk['onlydepth']=1; dsk.hide_render=True; spinblur(M['wheel'],0)
    W_=M['wheel']; M['wheel']=empty('noW',(0,0,-500))
    def anim(t): sewpose(M,F,t*30+3)
    return dict(cam=move(dict(pos=(-9,-104,40),tgt=(1,0,18),lens=50,focus=(-2,-6,18),ap=.30),dict(pos=(10,-93,33),tgt=(1,0,17.6),lens=50,focus=(0,-6,18),ap=.30)),anim=anim,ids=[M['needle'],F,M['take']],spp=34)
# ---------------------------------------------------------------- 9 stove
def s09():
    hdri('interior_soft',.26,.9,cam=('interior_soft',.02,.9)); P,ph=stove.stove(); P.scale=(1.9,)*3; P.rotation_euler=(0,0,.30); box('floor',(700,500,6),(0,40,-3),woodm('floor','oak',(.42,.31,.23),(.5,.85,.62),(.011,.011,.011),coat=.18,bump=.06,dirt=.5),0)
    m=paint('tilew',(.62,.60,.54),.14,.8,.03,.06,.05); g=paint('grout',(.20,.18,.16),.9,0); box('gw',(500,4,300),(0,78,140),g,0); t=box('tile',(14.6,1.6,14.6),(0,0,0),m,.35,3)
    for i in range(-14,15):
        for j in range(13): dup(t,(i*15,75.2+.18*math.sin(i*7.1+j*3.3),8+j*15))
    t.location=(0,0,-900); kt=turn('ket',[(0,0),(9.5,0),(10.6,.8),(11.2,4),(10.2,8.6),(7,12),(4.4,13.2),(4.2,13.8),(0,14.2)],(-22,2,77.6),mat=metal('copk',(.78,.34,.17),.16,.12,.3,stain=(.25,.09,.04),stain_amt=.05,edge=(1,.62,.42)),smooth_n=6); turn('kn',[(0,0),(.7,0),(.6,1),(1.4,2),(1.2,3.1),(0,3.5)],(-22,2,91.6),mat=paint('kn',(.01,.01,.01),.3),seg=36,smooth_n=4); cm=D.materials['copk']; tube('ksp',[(-12.5,-1,84),(-7,-3,86.5),(-3.6,-4.6,92),(-1,-5.6,94.4)],1.5,cm,radii=[1.7,1.2,.9,.8]); tube('kh',[(-29.3,3,87.4),(-30.7,3.1,91.4),(-32,3.4,99),(-22,2,104),(-12,.6,99),(-13.3,.9,91.4),(-14.7,1,87.4)],.8,cm); [turn('kear',[(0,-1.4),(1.3,-1.3),(1.75,-.5),(1.75,.5),(1.25,1.3),(0,1.5)],q,mat=cm,seg=40,smooth_n=4) for q in((-29.4,3,88.4),(-14.6,1,88.4))]
    softbox('key',(-120,-90,170),(0,0,45),50,260000,(1,.84,.63)); softbox('rim',(130,10,150),(0,0,45),50,230000,(.50,.73,1)); softbox('st',(60,-160,60),(0,0,40),16,26000,(1,.95,.9),120)
    def anim(t):
        for i,p in enumerate(ph): p.outputs[0].default_value=.4+i*1.3+t*2.3
        l=[o for o in D.objects if o.name.startswith('fireL')][0]; l.data.energy=5200*3.2*(1+.22*math.sin(t*23)+.16*math.sin(t*41+1))
    return dict(cam=move(dict(pos=(-34,-205,78),tgt=(0,0,50),lens=48,focus=(-14,-26,48),ap=.6),dict(pos=(-10,-176,66),tgt=(-2,0,48),lens=48,focus=(-14,-26,48),ap=.6)),anim=anim,groups=('amb','fire'),spp=34)
# ---------------------------------------------------------------- 10 typewriter
def s10():
    typew.keytex(); typew.papertex(['','1689  rifles','1872  sewing machines','then  stoves','1895  typewriter'],'tpaper.png',top=690); hdri('interior_soft',.34,.9,cam=('interior_soft',.02,.9)); workshop(150,winx=60,winz=78,wp=2.6,lamps=False); bokeh([(-40,100,58),(-10,112,74),(30,104,54),(10,120,90)],2.0,(1,.50,.18),26); P,K,B,_=typew.typewriter(); P.rotation_euler=(0,0,.22); bench(0,(420,190,7),(0,40),(.42,.29,.20),val=.6,sc=.030,rot=pi/2)
    softbox('key',(-44,-12,46),(0,0,9),15,17000,(1,.82,.60)); softbox('rim',(36,42,44),(0,0,10),18,34000,(.50,.73,1)); softbox('top',(8,-34,44),(0,-6,6),12,5200,(1,.96,.9))
    seq=[(1,3,19),(1,4,23),(2,6,11),(1,2,30)]   # row, col, bar
    def anim(t):
        for n,(r,c,b) in enumerate(seq):
            u=(t-.10-n*.27)/.24; d=math.sin(pi*min(1,max(0,u))); k,z=K[(r,c)]; k.location.z=z-.75*d; e,q,out=B[b]; tgt=Vector((0,7.9,13.4))-e.location; a=d**1.3; v=(out.normalized()*(1-a)+(Vector((0,.35,1))).normalized()*(math.sin(a*pi)*.75)+tgt.normalized()*a).normalized(); q.rotation_quaternion=v.to_track_quat('X','Z')
    return dict(cam=move(dict(pos=(15,-47,41),tgt=(.6,.6,9.8),lens=46,focus=(1,-4,8.4),ap=.17,roll=-.02),dict(pos=(5,-42,36),tgt=(.4,1.0,10.2),lens=46,focus=(.5,-3,8.6),ap=.17,roll=.01)),anim=anim,ids=[K[(r,c)][0] for r,c,_ in seq]+[B[b][1] for _,_,b in seq],spp=34)
# ---------------------------------------------------------------- 11 bicycle against a sunny wall
def cobbles(x0,x1,y0,y1,s=9.5,seed=2):
    rng=np.random.default_rng(seed); ms=[paint(f'cb{i}',c,.62,.15,.3,.2,.2,grain=.10,grain_s=1.4) for i,c in enumerate(((.17,.155,.14),(.12,.115,.115),(.22,.19,.165),(.145,.12,.105)))]; P=[]
    for i in range(6):
        o=box('cb',(s*.93,s*.93,s*.7),(0,0,0),ms[i%4],s*.13,4); 
        for v in o.data.vertices: v.co+=Vector([noise.noise(v.co*.22+Vector((i*7+k*3,0,0)))*s*.075 for k in range(3)])
        P.append(o)
    y=y0; r=0
    while y<y1:
        x=x0+(s*.5 if r%2 else 0)
        while x<x1: q=dup(P[rng.integers(6)],(x+rng.normal(0,.25),y+rng.normal(0,.25),-s*.335+rng.normal(0,.22)),(rng.normal(0,.03),rng.normal(0,.03),rng.integers(4)*pi/2+rng.normal(0,.05)),rng.uniform(.95,1.03)); x+=s
        y+=s; r+=1
    for p in P: p.location=(0,0,-900)
    box('sand',(x1-x0+300,y1-y0+300,2),((x0+x1)/2,(y0+y1)/2,-3.2),pmat('sand',(.10,.085,.065),.95)[0],0)
def s11():
    hdri('courtyard_soft',.55,2.4,cam=('courtyard_soft',.5,2.4),sat=.7); m=paint('ochre',(.56,.29,.075),.90,0,var=.1,scale=.022,grain=.35,grain_s=.42); box('wall',(900,8,420),(60,40,200),m,0); box('sock',(900,12,34),(60,37,17),paint('sock',(.24,.21,.18),.9,0,scale=.05,grain=.5,grain_s=.25),1.2); cobbles(-190,330,-190,32)
    w=paint('winf',(.62,.58,.50),.4,.3); box('wn',(74,8,96),(150,37,150),w,1.0); 
    for i in range(2):
        for j in range(3): box('pane',(29,2,26),(134+i*33,33.2,121+j*29.5),paint('pane',(.015,.022,.03),.03,1.0,.01,.01),.3)
    P,W=bike.cycle('bike',(.006,.035,.020)); P.location=(0,12,0); P.rotation_euler=(math.radians(-4.5),0,0)
    sun('sun',(.62,.80,-.56),7.0,(1,.77,.50),.9); softbox('fill',(-120,-260,120),(50,0,50),160,150000,(.62,.80,1)); lv=garden.leafmat('leaf',(.05,.12,.02),(.10,.17,.03)); rng=np.random.default_rng(4)
    def anim(t): W[1].rotation_euler=(0,2.2,0); W[2].rotation_euler=(0,.55,0)
    return dict(cam=move(dict(pos=(126,-205,66),tgt=(64,12,58),lens=46,focus=(92,8,56),ap=.9),dict(pos=(92,-190,60),tgt=(60,12,57),lens=46,focus=(80,8,56),ap=.9)),anim=anim,ids=[W[1]],spp=30)
# ---------------------------------------------------------------- 12 motorcycle in a dark garage
def s12():
    hdri('interior_soft',.22,.9,cam=('interior_soft',.012,.9)); workshop(330,winx=-120,winz=150,wp=1.6,lamps=False); bokeh([(-60,250,120),(10,270,150),(80,240,110),(140,260,160),(190,250,120)],3.6,(1,.50,.18),24); fl=paint('conc',(.105,.095,.085),.26,.35,.12,.24,.02,grain=.05,grain_s=.3); box('floor',(1400,900,6),(50,60,-3),fl,0); M,W=bike.cycle('moto'); M.rotation_euler=(0,0,-.10); st=dsteel('stand'); tube('stnd',[(2,-14,0),(0,-10,34)],1.2,st); tube('stnd2',[(2,14,0),(0,10,34)],1.2,st)
    softbox('key',(-40,-150,190),(60,0,50),50,330000,(1,.80,.58)); softbox('rim',(150,150,160),(60,0,60),80,560000,(.48,.72,1)); softbox('st',(40,-200,60),(60,0,40),14,40000,(1,.95,.9),200)
    def anim(t): W[1].rotation_euler=(0,1.2,0)
    return dict(cam=move(dict(pos=(48,-108,56),tgt=(58,0,46),lens=48,focus=(62,-6,42),ap=.42,roll=.03),dict(pos=(78,-196,74),tgt=(60,0,58),lens=48,focus=(66,-4,48),ap=.6,roll=0),ease=.7),anim=anim,spp=34)
# ---------------------------------------------------------------- 13 the first chainsaw, in the forest
ZC=33.0; CUT=-7.25; FACE=-20.5
def lips(log_,yc,mt):
    """fresh pale wood along both edges of the saw cut, following the bark. short pieces: (object, height), shown once the bar has passed"""
    from mathutils.bvhtree import BVHTree
    b=BVHTree.FromPolygons([v.co.copy() for v in log_.data.vertices],[tuple(p.vertices) for p in log_.data.polygons]); par_=log_.parent; O=[]
    def pt(a,y,h): hit=b.ray_cast(Vector((math.cos(a)*40,y,math.sin(a)*40)),Vector((-math.cos(a),0,-math.sin(a)))); r=(math.hypot(hit[0].x,hit[0].z) if hit[0] else 14.0)+h; return (r*math.cos(a),y,r*math.sin(a))
    for g in range(48):
        a0=math.radians(-6+192*g/48); a1=math.radians(-6+192*(g+1)/48)+.004
        for s in(-1,1):
            V=[];F=[]; n=4
            for i in range(n+1):
                a=a0+(a1-a0)*i/n
                for q,h in((.50,-.05),(.60,.16),(.95+.25*noise.noise(Vector((a*9,s,1))),.13),(1.30+.45*noise.noise(Vector((a*13,s,5))),-.12)): V.append(pt(a,yc+s*q,h))
            for i in range(n):
                for k in range(3): c=i*4+k; F.append((c,c+1,c+5,c+4)[::s])
            o=mesh_obj('lip',V,F,mt,True); o.parent=par_; O.append((o,14.2*math.sin((a0+a1)/2)))
    return O
def bar_z(t): u=min(1,max(0,t/3.1)); return ZC+13.2-9.6*u     # centre of the bar while it sinks into the log
def s13():
    c0,c1=(-62,-128),(22,-6); hdri('forest_soft',.62,5.2,cam=('forest_soft',.85,5.2),sat=.85); H=forest(c0,c1,3,clear=lambda x,y: 14<x<52 and -30<y<110)
    P,B=saw.vintage(); running_chain(B,41,3.75,0); L=garden.log(14.4,120,'LOG'); L.location=(32.6,FACE,ZC); fl=[o for o in allkids(L) if o.name.startswith('logbark')][0]
    mt=pmat('kerf',(.60,.38,.18),.85)[0]; fl.data.materials.append(mt); k=box('kf',(60,1.05,40),(0,CUT-FACE,20+.2),bev=0); lm=pmat('lipm',(.40,.255,.125),.9)[0]; LP=lips(fl,CUT-FACE,lm); m=add_mod(fl,'BOOLEAN',operation='DIFFERENCE',object=k,solver='EXACT'); apply(fl); D.objects.remove(k)
    for y in(6,72): S=garden.log(9.0,80,'SUP'); S.rotation_euler=(0,0,-pi/2); S.location=(-6,y,ZC-14.4-8.6)
    shavings(1300,(6,-14),40,seed=7,z=1.0); nx=56; V=[];F=[]
    for j in range(nx+1):
        for i in range(nx+1): u,v=i/nx*2-1,j/nx*2-1; r=math.hypot(u,v)*(1+.22*noise.noise(Vector((u*2.2,v*2.2,4)))); x,y=8+u*30,-10+v*24; V.append((x,y,H(x,y)+max(-1.5,4.2*(1-r**1.0)-1.2)+.8*noise.noise(Vector((x*.12,y*.12,1)))+.35*noise.noise(Vector((x*.6,y*.6,1)))))
    for j in range(nx):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    def dst(): m_,t,b=pmat('dust',(.62,.40,.19),.95); v=_coord(t); n=_noise(t,v,3.5,8,.8); n2=_noise(t,v,1.1,6,.7); t.link(_mix(t,_map(t,_math(t,'ADD',n,_math(t,'MULTIPLY',n2,.4)),.50,.95,0,1),(.56,.35,.16),(.24,.125,.050)),b.inputs['Base Color']); _bump(t,b,n,1.3); return m_
    mesh_obj('pile',V,F,cached('dust',dst),True)
    sun('sun',(-.60,-.52,-.50),13,(1,.74,.44),.8); softbox('fill',(-90,-190,150),(20,0,30),110,88000,(.86,.93,1)); softbox('rim',(70,60,90),(10,0,38),36,52000,(1,.80,.50)); softbox('glint',(-70,-70,30),(5,0,38),16,11000,(1,.93,.84))
    def anim(t):
        for o,z_ in LP: o.hide_render=z_<bar_z(t)-ZC-3.3
        P.location=(.05*math.sin(t*79),.04*math.sin(t*93),bar_z(t)-5.2+.05*math.sin(t*88)); P.rotation_euler=(.003*math.sin(t*84),.05*(1-min(1,t/3.1))+.004*math.sin(t*71),0)
    return dict(cam=move(dict(pos=(c0[0]-10,c0[1]-8,88),tgt=(17,-6,39),lens=46,focus=(12,-14,40),ap=.42,roll=.02),dict(pos=(-34,-118,70),tgt=(21,-6,36),lens=46,focus=(18,-14,38),ap=.42,roll=-.01),ease=.5),anim=anim,ids=[P],spp=34,bounces=5,exp=1.05,anchors=dict(jet=(16,-7.25,33)))
# ---------------------------------------------------------------- 14 the rings
RR=None
def ringr(y,R=24.0): 
    """radius (cm) of the ring grown in the given year"""
    global RR
    if RR is None: RR=np.load(TX+'rings_R.npy')
    i=max(0,min(269,y-1690)); return float(RR[i] if y>1689 else 0)/1.0*R*1.075
def s14():
    if not os.path.exists(TX+'big_rings.ok'): garden.ringtex(270,5120); open(TX+'big_rings.ok','w').write('1')
    hdri('forest_soft',.55,.6,cam=('forest_soft',.75,.6),sat=.85); L=garden.log(24,60); L.location=(0,0,0); L.rotation_euler=(pi/2*0,0,0)
    softbox('key',(-58,-13,34),(6,0,0),7,30000,(1,.76,.48)); softbox('rim',(52,-14,-24),(8,0,0),14,9000,(.55,.76,1)); softbox('top',(6,-80,40),(8,0,0),26,4200,(1,.95,.9)); sun('sun',(.70,.34,-.62),3.2,(1,.80,.52),.8)
    return dict(cam=move(dict(pos=(2.2,-30,3.2),tgt=(1.6,0,.6),lens=50,focus=(1.0,0,0),ap=.18,roll=.05),dict(pos=(9.6,-68,6.5),tgt=(9.6,0,.8),lens=50,focus=(9.0,0,0),ap=.18,roll=0),ease=.75),spp=30,anchors=dict(c=(.035*24*1.075,-.05,-.03*-24*1.075*-1)))
# ---------------------------------------------------------------- 15 the robot on the lawn
def s15():
    hdri('sky_soft',.62,.6,cam=('sky_soft',.95,.6)); M,W=garden.mower(); O=garden.lawn(-150,190,-112,120,3.1,7.6,seed=5,n=44,daisies=150); g2=garden.leafmat('grass2',(.050,.150,.012),(.115,.235,.022),.5,.38,(.21,.33,.05),7); P2=[garden.clump(f'gf{i}',60,8,7.6,.55,g2,60+i) for i in range(4)]; rng=np.random.default_rng(3); garden.scatter(P2,[(x+rng.uniform(-4,4),y+rng.uniform(-4,4),0) for x in np.arange(-420,460,9) for y in np.arange(124,640,10)],(.8,1.2),8,tilt=.05)
    mesh_obj('soil2',[(-900,100,-.2),(900,100,-.2),(900,900,-.2),(-900,900,-.2)],[(0,1,2,3)],D.materials['soil']); cottage((-560,560,0)); bs=bush('bush',46,3200,2); 
    for x,y,s in ((-245,560,1.25),(-160,640,1.5),(-60,700,1.7),(60,740,1.8),(-440,545,.62),(-660,545,.62),(-820,560,1.2)): q=dup(bs,(x,y,0),(0,0,x),s)
    bs.location=(0,0,-1e4); fr=bush('rose',22,1500,6,(.05,.12,.02),(.10,.17,.03),2.4); fl2=bush('rosef',22.6,300,9,(.60,.05,.12),(.75,.25,.30),3.0); [ (dup(fr,(x,y,0)),dup(fl2,(x,y,0))) for x,y in((-700,540),(-480,540),(-330,540))]; fr.location=fl2.location=(0,0,-1e4)
    pole=None; fg=Flag((-282,424,8),11.2,.50,0,False); 
    G=[(q,q.scale.x) for q in O if abs(q.location.y)<21.5]
    sun('sun',(.74,.42,-.46),8.5,(1,.77,.49),.9); softbox('fill',(110,-230,110),(0,0,10),130,60000,(.80,.90,1)); softbox('edge',(150,-40,50),(20,0,14),20,14000,(1,.95,.9))
    def anim(t):
        x=-34+t*27; M.location=(x,0,.25+.10*math.sin(t*17)); M.rotation_euler=(.004*math.sin(t*13),.006*math.sin(t*15+1),.0); fg.set(t*4.0)
        for i,w in enumerate(W): w.rotation_euler=(0,(x+34)/(11.2 if i%2==0 else 4.4),0)
        for q,s0 in G: q.scale=(s0,s0,s0*(.50 if q.location.x<x+6 else 1.0))
    return dict(cam=move(dict(pos=(92,-150,42),tgt=(-22,0,27),lens=46,focus=(-8,-14,15),ap=.70,roll=.012),dict(pos=(136,-104,30),tgt=(36,0,24),lens=46,focus=(60,-12,13),ap=.70,roll=-.01),ease=.4),anim=anim,ids=[M]+W+fg.ids,spp=30,bounces=5)
# ---------------------------------------------------------------- 16 over the sights
def s16():
    hdri('forest_soft',.60,2.2,cam=('forest_soft',.95,2.2),sat=.85); G,K,Z=gun.musket(); K.rotation_euler=(0,-gun.HALF,0); G.location=(0,0,0)
    tx=np.ones((1400,1400,3),np.float32)*np.array((228,214,184),np.float32); im=paper_noise(1400,1400,21,(230,217,188),.7); yy,xx=np.mgrid[0:1400,0:1400]; r=np.hypot(xx-700,yy-700); 
    for a,b in((560,548),(450,438)): im[(r<a)&(r>b)]*=.25
    im[r<340]=im[r<340]*.10; 
    for a,b in((232,224),(124,116)): im[(r<a)&(r>b)]=np.array((225,210,180),np.float32)
    im[r<44]=np.array((190,30,22),np.float32); cv2.imwrite(TX+'target.png',im[...,::-1].clip(0,255).astype(np.uint8)); T=mesh_obj('target',[(0,38,-38),(0,-38,-38),(0,-38,38),(0,38,38)],[(0,1,2,3)],imgmat('tgt',TX+'target.png',.85),False,[(0,0),(1,0),(1,1),(0,1)]); T.location=(620,0,12); box('tb',(3,92,92),(623,0,12),woodm('tbw','oak',(.55,.42,.30),(.5,.8,.8),(.02,.02,.02),coat=0),.5); [box('tl',(5,6,190),(627,s*32,-60),woodm('tbw'),.5) for s in(-1,1)]
    softbox('key',(-20,-40,46),(30,0,2),14,16000,(1,.82,.58)); softbox('rim',(70,46,36),(50,0,2),30,30000,(.62,.80,1)); softbox('fr',(100,-60,50),(94,0,3),16,12000,(1,.90,.72)); sun('sun',(-.72,.30,-.60),4.0,(1,.78,.50),.8)
    def cam(u):
        a=dict(pos=(-21,-3.2,9.6),tgt=(60,.3,1.2),lens=84,roll=.03); b=dict(pos=(-15.5,0,4.02),tgt=(60,.0,2.55),lens=104,roll=0); v=u*u*(3-2*u); q=lerpc(a,b,v); w=min(1,max(0,(u-.28)/.26)); w=w*w*(3-2*w); d0,d1=(13.5,0,3.0),(94.5,0,3.0); q['focus']=tuple(x+(y-x)*w for x,y in zip(d0,d1)); q['ap']=.16-.055*w; return q
    return dict(cam=cam,spp=40,anchors=dict(front=(94.5,0,3.6),rear=(13.5,0,3.0)))
# ---------------------------------------------------------------- 17 everything on one wall
def s17():
    hdri('interior_soft',.40,.6,cam=('interior_soft',.02,.6)); wd=woodm('barn','oak',(.40,.28,.19),(.5,.85,.62),(.012,.012,.012),coat=.05,bump=.06,dirt=.5)
    for i in range(-14,15): box('pl',(17.4,5,460),(i*17.8,60+.35*math.sin(i*2.3),230),wd,.6)
    box('floor',(900,500,6),(0,-60,-3),woodm('floor','oak',(.42,.31,.23),(.5,.85,.62),(.011,.011,.011),coat=.22,bump=.06,dirt=.5),0); bw=woodm('benchw','oak',(.50,.34,.22),(.5,1,.85),(.016,.016,.016),coat=.3,dirt=.3)
    box('btop',(206,44,6),(0,34,86),bw,.6); [box('bleg',(9,9,83),(x,y,41.5),bw,.5) for x in(-94,94) for y in(18,50)]; box('bsh',(188,32,4),(0,36,24),bw,.4)
    # wall: musket on pegs, bicycle hung below it
    G,K,Z=gun.musket(); G.location=(-27,50,276); K.rotation_euler=(0,0,0); [box('peg',(3,14,3),(x,54,272.0),bw,.4) for x in(-52,48)]
    BK,W=bike.cycle('bike',(.006,.035,.020)); BK.location=(-52,46,146); BK.rotation_euler=(0,0,0); [box('peg2',(3,16,3),(x,50,184),bw,.4) for x in(-30,6)]
    # bench: sewing machine and typewriter
    SM,M=sew.machine(); SM.location=(-50,30,94.9); SM.rotation_euler=(0,0,.25); typew.keytex(); typew.papertex(['','1689  rifles','1872  sewing machines','then  stoves','1895  typewriter'],'tpaper.png',top=690); TW,_,_,_=typew.typewriter(); TW.location=(42,28,89); TW.rotation_euler=(0,0,-.18); TW.scale=(1.25,)*3
    # floor: stove, motorcycle, saw, mower
    SV,ph=stove.stove(); SV.scale=(1.18,)*3; SV.location=(-74,4,0); SV.rotation_euler=(0,0,.30); [setattr(p.outputs[0],'default_value',.4+i*1.3) for i,p in enumerate(ph)]
    MC,W2=bike.cycle('moto'); MC.location=(-33,-28,0); MC.rotation_euler=(0,0,-.38); MC.scale=(.92,)*3
    S,upd,_=saw.modern(); upd(0); S.location=(-52,-108,.1); S.rotation_euler=(0,0,-.55); MW,_=garden.mower(); MW.location=(34,-112,.1); MW.rotation_euler=(0,0,-1.05)
    fl=Flag((74,30,89),4.4,-.25,0); bokeh([(-94,30,300),(94,30,306)],3.4,(1,.55,.22),30)
    softbox('key',(-150,-190,260),(0,0,110),60,900000,(1,.80,.56)); softbox('rim',(190,-20,280),(0,20,130),70,560000,(.55,.76,1)); softbox('low',(40,-260,70),(0,-60,40),40,90000,(1,.95,.88)); spot('sw',(0,-60,360),(0,50,210),900000,(1,.76,.48),62,.8,8)
    for w_,r_ in((W[0],31.5),(W[1],31.5),(W2[0],30),(W2[1],30)): dk=turn('dsk',[(0,-.1),(r_,-.1),(r_,.1),(0,.1)],(0,0,0),'Y',wd,64); dk.parent=w_; dk['onlydepth']=1; dk.hide_render=True
    def anim(t): fl.set(t*4.6); M['wheel'].rotation_euler=(t*6,0,0); [setattr(p.outputs[0],'default_value',.4+i*1.3+t*2.3) for i,p in enumerate(ph)]
    return dict(cam=move(dict(pos=(-14,-388,122),tgt=(-4,0,107),lens=34,focus=(0,-20,100),ap=.5,roll=0),dict(pos=(8,-474,142),tgt=(0,0,106),lens=34,focus=(0,-20,100),ap=.5,roll=0)),anim=anim,ids=[M['wheel']]+fl.ids,groups=('amb','fire'),spp=36)
# ---------------------------------------------------------------- 18 and that's the tea
def s18():
    hdri('courtyard_soft',.55,2.4,cam=('courtyard_soft',.55,2.4),sat=.75); bench(0,(260,150,4),(0,40),(.62,.46,.33),val=.85,coat=.35,sc=.06,rot=0); T=teacup((0,0,0)); fl=Flag((-6.4,13.5,0),.66,-.10,0)
    sp=steel('spn',color=(.75,.74,.71),rough=.10); s=tube('spoon',[(5.02,-6.12,.37),(5.55,-5.78,.45),(8.0,-4.2,.55),(12.2,-1.4,.42)],.20,sp,radii=[.55,.72,1,1.5]); b=turn('bowl',[(0,-.35),(.7,-.28),(1.15,.0),(1.22,.06),(1.12,.06),(.66,-.18),(0,-.24)],(3.6,-7.05,.42),mat=sp,seg=60,smooth_n=5); b.scale=(1.45,.95,1); b.rotation_euler=(0,0,.58)
    # cinnamon buns on a plate, out of focus
    pl=cached('porc',lambda:None); lathe('pl',spline([(.0001,.2),(5.2,.2),(7.6,.9),(7.7,1.05),(5.2,.5),(.0001,.45)],7),120,pl).location=(9.2,16,0); bn=pmat('bun',(.42,.17,.045),.42,0,Subsurface_Weight=.15,Coat_Weight=.35,Coat_Roughness=.2)[0]; bd=pmat('bun2',(.17,.055,.014),.55)[0]; sg=pmat('sug',(.93,.92,.90),.5)[0]; rng=np.random.default_rng(5); g=box('gr',(.24,.17,.15),(0,0,0),sg,.03)
    for x,y,z,a in ((7.3,14.4,.7,0),(11.7,17.0,.7,2),(9.1,17.6,3.2,4)):
        P=[(( .35+.36*th)*math.cos(th+a),(.35+.36*th)*math.sin(th+a),1.3+.5*math.exp(-th*.25)) for th in np.linspace(0,2*pi*1.45,60)]; q=sweep('bun',P,[(.62*math.cos(v),1.15*math.sin(v)) for v in np.linspace(0,2*pi,17)[:-1]],bn,[(.6,.8)]+[(1,1)]*8+[(.5,.5)],deg=60); q.location=(x,y,z); w=sweep('bun2',[(px*1.0,py*1.0,pz+.95) for px,py,pz in P],[(.20*math.cos(v),.16*math.sin(v)) for v in np.linspace(0,2*pi,9)[:-1]],bd); w.location=(x,y,z)
        for i in range(70): r=2.9*math.sqrt(rng.random()); th=rng.random()*6.3; dup(g,(x+r*math.cos(th),y+r*math.sin(th),z+2.45+.25*(1-r/3)),(rng.random()*3,rng.random()*3,rng.random()*3),rng.uniform(.8,1.3))
    g.location=(0,0,-900); sun('sun',(.66,.30,-.50),6.2,(1,.77,.48),1.0); softbox('win',(-24,14,24),(0,0,2),14,9000,(1,.90,.74)); softbox('rim',(18,22,14),(0,0,3),8,5200,(1,.86,.62)); softbox('fr',(4,-34,22),(0,0,3),14,2600,(.90,.95,1))
    def anim(t): fl.set(t*4.4)
    return dict(cam=move(dict(pos=(-3.2,-32,17.0),tgt=(.4,0,.9),lens=46,focus=(0,-3.4,4.0),ap=.26,roll=.0),dict(pos=(1.4,-28.8,14.8),tgt=(.4,0,1.1),lens=46,focus=(0,-3.4,4.0),ap=.26)),anim=anim,ids=fl.ids,spp=34,bounces=7,anchors=dict(tea=(0,0,3.95)))
def geo(a,b,n,p=1.0): return sorted({int(round(a+(b-1-a)*(i/(n-1))**p)) for i in range(n)})
SHOTS={'s01':dict(f=(0,60),build=s01,kf=geo(0,60,11)),'s02':dict(f=(60,112),build=s02,kf=[60,68,76,84,89,90,91,92,93,94,95,97,99,102,106,111]),'s03':dict(f=(112,192),build=s03,kf=geo(112,192,11)),'s04':dict(f=(192,226),build=s04,kf=geo(192,226,8)),
 's05':dict(f=S5,build=s05,kf=[226,236,244,249,251,253,255,257,259,261,263,264,266,268,270,273,278,283]),'s06':dict(f=(284,346),build=s06,kf=geo(284,346,7)),'s07':dict(f=(346,410),build=s07,step=4),'s08':dict(f=(410,460),build=s08,kf=geo(410,460,8)),'s09':dict(f=(460,502),build=s09,kf=geo(460,502,9)),
 's10':dict(f=(502,536),build=s10,step=3),'s11':dict(f=(536,568),build=s11,kf=geo(536,568,6)),'s12':dict(f=(568,609),build=s12,kf=geo(568,609,9,1.3)),'s13':dict(f=(609,703),build=s13,kf=geo(609,703,13)),'s14':dict(f=(703,768),build=s14,kf=geo(703,768,9)),'s15':dict(f=(768,855),build=s15,kf=geo(768,855,16)),
 's16':dict(f=(855,939),build=s16,kf=[855,865,875,879,883,887,891,895,899,903,912,925,938]),'s17':dict(f=(939,1029),build=s17,kf=geo(939,1029,11)),'s18':dict(f=(1029,1110),build=s18,kf=geo(1029,1110,10))}
