import sys; sys.path[:0]=['/home/claude/work/r2/lib']
from snd import *; from kiruna_comp import SH,NF,PAID
B='/home/claude/work/r2/kiruna/build/'; X=Mix(NF/30,B+'timing.json',B+'vo.wav','/home/claude/work/r2/out/kiruna_stems'); add,cue=X.add,X.cue; S={n:a/30 for n,a,b in SH}; D={n:(b-a)/30 for n,a,b in SH}
heavy=lambda d,db,t,p=0: (add(rumble(d+.1),t,db,p,.15),add(engine(d+.1,31,.35,.03,40,700,9)*env(d+.1,.2,.2),t,db-5,p,.15))
# 1 convoy, 2 wheels
heavy(D['k01'],-17,0,.1); add(wind(D['k01']+.2),0,-32,-.3); add(flap(D['k01']),0,-24,-.5,.1); add(thud(48,.6),0,-14,0,.4); add(crowdn(D['k01'],5,8),0,-34,-.5); add(whoosh(.45),S['k02']-.2,-25); heavy(D['k02'],-14.5,S['k02'],.1); add(gravel(D['k02'],190),S['k02'],-24,.1); add(cracks(1.2,5,8),S['k02']+.2,-29,.2,.5); add(bell(392,2.0,1.6),cue('Church')-.02,-23,0,.6)
# 3 mine, 4 tunnel
add(whoosh(.5,150,1500),S['k03']-.2,-25); add(drone(D['k03']+D['k04']),S['k03'],-24,0,.5); add(thud(50,.6),cue('iron')-.02,-13,0,.5); 
for i,q in enumerate((.6,1.5,2.4,3.1)): add(woodhit(180+30*i),S['k03']+q,-26,(-.5,.4,-.3,.5)[i],.8)
add(engine(D['k04']+.1,lambda t: 38-3*t,.7,.04,40,1400,5)*env(D['k04']+.1,.08,.2),S['k04'],-19,.1,.6)
for i,q in enumerate((.12,.62,.97,1.31)): add(drip(1300+260*i),S['k04']+q,-22,(-.6,.5,-.2,.6)[i],1.0)
# 5 crack
add(rumble(D['k05'],24,110,9),S['k05'],-11,0,.3); add(cracks(D['k05'],30,3),S['k05'],-13,0,.3); add(debris(D['k05'],70),S['k05']+.1,-24,.2); add(boom(1.2),cue('cracks')-.02,-11,0,.3)
# 6 the map: little wooden taps as the houses arrive
import numpy as _n; r_=_n.random.default_rng(12); add(paper(.4),S['k06']+.02,-27,-.2)
import json as _j
for h in sorted(_j.load(open('/home/claude/work/r2/tex/mapplan.json'))['houses'],key=lambda h:h['t0']): add(woodhit(260+int(r_.integers(0,260))),S['k06']+h['t0']+.92,-25+r_.uniform(-3,2),r_.uniform(-.1,.5),.2)   # one tap when each house touches its plot
add(whoosh(1.2,300,2200),cue('moving',1)-.1,-29,.2); add(glass(2100,1.2),cue('east')-.02,-25,.3,.5)
# 7 bells
for i in range(3): add(bell(330,3.4,.8),S['k07']+.10+i*1.12,-19 if i else -17,(-.15,.15)[i%2],.7)
heavy(D['k07'],-23,S['k07']); add(wind(D['k07']),S['k07'],-34); add(birds(D['k07'],5,9),S['k07'],-35,.5,.5)
# 8 weight, 9 wheels
a,b=cue('672')-.06,cue('tonnes')-.02; add(ticks(b-a-.15,lambda u: 26-12*u,2000),a,-26,0,.2); add(thud(44,.7),b,-8.5,0,.4); add(cracks(.5,5,12),b+.03,-24,.2,.3); add(woodhit(190),cue('wood')-.03,-17,0,.3); add(whoosh(.4),S['k09']-.18,-26); heavy(D['k09'],-14,S['k09']); add(gravel(D['k09'],230),S['k09'],-20,-.1,.1); add(thud(52,.5),cue('224')-.04,-11,0,.3)
# 10 air, 11 dial, 12 crowd, 13 crown
add(wind(D['k10'],140,700),S['k10'],-26); heavy(D['k10'],-27,S['k10']); add(whoosh(.5,200,1800),S['k10']-.2,-26); add(engine(D['k11'],13,.4,.05,40,900,3)*env(D['k11'],.05,.1),S['k11'],-24)
for i in range(6): add(click(2400,.05,130),S['k11']+.14+i*.31,-26,.1,.2)
add(crowdn(D['k12']+D['k13']-.2,7,60),S['k12'],-19,0,.35); add(flap(D['k12']),S['k12'],-29,-.4); heavy(D['k12'],-25,S['k12']); add(shimmer(1.5),S['k13']+.05,-24,.2,.6); add(glass(2350,1.6),cue('king')-.03,-20,0,.6)
# 14 bill, 15 dusk, 16 tea
add(paper(.45),S['k14']+.02,-25,-.3); add(woodhit(150),S['k14']+.12,-24,-.4,.2); add(thud(66,.4),PAID,-8.5,0,.25); add(woodhit(210),PAID,-13,0,.2); add(coins(.5,4),PAID+.12,-25,.3,.3); add(wind(D['k15'],160,600),S['k15'],-33)
for i in range(5): add(pop_(),33.9+i*.26,-19,(-.4,.4)[i%2],.15)
add(bell(330,2.6,1.0),S['k15']+.15,-29,-.3,.9); add(woodhit(240),S['k16']+.10,-17,.1,.3); add(woodhit(330),S['k16']+.21,-22,.2,.3); add(hiss(1.7),S['k16'],-39); add(birds(2.0,4,3),S['k16'],-33,.5,.5)
for t in (cue('Church')-.02,cue('Kiruna')+.1,cue('deeper')-.02,cue('town',1)-.05,cue('moving',1)-.02,cue('August'),cue("church's"),cue('five')-.02,cue('two')-.02,cue('half')-.02,cue('hour')-.05,cue('Thousands')-.02,S['k14']+.03,S['k15']+.04,37.20,37.46): add(pop_(),t,-22,0,.15)
X.render(join_music([('curious',0,5),('tense',S['k03'],7),('story',S['k06'],9)],NF/30),SH,sfx_lim=15.5,mus_lim=15.0)
