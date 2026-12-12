# Playbook – live rules for @goodtoooknow

The daily batch follows these rules. They override the skill's defaults. The weekly review updates them: one line per rule, with the date and the evidence.

## Current rules
- Length 20–35 s, 9–13 lines, voice af_heart ×1.15, 110 bpm bed. (default, 2026-12-06)
- Hook: bold claim + climax visual in frame 0. (default)
- CTA: "Send this to [specific person]". (default)
- Categories rotate: design-history, everyday-science, safety, body, space-nature. (default)
- Posting slots (Oslo): 13:00, 16:00, 19:00, 21:00. (user, 2026-12-07)
- Posting mode: auto (user, 2026-12-07: publish 4 a day without approval)
- Platforms: Instagram reel + TikTok, same video, same slot. TikTok caption: searchable first sentence, 1 fact, CTA, Sources/Voiceover line, 5 hashtags incl. #learnontiktok. (user, 2026-12-07)
- Shared TikTok + Reels safe zone (user, 2026-12-10): everything inside x 90–960, y 230–1600 of 1080×1920. tools/kit.py does it automatically: stage scaled 0.86 around x=525 (clear of TikTok's right-hand button rail), brand pill at y 236 (below IG's top bar), captions at y≈1370, max width 840. Draw scenes in the usual 1000 px stage (x 40–1040); never place art outside the stage. Check stills against the safe zone before rendering.
- Voice: ElevenLabs Alice, eleven_v4. (user, 2026-12-07)

## Craft rules (from daily reviews)
- Main object ≥ 55% of frame width, fill y 380–1300; no large empty areas. (daily review 2026-12-07)
- Illustrations with depth: gradient fills, soft shadow, highlights, 2–3 tones per object. (2026-12-07)
- Badges/icons never overlap text; check every frame on the contact sheet. (2026-12-07)
- Continuous motion on every line; nothing static > 1.5 s. (2026-12-07)
- Length 24–30 s for now (cold-start completion rate). (2026-12-07)
- CTA frame complete within 0.4 s; last line loops back to the hook. (2026-12-07)
- Hard cap: ≤ 72 spoken words, 9–10 lines; check the measured take is ≤ 30 s before rendering (posted 12-07 reels ran 33–39 s). (2026-12-08)
- Every scene has a ground/context plane filling to y≈1300; hero object ≥ 65% of width; never a lone shape or a bare number on navy. (2026-12-08)
- Hook keyword line ≥ 120 px. (2026-12-08)
- Hook has a visible event at 0.6–1.2 s (drop, chop, splash, pulse + SFX) and a second change by ~2.5 s; the cover frame alone is not the hook. Evidence: 12-07 TT avg watch 4.7–7.4 s (13–22 %) and 12-08 reels showed the same frame at 0.2/1/2.5 s. (2026-12-09)
- The concrete number or "aha" visual lands by ~4–6 s (line 1–2), not in the second half. (2026-12-09)
- Use k.floor() (or a drawn ground: road, water, board) on every scene; no figure floats over bare navy below y≈1100. (2026-12-09)
- ≥ 5 distinct compositions per reel (wide → close-up/cut-away → diagram → comparison → result); never the same drawing at the same scale for > 3 lines. Evidence: 12-09 ice and finger reels showed one drawing on 6/7 sampled frames. (2026-12-10)
- Hook event by 0.8 s must change ≥ 30 % of the frame (crack, split, fold, flash), not a small nudge. Evidence: 12-09 manhole/onion 1 s frame ≈ 0.2 s frame. (2026-12-10)
- Hero ≥ 70 % of frame width; stage filled to y≈1320 (supersedes 65 %). (2026-12-10)
- Safe-zone scale (0.86) shrinks everything: draw the hero ≥ 880 px wide in stage coordinates and check its width in screen pixels on the contact sheet. Evidence: 12-10 v2 heroes were 25–40 % of frame width. (2026-12-11)
- No full-frame white wash: hook events are coloured bursts/rings + shake; any k.flash ≤ 0.15 s and ≤ 0.35 strength. Evidence: 3 of 4 12-10 reels showed a faded grey frame at 1 s. (2026-12-11)
- Labels ≥ 44 px (stage) on solid pills, max 3 per scene. Evidence: 12-10 diagram labels rendered at ~15–20 px. (2026-12-11)
- Second beat by ~2.2 s: hook line ≤ 9 spoken words and the hook event leaves a lasting state change (no overlay that fades back to the cover). Evidence: 12-11 reels showed the cover picture again at 2.5 s in 4/4. (2026-12-12)
- Full-bleed by default: ≥ half the scenes per reel draw edge-to-edge (x 40–1040, y≈580–1340) with a ground plane; rounded card panels only for side-by-side comparisons. Evidence: 12-11 reels used the same 1000×720 card on every line. (2026-12-12)

## Lessons from data
- Early read (18–24 h, n=4 reels): IG viewers watch ~2× longer than TT (9–14 s vs 5–7 s). TT gives every reel the same ~250-view test pool; none broke out. Lightning (usable rule + number) was best on IG and got the only share/save. Not yet a rule. (2026-12-09)

- Day 4 (n=8 reels with IG data): IG 100–210 views per reel, TT capped ~250. Usable rule + number (lightning) and 'wait, really?' facts (moon: 14 TT likes) lead; 38.6 s plane reel had the lowest IG watch % (15 %). Shorter reels keep the same absolute watch time. (2026-12-10)

- Day 5 (12-09 reels, ~20 h): IG avg watch rose to 8.5–11.8 s (29–47 %) after the hook-event + early-number rules, vs 6–11 s (15–33 %) before; views still 130–150. Best: manhole (shortest, clearest 5-step progression). IG carousels: last 3 all rejected as "potential spam". (2026-12-11)
- Day 6 (12-10 reels): IG avg watch fell to 7.6 s (26 %) from 10.5 s on 12-09 – the batch with shrunken heroes + white-wash flashes; craft regressions cost watch time directly. TT: every reel still capped ~250; body tips and 'why is X' science lead on TT likes. (2026-12-12)

## Tried, didn't win
(none yet)

## Banned patterns
- Topics or claims that couldn't be confirmed in two opened sources.
