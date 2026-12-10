# Motion – calm, motivated camera (owner's call 2026-12-07: no bumps, no jitter, no hard punch-ins)

Research basis (Dec 2026): Instagram ranks on watch time and skip rate (share of viewers who leave in the first 3 s), so the
opening must move and pose a question at once. For still images, the documentary craft is the Ken Burns approach: slow pans and
zooms with ease-in/ease-out, used to *look for the small but important things* at the moment the narration mentions them.
Tested and rejected for this account: settle-bump after cuts, line boil, fast 2× punch-ins (felt jumpy), AI image-to-video
(≈4,600 credits / 5 s and it broke the style), 2.5D parallax from generated art (scripts/layers.py: faint doubled lines at figure edges).

## Rules (scripts/reel.py does the work; you set the numbers in post.json)
1. **Opening (hook).** `frames[0].intro`: start a little closer on the telling detail (zoom ~1.35–1.45, focus on the object)
   and ease back over ~2.5–3 s while the first line plays. The on-screen question line appears at once (`onscreen_at: 0`).
   The first spoken words do the hooking; the picture just must already be moving.
2. **Motivated glides, not cuts.** Inside one drawing, `shots` move the camera to the next point of interest when the line that
   mentions it starts: `{"line": 2, "focus": [x, y], "zoom": [1.35, 1.4]}`. The camera travels there in 1.5 s with a smooth
   ease-in/ease-out, then keeps drifting slowly. Keep zooms between 1.0 and ~1.5. 1–2 shots per drawing is plenty.
3. **Always a slow drift.** Every shot has a small push (`zoom` from → to, e.g. 1.0 → 1.05). Never a static hold, never fast.
4. **Between drawings:** the 0.4 s soft dissolve (automatic).
5. **Words light up as they are spoken** (word-by-word subtitles from the voice timings, automatic after align.py).
6. **End:** last shot holds on the turn with a slow push, ~1.5 s after the last word.

Focus points are in the drawing's own coordinates (0–1 across the artwork), also for padded 4:5 art.
When the camera is zoomed past 1.12 (was 1.25 until 2026-12-10), the text automatically gets a flat paper card so art never runs under the copy.
`examples/bedtime-repair-reel/post.json` is the reference setup.
