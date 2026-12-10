"""reelkit: shared drawing + timing engine for Good to Know reels.

A reel folder holds reel.json (script, timing hints, cues) and scenes.py (the visuals).
scenes.py defines   draw(cr, t, i, lt, k)
    cr  cairo context (1080x1920), already inside the camera transform
    t   global time (s)        i  index of the line being spoken
    lt  time since line i started            k  this module (helpers, colours, k.L / k.E line starts/ends)
Everything else (background, brand pill, captions, punch-in on cuts, shakes) is handled here.
"""
import cairo, math, json, random, os

W, H, FPS = 1080, 1920, 30
BG = (0.055, 0.10, 0.17)
NAVY2 = (0.09, 0.15, 0.24)
AMBER = (1.0, 0.69, 0.13)
RED = (1.0, 0.30, 0.30)
GREEN = (0.24, 0.86, 0.59)
BLUE = (0.42, 0.72, 0.98)
WHITE = (1, 1, 1)
GREY = (0.6, 0.7, 0.85)
SKY1 = (0.42, 0.72, 0.98)
SKY2 = (0.80, 0.91, 1.0)
COLORS = {"amber": AMBER, "red": RED, "green": GREEN, "blue": BLUE, "white": WHITE}
FONT = "Montserrat"
BRAND = "GOOD TO KNOW"

# filled by load()
L, E, SPEC, CHUNKS, CUTS, SHAKES, DUR = [], [], {}, [], [], [], 0.0


