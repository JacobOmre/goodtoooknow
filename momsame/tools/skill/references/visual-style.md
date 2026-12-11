# Visual direction – Mom, Same.

Every post should feel like a short illustrated story from an independent magazine for adults.
`assets/style-reference.png` is the approved look (the media repo also serves it at `<Pages base>/brand/style-reference.png`).

## Look
- Loose colored-pencil outlines with slight variation in pressure. Matte, flat gouache fills. Faint paper texture. Plenty of open space.
- Faces stay simple: dot or line eyes, small mouth. Posture, hands and ordinary objects carry the emotion. No oversized expressions.
- One telling detail per scene (a child's sock under a chair, a mug that's been sitting there all morning, a half-zipped bag by the door).
- Economical lines, gentle asymmetry. No glossy rendering, gradients, perfectly smooth outlines, decorative hearts or clutter.

## Palette
| Role | Colour |
|---|---|
| Background | warm cream `#FBF1E3` |
| All text, most outlines | dark plum `#4B2C36` |
| Main accent | terracotta `#C66E56` |
| Secondary accent | dusty rose `#EBC0B7` |

Use ONE accent prominently per frame (the sweater, the towel, the socks). Different moms and households across posts:
vary skin tone, age (early 20s to mid 40s), body type, hair, home (flat, house, small kitchen, shared room), family setup
(two parents, solo mom, two moms, grandparent nearby, step-family). Within one story the character's appearance, outfit and
recurring props stay identical; write them once in `post.json` → `"character"` and paste that text into every prompt.

## Type (set by the scripts, never drawn by the image model)
- DM Serif Text for short headlines, on-screen lines in Reels, the cover and text-only slides.
- DM Sans for story copy, subtitles and anything longer than a line.
- Left-aligned, generous margins, dark plum on light backgrounds. Wordmark "Mom, Same." small, in DM Serif Text.

## Generating the artwork (ElevenLabs creative tools)
Generate artwork WITHOUT lettering, with a clear empty area where the copy will sit.

