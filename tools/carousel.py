#!/usr/bin/env python3
"""Render a Good to Know carousel (swipe post) in the house style.

Usage:  python3 carousel.py CAROUSEL_DIR [--sheet]

CAROUSEL_DIR/carousel.json   slides + captions (see SKILL.md, "Carousels")
CAROUSEL_DIR/art.py          optional: def art(cr, i, k, cx, cy, s, slide) draws slide i's illustration
                             centred on (cx, cy) inside a box of size s. Return False to skip.

Writes CAROUSEL_DIR/out/<slug>/ig-01.jpg … (1080x1350, Instagram 4:5) and tt-01.jpg … (1080x1920, TikTok photo mode),
plus sheet.png (all Instagram slides side by side) for review.
"""
import json, math, os, re, sys, importlib.util
import cairo
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as k

CW, CH = 1080, 1350           # content canvas (Instagram 4:5)
TW, TH = 1080, 1920           # TikTok canvas
TT_SCALE, TT_X, TT_Y = 0.92, 43, 150   # content placement on TikTok (clear of the bottom/right UI)


def bg(cr, w, h, cy):
    cr.set_source_rgb(*k.BG); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.035); cr.set_line_width(2)
    for x in range(0, w + 1, 90): cr.move_to(x, 0); cr.line_to(x, h)
    for y in range(0, h + 1, 90): cr.move_to(0, y); cr.line_to(w, y)
    cr.stroke()
    r = cairo.RadialGradient(w / 2, cy, 40, w / 2, cy, 700)
    r.add_color_stop_rgba(0, 0.30, 0.45, 0.70, 0.30); r.add_color_stop_rgba(1, 0.30, 0.45, 0.70, 0.0)
    cr.set_source(r); cr.paint()
    v = cairo.RadialGradient(w / 2, h / 2, min(w, h) * 0.55, w / 2, h / 2, max(w, h) * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(v); cr.paint()


def tokens(s):
    """'Water *sinks* fast' -> [('Water', False), ('sinks', True), ('fast', False)]"""
    out = []
    for part in re.split(r"(\*[^*]+\*)", s):
        if not part: continue
        hot = part.startswith("*") and part.endswith("*")
        words = part.strip("*").split()
        # punctuation glued to the previous word ("*safety*." -> "safety.")
        if not hot and out and words and not part[0].isspace() and re.match(r"^[.,:;!?)]+", words[0]):
            m = re.match(r"^[.,:;!?)]+", words[0]).group(0)
            out[-1] = (out[-1][0] + m, out[-1][1]); words[0] = words[0][len(m):]
            if not words[0]: words = words[1:]
        for w in words:
            out.append((w, hot))
    return out


def wrap(cr, s, size, maxw, bold=True):
    cr.select_font_face(k.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    sp = cr.text_extents("a a").x_advance - cr.text_extents("aa").x_advance
    lines, cur, cw = [], [], 0
    for w, hot in tokens(s):
        ww = cr.text_extents(w).x_advance
        if cur and cw + sp + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((w, hot, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return lines, sp


def rich(cr, s, y, size, maxw=920, color=k.WHITE, hot=k.AMBER, lh=1.22, bold=True, outline=0):
    """Centred, wrapped text with *hot* words. Returns the y after the last line."""
    lines, sp = wrap(cr, s, size, maxw, bold)
    for li, line in enumerate(lines):
        width = sum(t[2] for t in line) + sp * (len(line) - 1)
        x = CW / 2 - width / 2; yy = y + li * size * lh
        for w, ht, ww in line:
            k.text(cr, w, x, yy, size, hot if ht else color, bold=bold, anchor="l", outline=outline)
            x += ww + sp
    return y + len(lines) * size * lh


def bookmark(cr, x, y, s=1.0):
    """Save icon: a bookmark ribbon."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-85, -130); cr.line_to(85, -130); cr.line_to(85, 130); cr.line_to(0, 60); cr.line_to(-85, 130); cr.close_path()
    g = cairo.LinearGradient(0, -130, 0, 130); g.add_color_stop_rgb(0, 1.0, 0.8, 0.35); g.add_color_stop_rgb(1, *k.AMBER)
    cr.set_source(g); cr.fill()
    cr.restore()


def chrome(cr, i, n, slide):
    # brand pill + slide counter
    k.rrect(cr, CW / 2 - 150, 52, 300, 60, 30); cr.set_source_rgba(*k.AMBER, 0.97); cr.fill()
    k.text(cr, k.BRAND, CW / 2, 92, 27, k.BG)
    k.text(cr, f"{i + 1}/{n}", CW - 64, 92, 30, k.GREY, 0.9, anchor="r")
    if slide.get("kind") == "cover":
        # swipe cue
        k.rrect(cr, CW - 330, CH - 130, 270, 76, 38); cr.set_source_rgba(*k.AMBER, 0.18); cr.fill()
        k.text(cr, "SWIPE", CW - 225, CH - 78, 34, k.AMBER)
        k.arrow(cr, CW - 150, CH - 92, CW - 92, CH - 92, k.AMBER, 1, 8, 22)


def content(cr, i, n, slide, art):
    kind = slide.get("kind", "point")
    col = k.COLORS.get(slide.get("color", "amber"), k.AMBER)
    if kind == "cover":
        y = 250
        if slide.get("kicker"):
            k.text(cr, slide["kicker"], CW / 2, y, 50, k.WHITE, outline=8); y += 115
        for li, line in enumerate(slide["title"]):
            c = col if li in slide.get("hot_lines", [len(slide["title"]) - 1]) else k.WHITE
            k.fit_text(cr, line, CW / 2, y, slide.get("size", 112), maxw=960, color=c, outline=12); y += slide.get("size", 112) * 1.05
        art_ok = art and art(cr, i, k, CW / 2, slide.get("art_y", 850), slide.get("art_size", 560), slide) is not False
        if slide.get("sub"):
            rich(cr, slide["sub"], slide.get("sub_y", 1115), 44, 760, k.GREY)
    elif kind == "point":
        if slide.get("n") is not None:
            k.circle(cr, CW / 2, 215, 58, col)
            k.text(cr, str(slide["n"]), CW / 2, 238, 66, k.BG)
        y = rich(cr, slide["title"], 365, slide.get("size", 74), 940, k.WHITE, col, lh=1.12, outline=10)
        top = y - 10; body = slide.get("body", "")
        # measure body to place the art between title and body
        bl, _ = wrap(cr, body, 44, 900, False) if body else ([], 0)
        body_h = len(bl) * 44 * 1.3
        body_y = CH - 95 - body_h + 44
        if art:
            box_top, box_bot = top + 20, body_y - 75
            s = min(slide.get("art_size", 560), box_bot - box_top)
            art(cr, i, k, CW / 2, (box_top + box_bot) / 2, s, slide)
        if body:
            rich(cr, body, body_y, 44, 900, (0.85, 0.9, 1.0), k.COLORS.get(slide.get("body_hot"), col), lh=1.3, bold=False)
    elif kind == "end":
        rich(cr, slide.get("title", "*SAVE THIS* for later"), 330, 96, 960, k.WHITE, k.AMBER, lh=1.08, outline=12)
        if not art or art(cr, i, k, CW / 2, 740, 420, slide) is False:
            bookmark(cr, CW / 2 - 150, 740); k.send_icon(cr, CW / 2 + 150, 740, 1.0, k.AMBER, 2.6)
        rich(cr, slide.get("body", "Send it to someone who needs it."), 1040, 50, 900, k.WHITE, k.AMBER)
        k.text(cr, slide.get("follow", "Follow @goodtoooknow for more"), CW / 2, 1200, 40, k.GREY)


def render_slide(i, n, slide, art, w, h, scale, ox, oy):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    cr = cairo.Context(surf)
    bg(cr, w, h, oy + 760 * scale)
    cr.push_group()
    cr.save(); cr.translate(ox, oy); cr.scale(scale, scale)
    content(cr, i, n, slide, art)
    cr.restore()
    layer = cr.pop_group()
    for dx, dy, a in ((0, 26, 0.10), (0, 18, 0.12), (0, 11, 0.14), (5, 30, 0.06), (-5, 30, 0.06)):
        cr.save(); cr.translate(dx, dy); cr.set_source_rgba(0, 0.01, 0.04, a); cr.mask(layer); cr.restore()
    cr.set_source(layer); cr.paint()
    lg = cairo.LinearGradient(0, oy + 150 * scale, 0, oy + 1300 * scale)
    lg.add_color_stop_rgba(0, 1, 1, 1, 0.08); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0); lg.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    cr.set_source(lg); cr.mask(layer)
    cr.save(); cr.translate(ox, oy); cr.scale(scale, scale); chrome(cr, i, n, slide); cr.restore()
    return surf


def to_jpg(surf, path):
    surf.flush()
    im = Image.frombuffer("RGBA", (surf.get_width(), surf.get_height()), bytes(surf.get_data()), "raw", "BGRA", 0, 1)
    im.convert("RGB").save(path, "JPEG", quality=92, optimize=True)


def main():
    d = os.path.abspath(sys.argv[1])
    spec = json.load(open(os.path.join(d, "carousel.json")))
    art = None
    ap = os.path.join(d, "art.py")
    if os.path.exists(ap):
        m = importlib.util.spec_from_file_location("art_mod", ap); mod = importlib.util.module_from_spec(m); m.loader.exec_module(mod)
        art = getattr(mod, "art", None)
    slides = spec["slides"]; n = len(slides)
    out = os.path.join(d, "out", spec["slug"]); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    for i, s in enumerate(slides):
        to_jpg(render_slide(i, n, s, art, CW, CH, 1.0, 0, 0), os.path.join(out, f"ig-{i + 1:02d}.jpg"))
        to_jpg(render_slide(i, n, s, art, TW, TH, TT_SCALE, TT_X, TT_Y), os.path.join(out, f"tt-{i + 1:02d}.jpg"))
    ims = [Image.open(os.path.join(out, f"ig-{i + 1:02d}.jpg")).resize((360, 450)) for i in range(n)]
    cols = 4; rows = math.ceil(n / cols)
    sheet = Image.new("RGB", (cols * 360 + (cols - 1) * 8, rows * 450 + (rows - 1) * 8), (0, 0, 0))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 368, (i // cols) * 458))
    sheet.save(os.path.join(d, "sheet.png"))
    print("OK", out, n, "slides")


if __name__ == "__main__":
    main()
