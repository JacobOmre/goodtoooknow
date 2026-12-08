---
name: mom-same-posts
description: Research, write, illustrate, voice and publish "Mom, Same." (@heymomsame) Reels/TikToks and carousels in English, run the daily batch via Buffer, and run the weekly review. Use for any Mom, Same. post, batch or review task.
---

# Mom, Same. posts

Short illustrated stories where moms recognise themselves: one scene, one feeling, one small believable turn.
Two formats: a 30–45-second Reel/TikTok (3–6 illustrated frames, AI voiceover, subtitles) and a 5–7-slide carousel.
Artwork is generated per post in one fixed look (colored pencil + matte gouache, cream/plum/terracotta/dusty rose);
all lettering is typeset by the scripts in DM Serif Text / DM Sans.

Read before any work:
- `references/brief.md` – the owner's editorial brief. It wins on voice, research and safety.
- `references/playbook.md` – formulas for both formats, caption template, words to cut, topic filter.
- `references/visual-style.md` – the look, palette, layout zones and the exact image-generation workflow + STYLE BLOCK.
- `references/motion.md` – how every Reel moves: calm, motivated camera (gentle opening pull-back, eased glides to what the voice mentions, word-by-word subtitles). No bumps, jitter or hard punch-ins.
- `references/improvement-loop.md` before any batch or review. The media repo's `strategy/playbook-live.md` overrides the defaults here.
`examples/bedtime-repair-reel` (40 s, reference motion setup: intro + glides), `examples/touched-out-reel` and `examples/touched-out-carousel` are complete post.json files (research note included). Copy their structure; copy the motion setup from bedtime-repair-reel.

`SKILL_DIR` = this skill's base directory. Work in `work/<slug>/`.

## Make one post
1. `bash $SKILL_DIR/scripts/setup.sh` (Pillow, numpy, soundfile, DM fonts).
2. **Find the moment.** Pick a lead (topic-seeds.md or your own) that passes the topic filter. Search the web for the specific experience;
   read several independent first-person accounts, interviews or support-organisation pages. Use them to recognise recurring
   situations and feelings, not as proof of how common something is. Narrow to one scene, one feeling, one turn.
3. **Research the facts.** Open (WebFetch) at least 2 relevant sources per topic. Health, feeding, infant sleep safety, child development
   or mental health: cross-check against 2 independent authoritative bodies and note whom/where the guidance applies. Drop anything unsupported.
   If you can't verify the angle, stop that post: set `"status": "Research needed"` with what's missing, and pick another topic.
   Never invent sources, dates, quotes or testimonials. Real moms' identifiable stories only with permission.
4. **Write `post.json`** (copy an example): `slug`, `format` (`reel`|`carousel`), `topic`, `category` (theme), `stage`, `household`,
   `illustrative: true`, `character` (appearance, outfit, props – reused in every prompt), the copy, `post.caption` + `hashtags`
   (per the caption template; "(Illustrative story)" in the caption), `research_note` (`sources`: title, url, date or null, exactly what each supports;
   `uncertainty`), `facts_checked`. Reel: `lines` (text/say/frame), `frames` (image, prompt, onscreen, zone, focus, zoom, `"fit": "pad"`),
   `cover.text` (≤ 6 words), `shot_list` (time, vo, onscreen, visual). Carousel: `slides` (kind, text, image, prompt, zone, alt; wordmark on the last).
   Check: Reel 60–75 spoken words for ~30 s, up to ~110 words (~45 s) only when the story needs the extra beat; carousel ≤ ~20 words per slide; no stock lines; the ending follows naturally.
5. **Illustrate.** Follow "Generating the artwork" in visual-style.md: one flow per post, style reference attached from
   `<Pages base>/brand/style-reference.png`, nodes with the image model from playbook-live (default `gpt-image-2`, quality `medium`;
   fallback `gemini-3.1-flash-image`) and an explicit `aspect_ratio: "4:5"` (works for both formats),
   `generations_count: 1`, frame 1 first and checked, later frames wired to frame 1 for the same character.
   Download each image with curl to `work/<slug>/art/` immediately. 3–6 images per Reel (one set of 4:5 art can serve the Reel and the carousel of the same story) (text-only slides need none).
6. **Voice (Reels only).** Voice = playbook-live (default Lisa `xSAwJoUcU9uxlTy4raxX`, `eleven_v4`). Write for the ear; US spelling (mom, diaper)
   unless the story is set elsewhere; digits in `text`, spoken form in `say`; `"tag": "[softly]"` on line 0 if it helps.
   - Prompt = `python3 -c "import json,sys; sys.path.insert(0,'$SKILL_DIR/scripts'); from align import elevenlabs_script; print(elevenlabs_script(json.load(open('work/<slug>/post.json'))))"`
   - `creative_generate_speech` with that prompt, the voice_id, model `eleven_v4`, `generations_count: 1`. Wait ~20 s, one `creative_get_flow_run_status`;
     save `media[0].words` as `work/voice/<slug>.json` and curl `media[0].url` to `work/voice/<slug>.mp3` right away.
   - `python3 $SKILL_DIR/scripts/align.py work/<slug> work/voice/<slug>.mp3 work/voice/<slug>.json` (4th arg TEMPO ≤ 1.05 only if the take runs 1–3 s over the target; more → cut words).
   Check `account_get_usage` before a batch (≈ 3,000 credits per post incl. images); never switch voice mid-account to save credits – make fewer Reels and tell the user.
