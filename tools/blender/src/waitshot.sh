#!/bin/bash
# waitshot.sh reel shot n : wait until n keyframes are there and the renderer has left the shot, then composite it
cd /home/claude/work/r2; r=$1; s=$2; n=$3; d=plates/$s; [ $r = kiruna ] && d=plates/kiruna_$s
while [ $(ls $d/k*.npz 2>/dev/null | grep -vc tmp) -lt $n ] || pgrep -f "drive2.py $r $s final" >/dev/null; do sleep 4; done
python3 ${r}_comp.py render $s 2>&1 | grep -E "done|Error"; python3 lib/tcheck.py out/$s.mp4 test/tc_$s.jpg 2>&1 | tail -1
