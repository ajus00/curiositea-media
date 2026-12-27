#!/bin/bash
# renders everything that is still missing; safe to start again at any time
cd /home/claude/work/r2
exec 9>/tmp/queue.lock; flock -n 9 || exit 0
one(){ for k in 1 2 3; do python3 lib/drive2.py $1 $2 final all >> out/$1_render.log 2>&1 && return; sleep 2; done; }
for s in s13 s01 s16 s17 s15 s18 s05 s04 s06 s09 s10 s11 s12 s14; do one husq $s; done
echo ALLDONE >> out/husq_render.log
for s in k01 k03 k05 k06 k07 k02 k09 k12 k08 k14 k10 k11 k13 k15 k16 k04; do one kiruna $s; done
echo ALLDONE >> out/kiruna_render.log
