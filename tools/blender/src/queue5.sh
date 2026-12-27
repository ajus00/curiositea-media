#!/bin/bash
# round 2 repairs after the first review. every step leaves a marker, so a stopped run continues where it was
cd /home/claude/work/r2; exec 9>out/queue5.lock; flock -n 9 || exit 0; mkdir -p out/steps; L=out/kiruna_render.log
while ! grep -q ALLDONE4 $L; do sleep 5; done
st(){ n=$1; shift; [ -f out/steps/$n.ok ] && return; for k in 1 2; do "$@" >> $L 2>&1 && { touch out/steps/$n.ok; echo "STEP $n ok $(date +%H:%M)" >> $L; return; }; sleep 2; done; echo "STEP $n FAILED" >> $L; }
D="python3 lib/drive2.py kiruna"
st k10patch $D k10 patch all 0,0,1116,410
st k14final $D k14 final all
st k15patch $D k15 patch all 0,600,1116,1640
st k07patch $D k07 patch all 0,870,1116,1210
st k01patch $D k01 patch all 0,1030,1116,1370
st k01box $D k01 box 43-58 0,1060,480,1600
st k01bake python3 lib/bake.py kiruna_k01
st k02patch $D k02 patch all 0,0,1116,1250
st k02box $D k02 box 76-117 440,1165,1116,1500
st k02bake python3 lib/bake.py kiruna_k02
st k06patch $D k06 patch all 30,1215,970,1810
st k06box $D k06 box 361-363,377-379 0,600,1116,1290
st k06bake python3 lib/bake.py kiruna_k06
st k05patch $D k05 patch all 0,0,1116,520
st k05box $D k05 box 269-312 270,1010,740,1968
st k05bake python3 lib/bake.py kiruna_k05
st k09box $D k09 box 604-640 880,880,1116,1340
st k09bake python3 lib/bake.py kiruna_k09
st k11kf $D k11 final 748,755,763,766,770,774,778,781,785,789,792,796,800,804,807
echo ALLDONE5 >> $L
