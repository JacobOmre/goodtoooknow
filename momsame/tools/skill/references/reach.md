# Reach – what Instagram and TikTok reward (research 2026-12-08)

Read before writing any post. Rules here are research-based defaults; the live data in `strategy/` overrides them.
Re-check every 3rd day in the daily review (1–2 searches) and update this file with dated lines when something changes.

## What the platforms rank on
| Finding (source, date) | What we do |
|---|---|
| Instagram: the three signals that matter most are watch time, likes and sends; sends weigh a bit more for people who don't follow you, and Mosseri said in Oct 2026 that Instagram now focuses far more on sends than on comments. Track sends per reach, likes per reach, average watch time. (Mosseri via Buffer, Zoomsphere, Social Media Today, 2025–26) | Every story is built so one mom thinks of ONE specific other person ("this is her"). The turn is the shareable part. |
| Instagram Insights show *skip rate* = share of viewers who leave in the first 3 s. (Meta / Social Media Today, 2025) | Hook rules below. The picture moves and the on-screen line is readable from frame 0. |
| TikTok: completion, rewatches, shares and saves weigh most; several 2026 analyses (third-party, not official) report that a ~70% completion rate is needed for wider pushes and that new videos are tested on followers first. Treat the numbers as indicative. | Default Reel length 24–34 s. Longer only if the story truly needs it (A/B tested, see experiments). Loop-friendly endings. |
| TikTok search reads spoken words, on-screen text (OCR) and the caption; keyword in the first line of the caption, on screen in the first seconds and spoken early. (Hootsuite, Metricool, Darkroom 2026) Instagram search and Google index captions, alt text and on-screen text of public professional accounts. (Later, Buffer 2025–26) | SEO rules below. |
| Instagram caps hashtags at 5 per post/Reel (Dec 2025). (Later, Business Today) | Exactly 5: #momsame + 1 broad + 2 topic + 1 niche. |
| AI labels: TikTok and Instagram say a disclosed AI label does not by itself reduce distribution; undisclosed realistic AI is what gets restricted. Stylised illustration is reported as unaffected. (TikTok Help Center via SocialPilot/Kompozy 2026) | Keep `isAiGenerated: true` on every post. |
| Instagram removes accounts that mainly post unoriginal (reposted) Reels, photos or carousels from recommendations (Apr 2026). (Instagram Creators blog) | Everything is original. Never re-upload another account's material; never post the same file twice. |
| Posting frequency: Mosseri says there's no magic number but more posts generally means more reach; recency matters in ranking. (Routenote, Social Media Today 2026) | 4 posts/day is fine on Instagram. On TikTok, watch per-post views: if they fall as volume rises, report it. |
| Best times (multi-study, 2026): Instagram peaks on weekday mornings and midday/evenings in the audience's local time; TikTok late afternoon/evening (8 p.m. in Metricool's 2.3M-post study). Our audience is US + UK, so Oslo times must be converted. | Slots (Europe/Oslo): 13:00 Reel (US 7 a.m. ET / UK lunch) · 16:30 carousel (US late morning / UK after school) · 21:00 Reel (US 3 p.m. ET / UK evening) · 01:30 next day carousel (US 7:30 p.m. ET evening scroll). |
| TikTok photo posts compete in the same For You feed as videos; small accounts report similar or higher reach for carousels. Buffer can't add TikTok's auto music, so ours go out silent. | Keep TikTok photo carousels; experiment later with a slideshow-video version with our piano bed (backlog: `tt-carousel-video`). |
| Instagram trial reels (shown to non-followers first) can be scheduled in Buffer's app, but not through the Buffer tool we use. | Not used by the automation. The owner can use it manually. |

| 2026-12-10: Mosseri (Colin and Samir interview, via Uppbeat 2026-11-03): sends per reach is "probably one of the most important metrics" for a new creator; every post gets a fair first test; carousels with music can appear in the Reels viewer; a carousel someone scrolled past may come back showing slide 2. Third-party summary, not official. | Write for sends. Slide 2 must work as a second hook. Our silent (Buffer) IG carousels likely miss the Reels viewer – owner can add music by hand; see playbook-live data. |
| 2026-12-10: Uppbeat (Mosseri, Nov 2026) says Instagram "leans on watch time less than its competitors"; SocialPilot (Sep 2026, partly unsourced) still ranks watch/completion first for Reels. The sources disagree. | Keep both: short Reels for completion, the turn written for sends. |

## Hook rules (first 3 seconds)
1. **On-screen line = topic + tension, ≤ 7 words, readable at frame 0**, and it contains the plain words a mom would search
   ("Mental load at 9:40 p.m.", "Touched out at bath time", "Daycare drop-off tears"). Poetic is fine as long as the topic word is in it.
2. **First spoken sentence** names the situation in concrete words within ~2 s (time + object + who). No "hey mamas", no intro.
3. **Frame 0 already moves** (intro pull-back) and shows the telling detail.
4. **Cover text** = the searchable question or quote people recognise (≤ 6 words).

## Watch-through and rewatch
- One scene, short sentences, a new visual beat every 4–7 s (glide or frame change).
- **Loop ending:** the last line or image echoes the first (47 → "Forty-six."; the same cup, now drunk). A loop invites a rewatch.
- End on the turn, ~1.4 s of tail. Nothing after the turn (no outro, no "follow for more").

## Sends (the main lever for new audiences)
- Write for a recipient: partner, best friend, sister, own mom, "the mom friend who…". The story should make her think of that person.
- A "Send this to…" line in the caption is allowed but sparing (owner's brief): at most every other post, specific, never pushy.
- Carousels: the last slide carries the turn people want to keep or forward.

## Search (SEO)
- **Caption line 1:** the topic in the words people type ("Mental load is invisible work", "Touched out as a mom"), then "(Illustrative story)".
- Same key phrase: on screen early, spoken early, in caption line 1, in one hashtag, and in carousel alt text for slide 1.
- TikTok `title`: the searchable phrase, not a teaser.
- Keep the 5-hashtag set specific (#mentalload beats #mom).

## The owner can help (not automatable)
- 2026-12-09: TikTok 0–1 views on all first 8 posts. Scheduler-tool help pages and case reports (OneUp help centre, Indie Hackers case, Nestscale, 2026; vendor claims, not TikTok rules) point to new accounts that only post via a scheduler with no native activity: warm up with a few posts made in the TikTok app, follow/like/comment for a few minutes a day, check that posts are public and no review notice sits in the inbox.
- Reply to comments in the first hour after a post when possible; follow and comment on other motherhood accounts for 10 min/day in the first weeks.
- Profile: name/bio with search words (e.g. name "Mom, Same. | motherhood stories"); Instagram search-engine indexing on.
- Optional: trial reels in the Buffer app; TikTok music on carousels by hand.