1. `creative_create_flow` once per post (all frames on one flow so references can be wired).
2. `creative_attach_reference_file` with `url = <Pages base>/brand/style-reference.png` and that `flow_id` → style node.
3. Add each image as a node, so the aspect ratio is set (the model's default is 16:9, which is wrong for both formats):
   `creative_add_flow_node` with `node_type: "image-generation"`, `model_id` = playbook-live's image model
   (default `"gpt-image-2"` – OpenAI's ChatGPT image model, run through ElevenLabs; fallback `"gemini-3.1-flash-image"`),
   `model_parameters: {"aspect_ratio": "4:5", "quality": "medium"}` (drop `quality` for gemini) (Reels use the same 4:5 art via `"fit": "pad"`, so one set of images can serve both formats), `prompt`, `flow_id`, `label` (f1, f2 …),
   `connect_from: [style node]` for the first image, `[style node, f1 node]` for every later image of the same story.
   Then `creative_run_flow_nodes` with `node_ids: [that node]`, `generations_count: 1`.
   Generate f1 first and look at it (download + Read) before generating the rest: it fixes the character for the whole story.
   Later frames can be started together in one `creative_run_flow_nodes` call.
4. Wait ~25 s, then ONE `creative_get_flow_run_status` (poll again only if not completed). Download each generation's `master_url` (full-size PNG; `url` is only a webp preview) with curl to
   `work/<slug>/art/<label>.png` straight away (signed URLs expire).
5. Prompts for later frames say: "Reference 1 gives the drawing style and palette only. Reference 2 gives the character's face, hair, outfit
   and the home; keep them identical."
6. Check hands and arms in every frame: each hand attached to the right body, right number of fingers. Hand-to-hand or
   hand-on-shoulder contact between two people is where the model fails most: prefer compositions where hands don't touch
   (a hand paused in the air, a hand on an object). If a result has lettering, a glossy look, a gradient, a second accent fighting the first, or the character drifts: regenerate that frame once
   with the fix stated plainly ("no text anywhere", "same red sweater"). If flash still fails, use `gemini-3-pro-image` for that frame (about 3× the cost).
   Max 2 retries per frame.
7. Cost (2026-12-11: gpt-image-2 medium 4:5 with one reference = 242 credits per image; eleven_v4 voice ≈ 180–210 per ~30 s take; a full day of 2 Reels + 2 carousels with 5 images each ≈ 5,200 credits). Older measurements (Dec 2026): gpt-image-2 medium ≈ 250 credits per 1K image without a reference, ≈ 480 with one reference (wire later frames to frame 1 only, not also to the style reference);
   flash ≈ 400 credits for frame 1, ≈ 600 for each frame wired to a reference; pro ≈ 1,200 alone and ≈ 1,800 with a reference (use it only to rescue a frame, e.g. bad anatomy). Voice ≈ 390 per 30 s take.
   A Reel with 5 images + voice ≈ 3,200 credits; a 5-image carousel ≈ 2,800. Generate at 4:5: the same art then works for both formats.
   Check `account_get_usage` before a batch and make fewer posts rather than cheaper-looking ones; tell the user.
8. `"fit": "pad"` stays on Reel frames as a safety net: if an image comes back 4:5, the whole drawing is kept and its paper colour extended.

gpt-image-2 notes: it draws richer, more 'picture-book' scenes than gemini – more wood tones and detail. Hold it to the look by
saying "lots of empty cream paper, flat matte fills, no wood texture, no shading on walls" and by keeping the palette line. It is
good at hands and object counts; still check every frame.

### STYLE BLOCK (start every prompt with this, then add the character and the scene)
> Using the attached references: Reference 1 provides the drawing style, line quality, paper texture and palette only (do not copy its person or scene).
> An editorial illustration for an independent adult magazine: loose colored-pencil outlines with slight pressure variation, matte flat gouache fills,
> faint paper grain, warm cream background (#FBF1E3), dark plum outlines (#4B2C36), terracotta (#C66E56) as the one main accent, dusty rose (#EBC0B7) used sparingly.
> Simple face, emotion carried by posture and hands. Economical lines, gentle asymmetry, plenty of empty cream space.
> No text, letters, numbers, logos or signage anywhere. No gradients, no glossy shading, no hearts, no clutter.

Then: "Character: <character text>. Scene: <one sentence of action>. Telling detail: <object>. Composition: <wide / close-up / detail>,
subject in the lower two thirds, the top third left as empty cream paper." (Reels: "the top quarter and the bottom fifth left as empty paper".)

## Layout per format
**Carousel 1080 × 1350.** Slide 1: a short line + one immediately readable image. Alternate wide scenes, close-ups and the occasional
text-only slide (kind `text`). The last slide lets a small action or object carry the turn. Copy sits in the empty area (`zone`), normally top.
Wordmark on the closing slide, under the copy, every post (`"wordmark": true` on the last slide only).

**Reel / TikTok 1080 × 1920.** 3–5 illustrated frames for ~30 s, each held long enough to read its subtitles (≥ 4 s).
Move between them with a slow push-in, a cut to a detail (same image, new `focus`, zoom ~1.6–1.8) or one small change.
4:5 art is placed at the bottom of the frame (`"fit": "pad"`), leaving open paper above. On-screen line top-left at y≈250
(DM Serif Text 68 px); subtitles (DM Sans 50 px) right under it at y≈440 in that open paper, no card (`"subs": "top"`, default).
`"subs": "bottom"` puts them in a flat cream card at y≈1330 instead, never below y=1490. Keep 180 px clear on the right:
Instagram and TikTok put buttons on the right and captions at the bottom.
Cover: the cover line (DM Serif Text 92 px) plus wordmark around y 610–900 with the main subject near the centre, so it survives 4:5, 3:4 and 1:1 crops.
