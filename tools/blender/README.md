# Photoreal 3D reels (Blender)

How the 3D Curiositea reels are made, and how to make the next one. Three so far: safety match (25 Dec 2026), Husqvarna (28 Dec), Kiruna (29 Dec). Post texts are in the folder of each reel; the finished videos are in `reels/`.

## The idea

There is no graphics card in the workspace, so rendering every frame would take days. Only some frames of each shot ("keyframes", one every 4 to 10 frames) are rendered in Blender (Cycles), together with depth and an object number for every pixel. A small C program works out the frames in between: every pixel follows its own object, because the exact camera and object positions are known. Motion blur, bloom, smoke, sparks, labels and captions are added afterwards.

One reel is about 160 to 190 keyframes at 1 to 3 minutes each on two processors: 5 to 7 hours of rendering, plus 4 to 8 hours of repairs after reviews.

Where computing frames in between does not work (crowds in front of each other, wheels, hopping or falling things, lamps, needles), a box around the difficult area is rendered for real in every frame. That takes 8 to 25 seconds per frame instead of 90. Plan these boxes from the start: they saved Kiruna.

## Folders in `src/`

- `match-lib/`: base kit from the first reel (Blender helpers `bl.py`, engine `eng.py` + `engine.c`, effects `fx.c`, textures `tex.c`, props)
- `lib/`: second version. `kit.py` (materials, camera, lights), `sets.py` (benches, workshop, garden, flag), one file per prop (`saw.py`, `gun.py`, `sew.py`, `typew.py`, `bike.py`, `stove.py`, `church.py`, `kland.py`), `eng2.py` + `engine2.c` (frames in between), `comp2.py` (final picture), `ui.py` (labels, captions), `snd.py` (sound), `drive2.py` (renders keyframes), checking tools
- `husq.py`, `kiruna.py`: the scenes, one function per shot, and `SHOTS` with the keyframe lists
- `husq_comp.py`, `kiruna_comp.py`: colour, effects and labels per shot. `husq_audio.py`, `kiruna_audio.py`: sound
- `finish.sh`, `queue.sh`, `waitshot.sh`

All paths in the code are absolute: unpack `src/match-lib` to `/home/claude/work/match/lib` and the rest of `src` to `/home/claude/work/r2`.

## Setting up

```
pip install --break-system-packages bpy==5.3.1 cairocffi opencv-python-headless scipy soundfile OpenEXR
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC engine2.c -o libengine2.so -lm    # same for engine.c, fx.c, tex.c
```

Light maps (`/home/claude/work/match/hdri`) are not in the repo: the ones that ship with Blender (interior, courtyard, forest, city, sunrise, sunset, night, studio) and `pm_*.exr` from the npm package `@pmndrs/assets` (free Poly Haven maps). The `*_soft.exr` files are blurred copies used as backgrounds. Textures (`tex/`) are drawn by the scene code when they are missing.

## Steps

1. `python3 lib/drive2.py kiruna k05 prev 280,310 .5`: quick test pictures in `test/`
2. `./queue.sh` (or `drive2.py kiruna k05 final all`): keyframes. Finished ones are skipped, so it can be stopped and started again
3. `python3 kiruna_comp.py render k05`: makes `out/k05.mp4`
4. `python3 lib/midcheck.py k05 9`: finds short glitches, frame by frame. `lib/strip.py`: enlarged crops side by side
5. `python3 kiruna_audio.py`, then `./finish.sh kiruna`
6. Independent review (see `claude/reel-qa-checklist.md` in the project), fix, review again

`drive2.py ... patch all x0,y0,x1,y1` renders only a part of finished keyframes again (5 to 30 s each). `... ids` recomputes only depth and object numbers.

`drive2.py ... box 325-407 x0,y0,x1,y1` renders only that area for all frames that are not keyframes; then `python3 lib/bake.py kiruna_k06` puts it into the computed frames and stores them as keyframes. `PFX=q` before the command adds a second area to the same shot. `queue5.sh` is an example of a whole repair night.

## What went wrong, and what fixed it

- **Things that move against each other** (flower in front of a wheel, stamp over paper) left rings and dots at their borders: `clean=3`.
- **Blurred objects near the camera** pulsed between two rendered frames, because their soft edge followed the background: `fine=True` (default for Kiruna). Where a busy background shows through a very large blur, add keyframes instead (every 2 to 3 frames).
- **Small things against a far sky** (roofs, chimneys) must not get that treatment when the camera moves fast: it leaves flakes of roof in the sky. Use `fine='lamps'` there: only light sources take their glow with them.
- **Lamps** need a rim of at least 3 px (`lamps=True`, default), otherwise they double. Switch it off where gold glints in the sun.
- **Light line under a dark ridge**: `far=True`.
- **Glints on a wet floor** popped on and off: `logmix=True` fades them in log light.
- **Fast parts** (levers, needle, stamp, type bars) need a keyframe at the far end of every swing.
- **Shadows on the road** double up between keyframes when the thing that throws them rolls. Put the ground with the shadow into the box.
- **Objects that fly past each other** (houses on the map): `lib/mapplan.py` searches flights, start times and landing plots without contact; `lib/mapcheck.py check` then tests the real shapes in every frame. It takes a minute and saves a round of review.
- **Hill against sky in baked frames**: the computed depth is a mix of both and gives a light double line once haze is added. `bake.py` snaps it to one of the two; for a perfect ridge render the strip along the horizon for real as well.
- **Sharp object in front of a waving, out-of-focus flag** (crown): the motion blur step draws thin scratches along the object. Set `mb=0` for that shot.
- **Far limit of the camera**: hills were cut off at 5000 units, and the cut line jumped from keyframe to keyframe. Set `clip=30000` in the shot when there is landscape.
- **Small tumbling things** (stones): `S.uni=('chunk',)` blurs them as a whole in the direction they travel.
- **Window frames**: faces that lie in one plane turn black where they cross. Make one a little deeper.
- **A fast thing over print** (the stamp over the bill) dragged the letters along. `S.empty` names a keyframe without the thing: the blur is then laid over a clean picture of what is behind it. This made the biggest difference of all fixes.
- **Wheels** should turn less than about 30 degrees between two keyframes, otherwise their shading turns with them. Really fast wheels: `spinblur`.
- **Motion blur** wrapped around the picture edge and left a strip of 16 pixels. Fixed in `mblur`.
- **Loose things near a gap** must rest on something until they fall. **Scattered plants** must not stand inside props.
- **Open ends** of a set (end of a crack, back of a room) let the sky through. Look for bright patches in dark places.
- **Sound effects** for labels must be retimed when the labels are.
- Source notes on screen: at least 1 second, better 1.3.
- Voice: sound effects 15.5 dB and music 15 dB below it for every word.
