"""Split each Reel illustration into two layers for a calm 2.5D parallax (free, runs locally).

python3 layers.py POST_DIR            -> for every frame image art/X.png: art/X.mask.png (figures) + art/X.bg.png (room with figures painted out)

reel.py uses the layers automatically when they exist ("parallax": true by default): the figures move a little more
than the room when the camera pushes in or glides, which reads as depth instead of a flat picture being zoomed.
Check build/sheet.png after: if a mask misses a body part or grabs half the room, delete that frame's .mask.png
(the frame then falls back to a plain move) or set "parallax": false on the frame.
"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import cv2
from rembg import remove, new_session


def figure_mask(img, session):
    m = np.array(remove(img, session=session, only_mask=True).convert("L")) > 110
    m = nd.binary_opening(m, iterations=4)          # drop thin line work (door frames, bed edges)
    m = nd.binary_closing(m, iterations=6)
    m = nd.binary_fill_holes(m)
    lab, n = nd.label(m)
    if n == 0: return None
    sizes = nd.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.01 * m.size])
    if keep.sum() < 0.02 * m.size or keep.sum() > 0.6 * m.size: return None     # nothing found / grabbed the whole room
    keep = nd.binary_dilation(keep, iterations=12)   # carry a margin of the original paper with the figure, so little filled-in background ever shows
    return keep


if __name__ == "__main__":
    post_dir = os.path.abspath(sys.argv[1])
    spec = json.load(open(os.path.join(post_dir, "post.json")))
    session = new_session("isnet-general-use")
    done = set()
    for fr in spec.get("frames", []):
        p = os.path.join(post_dir, fr["image"])
        if p in done or fr.get("parallax") is False: continue
        done.add(p)
        base = p[:-4]
        img = Image.open(p).convert("RGB")
        m = figure_mask(img, session)
        if m is None:
            print("no clean figure mask:", fr["image"]); continue
        soft = Image.fromarray((m * 255).astype("uint8")).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(4))
        soft.save(base + ".mask.png")
        hole = nd.binary_dilation(m, iterations=5).astype("uint8") * 255
        bg = cv2.inpaint(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), hole, 9, cv2.INPAINT_TELEA)
        Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).save(base + ".bg.png")
        print("layers:", fr["image"], f"{m.mean() * 100:.0f}% figure")
