"""Put finished Mom, Same. posts on the public media repo (GitHub Pages) so Buffer can fetch them, and log them.

python3 publish.py --repo DIR --pages-base https://OWNER.github.io/REPO [--subdir momsame] POST_DIR [POST_DIR ...]
(--subdir keeps everything for this account inside one folder of a shared media repo.)

Reel:     copies out/<slug>.mp4 + out/<slug>-cover.jpg
Carousel: copies out/<slug>-01.jpg ... out/<slug>-NN.jpg
to DIR/media/<YYYY-MM-DD>/, appends to DIR/log.json (topic, stage, category, sources, experiment, review),
writes DIR/research/<slug>.md (the editor's research note), prunes media older than 14 days, commits and pushes.
Prints one JSON line per post with the public URLs.
"""
import sys, os, json, shutil, subprocess, datetime, argparse, glob

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--pages-base", required=True)
ap.add_argument("--keep-days", type=int, default=14)
ap.add_argument("--subdir", default="")
ap.add_argument("posts", nargs="+")
a = ap.parse_args()

today = datetime.date.today().isoformat()
root = os.path.join(a.repo, a.subdir) if a.subdir else a.repo
dest = os.path.join(root, "media", today); os.makedirs(dest, exist_ok=True)
rdir = os.path.join(root, "research"); os.makedirs(rdir, exist_ok=True)
logp = os.path.join(root, "log.json")
log = json.load(open(logp)) if os.path.exists(logp) else []
base_url = f"{a.pages_base.rstrip('/')}/{a.subdir + '/' if a.subdir else ''}media/{today}/"
out = []
for p in a.posts:
    spec = json.load(open(os.path.join(p, "post.json")))
    slug, fmt = spec["slug"], spec["format"]
    if fmt == "reel":
        files = [f"{slug}.mp4", f"{slug}-cover.jpg"]
    else:
        files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(p, "out", f"{slug}-[0-9][0-9].jpg")))
        if not files: sys.exit(f"no slides in {p}/out")
        tt_files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(p, "out", f"{slug}-tt-[0-9][0-9].jpg")))
        files += tt_files
    for f in files: shutil.copy(os.path.join(p, "out", f), os.path.join(dest, f))
    entry = {"date": today, "slug": slug, "format": fmt, "topic": spec.get("topic", ""), "stage": spec.get("stage"),
             "category": spec.get("category"), "sources": [s.get("url") for s in spec.get("research_note", {}).get("sources", [])],
             "experiment": spec.get("experiment"), "review": spec.get("review")}
    if fmt == "reel":
        entry.update(video_url=base_url + files[0], cover_url=base_url + files[1])
    else:
        entry.update(image_urls=[base_url + f for f in files if "-tt-" not in f],
                     tt_image_urls=[base_url + f for f in files if "-tt-" in f],
                     alt=[sl.get("alt", "") for sl in spec.get("slides", [])])
    log.append(entry); out.append(entry)
    rn = spec.get("research_note", {})
    lines = [f"# Research note: {slug} ({today})", "", f"Topic: {spec.get('topic','')}", ""]
    for s in rn.get("sources", []):
        lines.append(f"- [{s.get('title','')}]({s.get('url','')}) ({s.get('date') or 'no date shown'}): {s.get('supports','')}")
    if rn.get("uncertainty"): lines += ["", "Uncertainty: " + rn["uncertainty"]]
    open(os.path.join(rdir, f"{slug}.md"), "w").write("\n".join(lines) + "\n")
sdir = os.path.join(root, "strategy")
if not os.path.isdir(sdir):
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "strategy"), sdir)
bdir = os.path.join(root, "brand"); os.makedirs(bdir, exist_ok=True)       # public style reference for image generation
if not os.path.exists(os.path.join(bdir, "style-reference.png")):
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "style-reference.png"), bdir)
os.makedirs(os.path.join(root, "metrics"), exist_ok=True)
open(os.path.join(root, "metrics", ".keep"), "a").close()
cut = datetime.date.today() - datetime.timedelta(days=a.keep_days)
mdir = os.path.join(root, "media")
for d in os.listdir(mdir):
    try:
        if datetime.date.fromisoformat(d) < cut: shutil.rmtree(os.path.join(mdir, d))
    except ValueError:
        pass
json.dump(log, open(logp, "w"), indent=1)
if not a.subdir and not os.path.exists(os.path.join(a.repo, ".nojekyll")): open(os.path.join(a.repo, ".nojekyll"), "w").close()
g = lambda *c: subprocess.run(["git", "-C", a.repo, *c], check=True)
g("add", "-A", "--", a.subdir or ".");   # shared repo: stage only this account's folder (2026-12-09)
g("commit", "-m", f"Mom, Same. {today}: " + ", ".join(e["slug"] for e in out))
subprocess.run(["git", "-C", a.repo, "pull", "--rebase", "--depth=50"], check=False)   # other jobs may share the repo
subprocess.run(["git", "-C", a.repo, "-c", "push.negotiate=true", "push"], check=True)
for e in out: print(json.dumps(e))