7. **Look before rendering.**
   Reel: first add the motion to post.json (motion.md: `intro` on frame 0, 1–2 `shots` per drawing as eased glides to what the voice mentions).
   `python3 $SKILL_DIR/scripts/reel.py work/<slug> --stills` → Read `build/sheet.png` (cover + every subtitle moment).
   Carousel: `python3 $SKILL_DIR/scripts/carousel.py work/<slug> --sheet` → Read `build/sheet.png`.
   Fix: copy over a busy part of the art (move `zone`, change `focus`, or `"panel": true` as last resort), character drift, unsafe details,
   anything in the right 180 px or below y=1490 on Reels, subtitles running into the art (set the frame's `subs` or use `focus`). Then score the self-review rubric (improvement-loop.md); redo below 4 or total < 26.
8. **Render.** Reel: `python3 $SKILL_DIR/scripts/reel.py work/<slug>` → `out/<slug>.mp4` + `out/<slug>-cover.jpg`.
   Carousel: `python3 $SKILL_DIR/scripts/carousel.py work/<slug>` → `out/<slug>-01.jpg …`. (`reel.py --draft` renders with estimated timing and no voice, for testing.)
9. **Hand-over (when the user asks for a post, not in the unattended batch):** send the files, the shot list or slide texts, cover text, caption,
   alt text, and a separate **Research note** for the editor (sources opened, dates, links, what each supports, uncertainty).

## Daily batch (via Buffer)
Inputs from the scheduled task prompt: media repo `OWNER/REPO` (public, GitHub Pages on), Pages base URL, Buffer channel ids (Instagram, TikTok), slots, volume.
0. `list_posts` (sent, last 7 days, includeMetrics) on the channels; one line per post in `strategy/notes.md`.
1. `add_repo` with push access, clone, read `log.json`, `strategy/playbook-live.md`, `strategy/experiments.json` (templates if missing).
   If `brand/style-reference.png` is missing in the repo, copy `$SKILL_DIR/assets/style-reference.png` there, commit, push and wait ~90 s
   so the style reference has a public URL before you illustrate.
2. Pick topics per playbook-live (volume, formats, rotation of themes and stages). Assign experiment arms.
3. Make each post (steps 2–8). If one can't be verified or illustrated well, swap the topic; never publish "Research needed".
4. `python3 $SKILL_DIR/scripts/publish.py --repo <clone> --pages-base <Pages URL> work/<slug> …` (copies media, writes log + research notes,
   seeds `brand/` and `strategy/`, prunes media > 14 days, pushes). Wait ~90 s for Pages.
5. Buffer, per post and channel, at the next free slot, `metadata.instagram.isAiGenerated = true` where available, text = caption + hashtags (no firstComment):
   - Reel → Instagram type Reel (share to feed on), video = `video_url`, thumbnail = `cover_url`; TikTok video = `video_url`.
   - Carousel → Instagram carousel with `image_urls` in order; TikTok photo post with the same images if the channel supports it, else skip TikTok and say so.
   If Buffer rejects a URL, report the exact error and stop. Don't retry with another host.
6. Report with SendUserMessage (+ PushNotification if available): titles, formats, slots, Buffer status, anything skipped and why, and the research notes' paths.

## Weekly review (Sunday)
"Weekly review" in improvement-loop.md: metrics → `metrics/<date>.json` → `python3 $SKILL_DIR/scripts/review.py --repo <clone>` → decide →
update playbook-live and experiments.json → best post to `strategy/best/` → commit, push → report. No metrics source → ask the user for an Insights screenshot.

## Quality bar (reject and redo if any fails)
- A factual statement not backed by an opened source; a health claim without two authoritative bodies; a missing "Illustrative story" label.
- A stock line, a lecture, or an ending that doesn't follow from the story.
- Reel outside 26–46 s or over ~110 words, or a long Reel whose extra length adds no new beat; carousel slide over ~25 words.
- Lettering inside the artwork, a gradient/glossy look, character drift within a story, more than one loud accent.
- Anything unsafe shown as normal (infant sleep, feeding, car seats, bath), any real brand, logo, character or identifiable person.
- Text overlapping busy art, cut off, or inside the UI zones.
- A Reel without the opening move in frame 0, a camera move that feels fast or jumpy, or a zoom past ~1.5.
