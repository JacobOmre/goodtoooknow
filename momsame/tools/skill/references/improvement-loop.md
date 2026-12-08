# Improvement loop – Mom, Same.

Goal: reach moms who will feel understood, measured as views, with sends and saves as the signals that matter most.
The account learns from its own numbers every week. Same mechanics as Good to Know, different rubric.

## Living playbook (in the media repo)
- `strategy/playbook-live.md` – current house rules; overrides the skill. Weekly review updates it.
- `strategy/experiments.json` – running experiment, backlog, finished results.
- `metrics/<date>.json` – raw numbers per post: `{slug, format, views, reach, likes, comments, shares, saves, avg_watch_s, skip_rate}`.
- `log.json` – every published post (written by publish.py). `research/<slug>.md` – the editor's research note per post.
If `strategy/` is missing, publish.py copies `templates/strategy/*` on the first publish.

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
