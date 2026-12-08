"""Mom, Same. kit: palette, fonts, image fitting and typesetting shared by carousel.py and reel.py (Pillow only)."""
import os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

CREAM = (0xFB, 0xF1, 0xE3)
PLUM = (0x4B, 0x2C, 0x36)
TERRA = (0xC6, 0x6E, 0x56)
ROSE = (0xEB, 0xC0, 0xB7)
ACCENTS = {"terracotta": TERRA, "rose": ROSE, "plum": PLUM}
WORDMARK = "Mom, Same."
FONT_DIR = os.environ.get("MOMSAME_FONTS", os.path.expanduser("~/.cache/momsame/fonts"))
_fc = {}


def font(kind, size):
    """kind: serif | serif-italic | sans | sans-medium | sans-semibold"""
    key = (kind, size)
    if key in _fc: return _fc[key]
    if kind.startswith("serif"):
        f = ImageFont.truetype(os.path.join(FONT_DIR, "DMSerifText-Italic.ttf" if kind.endswith("italic") else "DMSerifText-Regular.ttf"), size)
    else:
        f = ImageFont.truetype(os.path.join(FONT_DIR, "DMSans.ttf"), size)
        w = {"sans": "Regular", "sans-medium": "Medium", "sans-semibold": "SemiBold"}[kind]
        try: f.set_variation_by_name(w)
        except Exception: pass
        try: f.set_variation_by_axes([14, {"Regular": 400, "Medium": 500, "SemiBold": 600}[w]])   # opsz, wght
        except Exception: pass
    _fc[key] = f
    return f


def load(post_dir):
    return json.load(open(os.path.join(post_dir, "post.json")))


def paper(w, h, seed=3):
    """Warm cream with a faint paper grain (no gradient)."""
    random.seed(seed)
    im = Image.new("RGB", (w, h), CREAM)
    noise = Image.effect_noise((w // 2, h // 2), 9).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))
    tint = Image.new("RGB", (w, h), (0xE9, 0xDB, 0xC6))
    return Image.composite(tint, im, noise.point(lambda v: max(0, min(255, int((v - 128) * 1.6 + 18)))))


def cover_fit(img, w, h, focus=(0.5, 0.5), zoom=1.0):
    """Crop img to w:h around focus (0-1 fractions), optional extra zoom, resize to w x h."""
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    cx = min(max(focus[0] * iw, cw / 2), iw - cw / 2)
    cy = min(max(focus[1] * ih, ch / 2), ih - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.transform((w, h), Image.EXTENT, box, Image.BICUBIC)


def pad_fit(img, w, h, valign=0.65):
    """Fit the whole artwork to the width and extend the canvas with its own paper colour (sampled from the
    top corners) above/below. Use when the art's aspect doesn't match (e.g. a 4:5 image in a 9:16 reel):
    nothing is cropped and the extra paper becomes clean space for copy. valign 0 = art at top, 1 = at bottom."""
    s = min(w / img.width, h / img.height) if img.width / img.height > w / h else w / img.width
    art = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    px = [img.getpixel((x, y)) for x in (4, img.width - 5) for y in (4, 12)]
    fill = tuple(sum(c[i] for c in px) // len(px) for i in range(3))
    can = Image.new("RGB", (w, h), fill)
    can.paste(art, ((w - art.width) // 2, int((h - art.height) * valign)))
    return can


def wrap(text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            t = (cur + " " + word).strip()
            if f.getlength(t) <= maxw or not cur: cur = t
            else: lines.append(cur); cur = word
        lines.append(cur)
    return lines


def text_block(draw, text, x, y, maxw, kind="serif", size=72, color=PLUM, leading=1.18, anchor_bottom=False, measure=False):
    """Left-aligned wrapped text. Returns (height, width). If anchor_bottom, y is the bottom edge."""
    f = font(kind, size)
    lines = wrap(text, f, maxw)
    lh = int(size * leading)
    hgt = lh * len(lines)
    wid = max(f.getlength(l) for l in lines) if lines else 0
    if measure: return hgt, wid
    y0 = y - hgt if anchor_bottom else y
    for n, l in enumerate(lines):
        draw.text((x, y0 + n * lh), l, font=f, fill=color)
    return hgt, wid


def text_reveal(draw, text, x, y, maxw, kind, size, shown, color=PLUM, leading=1.3, dim=85):
    """Like text_block, but only the first `shown` words are full strength; the rest are drawn faint (alpha `dim`),
    so the layout never jumps while words light up as they are spoken."""
    f = font(kind, size); lh = int(size * leading); n = 0
    for row, line in enumerate(wrap(text, f, maxw)):
        cx = x
        for word in line.split(" "):
            a = 255 if n < shown else dim
            draw.text((cx, y + row * lh), word, font=f, fill=color + (a,))
            cx += f.getlength(word + " "); n += 1


def boil(img, k, amp=1.3, cols=6, rows=10):
    """Hand-drawn 'line boil': a tiny, smooth mesh warp that changes a few times a second (k = variant number)."""
    import random as _r
    w, h = img.size; rnd = _r.Random(k * 7919)
    pts = [[(c * w / cols + (rnd.uniform(-amp, amp) if 0 < c < cols else 0),
             r * h / rows + (rnd.uniform(-amp, amp) if 0 < r < rows else 0)) for c in range(cols + 1)] for r in range(rows + 1)]
    mesh = []
    for r in range(rows):
        for c in range(cols):
            box = (int(c * w / cols), int(r * h / rows), int((c + 1) * w / cols), int((r + 1) * h / rows))
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts[r][c], pts[r + 1][c], pts[r + 1][c + 1], pts[r][c + 1]
            mesh.append((box, (x0, y0, x1, y1, x2, y2, x3, y3)))
    return img.transform((w, h), Image.MESH, mesh, Image.BILINEAR)


def panel(img, box, alpha=0.93, radius=22, color=CREAM):
    """Flat cream backing card behind text (no gradient, no shadow)."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius, fill=color + (int(255 * alpha),))
    img.alpha_composite(ov) if img.mode == "RGBA" else img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert(img.mode))


def wordmark(draw, x, y, size=36, color=PLUM):
    draw.text((x, y), WORDMARK, font=font("serif", size), fill=color)


def contact_sheet(paths, out, tw=270, cols=6):
    ims = [Image.open(p).convert("RGB") for p in paths]
    th = int(tw * ims[0].height / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * min(cols, len(ims)), th * rows), (40, 40, 40))
    for n, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((n % cols) * tw, (n // cols) * th))
    sheet.save(out)
    return out
