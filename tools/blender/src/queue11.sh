#!/bin/bash
# first shot: the whole flag area for real in every frame (takes the place of the last step of queue9)
cd /home/claude/work/r2; L=out/kiruna_render.log; ok(){ echo "STEP $1 ok" >> $L; touch out/steps/$1.ok; }
until [ -f out/steps/k05all9.ok ]; do sleep 1; done
pkill -f queue9.sh; sleep 1; pkill -f "drive2.py kiruna k01 box"; sleep 2
python3 lib/drive2.py kiruna k01 box 1-74 0,1060,480,1600 && python3 lib/bake.py kiruna_k01 && ok k01all11
ok ALL9
