"""Align ONE natural ElevenLabs take with the script lines (Mom, Same. reels).

python3 align.py POST_DIR AUDIO_FILE WORDS_JSON [TEMPO]

AUDIO_FILE  the downloaded take (mp3/wav) of the full script (spoken text = elevenlabs_script(post.json))
WORDS_JSON  the "words" list ElevenLabs returned for that take: [{"text","type","start","end"}, ...]

Writes build/vo.wav, build/timeline.json (line start/end from real word times) and build/words.json
(per-line word timings).
"""
import sys, os, json, re, subprocess

def tokens(s):
    return [w for w in s.split() if re.search(r"[A-Za-z0-9]", w) and not (w.startswith("[") and w.endswith("]"))]

def elevenlabs_script(spec):
    """The prompt to send to ElevenLabs: each line's `say` (or text), with optional `tag` like "[casual]" in front."""
    return " ".join(((l.get("tag", "") + " ") if l.get("tag") else "") + l.get("say", l["text"]) for l in spec["lines"])

if __name__ == "__main__":
    reel, audio, wj = sys.argv[1:4]
    tempo = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0     # e.g. 1.08 to tighten a slow take (pitch kept)
    spec = json.load(open(os.path.join(reel, "post.json")))
    words, inside = [], False
    for w in json.load(open(wj)):
        tx = w["text"]
        if w.get("type", "word") != "word": continue
        if tx.startswith("["): inside = True
        if inside:
            if tx.endswith("]"): inside = False
            continue
        if not re.search(r"[A-Za-z0-9]", tx): continue          # dashes etc.
        words.append(w)
    B = os.path.join(reel, "build"); os.makedirs(B, exist_ok=True)
    tl, per_line, k = [], [], 0
    for n, line in enumerate(spec["lines"]):
        cnt = len(tokens(line.get("say", line["text"])))
        seg = words[k:k + cnt]; k += cnt
        if not seg: sys.exit(f"alignment ran out of words at line {n}: {line['text']}")
        tl.append({"i": n, "text": line["text"], "start": round(seg[0]["start"], 3), "end": round(seg[-1]["end"], 3)})
        per_line.append([[w["start"], w["end"]] for w in seg])
    if k != len(words):
        print(f"warning: {len(words) - k} spoken words left over (check `say` vs the prompt)")
    # trim leading silence, then add a short clean lead-in (no captions yet) that doubles as the cover frame
    lead = float(spec.get("lead_in", 0.35))
    off = tl[0]["start"]
    for d in tl: d["start"] = round(d["start"] - off, 3); d["end"] = round(d["end"] - off, 3)
    per_line = [[[a - off, b - off] for a, b in pl] for pl in per_line]
    if tempo != 1.0:
        for d in tl: d["start"] = round(d["start"] / tempo, 3); d["end"] = round(d["end"] / tempo, 3)
        per_line = [[[a / tempo, b / tempo] for a, b in pl] for pl in per_line]
    for d in tl: d["start"] = round(d["start"] + lead, 3); d["end"] = round(d["end"] + lead, 3)
    per_line = [[[a + lead, b + lead] for a, b in pl] for pl in per_line]
    ms = int(lead * 1000)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(off), "-i", audio, "-af", f"atempo={tempo},adelay={ms}|{ms}",
                    "-ac", "1", "-ar", "24000", os.path.join(B, "vo.wav")], check=True)
    json.dump(tl, open(os.path.join(B, "timeline.json"), "w"), indent=1)
    json.dump(per_line, open(os.path.join(B, "words.json"), "w"))
    print(f"aligned {len(tl)} lines, {k} words, {tl[-1]['end']:.2f}s")
