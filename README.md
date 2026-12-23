# The song on the sinner

*A 500-year-old painting, one damned man, music on his buttocks — 49 notes in 6 lines, read off the paint and played back.*

| Film | What it does |
|---|---|
| [![preview](media/preview.webp)](media/astra-song-from-hell.mp4) | ASTRA 6.3 starts on the whole of Bosch's *Garden of Earthly Delights*, dives ×105 into the Hell panel, turns the sinner under the harp so his music lies flat, rebuilds the staff on his skin, reads every note and plays it. [Melody alone](media/melody.mp3). |

**Contents** · [Abstract](#abstract) · [Findings](#findings) · [1. Background](#1-background) · [2. Methods](#2-methods) · [3. Results](#3-results) · [4. Checks](#4-checks) · [5. Community review](#5-community-review) · [6. Limitations](#6-limitations) · [Reproduce it](#reproduce-it) · [FAQ](#faq) · [Statements](#statements) · [References](#references)

---

## Abstract

In the right-hand panel of Hieronymus Bosch's *The Garden of Earthly Delights* (c. 1500, Museo del Prado), a sinner lies crushed under a lute and a harp. Painted across his buttocks is a block of music notation. The notes are real brushwork; what they were meant to sound like has never been settled. A 2014 transcription by a university student went viral, but it remains one reading among many.

ASTRA 6.3 made its own. Working from a 39137 × 22279 px public-domain scan, it cut out the sinner, rotated the music upright, separated note heads from paint cracks, sorted them into **6 lines of music**, fitted a sloped five-line staff to each line so the heads fall onto lines and spaces, and read every head as a pitch using the period convention of **C on the second line**. It found **49 notes** spanning **one octave (B3–B4)**, centred on **C and E**, and played them in a lilting 6/8.

## Findings

| # | Finding | Value |
|---|---|---|
| F1 | Note heads read | **49** |
| F2 | Lines of music | **6** (5, 4, 10, 6, 20, 4 notes) |
| F3 | Range | **B3 – B4** (one octave) |
| F4 | Most frequent pitches | **C4 and E4**, 10 each |
| F5 | Staff spacing on the skin | **28.5 px** at 3× (≈ 9.5 px in the scan) |
| F6 | Zoom from whole triptych to the notes | **×105** |
| F7 | Length played | **16.2 s** in 6/8 at ♪ = 0.21 s |

---

## 1. Background

| Item | Value | Source |
|---|---|---|
| Painting | *The Garden of Earthly Delights*, triptych | Museo del Prado, Madrid |
| Painter | Hieronymus Bosch (c. 1450–1516) | [1] |
| Date | c. 1490–1510 | [1] |
| Where | Right panel (Hell), lower left, under the harp | — |
| Scan used | 39137 × 22279 px, public domain | Wikimedia Commons [2] |
| Earlier reading | 2014, student transcription, "C on the second line" | [3] |

A 2026 fact-check rates the painted staff as established and the 2014 tune being Bosch's own melody as unverified [4]. There is no agreed transcription.

## 2. Methods

```mermaid
flowchart LR
    A[full scan<br/>39137 × 22279] --> B[cut 600 × 600 px<br/>around the sinner]
    B --> C[upscale ×3<br/>rotate 288°]
    C --> D[ink vs. skin<br/>morphological close]
    D --> E[note heads<br/>blobs > 900 px²]
    D --> F[crowded cluster<br/>picked head by head]
    E --> G[6 lines of music<br/>by sloped offset]
    F --> G
    G --> H[staff fit per line<br/>spacing 28.5, slope 0.265]
    H --> I[pitch<br/>C on 2nd line]
    I --> J[6/8 playback<br/>lute + low choir]
```

**Finding the heads.** The skin's brightness is estimated with a large morphological close, which erases thin ink. Ink is anything at least 60 grey levels darker than that estimate. An opening with a 15 px disk keeps the filled heads and drops staff lines and cracks. Heads larger than 900 px² are kept. In the lower right the heads touch each other and lie in shadow; those 20 were placed one by one.

**Lines and staves.** Heads are grouped by their offset from a common slope (0.22). For each line of music, a five-line staff with spacing 28.5 px and slope 0.265 is shifted until the heads land as close as possible to lines and spaces.

**Pitch.** Positions are counted in half-spaces from the staff's middle line. The second line from the bottom is C4, so the bottom line is A3.

**Rhythm.** Every head on the skin has the same shape, so the painting gives no reliable note values. ASTRA plays them in 6/8, long–short, with a dotted quarter at each line end.

## 3. Results

![where](figures/01-where.png)

**Figure 1.** The Hell panel. The music is inside the box, on the sinner under the harp.

![staves](figures/02-staves-on-skin.png)

**Figure 2.** The music turned upright. Circles are the 49 note heads, one colour per line of music; the thick line of each staff is C.

| Line | Notes |
|---|---|
| 1 | B3 E4 C4 A4 E4 |
| 2 | C4 C4 B4 F4 |
| 3 | F4 G4 C4 B3 D4 G4 B3 C4 A4 B4 |
| 4 | E4 D4 E4 A4 C4 B4 |
| 5 | B3 A4 E4 C4 E4 C4 D4 E4 F4 G4 C4 D4 G4 F4 D4 G4 D4 A4 A4 B4 |
| 6 | E4 E4 C4 E4 |

![melody](figures/03-melody.png)

**Figure 3.** The reading as a piano roll, coloured by line.

## 4. Checks

| Check | Result |
|---|---|
| Heads that sit on a line or a space after fitting (mean squared offset, 0 = perfect, 0.083 = random) | 0.017 – 0.059 per line |
| Range fits one staff | yes, B3 – B4 |

## 5. Community review

| Objection | Response |
|---|---|
| "That's not the 2014 version." | Correct. This is a separate reading from the scan; both depend on choices the painting doesn't fix. |
| "The rhythm is invented." | Yes. The heads are all the same shape, so any rhythm is an interpretation. |
| "Bosch was joking." | Possibly. He still painted a staff and noteheads, not random dots. |
| "Is it really a butt?" | Yes. Bosch left no room for doubt. |

## 6. Limitations

- Paint cracks, curvature of the body and shadow make some heads ambiguous; 20 of the 49 were placed by eye.
- Staff lines are faint, so the staves were fitted to the heads rather than traced.
- The clef is assumed. A different clef shifts every pitch by the same amount.
- Note order follows left-to-right position within each line; overlapping heads may be swapped.

## Reproduce it

```bash
pip install -r requirements.txt
python analysis/find_heads.py The_Garden_of_earthly_delights.jpg   # from Wikimedia Commons
python analysis/read_notes.py
python figures/make_figures.py
# the film: see film/README.md
```

## FAQ

**Is this the real song?** Nobody knows what Bosch intended. This is one careful reading.

**Why does it sound dark?** The line jumps between B and F, the interval medieval theorists called *diabolus in musica*. It is in Hell, after all.

**Can I sing it?** `data/notes.csv` has every note.

## Statements

**Images.** *The Garden of Earthly Delights* is in the public domain; scan from Wikimedia Commons.
**Code.** MIT.
**Conflicts of interest.** None. The sinner was not consulted.

## References

1. Museo Nacional del Prado. *The Garden of Earthly Delights*, Hieronymus Bosch.
2. Wikimedia Commons. *File:The Garden of earthly delights.jpg* (39137 × 22279).
3. artnet News (2014). Student transcribes "butt song" from Bosch's Garden of Earthly Delights.
4. Ancient Origins (2026). 500 Years On, Bosch's Butt Song From Hell Is Still a Guess.

---

<sub>ASTRA 6.3 / GPT-6.3 is a staged concept used for entertainment content. The film and this repository were made by a person with ordinary tools; the painting, the scan and the method are real.</sub>
