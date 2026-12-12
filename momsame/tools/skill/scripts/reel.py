"""Build a Mom, Same. Reel / TikTok (1080 x 1920, ~30 s) from post.json + 3-5 illustrated frames + the voice take.

python3 reel.py POST_DIR --stills     -> build/sheet.png (each frame mid-hold + cover) for checking layout
python3 reel.py POST_DIR              -> out/<slug>.mp4 + out/<slug>-cover.jpg
python3 reel.py POST_DIR --draft      -> same, but with estimated timing and no voice (layout/pacing test before paying for a take)

Needs build/timeline.json + build/vo.wav from align.py (except --draft).

post.json (reel):
  "lines":  [{"text": "...", "say": "...", "frame": 0}, ...]   one subtitle per line; "frame" = which illustration is on screen
  "frames": [{"image": "art/f1.png", "focus": [0.5, 0.45], "zoom": [1.0, 1.06],     slow push-in from zoom[0] to zoom[1]
              "fit": "pad", "valign": 1.0,            optional: keep the whole 4:5 artwork and extend the paper above it
              "onscreen": "short on-screen text", "zone": "top" | "middle", "onscreen_at": 0.4}, ...]
            A "cut to a detail" = same image with a new focus and zoom like [1.7, 1.75].
  "cover":  {"text": "Short cover line", "image": "art/cover.png" (optional, else frame 0), "focus": [0.5, 0.5]}
  Motion (all optional, see references/motion.md):
  frames[i]."shots": [{"line": 3, "focus": [x, y], "zoom": [1.3, 1.34]}, ...]   camera glides (1.5 s, eased) to a new point of interest as that line starts
  frames[0]."intro": {"focus": [x, y], "zoom": 1.35, "dur": 2.6}                 hook: open close on the telling detail, ease back while the first line plays
  frames[i]."video": "art/f1.mp4"                                                use an animated clip instead of the still (still = fallback/last frame)
  "parallax": true   experimental 2.5D depth from layers.py (default OFF: leaves faint doubled lines at figure edges)
  "subs": "top" | "bottom"   (default top: in the paper space under the on-screen line; bottom = cream card at y≈1330; per frame too)
  "music": true, "tail": 1.4, "lead_in": 0.35
"""
import sys, os, json, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msk

W, H, FPS = 1080, 1920, 30
M, SAFE_R = 84, 180                 # left margin; keep the right edge clear for Instagram/TikTok buttons
SUB_W = W - M - SAFE_R
SUB_CY, SUB_MAXB = 1330, 1490       # subtitles centred near here, never below SUB_MAXB (bottom ~430 px is UI)
XF = 0.4                            # crossfade between frames (s)


def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def timeline(post_dir, spec, draft):
    p = os.path.join(post_dir, "build", "timeline.json")
    if not draft and os.path.exists(p): return json.load(open(p))
    t, tl = spec.get("lead_in", 0.35), []
    for n, l in enumerate(spec["lines"]):
        d = len(l.get("say", l["text"]).split()) / 2.4
        tl.append({"i": n, "start": round(t, 3), "end": round(t + d, 3)}); t += d + 0.3
    return tl


def plan(spec, tl):
    L = [d["start"] for d in tl]
    dur = tl[-1]["end"] + spec.get("tail", 1.4)
    fs = []
    for f in range(len(spec["frames"])):
        idx = [n for n, l in enumerate(spec["lines"]) if l.get("frame", 0) == f]
        fs.append(0.0 if f == 0 else L[idx[0]] - 0.15)
    fe = fs[1:] + [dur]
    subs = []
    for n, d in enumerate(tl):
        nxt = tl[n + 1]["start"] if n + 1 < len(tl) else dur - 0.3
        subs.append((d["start"] - 0.05, max(d["end"] + 0.25, nxt - 0.05) if n + 1 == len(tl) else nxt - 0.05))
    return fs, fe, subs, dur, L


