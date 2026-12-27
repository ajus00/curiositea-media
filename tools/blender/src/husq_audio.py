import sys; sys.path[:0]=['/home/claude/work/r2/lib']
from snd import *; from husq_comp import SH,NF
B='/home/claude/work/r2/husq/build/'; X=Mix(NF/30,B+'timing.json',B+'vo.wav','/home/claude/work/r2/out/husq_stems'); add,cue=X.add,X.cue; S={n:a/30 for n,a,b in SH}
# 1 saw: starts at full throttle, settles to idle under the voice
add(engine(2.05,lambda t: 46+118*math.exp(-max(0,t-.28)/.20)*(1 if t>.0 else 0)+14*math.sin(t*9)*(t>1),.7,.05)*env(2.05,.01,.12),0,-14.5,.1,.10); add(clack(),1.95,-20,-.2)
# 2 flintlock
q=cue('guns')+.045; add(click(1500,.05),q-.07,-17,-.3); add(clack(.12),q-.005,-9.5,-.05,.3); add(scrape(.16),q,-13,0); add(flare(.95,.7),q+.045,-10,.05,.3); add(crackle(.7,60,decay=.2),q+.06,-20,.1)
# 3 the rack: soft marching drum
for i in range(14):
    t=S['s03']+.10+i*.215; k=i%4; add(snare(),t,-30 if k else -26,-.35,.5)
    if k==3: add(snare(.10),t+.107,-33,-.35,.5)
add(thud(58),cue('1689')-.02,-15,0,.3); add(click(2200,.09,60),S['s03']+.9,-30,.5,.5)
# 4 crown, 5 orders and stamp
add(shimmer(1.4),S['s04']+.05,-25,.2,.6); add(glass(2350,1.5),cue('crown')-.02,-22,0,.6); add(paper(.45),S['s05']+.02,-25,-.3); add(pencil(.9),S['s05']+.12,-31,-.3)
h=264/30; add(thud(66,.4),h,-8.5,0,.25); add(woodhit(210),h,-13,0,.2); add(paper(.3),h+.18,-27,.2)
# 6 drawing
add(pencil(1.75),9.60,-24,.2,.25); add(whoosh(.35),S['s06']-.1,-30); add(glass(2640,1.2),cue('new')-.02,-26,.1,.5)
# 7, 8 sewing machine, one stitch every 0.3 s
def stitch(t,db):
    add(clack(.07),t,db,-.15,.12); add(click(900,.05,70),t+.075,db-6,.1,.12); add(click(3000,.03,160),t+.15,db-9,0,.1)
n=0
while S['s07']+(n+.5)*.3<S['s08']-.05: stitch(S['s07']+(n+.5)*.3,-20); n+=1
n=0
while S['s08']+(n+.5)*.3-.1<S['s09']-.05: stitch(S['s08']+(n+.5)*.3-.1,-22); n+=1
add(lp(engine(S['s09']-S['s07'],22,.2,.05,50,900),700)*env(S['s09']-S['s07'],.1,.1),S['s07'],-30); add(thud(58),cue('1872')-.02,-16,0,.3)
# 9 stove, 10 typewriter, 11 bicycle, 12 motorcycle
add(bed(1.42),S['s09'],-23); add(crackle(1.4,26,900,6000),S['s09'],-22,-.2); add(hiss(1.4),S['s09'],-32,-.3); add(clack(.10),S['s09']+.02,-24,.3,.3)
for i in range(4): t=S['s10']+.10+i*.27+.115; add(clack(.08),t,-13+(-1.5 if i%2 else 0),(-.3,.0,.3,.1)[i],.2); add(click(1400,.04),t-.05,-24,-.2)
add(ding(2750,.9),S['s10']+1.12,-23,.4,.5); add(bikebell(),S['s11']+.02,-21,.2,.4); add(ticks(1.0,26,2600),S['s11'],-32,-.2,.15)
add(engine(1.5,lambda t: 15+17*min(1,max(0,(t-.25)/.5)),.9,.05,45,2600,4)*env(1.5,.04,.15),S['s12'],-15.5,0,.15)
# 13 the first saw bites
d=S['s14']-S['s13']; add(engine(d+.05,lambda t: 92+16*math.sin(t*5.1)-14*math.sin(t*1.7+1)+(26 if t<.25 else 0),1.0,.09,70,4600,7)*env(d+.05,.02,.10),S['s13'],-15,-.05,.12); add(nrm(bp(nz(d),1500,7500))*env(d,.1,.1),S['s13'],-29,-.2); add(debris(d,90),S['s13'],-31,-.4); add(thud(56),cue('1959')-.02,-13,0,.3)
# 14 rings
a,b=cue('two')-.06,cue('years')-.02; add(ticks(b-a,lambda u: 14+34*u,2400),a,-25,.0,.2); add(thud(60,.45),b,-10.5,0,.3); add(glass(1980,1.4),b,-24,.2,.6); add(birds(1.9,5,8),S['s14'],-34,.5,.5)
# 15 lawn
d=S['s16']-S['s15']; add(birds(d,10),S['s15'],-27,.4,.5); add(nrm(np.sin(2*np.pi*233*T(d))+.4*np.sin(2*np.pi*466*T(d)+1)+.8*nrm(bp(nz(d),500,2600)))*env(d,.15,.2),S['s15'],-32,-.1); add(gravel(d,60),S['s15'],-39,-.1)
# 16 sight
add(whoosh(.6,200,1800),cue('still')-.25,-26,0,.3); add(click(2100,.08,70),cue('gun')-.03,-17,0,.35); add(thud(62,.4),cue('gun'),-11,0,.3); add(wind(2.7),S['s16'],-37)
# 17 pops, 18 tea
for i in range(8): add(pop_(),31.47+i*.115,-19,(-.4,.4)[i%2],.15)
add(glass(3050,1.0),S['s18']+.10,-20,.25,.4); add(glass(2480,.9),S['s18']+.20,-25,.3,.4); add(hiss(1.8),S['s18'],-39)
for t in (1.09,cue('rifle')+.02,cue('crown')-.02,S['s06']+.02,cue('something')+.02,cue('sewing'),cue('stoves')-.03,cue('typewriters')-.03,cue('bicycles')-.03,cue('motorcycles')-.03,cue('first')+.02,cue('today'),cue('robot'),cue('logo')-.06,S['s17']+.04,35.42,35.70): add(pop_(),t,-22,0,.15)
X.render(join_music([('story',0,7)],NF/30),SH)
