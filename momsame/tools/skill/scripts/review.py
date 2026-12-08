"""Weekly review (Mom, Same.): join log.json with metrics/*.json and compare experiment arms.

python3 review.py --repo DIR [--experiment ID]
Prints a markdown report (arm comparison, top/bottom reels, categories) and writes strategy/last-review.md.
"""
import json, os, glob, argparse, statistics as st

ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--experiment")
a = ap.parse_args()
log = {e["slug"]: e for e in json.load(open(os.path.join(a.repo, "log.json")))}
m = {}
for f in sorted(glob.glob(os.path.join(a.repo, "metrics", "*.json"))):
    for r in json.load(open(f)): m[r["slug"]] = r          # later files overwrite older numbers
rows = []
for slug, r in m.items():
    e = log.get(slug, {}); reach = r.get("reach") or r.get("views") or 0
    rows.append({**r, "category": e.get("category", "?"), "exp": (e.get("experiment") or {}).get("id"),
                 "arm": (e.get("experiment") or {}).get("arm"), "score": (e.get("review") or {}).get("total"),
                 "spr": (r.get("shares") or 0) / reach if reach else None})
out = ["# Weekly review", "", f"Posts with metrics: {len(rows)}", ""]

def med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None
def fmt(x, pct=False):
    return "–" if x is None else (f"{x*100:.2f}%" if pct else f"{x:,.0f}" if x >= 10 else f"{x:.2f}")

exps = sorted({r["exp"] for r in rows if r["exp"]})
if a.experiment: exps = [a.experiment]
for ex in exps:
    out += [f"## Experiment `{ex}`", "", "| Arm | Reels | Median views | Median shares/reach | Median avg watch (s) | Median skip rate |", "|---|---|---|---|---|---|"]
    res = {}
    for arm in ("A", "B"):
        rs = [r for r in rows if r["exp"] == ex and r["arm"] == arm]
        res[arm] = (len(rs), med([r.get("views") for r in rs]), med([r["spr"] for r in rs]))
        out.append(f"| {arm} | {len(rs)} | {fmt(res[arm][1])} | {fmt(res[arm][2], True)} | {fmt(med([r.get('avg_watch_s') for r in rs]))} | {fmt(med([r.get('skip_rate') for r in rs]), True)} |")
    (na, va, sa), (nb, vb, sb) = res["A"], res["B"]
    if min(na, nb) < 8: verdict = f"Keep running (need 8 posts per arm; have A={na}, B={nb})."
    elif va and vb and vb >= va * 1.15 and (sb or 0) >= (sa or 0): verdict = "B WINS: make B the new default."
    elif va and vb and va >= vb * 1.15 and (sa or 0) >= (sb or 0): verdict = "A WINS: keep A, log B as tried."
    else: verdict = "No clear difference: keep the simpler or cheaper option and move on."
    out += ["", f"**Verdict:** {verdict}", ""]

rows.sort(key=lambda r: r.get("views") or 0, reverse=True)
out += ["## Top and bottom posts by views", "", "| Post | Category | Views | Shares/reach | Self-review |", "|---|---|---|---|---|"]
for r in rows[:3] + ([{"slug": "…"}] if len(rows) > 6 else []) + rows[-3:] if len(rows) > 6 else rows:
    if r.get("slug") == "…": out.append("| … | | | | |"); continue
    out.append(f"| {r['slug']} | {r['category']} | {fmt(r.get('views'))} | {fmt(r['spr'], True)} | {r['score'] or '–'} |")
cats = {}
for r in rows: cats.setdefault(r["category"], []).append(r.get("views") or 0)
out += ["", "## Categories (median views)", "", "| Category | Reels | Median views |", "|---|---|---|"]
for c, v in sorted(cats.items(), key=lambda kv: -st.median(kv[1])): out.append(f"| {c} | {len(v)} | {fmt(st.median(v))} |")
scored = [r for r in rows if r["score"] and r.get("views")]
if len(scored) >= 8:
    hi = [r["views"] for r in scored if r["score"] >= 28]; lo = [r["views"] for r in scored if r["score"] < 28]
    if hi and lo: out += ["", f"Self-review check: posts scoring ≥28 have median views {fmt(st.median(hi))} vs {fmt(st.median(lo))} below 28. If these are close, the rubric doesn't predict views: revise it."]
txt = "\n".join(out)
os.makedirs(os.path.join(a.repo, "strategy"), exist_ok=True)
open(os.path.join(a.repo, "strategy", "last-review.md"), "w").write(txt)
print(txt)