def eout(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


GLIDE = 1.5        # seconds the camera takes to travel to a new point of interest (ease in/out, no cuts)
DEPTH = 0.03       # max extra scale of the figure layer vs the room (2.5D parallax)


def smooth(x): x = min(max(x, 0), 1); return x * x * x * (x * (6 * x - 15) + 10)     # smootherstep


class Frames:
    def __init__(self, post_dir, spec):
        self.spec = spec
        self.src, self.geo, self.bg, self.mask = [], [], [], []
        cw, ch = int(W * 1.25), int(H * 1.25)
        for fr in spec["frames"]:
            path = os.path.join(post_dir, fr["image"])
            im = Image.open(path).convert("RGB")
            layers = None
            if spec.get("parallax", False) and fr.get("parallax", True) and os.path.exists(path[:-4] + ".mask.png"):
                layers = (Image.open(path[:-4] + ".bg.png").convert("RGB"), Image.open(path[:-4] + ".mask.png").convert("L"))
            g = (0.0, 0.0, 1.0, 1.0)
            if fr.get("fit") == "pad":
                sc = min(cw / im.width, ch / im.height) if im.width / im.height > cw / ch else cw / im.width
                aw, ah = im.width * sc, im.height * sc
                g = ((cw - aw) / 2 / cw, (ch - ah) * fr.get("valign", 1.0) / ch, aw / cw, ah / ch)
                fill = msk.pad_fit(im, cw, ch, fr.get("valign", 1.0))
                if layers:
                    bgp = msk.pad_fit(layers[0], cw, ch, fr.get("valign", 1.0))
                    m = Image.new("L", (cw, ch), 0); m.paste(layers[1].resize((int(aw), int(ah)), Image.LANCZOS), (int(g[0] * cw), int(g[1] * ch)))
                    layers = (bgp, m)
                im = fill
            self.geo.append(g)
            s = max(cw / im.width, ch / im.height, 1.0)
            up = lambda x: x.resize((int(x.width * s), int(x.height * s)), Image.LANCZOS) if s > 1 else x
            self.src.append(up(im))
            self.bg.append(up(layers[0]) if layers else None)
            self.mask.append(up(layers[1]) if layers else None)
        self.clips = {}
        for n, fr in enumerate(spec["frames"]):
            if fr.get("video"):
                d = os.path.join(post_dir, "build", f"clip{n}"); os.makedirs(d, exist_ok=True)
                if not os.listdir(d):
                    subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(post_dir, fr["video"]), "-r", str(FPS), "-q:v", "2",
                                    os.path.join(d, "%04d.jpg")], check=True)
                self.clips[n] = sorted(os.path.join(d, x) for x in os.listdir(d))
        self.last_zoom = 1.0

    def fp(self, f, p):
        """Focus points are given in the artwork's own coordinates (0-1 across the drawing), also for padded frames."""
        x0, y0, w, h = self.geo[f]
        return (x0 + p[0] * w, y0 + p[1] * h)

    def camera(self, f, t, fs, fe, L):
        """(focus, zoom) at time t: slow push-in inside each shot, smooth glides between shots, gentle opening pull-back."""
        fr = self.spec["frames"][f]; lt = t - fs[f]
        shots = [(fs[f], self.fp(f, fr.get("focus", (0.5, 0.5))), fr.get("zoom", [1.0, 1.05]))]
        for sh in fr.get("shots", []):
            shots.append((L[sh["line"]] - 0.3, self.fp(f, sh.get("focus", (0.5, 0.5))), sh.get("zoom", [1.3, 1.34])))
        shots.sort(key=lambda x: x[0])

        def state(k, tt):
            s0 = shots[k][0]; s1 = shots[k + 1][0] if k + 1 < len(shots) else fe[f]
            start = s0 + (GLIDE if k > 0 else 0)
            z0, z1 = shots[k][2]
            u = (tt - start) / max(s1 - start, 0.1)
            return shots[k][1], z0 + (z1 - z0) * smooth(u) if u > 0 else z0
        k = max(i for i in range(len(shots)) if shots[i][0] <= t + 1e-6)
        foc, z = state(k, t)
        if k > 0 and t - shots[k][0] < GLIDE:                     # glide from where the last shot ended
            pf, pz = state(k - 1, shots[k][0])
            e = smooth((t - shots[k][0]) / GLIDE)
            foc = tuple(a + (b - a) * e for a, b in zip(pf, foc)); z = pz + (z - pz) * e
        intro = fr.get("intro")
        if intro and k == 0 and lt < intro.get("dur", 2.6):
            e = eout(lt / intro.get("dur", 2.6))
            iz = intro.get("zoom", 1.35)
            z = iz + (z - iz) * e
            if "focus" in intro: foc = tuple(a + (b - a) * e for a, b in zip(self.fp(f, intro["focus"]), foc))
        return foc, z

    def source(self, f, lt):
        if f in self.clips:
            fr = self.spec["frames"][f]; files = self.clips[f]
            im = Image.open(files[min(int(lt * FPS), len(files) - 1)]).convert("RGB")
            if fr.get("fit") == "pad": im = msk.pad_fit(im, int(W * 1.25), int(H * 1.25), fr.get("valign", 1.0))
            return im
        return self.src[f]

    def art(self, f, t, fs, fe, L):
        foc, z = self.camera(f, t, fs, fe, L)
        self.last_zoom = z
        lt = t - fs[f]
        if self.bg[f] is None or f in self.clips:
            return msk.cover_fit(self.source(f, lt), W, H, tuple(foc), z)
        # 2.5D: the room follows the camera; the figures (nearer) scale a little more, around the same point
        zr = self.spec["frames"][f].get("zoom", [1.0, 1.05])[0]
        extra = 1 + min(DEPTH, 0.55 * max(z / zr - 1, 0) + 0.02 * smooth(lt / max(fe[f] - fs[f], 0.1)))
        room = msk.cover_fit(self.bg[f], W, H, tuple(foc), z)
        fig = msk.cover_fit(self.src[f], W, H, tuple(foc), z * extra)
        m = msk.cover_fit(self.mask[f].convert("RGB"), W, H, tuple(foc), z * extra).convert("L")
        room.paste(fig, (0, 0), m)
        return room


