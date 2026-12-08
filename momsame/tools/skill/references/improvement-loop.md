# Improvement loop – Mom, Same.

Goal: reach moms who will feel understood, measured as views, with sends and saves as the signals that matter most.
The account learns from its own numbers every week. Same mechanics as Good to Know, different rubric.

## Living playbook (in the media repo)
- `strategy/playbook-live.md` – current house rules; overrides the skill. Weekly review updates it.
- `strategy/experiments.json` – running experiment, backlog, finished results.
- `metrics/<date>.json` – raw numbers per post: `{slug, format, views, reach, likes, comments, shares, saves, avg_watch_s, skip_rate}`.
- `log.json` – every published post (written by publish.py). `research/<slug>.md` – the editor's research note per post.
If `strategy/` is missing, publish.py copies `templates/strategy/*` on the first publish.

## Daily review (every run, BEFORE making anything)
The goal is that every day's posts are better than yesterday's. Be honest and demanding, like a creative director.
a) **Data.** list_posts (status sent, last 7 days, includeMetrics true) on every Mom, Same. channel. Per post note views, likes,
   comments, shares, saves, reach and watch time where available. Compare posts with each other and day by day: which theme,
   stage, opening line, turn, length and format (Reel vs carousel) did better, and per platform.
b) **Craft.** Look at yesterday's posts as a viewer would: for Reels extract frames at 0.2, 1, 2.5, 5, 10, 20 s and the last
   second into one contact sheet; for carousels look at the slide sheet. Read them with the Read tool. Judge: does the first
   frame/slide stop the scroll, is the scene specific, is the copy readable and in the clear area, are hands/faces/characters
   right and consistent, does the motion feel calm and motivated, does the ending land, is anything generic or repeated?
c) **Research** (1–2 searches) only when a recurring weakness needs new knowledge, or every 3rd day for new findings on
   TikTok/Instagram ranking for storytelling accounts.
d) **Write** strategy/daily-review/<today>.md: Data · What works (keep) · What's weak (fix today) · 1–3 concrete improvements
   for today's posts. Craft and quality fixes apply right away. Bigger strategic changes (format mix, length, hook style, posting
   times, themes) go through the running A/B experiment or become the next experiment – never more than one strategic variable
   at a time. Improvements that should stick become a dated line under "Craft rules" in strategy/playbook-live.md; remove rules
   the data shows don't work. Append one line per post to strategy/notes.md. Commit and push.
e) Every post made today must visibly apply today's improvements; each post's self-review says how (`review.applied`).

## Daily: one experiment, always running
Exactly one variable at a time. Split the day's posts of the experiment's format evenly between arm A and arm B and alternate the slots
day by day. Record `"experiment": {"id", "arm"}` in post.json. Decide when each arm has ≥ 8 posts with 72 h of data.

## Self-review gate (every post, before publishing)
Score 1–5 from the contact sheet, the script and the research note. Record `"review": {..., "total"}` in post.json.
Redo if any item is below 4 or the total is below 26/30.

| Item | 5 means |
|---|---|
| Specificity | One scene, one feeling, one turn. A physical detail, a choice or a line of dialogue does the work. No generic statements. |
| Recognition | A mom reading slide 1 / the first 2 s thinks "that's me" or "that's her". Clear on mute. |
| Turn | The ending shifts a little and believably, follows from the story, and doesn't pretend everything is fixed. |
| Restraint | No stock lines, no telling her how to feel, no lecture. Emotional support kept separate from medical advice. |
| Visual | Matches visual-style.md: colored-pencil + gouache, one accent, consistent character, nothing unsafe pictured, copy readable, nothing in the UI zones. |
| Accuracy | Every factual statement traceable to an opened source; health claims cross-checked with 2 authoritative bodies; story labelled illustrative; caption credits sources. |

## Weekly review (Sunday)
1. Metrics for every post ≥ 72 h old without metrics: Buffer post metrics (`list_posts` with metrics / `get_aggregated_post_metrics`),
   or numbers/screenshots the user pastes. Save `metrics/<date>.json`.
2. `python3 $SKILL_DIR/scripts/review.py --repo <clone>`.
3. Rules: primary metric = views; tiebreak = (shares + saves) per reach. B wins at ≥ 15% higher median views without lower tiebreak. < 8 per arm → keep running.
   Compare Reels with Reels and carousels with carousels.
4. Winners → rules in playbook-live (date + evidence). Losers → "Tried, didn't win".
5. Top 3 / bottom 3: write 3–5 concrete lessons (which themes, stages, openings, turns). Copy the best post's post.json to `strategy/best/<slug>/`.
6. Next experiment from the backlog, aimed at the weakest metric.
7. Short report to the user: views vs last week, experiment result, what changes, top post.

## Experiment backlog
| id | A (current) | B (challenger) | Watch |
|---|---|---|---|
| opening | Time + physical detail ("6:42 p.m. …") | Her unsaid thought first ("I love you. Please don't touch me.") | skip rate |
| turn | Someone else acts (partner, friend) | She does one small thing for herself | sends |
| send-line | No CTA | "Send this to the friend who…" | sends |
| reel-voice | Narrator (third person, "she") | First person ("I") | watch time |
| voice | Lisa (warm US) | a warm British voice | watch time |
| music | Soft piano bed | Voice only | retention |
| carousel-length | 6 slides | 8 slides with one extra beat | saves, completion |
| text-slide | One text-only slide | None | swipes |
| cover | Cover line on art | Close-up detail + 3-word line | profile visits |
| stage | Rotation | Double up on best stage | views |
| post-times | default slots | slots shifted +2 h | views |

## Reach checklist in the daily review (added 2026-12-08, see reach.md)
For each post and platform, where the data exists: skip rate / 3-s hold (Instagram), average watch time as % of length,
sends (shares) per reach, saves per reach, likes per reach, follows. Compare: hook wording (did the on-screen line carry the
topic word?), length band, loop ending yes/no, time slot. Every 3rd day: 1–2 searches for new Instagram/TikTok ranking findings
and update references/reach.md with dated lines.
