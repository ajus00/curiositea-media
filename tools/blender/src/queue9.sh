#!/bin/bash
# repairs after review round 2
cd /home/claude/work/r2; L=out/kiruna_render.log; ok(){ echo "STEP $1 ok" >> $L; touch out/steps/$1.ok; }
until [ -f out/steps/k10all.ok ]; do sleep 3; done
[ -d plates/_k06_r2 ] || mv plates/kiruna_k06 plates/_k06_r2
D="python3 lib/drive2.py kiruna"
$D k06 final && ok k06kf9; $D k06 box 325-410 0,440,1116,1400 && python3 lib/bake.py kiruna_k06 && ok k06all9
$D k13 box 865-907 90,600,1010,1400 && python3 lib/bake.py kiruna_k13 && ok k13all9
$D k14 patch all 80,60,1116,1180 && ok k14p9
$D k07 box 413-514 20,1215,1000,1440 && python3 lib/bake.py kiruna_k07 && ok k07all9
mkdir -p plates/_k05_old; for f in 304 305 306 307 308 309 310 311 312; do [ -f plates/kiruna_k05/p$f.npz ] && mv plates/kiruna_k05/p$f.npz plates/_k05_old/; done
$D k05 patch 268,273,278,283,288,293,298,303 458,1100,778,1504 && $D k05 patch 308,313,318,323 270,1010,740,1968 && $D k05 box 304-312 270,1010,740,1968 && PFX=q $D k05 box 269-303 458,1100,778,1504 && python3 lib/bake.py kiruna_k05 && ok k05all9
PFX=q $D k01 box 1-74 160,1080,460,1330 && python3 lib/bake.py kiruna_k01 && ok k01q9
ok ALL9