SUB_TOP_Y = 440                     # "subs": "top" -> subtitles sit in the empty paper under the on-screen line, no card


def overlay(spec, f, lt, sub_text, sub_alpha, shown=None, card=False):
    """Text layer (doesn't move with the camera)."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fr = spec["frames"][f]
    if fr.get("onscreen"):
        # frame 0: the hook line is fully readable from the very first frame (2026-12-09 review: a 0.5 s fade left it at 40% at 0.2 s)
        a = 1.0 if f == 0 else ease((lt - fr.get("onscreen_at", 0.3)) / 0.5)
        if a > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            fsz = fr.get("onscreen_size", 68)        # 2026-12-12: frame 0 hook can be set larger (e.g. 84) – TikTok Reels lost viewers in ~3 s
            h, w = msk.text_block(d, fr["onscreen"], M, 0, SUB_W, "serif", fsz, leading=1.14, measure=True)
            y = {"top": 250, "middle": 760}[fr.get("zone", "top")]
            if fr.get("panel") or card: msk.panel(lay, (M - 30, y - 24, M + w + 30, y + h + 14), alpha=0.92); d = ImageDraw.Draw(lay)
            msk.text_block(d, fr["onscreen"], M, y, SUB_W, "serif", fsz, leading=1.14)
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
            ov.alpha_composite(lay)
    if sub_text and sub_alpha > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        if fr.get("subs", spec.get("subs", "top")) == "top":
            y0 = SUB_TOP_Y if fr.get("onscreen") else 260
            if fr.get("onscreen") and fr.get("onscreen_size", 68) > 68:      # larger hook: push the subtitles down under it
                hh, _ = msk.text_block(d, fr["onscreen"], M, 0, SUB_W, "serif", fr["onscreen_size"], leading=1.14, measure=True)
                y0 = max(SUB_TOP_Y, 250 + hh + 44)
            if card:                                   # zoomed shot: art may reach the text area, so give the copy a flat paper card
                h, w = msk.text_block(d, sub_text, M, y0, SUB_W, "sans-medium", 50, leading=1.3, measure=True)
                msk.panel(lay, (M - 30, y0 - 22, M + w + 30, y0 + h + 22), alpha=0.94); d = ImageDraw.Draw(lay)
            if shown is None: msk.text_block(d, sub_text, M, y0, SUB_W, "sans-medium", 50, leading=1.3)
            else: msk.text_reveal(d, sub_text, M, y0, SUB_W, "sans-medium", 50, shown)
        else:
            h, w = msk.text_block(d, sub_text, M + 28, 0, SUB_W - 56, "sans-medium", 48, leading=1.3, measure=True)
            y = min(SUB_CY - h // 2, SUB_MAXB - h)
            msk.panel(lay, (M, y - 22, M + 56 + w, y + h + 10), alpha=0.94, radius=20)
            d = ImageDraw.Draw(lay)
            if shown is None: msk.text_block(d, sub_text, M + 28, y, SUB_W - 56, "sans-medium", 48, leading=1.3)
            else: msk.text_reveal(d, sub_text, M + 28, y, SUB_W - 56, "sans-medium", 48, shown)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * sub_alpha)))
        ov.alpha_composite(lay)
    return ov


WORDS = None      # per-line spoken word times from align.py (build/words.json), for word-by-word subtitles


def render(fr_obj, spec, fs, fe, subs, L, t):
    f = max(i for i in range(len(fs)) if fs[i] <= t)
    img = fr_obj.art(f, t, fs, fe, L).convert("RGBA")
    if f > 0 and t - fs[f] < XF:                       # dissolve from the previous frame
        prev = fr_obj.art(f - 1, t, fs, fe, L).convert("RGBA")
        img = Image.blend(prev, img, ease((t - fs[f]) / XF))
    sub, sa, shown = None, 0, None
    for n, (a, b) in enumerate(subs):
        if a <= t < b:
            sub, sa = spec["lines"][n]["text"], min(1, (t - a) / 0.12, (b - t) / 0.12)
            if WORDS and n < len(WORDS) and WORDS[n]:
                said = sum(1 for w0, _ in WORDS[n] if w0 <= t + 0.05)
                shown = round(len(sub.split()) * said / len(WORDS[n]))
    img.alpha_composite(overlay(spec, f, t - fs[f], sub, sa, shown, card=fr_obj.last_zoom > 1.12))   # 2026-12-10: was 1.25; close-up frame 0 art reached the subtitles at zoom ~1.2
    return img.convert("RGB")


def cover(post_dir, spec, fr_obj):
    c = spec.get("cover", {})
    if c.get("image"):
        src = Image.open(os.path.join(post_dir, c["image"])).convert("RGB")
        if c.get("fit") == "pad": src = msk.pad_fit(src, W, H, c.get("valign", 0.75))
        im = msk.cover_fit(src, W, H, tuple(c.get("focus", (0.5, 0.5))))
    else:
        im = fr_obj.art(0, fr_obj.spec['frames'][0].get('intro', {}).get('dur', 2.6) + 0.01, [0.0] * 99, [99.0] * 99, [0.0] * 99)
    im = im.convert("RGBA"); d = ImageDraw.Draw(im)
    x, maxw = 130, W - 260                                  # centred block, left-aligned lines: survives 4:5, 3:4 and 1:1 crops
    h, w = msk.text_block(d, c.get("text", ""), x, 0, maxw, "serif", 92, leading=1.1, measure=True)
    y = c.get("y", 680)
    if c.get("panel"): msk.panel(im, (x - 36, y - 96, x + max(w, 220) + 36, y + h + 24)); d = ImageDraw.Draw(im)
    msk.wordmark(d, x, y - 70, 34)
    msk.text_block(d, c.get("text", ""), x, y, maxw, "serif", 92, leading=1.1)
    return im.convert("RGB")


def music(dur, sr=48000):
    """Quiet, warm bed: slow felt-piano-like notes over a soft pad. ~70 bpm, no drums."""
    n = int(dur * sr); out = np.zeros(n); t = np.arange(n) / sr
    chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
    bar = 60 / 70 * 4
    for k in range(int(dur / bar) + 1):
        ch = chords[k % 4]; a = int(k * bar * sr); b = min(n, int((k + 1) * bar * sr) + sr)
        if a >= n: break
        tt = np.arange(b - a) / sr
        env = np.minimum(1, tt / 1.2) * np.exp(-tt * 0.35)
        for f in ch: out[a:b] += 0.05 * np.sin(2 * np.pi * f * tt) * env
        for j, f in enumerate([ch[0] * 2, ch[2] * 2, ch[1] * 2, ch[2] * 2]):       # gentle plucks
            p = a + int(j * bar / 4 * sr)
            if p >= n: break
            m = min(n - p, int(2.5 * sr)); tp = np.arange(m) / sr
            out[p:p + m] += 0.06 * (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(4 * np.pi * f * tp)) * np.exp(-tp * 2.2)
    fade = int(1.5 * sr); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return (out / (np.abs(out).max() + 1e-9) * 0.5).astype(np.float32)


if __name__ == "__main__":
    post_dir = os.path.abspath(sys.argv[1]); args = sys.argv[2:]
    spec = msk.load(post_dir); draft = "--draft" in args
    B, O = os.path.join(post_dir, "build"), os.path.join(post_dir, "out")
    os.makedirs(B, exist_ok=True); os.makedirs(O, exist_ok=True)
    tl = timeline(post_dir, spec, draft)
    fs, fe, subs, dur, L = plan(spec, tl)
    wp = os.path.join(B, "words.json")
    if not draft and os.path.exists(wp): WORDS = json.load(open(wp))
    fr = Frames(post_dir, spec)
    cov = cover(post_dir, spec, fr); cov.save(os.path.join(B, "cover.png"))
    if "--stills" in args:
        paths = [os.path.join(B, "cover.png")]
        for n, (a, b) in enumerate(subs):
            p = os.path.join(B, f"still_{n:02d}.png"); render(fr, spec, fs, fe, subs, L, min(a + 1.0, (a + b) / 2)).save(p); paths.append(p)
        print("sheet:", msk.contact_sheet(paths, os.path.join(B, "sheet.png")))
        print("frames:", [(round(a, 2), round(b, 2)) for a, b in zip(fs, fe)], f"duration {dur:.1f}s"); sys.exit(0)
    tmp = os.path.join(B, "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        p.stdin.write(render(fr, spec, fs, fe, subs, L, k / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: sys.exit("render failed")
    sr = 48000
    vo_p = os.path.join(B, "vo.wav")
    if draft or not os.path.exists(vo_p): sf.write(vo_p, np.zeros(int(dur * sr), np.float32), sr)
    sf.write(os.path.join(B, "music.wav"), music(dur, sr) if spec.get("music", True) else np.zeros(int(dur * sr), np.float32), sr)
    mix = os.path.join(B, "mix.m4a")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vo_p, "-i", os.path.join(B, "music.wav"), "-filter_complex",
                    "[0:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[v];[1:a]volume=0.16[m];"
                    "[v][m]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5[o]",
                    "-map", "[o]", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", mix], check=True)
    final = os.path.join(O, spec["slug"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
                    "-shortest", "-movflags", "+faststart", final], check=True)
    cov.save(os.path.join(O, spec["slug"] + "-cover.jpg"), quality=92)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final]))
    print(f"OK {final}  {d:.1f}s" + ("  (DRAFT: estimated timing, no voice)" if draft else ""))
