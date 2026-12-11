"""Shared drawing helpers for 2026-12-11 reels (big heroes, readable labels, coloured hook bursts)."""
import math, cairo, random

def title(k, cr, l1, l2, col, lt=9.0, y=420, s2=128, white_first=True):
    """2-line headline: small white line + big coloured keyword line (pops in on cut)."""
    p = k.eo(k.prog(lt, 0, 0.25)) if lt < 0.25 else 1.0
    a = 0.4 + 0.6 * p
    if l1: k.fit_text(cr, l1, k.W / 2, y, 64, 960, outline=10, alpha=a)
    k.fit_text(cr, l2, k.W / 2, y + 120, s2, 980, color=col, outline=12, alpha=a)

def pill(k, cr, s, x, y, col, size=46, p=1.0, dark_text=True, rot=0.0):
    """Solid readable label (>= 44 px)."""
    if p <= 0: return
    cr.select_font_face(k.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    w = cr.text_extents(s).width + size * 1.1; h = size * 1.55
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(p, p)
    k.rrect(cr, -w / 2, -h / 2 + 6, w, h, h / 2); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    k.rrect(cr, -w / 2, -h / 2, w, h, h / 2); cr.set_source_rgb(*col); cr.fill()
    k.text(cr, s, 0, size * 0.36, size, k.BG if dark_text else k.WHITE)
    cr.restore()

def burst(k, cr, x, y, p, col, rmax=520, rays=14, width=16):
    """Coloured shock ring + rays (hook event, no white wash)."""
    if p <= 0 or p >= 1: return
    r = 60 + rmax * k.eo(p); a = 1 - p
    cr.set_line_width(width * (1 - 0.6 * p)); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*col, 0.85 * a); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(10 * a + 2)
    for j in range(rays):
        ang = j * 2 * math.pi / rays + 0.2
        r0 = r * 0.75; r1 = r * 1.05
        cr.move_to(x + math.cos(ang) * r0, y + math.sin(ang) * r0); cr.line_to(x + math.cos(ang) * r1, y + math.sin(ang) * r1)
    cr.set_source_rgba(*col, 0.9 * a); cr.stroke()
    k.hotspot(cr, x, y, r * 0.9, col, 0.35 * a)

def panel(k, cr, x, y, w, h, c1=(0.16, 0.24, 0.38), c2=(0.10, 0.16, 0.27), r=36, rim=(1, 1, 1)):
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    k.rrect(cr, x, y, w, h, r); cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgba(*rim, 0.18); cr.set_line_width(4); cr.stroke()

def glow_disc(k, cr, x, y, r, c_in, c_out, halo=None, ha=0.45):
    if halo: k.hotspot(cr, x, y, r * 2.1, halo, ha)
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, *c_in); g.add_color_stop_rgb(1, *c_out)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source(g); cr.fill()

def stars(k, cr, t, y0=380, y1=1100, n=40, seed=3, a=0.8):
    rnd = random.Random(seed)
    for j in range(n):
        x = rnd.uniform(40, 1040); y = rnd.uniform(y0, y1); r = rnd.uniform(2, 5)
        tw = 0.5 + 0.5 * math.sin(t * 3 + j)
        k.circle(cr, x, y, r, (1, 1, 1), a * (0.4 + 0.6 * tw))

def send_cta(k, cr, lt, x=860, y=560):
    k.send_icon(cr, x, y, k.pop(lt, 0.3), k.AMBER, 1.2)