# ---------------- maths / easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eo(x): return 1 - (1 - x) ** 3
def eob(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def pop(lt, d=0.25): return eob(prog(lt, 0, d))      # 0→1 with overshoot, for slams
def fade(lt, d=0.3, delay=0.0): return eo(prog(lt, delay, delay + d))


# ---------------- drawing primitives
def text(cr, s, x, y, size, color=WHITE, alpha=1.0, bold=True, anchor="c", outline=0):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    e = cr.text_extents(s)
    x0 = {"c": x - e.width / 2 - e.x_bearing, "l": x, "r": x - e.width}[anchor]
    if outline:
        cr.move_to(x0, y); cr.text_path(s)
        cr.set_source_rgba(0, 0, 0, 0.85 * alpha); cr.set_line_width(outline); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke()
    cr.move_to(x0, y); cr.set_source_rgba(*color, alpha); cr.show_text(s)
    return e.width


def fit_text(cr, s, x, y, size, maxw=960, **kw):
    """Like text() but shrinks to fit maxw."""
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    w = cr.text_extents(s).width
    return text(cr, s, x, y, size * min(1, maxw / max(w, 1)), **kw)


def slam(cr, s, lt, y=940, size=260, color=AMBER, delay=0.0, outline=0):
    """Big word that pops in (years, numbers, 'WHY?')."""
    p = pop(lt - delay)
    if p <= 0: return
    cr.save(); cr.translate(W / 2, y); cr.scale(0.6 + 0.4 * p, 0.6 + 0.4 * p)
    fit_text(cr, s, 0, size * 0.35, size, 980, color=color, alpha=clamp(p), outline=outline)
    cr.restore()


def tag(cr, s, lt, y, color=AMBER, delay=0.0, size=40, solid=False, rot=0.0):
    """Pill label that pops in."""
    p = pop(lt - delay)
    if p <= 0: return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    w = cr.text_extents(s).width + size * 1.6; h = size * 1.8
    cr.save(); cr.translate(W / 2, y); cr.rotate(rot); cr.scale(p, p)
    rrect(cr, -w / 2, -h / 2, w, h, h / 2 if not solid else 14)
    cr.set_source_rgba(*color, 1.0 if solid else 0.18); cr.fill()
    text(cr, s, 0, size * 0.35, size, WHITE if solid else color)
    cr.restore()


def rrect(cr, x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def circle(cr, x, y, r, color, alpha=1.0, stroke=0):
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(*color, alpha)
    if stroke: cr.set_line_width(stroke); cr.stroke()
    else: cr.fill()


def arrow(cr, x0, y0, x1, y1, color=AMBER, alpha=1.0, width=10, head=28):
    ang = math.atan2(y1 - y0, x1 - x0)
    cr.set_source_rgba(*color, alpha); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x0, y0); cr.line_to(x1, y1)
    for s in (-0.5, 0.5):
        cr.move_to(x1, y1); cr.line_to(x1 - math.cos(ang + s) * head, y1 - math.sin(ang + s) * head)
    cr.stroke()


def hotspot(cr, x, y, r, color, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *color, a); g.add_color_stop_rgba(1, *color, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


def check_badge(cr, x, y, p, color=GREEN):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(p, p)
    cr.arc(0, 0, 62, 0, 2 * math.pi); cr.set_source_rgb(*color); cr.fill()
    cr.set_source_rgb(*BG); cr.set_line_width(15); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(-26, 2); cr.line_to(-6, 22); cr.line_to(28, -18); cr.stroke()
    cr.restore()


def cross_badge(cr, x, y, p, color=RED):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(p, p)
    cr.arc(0, 0, 62, 0, 2 * math.pi); cr.set_source_rgb(*color); cr.fill()
    cr.set_source_rgb(*BG); cr.set_line_width(15); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(-22, -22); cr.line_to(22, 22); cr.move_to(22, -22); cr.line_to(-22, 22); cr.stroke()
    cr.restore()


def send_icon(cr, x, y, p, color=AMBER, scale=1.4):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(p * scale, p * scale); cr.rotate(-0.4)
    cr.move_to(-50, 0); cr.line_to(55, -40); cr.line_to(20, 50); cr.line_to(5, 10); cr.close_path()
    cr.set_source_rgb(*color); cr.fill()
    cr.restore()


def counter(cr, label, value, x, y, size=90, color=WHITE):
    text(cr, f"{label}{value:,}", x, y, size, color)


def crack_path(x0, y0, ang, n=14, seg=22, seed=7):
    rnd = random.Random(seed)
    pts = [(x0, y0)]; a = ang
    for _ in range(n):
        a += rnd.uniform(-0.5, 0.5)
        x, y = pts[-1]; pts.append((x + math.cos(a) * seg, y + math.sin(a) * seg))
    return pts


def draw_crack(cr, pts, p, width=9):
    if p <= 0: return
    m = int(1 + p * (len(pts) - 1))
    cr.move_to(*pts[0])
    for q in pts[1:m + 1]: cr.line_to(*q)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgb(0.07, 0.04, 0.04); cr.set_line_width(width); cr.stroke_preserve()
    cr.set_source_rgba(1, 0.85, 0.85, 0.85); cr.set_line_width(max(2, width / 3)); cr.stroke()


def flash(cr, lt, at, dur=0.4, strength=0.6):
    if at <= lt < at + dur:
        cr.set_source_rgba(1, 1, 1, strength * (1 - (lt - at) / dur)); cr.paint()


def floor(cr, t, y=1140, color=(0.16, 0.26, 0.42), glow=None, lines=True, y1=1340):
    """Lit ground plane from y to y1 (perspective grid, rim light), so scenes never float on bare navy."""
    g = cairo.LinearGradient(0, y, 0, y1)
    g.add_color_stop_rgb(0, *[min(1, c * 1.35) for c in color]); g.add_color_stop_rgb(1, *[c * 0.55 for c in color])
    cr.rectangle(-80, y, W + 160, y1 - y + 60); cr.set_source(g); cr.fill()
    if lines:
        cr.set_line_width(2)
        for n in range(-8, 9):
            cr.move_to(W / 2 + n * 40, y); cr.line_to(W / 2 + n * 190, y1 + 60)
        for f in (0.12, 0.3, 0.55, 0.85):
            yy = y + (y1 - y) * f; cr.move_to(-80, yy); cr.line_to(W + 80, yy)
        cr.set_source_rgba(1, 1, 1, 0.05); cr.stroke()
    cr.rectangle(-80, y - 3, W + 160, 6); cr.set_source_rgba(*(glow or (1, 1, 1)), 0.35 if glow else 0.12); cr.fill()


def blob(cr, cx, cy, rx, ry, c1, c2, alpha=1.0):
    """Ellipse with a top-lit radial gradient (2-tone shading)."""
    cr.save(); cr.translate(cx, cy); cr.scale(rx, ry)
    g = cairo.RadialGradient(-0.35, -0.45, 0.05, 0, 0, 1.05)
    g.add_color_stop_rgba(0, *c1, alpha); g.add_color_stop_rgba(1, *c2, alpha)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.set_source(g); cr.fill(); cr.restore()


# ---------------- frame furniture
def background(cr, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *NAVY2); g.add_color_stop_rgb(1, *BG)
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.035); cr.set_line_width(2)
    off = (t * 12) % 90
    for i in range(-1, 14): cr.move_to(i * 90 + off, 0); cr.line_to(i * 90 + off, H)
    for j in range(0, 23): cr.move_to(0, j * 90); cr.line_to(W, j * 90)
    cr.stroke()
    # stage spotlight behind the main visual + vignette (depth)
    r = cairo.RadialGradient(W / 2, 860, 40, W / 2, 860, 760)
    r.add_color_stop_rgba(0, 0.30, 0.45, 0.70, 0.30); r.add_color_stop_rgba(1, 0.30, 0.45, 0.70, 0.0)
    cr.set_source(r); cr.paint()
    v = cairo.RadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(v); cr.paint()


# Safe zone shared by TikTok and Instagram Reels (1080x1920): keep everything inside x 90-960, y 230-1600.
# TikTok: right ~120 px action rail, bottom ~320 px description, top ~108 px tabs. Reels: top ~210 px, bottom ~310 px, right ~84 px.
SAFE_CX = 525          # stage centre, nudged left of 540 to clear TikTok's right-hand buttons
STAGE_SCALE = 0.86     # the 1000 px wide stage (x 40-1040) lands at x 95-955
BRAND_Y = 236

def brand(cr):
    rrect(cr, SAFE_CX - 165, BRAND_Y, 330, 64, 32); cr.set_source_rgba(*AMBER, 0.97); cr.fill()
    text(cr, BRAND, SAFE_CX, BRAND_Y + 43, 30, BG)
    if SPEC.get("handle"):                      # experiment "handle": e.g. "@goodtoooknow"
        text(cr, SPEC["handle"], SAFE_CX, BRAND_Y + 104, 30, WHITE, 0.75, outline=6)


def caption(cr, t):
    """Word-by-word captions, 1-3 words per chunk, keywords coloured. Safe zone y≈1390 (clears TikTok and Instagram UI)."""
    idx = max([n for n, c in enumerate(CHUNKS) if c[0][0] <= t], default=None)
    if idx is None: return
    ch = CHUNKS[idx]
    end = CHUNKS[idx + 1][0][0] if idx + 1 < len(CHUNKS) else DUR
    if t > end or t > E[-1] + 0.3: return
    p = eob(prog(t, ch[0][0], ch[0][0] + 0.12))
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(84)
    words = [w for _, w, _ in ch]
    widths = [cr.text_extents(w).x_advance for w in words]
    space = cr.text_extents(" ").x_advance
    total = sum(widths) + space * (len(words) - 1)
    sc = min(1.0, 840 / total)                  # stays inside x 90-960 (TikTok/Reels safe zone)
    cr.save(); cr.translate(SAFE_CX, SPEC.get("caption_y", 1370)); s = sc * (0.82 + 0.18 * p); cr.scale(s, s)
    x = -total / 2
    for (wt, w, col), ww in zip(ch, widths):
        on = t >= wt
        a = 1.0 if on else 0.45
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(x, 0); cr.text_path(w)
        cr.set_source_rgba(0, 0, 0, 0.85 * a); cr.set_line_width(14); cr.stroke_preserve()
        cr.set_source_rgba(*(col if on else WHITE), a); cr.fill()
        x += ww + space
    cr.restore()


# ---------------- timeline
def load(reel_dir):
    global L, E, SPEC, CHUNKS, CUTS, SHAKES, DUR
    SPEC = json.load(open(os.path.join(reel_dir, "reel.json")))
    tl = json.load(open(os.path.join(reel_dir, "build", "timeline.json")))
    L[:] = [d["start"] for d in tl]; E[:] = [d["end"] for d in tl]
    DUR = E[-1] + SPEC.get("tail", 0.9)
    raw = SPEC.get("hot", {})
    exact = {w: COLORS[c] for w, c in raw.items()}                       # exact token (with punctuation) wins
    hot = {w.lower().strip(".,?!…"): COLORS[c] for w, c in raw.items()}
    words = []
    wpath = os.path.join(reel_dir, "build", "words.json")
    real = json.load(open(wpath)) if os.path.exists(wpath) else None      # per-line spoken word times (ElevenLabs)
    for n, (d, line) in enumerate(zip(tl, SPEC["lines"])):
        ws = line.get("caption", line["text"]).replace("...", "…").split()
        if real and len(real[n]) == len(ws):                                # caption words match spoken words 1:1
            for w, (a, _) in zip(ws, real[n]):
                words.append((a, w, exact.get(w, hot.get(w.lower().strip(".,?!…"), WHITE))))
            continue
        wts = [len(w) + 2 + (4 if w[-1] in ",.?!…" else 0) for w in ws]
        tot = sum(wts); tt = d["start"]; span = d["end"] - d["start"]
        for w in ws:
            words.append((tt, w, exact.get(w, hot.get(w.lower().strip(".,?!…"), WHITE))))
            tt += span * (len(w) + 2 + (4 if w[-1] in ",.?!…" else 0)) / tot
    CHUNKS.clear(); cur = []
    for wd in words:
        cur.append(wd)
        if len(cur) == 3 or wd[1][-1] in ",.?!…" or len(" ".join(x[1] for x in cur)) > 16:
            CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
    CUTS[:] = [L[n] for n, line in enumerate(SPEC["lines"]) if line.get("cut", True)]
    SHAKES[:] = [(L[s["line"]] + s.get("at", 0), s.get("dur", 0.4), s.get("amp", 12)) for s in SPEC.get("shakes", [])]


def frame(cr, t, draw):
    background(cr, t)
    i = max(n for n in range(len(L)) if L[n] <= t + 1e-6) if t >= L[0] else 0
    lt = t - L[i]
    last = max([c for c in CUTS if c <= t + 1e-6], default=0)
    z = 1 + 0.07 * (1 - eo(prog(t, last, last + 0.3)))
    sx = sy = 0
    for s0, d, amp in SHAKES:
        if s0 <= t < s0 + d:
            kk = 1 - (t - s0) / d
            sx += math.sin(t * 90) * amp * kk; sy += math.cos(t * 77) * amp * kk
    # continuous camera motion: slow push-in since the last cut + gentle float, so nothing is ever static
    z *= 1 + 0.045 * eo(prog(t, last, last + 4.0))
    sy += 7 * math.sin(t * 1.4) + SPEC.get("stage_dy", -45); sx += 4 * math.sin(t * 0.9)   # stage sits a bit higher, clear of captions
    cr.push_group()
    zs = z * SPEC.get("stage_scale", STAGE_SCALE)
    cr.save(); cr.translate(SAFE_CX + sx, 900 + sy); cr.scale(zs, zs); cr.translate(-W / 2, -900)
    import sys
    draw(cr, t, i, lt, sys.modules[__name__])
    cr.restore()
    layer = cr.pop_group()
    # soft drop shadow under everything in the scene (depth)
    for dx, dy, a in ((0, 30, 0.10), (0, 22, 0.12), (0, 14, 0.14), (6, 34, 0.06), (-6, 34, 0.06)):
        cr.save(); cr.translate(dx, dy); cr.set_source_rgba(0, 0.01, 0.04, a); cr.mask(layer); cr.restore()
    cr.set_source(layer); cr.paint()
    # top light: brighter on top, slightly darker towards the bottom of each shape
    lg = cairo.LinearGradient(0, 300, 0, 1350)
    lg.add_color_stop_rgba(0, 1, 1, 1, 0.10); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); lg.add_color_stop_rgba(1, 0, 0, 0, 0.14)
    cr.set_source(lg); cr.mask(layer)
    brand(cr)
    caption(cr, t)
