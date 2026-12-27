import cairocffi as cairo, numpy as np, cv2, json, math
INK=(.086,.090,.106); GOLD=(.949,.710,.267); ORANGE=(1.0,.478,.102); RED=(.843,.149,.239); GREEN=(.118,.620,.353); WHITE=(1,1,1); PAPER=(.98,.973,.953)
_c={}
def _ctx(W,H): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); return s,cairo.Context(s)
def _arr(s): a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(s.get_height(),-1,4)[:,:s.get_width()]; return a[...,[2,1,0,3]].copy()   # premultiplied RGBA
FACE={'black':('Inter Display','Black'),'xb':('Inter','ExtraBold'),'sb':('Inter','SemiBold')}
def font(c,kind,size): fam,st=FACE[kind]; c.select_font_face(f'{fam} {st}',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def twidth(t,kind,size,sp=0): s,c=_ctx(8,8); font(c,kind,size); return c.text_extents(t)[4]+sp*(len(t)-1)
def draw_text(c,t,x,y,kind,size,col,sp=0,outline=0,ocol=INK):
    font(c,kind,size); c.set_line_join(cairo.LINE_JOIN_ROUND); px=x; P=[]
    for q in t: P.append((q,px)); px+=c.text_extents(q)[4]+sp
    if outline:
        c.set_source_rgba(*ocol,.96); c.set_line_width(outline*2)
        for q,xx in P: c.move_to(xx,y); c.text_path(q)
        c.stroke()
    c.set_source_rgb(*col)
    for q,xx in P: c.move_to(xx,y); c.show_text(q)
def rrect(c,x,y,w,h,r): c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def pill(t,size=38,bg=WHITE,fg=INK,border=4,bcol=INK,kind='black',upper=False,padx=24,pady=13,r=16,sh=6,sp=0):
    k=('pill',t,size,bg,fg,border,kind,upper,padx,r)
    if k in _c: return _c[k]
    if upper: t=t.upper()
    w=twidth(t,kind,size,sp); W,H=int(w+2*padx+2*border+36),int(size*1.0+2*pady+2*border+36); s,c=_ctx(W,H); x=18;y=14;bw=W-36;bh=H-36
    c.set_source_rgba(0,0,0,.20); rrect(c,x+1,y+sh+5,bw,bh,r); c.fill(); c.set_source_rgb(*bcol); rrect(c,x,y+sh,bw,bh,r); c.fill(); rrect(c,x,y,bw,bh,r); c.set_source_rgb(*bcol); c.fill(); rrect(c,x+border,y+border,bw-2*border,bh-2*border,max(2,r-border)); c.set_source_rgb(*bg); c.fill()
    draw_text(c,t,W/2-w/2,y+bh/2+size*.362,kind,size,fg,sp); _c[k]=_arr(s); return _c[k]
def stamp(t,col=RED,size=96,border=10):
    k=('stamp',t,col,size)
    if k in _c: return _c[k]
    t=t.upper(); w=twidth(t,'black',size,size*.04); W,H=int(w+size*.9+30),int(size*1.55+30); s,c=_ctx(W,H); rrect(c,17,20,W-30,H-30,18); c.set_source_rgba(0,0,0,.28); c.fill(); rrect(c,13,13,W-30,H-30,18); c.set_source_rgba(.985,.975,.955,.97); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(border); c.stroke()
    draw_text(c,t,(W-4)/2-w/2,H/2-2+size*.362,'black',size,col,size*.04); _c[k]=_arr(s); return _c[k]
def title(parts,size=140,gap=.26):
    """parts: [(text,color)]"""
    k=('title',str(parts),size)
    if k in _c: return _c[k]
    ws=[twidth(t,'black',size,-size*.012) for t,_ in parts]; W=int(sum(ws)+size*gap*(len(parts)-1)+60); H=int(size*1.5); s,c=_ctx(W,H); x=30
    for dy,al in ((10,.55),(5,.35)):
        x=30
        for (t,_),w in zip(parts,ws):
            font(c,'black',size); c.set_source_rgba(.03,.03,.04,al); c.set_line_width(26); c.set_line_join(cairo.LINE_JOIN_ROUND); px=x
            for q in t: c.move_to(px,size*1.05+dy); c.text_path(q); font(c,'black',size); px+=c.text_extents(q)[4]-size*.012
            c.stroke(); x+=w+size*gap
    x=30
    for (t,col),w in zip(parts,ws): draw_text(c,t,x,size*1.05,'black',size,col,-size*.012,11); x+=w+size*gap
    _c[k]=_arr(s); return _c[k]
def card(t1,s1,t2,s2,bg=WHITE,fg=INK,border=4,padx=26,r=16,sh=6):
    """white label with a name and a smaller line under it"""
    k=('card',t1,s1,t2,s2,bg)
    if k in _c: return _c[k]
    w1=twidth(t1,'black',s1); w2=twidth(t2,'sb',s2); bw=int(max(w1,w2)+2*padx+2*border); bh=int(s1*1.02+s2*1.18+34+2*border); W,H=bw+36,bh+36; s,c=_ctx(W,H); x=18;y=14
    c.set_source_rgba(0,0,0,.20); rrect(c,x+1,y+sh+5,bw,bh,r); c.fill(); c.set_source_rgb(*INK); rrect(c,x,y+sh,bw,bh,r); c.fill(); rrect(c,x,y,bw,bh,r); c.fill(); rrect(c,x+border,y+border,bw-2*border,bh-2*border,r-border); c.set_source_rgb(*bg); c.fill()
    draw_text(c,t1,W/2-w1/2,y+border+13+s1*.80,'black',s1,fg); draw_text(c,t2,W/2-w2/2,y+border+13+s1*1.02+6+s2*.86,'sb',s2,(.30,.29,.28)); _c[k]=_arr(s); return _c[k]
def note(t,size=27):
    k=('note',t,size)
    if k in _c: return _c[k]
    w=twidth(t,'sb',size); W,H=int(w+44),int(size*1.75); s,c=_ctx(W,H); rrect(c,1,1,W-2,H-2,H/2-2); c.set_source_rgba(.05,.05,.06,.62); c.fill(); draw_text(c,t,W/2-w/2,H/2+size*.355,'sb',size,(.97,.96,.93)); _c[k]=_arr(s); return _c[k]
def put(im,sp,cx,cy,scale=1.0,rot=0.0,alpha=1.0):
    """im uint8 rgb; sprite premultiplied rgba; centred at cx,cy"""
    if alpha<=.003 or scale<=.01: return
    h,w=sp.shape[:2]; H,W=im.shape[:2]
    if abs(scale-1)<1e-3 and abs(rot)<1e-3 and abs(cx-round(cx))<.02 and abs(cy-round(cy))<.02 and False: pass
    r=math.radians(rot); c,s=math.cos(r)*scale,math.sin(r)*scale; bw=int(abs(w*c)+abs(h*s))+4; bh=int(abs(w*s)+abs(h*c))+4; x0=int(math.floor(cx-bw/2)); y0=int(math.floor(cy-bh/2)); M=np.float32([[c,-s,cx-x0-(c*w-s*h)/2],[s,c,cy-y0-(s*w+c*h)/2]]); q=cv2.warpAffine(sp,M,(bw,bh),flags=cv2.INTER_AREA if scale<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+bw),min(H,y0+bh)
    if X1<=X0 or Y1<=Y0: return
    q=q[Y0-y0:Y1-y0,X0-x0:X1-x0].astype(np.float32)*alpha; d=im[Y0:Y1,X0:X1]; a=q[...,3:4]/255; im[Y0:Y1,X0:X1]=np.clip(d*(1-a)+np.minimum(q[...,:3],q[...,3:4])+.5,0,255).astype(np.uint8)
def pop(t,d=.24):
    if t<0: return 0,0
    if t>=d: return 1,1
    x=t/d; s=1+2.2*(x-1)**3+1.2*(x-1)**2; return max(.05,.55+.45*s),min(1,x*3)
def punch(t,d=.13):
    if t<0: return 0,0
    if t>=d: return 1,1
    x=t/d; return 1+.75*(1-x)**2,min(1,x*2.5)
# ---------------- captions
class Captions:
    def __init__(s,words,size=72,y=1411,maxw=3,width=930):
        s.size,s.y=size,y; s.ch=[]; cur=[]
        def flush():
            nonlocal cur
            if cur: s.ch.append(cur); cur=[]
        for i,w in enumerate(words):
            tw=sum(twidth(q['text'],'xb',size) for q in cur+[w])+len(cur)*size*.27
            if cur and (len(cur)>=maxw or tw>width): flush()
            cur.append(w); 
            if w['text'][-1] in '.?!,:': flush()
        flush(); s.sp={}
        for c in s.ch:
            for w in c: s._word(w['text'],w.get('kw'))
        s.t0=[max(0,c[0]['s']-.06) for c in s.ch]; s.t1=[min(c[-1]['e']+.38,(s.t0[i+1] if i+1<len(s.ch) else 1e9)) for i,c in enumerate(s.ch)]; s.t0[0]=0.0
    def _word(s,t,kw):
        k=(t,bool(kw))
        if k in s.sp: return s.sp[k]
        z=s.size; w=twidth(t,'xb',z,-z*.012); W,H=int(w+64),int(z*1.72); out=[]
        for box in ((False,True) if kw else (False,)):
            sf,c=_ctx(W,H)
            if box: rrect(c,8,H/2-z*.62+7,W-16,z*1.24,16); c.set_source_rgba(.05,.05,.06,.92); c.fill(); rrect(c,8,H/2-z*.62,W-16,z*1.24,16); c.set_source_rgb(*ORANGE); c.fill(); draw_text(c,t,32,H/2+z*.36,'xb',z,WHITE,-z*.012)
            else:
                c.set_line_join(cairo.LINE_JOIN_ROUND); font(c,'xb',z); 
                for lw,al,dy in ((30,.13,6),(24,.20,5)):
                    px=32; c.set_source_rgba(0,0,0,al); c.set_line_width(lw)
                    for q in t: c.move_to(px,H/2+z*.36+dy); c.text_path(q); px+=c.text_extents(q)[4]-z*.012
                    c.stroke()
                draw_text(c,t,32,H/2+z*.36,'xb',z,WHITE,-z*.012,7.5)
            out.append(_arr(sf))
        s.sp[k]=(w,out); return s.sp[k]
    def draw(s,im,t):
        for c,a,b in zip(s.ch,s.t0,s.t1):
            if a<=t<b:
                g=s.size*.27; ws=[s._word(w['text'],w.get('kw'))[0]+(34 if w.get('kw') and len(c)>1 else 0) for w in c]; tot=sum(ws)+g*(len(c)-1); x=540-tot/2; k0=min(1,(t-a)/.10+(.0 if a>0 else 1)); 
                for w,wd in zip(c,ws):
                    sp=s._word(w['text'],w.get('kw'))[1]; on=t>=w['s']-(.07 if a==0 else .02); dt=t-w['s']+.02; sc=1+min(.09*math.exp(-max(0,dt)/.06),(g*.75+(16 if w.get('kw') and len(c)>1 else 0))/wd) if on else 1; al=(1 if on else .55)*(.35+.65*k0); put(im,sp[-1] if (on and w.get('kw')) else sp[0],x+wd/2,s.y+(1-k0)*10,sc,0,al); x+=wd+g
                return
