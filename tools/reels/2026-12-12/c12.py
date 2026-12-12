"""Shared helpers for 2026-12-12 reels: full-bleed scenes (x 40-1040, y 330-1400), title over a top scrim."""
import math, cairo, random
from common import pill, burst, glow_disc, send_cta

X0, Y0, SW, SH = 40, 330, 1000, 1070          # full-bleed scene rect (stage coords)

def scene(k, cr, c_top, c_bot, r=44):
    """Start a full-bleed scene: fill gradient, leave a clip active. Call end_scene() after drawing."""
    cr.save(); k.rrect(cr, X0, Y0, SW, SH, r); cr.clip()
    g = cairo.LinearGradient(0, Y0, 0, Y0 + SH); g.add_color_stop_rgb(0, *c_top); g.add_color_stop_rgb(1, *c_bot)
    cr.set_source(g); cr.paint()

def end_scene(k, cr, scrim=True, r=44):
    if scrim:   # dark band under the title for legibility
        g = cairo.LinearGradient(0, Y0, 0, Y0 + 330); g.add_color_stop_rgba(0, 0.02, 0.04, 0.09, 0.78); g.add_color_stop_rgba(1, 0.02, 0.04, 0.09, 0)
        cr.rectangle(X0, Y0, SW, 330); cr.set_source(g); cr.fill()
    cr.restore()
    k.rrect(cr, X0, Y0, SW, SH, r); cr.set_source_rgba(1, 1, 1, 0.16); cr.set_line_width(4); cr.stroke()

def card(k, cr, x, y, w, h, c1, c2, r=36):
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    k.rrect(cr, x, y, w, h, r); cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.16); cr.set_line_width(4); cr.stroke()

def title(k, cr, l1, l2, col, lt=9.0, y=440, s2=124):
    p = k.eo(k.prog(lt, 0, 0.25)) if lt < 0.25 else 1.0
    a = 0.4 + 0.6 * p
    if l1: k.fit_text(cr, l1, k.W / 2, y, 62, 900, outline=10, alpha=a)
    k.fit_text(cr, l2, k.W / 2, y + 118, s2, 940, color=col, outline=14, alpha=a)

def ground(k, cr, y, c1, c2, y1=1400):
    g = cairo.LinearGradient(0, y, 0, y1); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.rectangle(0, y, k.W, y1 - y + 10); cr.set_source(g); cr.fill()

def particles(k, cr, t, x0, y0, x1, y1, n, col, r=8, seed=1, speed=0.5, a=0.8, dx=0, dy=-1):
    rnd = random.Random(seed)
    for j in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); ph = rnd.random()
        f = (ph + t * speed) % 1.0
        xx = x + dx * f * 120; yy = y + dy * f * 120
        k.circle(cr, xx, yy, r * (0.6 + 0.4 * rnd.random()), col, a * math.sin(math.pi * f))

def wavy(cr, x0, x1, y, amp, ph, step=20):
    cr.move_to(x0, y)
    x = x0
    while x <= x1:
        cr.line_to(x, y + amp * math.sin(x * 0.02 + ph)); x += step
