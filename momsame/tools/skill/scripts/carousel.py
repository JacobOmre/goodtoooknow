"""Typeset a Mom, Same. carousel (1080 x 1350) from post.json + generated artwork.

python3 carousel.py POST_DIR            -> POST_DIR/out/<slug>-01.jpg ... (4:5, Instagram) + <slug>-tt-01.jpg ... (9:16, TikTok) + build/sheet.png
python3 carousel.py POST_DIR --sheet    -> only build/sheet.png (quick look)

post.json "slides": list of
  {"text": "...",                       exact copy (≈20 words max)
   "kind": "headline" | "story" | "text",   headline = DM Serif Text, story = DM Sans, text = text-only slide (no art)
   "image": "art/s1.png",               artwork without lettering (omit for kind "text")
   "zone": "top" | "bottom" | "middle", where the copy sits (the art must leave that area clear)
   "focus": [0.5, 0.5], "zoom": 1.0,    crop of the artwork
   "fit": "pad", "valign": 1.0,         optional: keep the whole artwork, extend its paper colour for copy space
   "panel": false,                      flat cream card behind the copy, only if the art isn't clear enough
   "accent": "terracotta" | "rose",     text-only slides: colour of the short rule above the copy
   "wordmark": true}                    small "Mom, Same." (use on cover OR closing slide, same spot every post)
"""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msk

W, H, M = 1080, 1350, 96          # size, outer margin
TEXT_W = W - 2 * M - 40           # keep a little extra air on the right


def slide(post_dir, s, n):
    kind = s.get("kind", "story")
    if kind == "text" or not s.get("image"):
        im = msk.paper(W, H, seed=n).convert("RGBA")
    else:
        art = Image.open(os.path.join(post_dir, s["image"])).convert("RGB")
        if s.get("fit") == "pad": art = msk.pad_fit(art, W, H, s.get("valign", 1.0))
        im = msk.cover_fit(art, W, H, tuple(s.get("focus", (0.5, 0.5))), s.get("zoom", 1.0)).convert("RGBA")
    d = ImageDraw.Draw(im)
    if kind == "headline": fk, size, lead = "serif", 78, 1.14
    elif kind == "text": fk, size, lead = "serif", 72, 1.2
    else: fk, size, lead = "sans", 50, 1.34
    size = s.get("size", size)
    h, w = msk.text_block(d, s["text"], M, 0, TEXT_W, fk, size, leading=lead, measure=True)
    zone = s.get("zone", "middle" if kind == "text" else "top")
    y = {"top": M + 20, "middle": (H - h) // 2, "bottom": H - M - 70 - h}[zone]
    if kind == "text":
        acc = msk.ACCENTS.get(s.get("accent", "terracotta"), msk.TERRA)
        d.rectangle((M, y - 56, M + 90, y - 48), fill=acc)
    if s.get("panel"):
        msk.panel(im, (M - 34, y - 30, M + w + 34, y + h + 18))
        d = ImageDraw.Draw(im)
    msk.text_block(d, s["text"], M, y, TEXT_W, fk, size, leading=lead)
    if s.get("wordmark"):                                  # sits right under the copy, in the same clear area
        msk.wordmark(d, M, y + h + 34, 38, msk.TERRA)
    return im.convert("RGB")


if __name__ == "__main__":
    post_dir = os.path.abspath(sys.argv[1]); spec = msk.load(post_dir)
    B, O = os.path.join(post_dir, "build"), os.path.join(post_dir, "out")
    os.makedirs(B, exist_ok=True); os.makedirs(O, exist_ok=True)
    paths = []
    for n, s in enumerate(spec["slides"], 1):
        im = slide(post_dir, s, n)
        p = os.path.join(B, f"slide_{n:02d}.png"); im.save(p); paths.append(p)
        if "--sheet" not in sys.argv:
            im.save(os.path.join(O, f"{spec['slug']}-{n:02d}.jpg"), quality=92)
            tt = msk.paper(1080, 1920, seed=n)                 # TikTok photo post: same slide on a 9:16 paper page
            tt.paste(im, (0, 250))
            tt.save(os.path.join(O, f"{spec['slug']}-tt-{n:02d}.jpg"), quality=92)
    print("sheet:", msk.contact_sheet(paths, os.path.join(B, "sheet.png"), tw=360, cols=4))
    if "--sheet" not in sys.argv: print(f"OK {len(paths)} slides -> {O}")
