#!/bin/bash
# build.sh <reeldir> stills|video|final|all  (fails loudly; 'final' refuses a video older than the scene or the timing)
set -eo pipefail
S=/root/.claude/skills/synced/9447a69c-9418-4540-afc6-95c50b7cd25f_499fbc67-7a21-4212-9125-cc93302e3d20/reel-maker/scripts
d=$1; cat /home/claude/reels2/lib/lib.js $d/scene.js > $d/build/scene_full.js
vid() { rm -f $d/build/video.mp4; python3 $S/render.py $d/build/scene_full.js --timing $d/build/timing.json --out $d/build --video; test -s $d/build/video.mp4 || { echo "VIDEO RENDER FAILED"; exit 1; }; }
fin() { for f in $d/scene.js $d/build/timing.json /home/claude/reels2/lib/lib.js; do [ $d/build/video.mp4 -nt $f ] || { echo "STALE VIDEO: older than $f"; exit 1; }; done
  python3 $S/make_audio.py --vo $d/build/vo.wav --meta $d/build/meta.json --music ${1:-story} --music-db ${2:--14} --sfx low --video $d/build/video.mp4 --final $d/build/final.mp4
  python3 $S/qa_reel.py $d/build/final.mp4 --meta $d/build/meta.json --timing $d/build/timing.json --out $d/build/qa || true; }
case $2 in
 stills) python3 $S/render.py $d/build/scene_full.js --timing $d/build/timing.json --out $d/build --stills ${3:-auto} --guides ;;
 video) vid ;;
 final) fin $3 $4 ;;
 all) vid; fin $3 $4 ;;
esac
