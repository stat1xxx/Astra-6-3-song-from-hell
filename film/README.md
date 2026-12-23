# film

`render.py` draws the 37-second film. The camera works in the coordinates of the full scan and blends three resolutions of it (whole triptych at 1/16, Hell panel at 1/4, the sinner at full size), so the dive from ×1 to ×105 never shows an edge or a jump. The path is one continuous zoom in log scale through four waypoints, with the turn to upright only in the last quarter. `sound.py` builds the score: drone, bells, a whoosh per stage, a tick per note found, then the melody on a plucked lute with a low choir and a frame drum on every 6/8 beat.

```bash
python sound.py && python render.py out.mp4
ffmpeg -i out.mp4 -i sound.wav -c:v copy -c:a aac -shortest final.mp4
```
Inputs (`L0.jpg`, `L1.jpg`, `region.jpg`, `reading.json`) come from `analysis/`.
