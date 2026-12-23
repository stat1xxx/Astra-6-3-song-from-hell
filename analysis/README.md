# analysis

| Script | In | Out |
|---|---|---|
| `find_heads.py` | the 39137 × 22279 Commons scan | `region.jpg` (6000 × 6000 crop), `upright.png` (the music, 3×, rotated), `pts.json` (ink blobs) |
| `read_notes.py` | `pts.json` | `reading.json`: 49 notes with line, pitch and position, plus the fitted staff of each line |
