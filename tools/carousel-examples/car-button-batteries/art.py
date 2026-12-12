import math, cairo

METAL = (0.93, 0.95, 0.98)
METAL_M = (0.72, 0.77, 0.84)
METAL_D = (0.45, 0.50, 0.58)
PLASTIC = (0.30, 0.34, 0.42)
PLASTIC_D = (0.16, 0.18, 0.24)
SKIN = (0.98, 0.80, 0.66)


def grad(cr, a0, a1, c1, c2, x=False, keep=False):
    g = cairo.LinearGradient(a0, 0, a1, 0) if x else cairo.LinearGradient(0, a0, 0, a1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g)
    cr.fill_preserve() if keep else cr.fill()


def shadow(cr, x, y, w, h, a=0.45):
    cr.save(); cr.translate(x, y); cr.scale(w, h)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()


def glow(cr, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


def coin(cr, k, x, y, r, tilt=0.42, label="3V", hot=False):
    """A generic lithium coin cell seen at an angle: (x, y) = centre of top face."""
    if hot:
        glow(cr, x, y + r * 0.1, r * 2.0, k.RED, 0.55)
    shadow(cr, x, y + r * tilt + r * 0.32, r * 1.05, r * 0.22, 0.5)
    th = r * 0.22
    # side band
    cr.save(); cr.translate(x, y + th); cr.scale(1, tilt); cr.arc(0, 0, r, 0, math.pi); cr.restore()
    cr.line_to(x - r, y); cr.save(); cr.translate(x, y); cr.scale(1, tilt); cr.arc_negative(0, 0, r, math.pi, 0); cr.restore()
    cr.close_path(); grad(cr, x - r, x + r, METAL_D, METAL_M, x=True)
    # top face
    cr.save(); cr.translate(x, y); cr.scale(1, tilt); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
    g = cairo.LinearGradient(x - r, y - r * tilt, x + r, y + r * tilt)
    g.add_color_stop_rgb(0, *METAL); g.add_color_stop_rgb(0.55, *METAL_M); g.add_color_stop_rgb(1, 0.86, 0.89, 0.93)
    cr.set_source(g); cr.fill()
    cr.save(); cr.translate(x, y); cr.scale(1, tilt); cr.arc(0, 0, r * 0.9, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(max(2, r * 0.02)); cr.stroke()
    # highlight
    cr.save(); cr.translate(x - r * 0.35, y - r * tilt * 0.4); cr.scale(r * 0.35, r * tilt * 0.18); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.6); cr.fill()
    if label:
        cr.save(); cr.translate(x, y); cr.scale(1, tilt * 1.5)
        k.text(cr, "+", -r * 0.32, r * 0.12, r * 0.32, METAL_D)
        k.text(cr, label, r * 0.18, r * 0.1, r * 0.26, METAL_D)
        cr.restore()


def coin_flat(cr, k, x, y, r, hot=False, label="3V"):
    """Coin cell seen face-on."""
    if hot:
        glow(cr, x, y, r * 1.9, k.RED, 0.5)
    shadow(cr, x, y + r * 0.95, r * 0.9, r * 0.14, 0.45)
    k.circle(cr, x, y + r * 0.07, r, METAL_D)
    cr.arc(x, y, r, 0, 2 * math.pi)
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r)
    g.add_color_stop_rgb(0, *METAL); g.add_color_stop_rgb(0.6, *METAL_M); g.add_color_stop_rgb(1, 0.85, 0.88, 0.92)
    cr.set_source(g); cr.fill()
    cr.arc(x, y, r * 0.86, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(max(2, r * 0.03)); cr.stroke()
    cr.save(); cr.translate(x - r * 0.38, y - r * 0.42); cr.rotate(-0.7); cr.scale(r * 0.3, r * 0.12); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.55); cr.fill()
    if label:
        k.text(cr, "+", x, y - r * 0.05, r * 0.55, METAL_D)
        k.text(cr, label, x, y + r * 0.5, r * 0.3, METAL_D)


def pill(cr, k, s, x, y, size, col, fg=None):
    cr.select_font_face(k.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    w = cr.text_extents(s).x_advance + size * 1.1
    k.rrect(cr, x - w / 2, y - size * 0.85, w, size * 1.4, size * 0.7); cr.set_source_rgb(*col); cr.fill()
    k.text(cr, s, x, y + size * 0.27, size, fg or k.BG)


def keyfob(cr, k, x, y, s):
    # ring
    cr.new_path(); cr.set_line_width(s * 0.05); cr.set_source_rgb(*METAL_M)
    cr.arc(x, y - s * 0.62, s * 0.18, 0, 2 * math.pi); cr.stroke()
    k.rrect(cr, x - s * 0.3, y - s * 0.5, s * 0.6, s * 0.95, s * 0.28); grad(cr, x - s * 0.3, x + s * 0.3, PLASTIC, PLASTIC_D, x=True)
    for j, c in enumerate(((0.45, 0.5, 0.6), (0.45, 0.5, 0.6), k.RED)):
        k.rrect(cr, x - s * 0.16, y - s * 0.32 + j * s * 0.24, s * 0.32, s * 0.16, s * 0.07); cr.set_source_rgb(*c); cr.fill()


def remote(cr, k, x, y, s):
    k.rrect(cr, x - s * 0.2, y - s * 0.6, s * 0.4, s * 1.2, s * 0.1); grad(cr, x - s * 0.2, x + s * 0.2, (0.38, 0.42, 0.5), PLASTIC_D, x=True)
    k.circle(cr, x, y - s * 0.42, s * 0.07, k.RED)
    for r_ in range(3):
        for c_ in range(2):
            k.rrect(cr, x - s * 0.13 + c_ * s * 0.16, y - s * 0.22 + r_ * s * 0.17, s * 0.1, s * 0.1, s * 0.03); cr.set_source_rgb(0.62, 0.66, 0.74); cr.fill()


def card(cr, k, x, y, s):
    # open greeting card with music notes
    cr.move_to(x - s * 0.5, y - s * 0.35); cr.line_to(x, y - s * 0.42); cr.line_to(x, y + s * 0.4); cr.line_to(x - s * 0.5, y + s * 0.47); cr.close_path()
    grad(cr, x - s * 0.5, x, (0.85, 0.3, 0.35), (0.65, 0.18, 0.24), x=True)
    cr.move_to(x, y - s * 0.42); cr.line_to(x + s * 0.5, y - s * 0.35); cr.line_to(x + s * 0.5, y + s * 0.47); cr.line_to(x, y + s * 0.4); cr.close_path()
    grad(cr, x, x + s * 0.5, (1, 0.98, 0.94), (0.86, 0.84, 0.8), x=True)
    for j, (dx, dy) in enumerate(((0.18, -0.12), (0.34, -0.2))):
        nx, ny = x + s * dx, y + s * dy
        k.circle(cr, nx, ny + s * 0.1, s * 0.05, k.AMBER)
        cr.rectangle(nx + s * 0.035, ny - s * 0.12, s * 0.02, s * 0.22); cr.set_source_rgb(*k.AMBER); cr.fill()
    k.rrect(cr, x + s * 0.12, y + s * 0.12, s * 0.26, s * 0.18, s * 0.04); cr.set_source_rgb(0.75, 0.75, 0.75); cr.fill()


def tealight(cr, k, x, y, s):
    glow(cr, x, y - s * 0.3, s * 0.35, (1, 0.8, 0.3), 0.6)
    k.rrect(cr, x - s * 0.32, y - s * 0.12, s * 0.64, s * 0.34, s * 0.08); grad(cr, y - s * 0.12, y + s * 0.22, (1, 0.97, 0.9), (0.82, 0.78, 0.7))
    cr.save(); cr.translate(x, y - s * 0.12); cr.scale(s * 0.32, s * 0.07); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(1, 1, 0.97); cr.fill()
    cr.save(); cr.translate(x, y - s * 0.28); cr.scale(s * 0.06, s * 0.12); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(1, 0.82, 0.35); cr.fill()


def flask(cr, k, x, y, s):
    """Lab flask with bubbling caustic liquid; (x, y) = centre bottom area."""
    glow(cr, x, y, s * 0.6, k.RED, 0.35)
    nw = s * 0.16; top = y - s * 0.55
    cr.move_to(x - nw, top); cr.line_to(x - nw, top + s * 0.25); cr.line_to(x - s * 0.4, y + s * 0.3)
    cr.curve_to(x - s * 0.44, y + s * 0.4, x - s * 0.4, y + s * 0.42, x - s * 0.32, y + s * 0.42)
    cr.line_to(x + s * 0.32, y + s * 0.42); cr.curve_to(x + s * 0.4, y + s * 0.42, x + s * 0.44, y + s * 0.4, x + s * 0.4, y + s * 0.3)
    cr.line_to(x + nw, top + s * 0.25); cr.line_to(x + nw, top); cr.close_path()
    cr.set_source_rgba(0.8, 0.9, 1, 0.18); cr.fill_preserve(); cr.set_source_rgba(0.85, 0.92, 1, 0.9); cr.set_line_width(s * 0.02); cr.stroke()
    # liquid
    ly = y + s * 0.02
    cr.move_to(x - s * 0.27, ly); cr.line_to(x - s * 0.4, y + s * 0.3)
    cr.curve_to(x - s * 0.44, y + s * 0.4, x - s * 0.4, y + s * 0.41, x - s * 0.32, y + s * 0.41)
    cr.line_to(x + s * 0.32, y + s * 0.41); cr.curve_to(x + s * 0.4, y + s * 0.41, x + s * 0.44, y + s * 0.4, x + s * 0.4, y + s * 0.3)
    cr.line_to(x + s * 0.27, ly); cr.close_path()
    grad(cr, ly, y + s * 0.42, (1, 0.5, 0.45), (0.75, 0.15, 0.2))
    for (dx, dy, r) in ((-0.12, 0.2, 0.035), (0.08, 0.28, 0.03), (0.15, 0.12, 0.025), (-0.02, -0.1, 0.03), (0.04, -0.3, 0.025), (-0.06, -0.45, 0.02)):
        cr.arc(x + s * dx, y + s * dy, s * r, 0, 2 * math.pi); cr.set_source_rgba(1, 0.85, 0.8, 0.85); cr.set_line_width(4); cr.stroke()


def hazard(cr, k, x, y, r):
    cr.move_to(x, y - r); cr.line_to(x + r * 0.95, y + r * 0.7); cr.line_to(x - r * 0.95, y + r * 0.7); cr.close_path()
    cr.set_source_rgb(*k.AMBER); cr.fill()
    k.text(cr, "!", x, y + r * 0.5, r * 1.0, k.BG)


def magnifier(cr, k, x, y, r):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_width(r * 0.28); cr.set_source_rgb(*PLASTIC_D)
    cr.move_to(x + r * 0.7, y + r * 0.7); cr.line_to(x + r * 1.5, y + r * 1.5); cr.stroke()
    cr.set_line_width(r * 0.2); cr.set_source_rgb(0.55, 0.36, 0.22)
    cr.move_to(x + r * 0.95, y + r * 0.95); cr.line_to(x + r * 1.5, y + r * 1.5); cr.stroke()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(0.6, 0.8, 1, 0.18); cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_line_width(r * 0.14); grad(cr, y - r, y + r, METAL, METAL_D, keep=True); cr.stroke()


def gauge(cr, k, x, y, w, h, level, col):
    k.rrect(cr, x - w / 2, y - h / 2, w, h, h * 0.18); cr.set_source_rgb(0.85, 0.9, 1); cr.set_line_width(h * 0.08); cr.stroke()
    k.rrect(cr, x + w / 2 + h * 0.04, y - h * 0.2, h * 0.14, h * 0.4, h * 0.05); cr.set_source_rgb(0.85, 0.9, 1); cr.fill()
    if level > 0:
        k.rrect(cr, x - w / 2 + h * 0.12, y - h / 2 + h * 0.12, (w - h * 0.24) * level, h * 0.76, h * 0.1); cr.set_source_rgb(*col); cr.fill()


def screw(cr, k, x, y, r):
    cr.arc(x, y, r, 0, 2 * math.pi); grad(cr, y - r, y + r, METAL, METAL_D)
    cr.set_source_rgb(*PLASTIC_D); cr.set_line_width(r * 0.25)
    cr.move_to(x - r * 0.6, y); cr.line_to(x + r * 0.6, y); cr.stroke()
    cr.move_to(x, y - r * 0.6); cr.line_to(x, y + r * 0.6); cr.stroke()


def screwdriver(cr, k, x, y, s, ang):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.rectangle(0, -s * 0.02, s * 0.45, s * 0.04); grad(cr, -s * 0.02, s * 0.02, METAL, METAL_D)
    k.rrect(cr, s * 0.43, -s * 0.07, s * 0.42, s * 0.14, s * 0.06); grad(cr, -s * 0.07, s * 0.07, (1, 0.55, 0.3), (0.8, 0.3, 0.15))
    for j in range(3):
        cr.rectangle(s * 0.5 + j * s * 0.1, -s * 0.07, s * 0.03, s * 0.14); cr.set_source_rgba(0, 0, 0, 0.15); cr.fill()
    cr.restore()


def hospital(cr, k, x, y, s):
    """Hospital building; (x, y) = bottom centre."""
    w, h = s * 0.9, s * 0.62
    shadow(cr, x, y + 8, w * 0.6, s * 0.04)
    cr.rectangle(x - w / 2, y - h, w, h); grad(cr, y - h, y, (0.95, 0.96, 0.99), (0.75, 0.8, 0.88))
    cr.rectangle(x - w / 2 - s * 0.03, y - h - s * 0.04, w + s * 0.06, s * 0.05); cr.set_source_rgb(0.6, 0.66, 0.76); cr.fill()
    for r_ in range(2):
        for c_ in range(4):
            if c_ in (1, 2) and r_ == 1: continue
            k.rrect(cr, x - w / 2 + s * 0.06 + c_ * s * 0.215, y - h + s * 0.2 + r_ * s * 0.18, s * 0.14, s * 0.11, 6)
            grad(cr, 0, 1, (0.55, 0.78, 1), (0.35, 0.55, 0.85))
    # doors
    k.rrect(cr, x - s * 0.14, y - s * 0.2, s * 0.28, s * 0.2, 6); grad(cr, y - s * 0.2, y, (0.55, 0.78, 1), (0.3, 0.5, 0.8))
    cr.rectangle(x - 2, y - s * 0.2, 4, s * 0.2); cr.set_source_rgb(0.85, 0.9, 1); cr.fill()
    # sign with cross
    k.rrect(cr, x - s * 0.2, y - h - s * 0.27, s * 0.4, s * 0.2, s * 0.04); cr.set_source_rgb(*k.RED); cr.fill()
    k.text(cr, "A&E  ER", x, y - h - s * 0.14, s * 0.075, k.WHITE)


def ambulance(cr, k, x, y, s):
    """(x, y) = bottom centre."""
    w = s * 0.62
    shadow(cr, x, y + 6, w * 0.6, s * 0.03)
    k.rrect(cr, x - w / 2, y - s * 0.3, w * 0.66, s * 0.26, s * 0.03); grad(cr, y - s * 0.3, y, (1, 1, 1), (0.8, 0.84, 0.9))
    cr.move_to(x - w / 2 + w * 0.66, y - s * 0.22); cr.line_to(x + w * 0.36, y - s * 0.22); cr.line_to(x + w / 2, y - s * 0.12)
    cr.line_to(x + w / 2, y - s * 0.04); cr.line_to(x - w / 2 + w * 0.66, y - s * 0.04); cr.close_path(); grad(cr, y - s * 0.22, y, (1, 1, 1), (0.8, 0.84, 0.9))
    cr.move_to(x + w * 0.2, y - s * 0.2); cr.line_to(x + w * 0.34, y - s * 0.2); cr.line_to(x + w * 0.44, y - s * 0.13); cr.line_to(x + w * 0.2, y - s * 0.13); cr.close_path()
    cr.set_source_rgb(0.45, 0.65, 0.9); cr.fill()
    cr.rectangle(x - w / 2, y - s * 0.17, w * 0.66, s * 0.035); cr.set_source_rgb(*k.RED); cr.fill()
    cx_, cy_ = x - w * 0.17, y - s * 0.24
    cr.rectangle(cx_ - s * 0.012, cy_ - s * 0.04, s * 0.024, s * 0.08); cr.set_source_rgb(*k.RED); cr.fill()
    cr.rectangle(cx_ - s * 0.04, cy_ - s * 0.012, s * 0.08, s * 0.024); cr.fill()
    glow(cr, x - w * 0.05, y - s * 0.33, s * 0.08, k.BLUE, 0.8)
    k.rrect(cr, x - w * 0.09, y - s * 0.345, s * 0.06, s * 0.03, 4); cr.set_source_rgb(*k.BLUE); cr.fill()
    for wx in (x - w * 0.3, x + w * 0.3):
        k.circle(cr, wx, y - s * 0.03, s * 0.055, (0.12, 0.13, 0.16)); k.circle(cr, wx, y - s * 0.03, s * 0.025, METAL_M)


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        # huge glowing coin cell + a finger for scale
        coin(cr, k, cx, cy - s * 0.02, s * 0.42, hot=True)
        # small objects it comes from
        keyfob(cr, k, cx - s * 0.74, cy + s * 0.2, s * 0.3)
        remote(cr, k, cx + s * 0.76, cy + s * 0.14, s * 0.34)
        hazard(cr, k, cx + s * 0.38, cy - s * 0.36, s * 0.1)
        return True
    if i == 1:
        S = s * 1.12
        k.hotspot(cr, cx, cy, S * 0.7, k.AMBER, 0.18)
        pos = [(-0.52, -0.2), (-0.17, -0.2), (0.2, -0.2), (0.54, -0.2)]
        keyfob(cr, k, cx + S * pos[0][0], cy + S * 0.05, S * 0.36)
        remote(cr, k, cx + S * pos[1][0], cy + S * 0.05, S * 0.42)
        card(cr, k, cx + S * pos[2][0], cy + S * 0.08, S * 0.36)
        tealight(cr, k, cx + S * pos[3][0], cy + S * 0.12, S * 0.36)
        # each has a battery inside -> small coins in front
        for (dx, _) in pos:
            coin(cr, k, cx + S * dx + S * 0.08, cy + S * 0.34, S * 0.075, label=None, hot=True)
        pill(cr, k, "ALL USE COIN CELLS", cx, cy - S * 0.38, 40, k.AMBER)
        return True
    if i == 2:
        S = s * 1.2
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.22)
        coin(cr, k, cx - S * 0.42, cy + S * 0.02, S * 0.2)
        # saliva drops
        for j, (dx, dy) in enumerate(((-0.52, -0.22), (-0.36, -0.28), (-0.44, -0.12))):
            x, y, r = cx + S * dx, cy + S * dy, S * 0.025
            cr.move_to(x, y - r * 1.6); cr.curve_to(x + r, y - r * 0.4, x + r, y + r, x, y + r)
            cr.curve_to(x - r, y + r, x - r, y - r * 0.4, x, y - r * 1.6); cr.set_source_rgb(*k.BLUE); cr.fill()
        k.arrow(cr, cx - S * 0.16, cy, cx + S * 0.04, cy, k.WHITE, 1, 10, 26)
        flask(cr, k, cx + S * 0.34, cy + S * 0.0, S * 0.5)
        pill(cr, k, "CAUSTIC", cx + S * 0.34, cy + S * 0.36, 40, k.RED, k.WHITE)
        return True
    if i == 3:
        S = s * 1.2
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.18)
        magnifier(cr, k, cx - S * 0.3, cy - S * 0.08, S * 0.22)
        k.text(cr, "?", cx - S * 0.3, cy + S * 0.0, S * 0.26, k.AMBER)
        for j, (t, c) in enumerate((("COUGHING", k.AMBER), ("GAGGING", k.AMBER), ("DROOLING", k.AMBER))):
            pill(cr, k, t, cx + S * 0.3, cy - S * 0.24 + j * S * 0.19, 40, c)
        pill(cr, k, "OR NO SIGNS AT ALL", cx, cy + S * 0.34, 40, k.RED, k.WHITE)
        return True
    if i == 4:
        S = s * 1.2
        # small button cell vs big coin cell
        coin(cr, k, cx - S * 0.36, cy + S * 0.12, S * 0.1, label=None)
        coin(cr, k, cx + S * 0.18, cy + S * 0.02, S * 0.3, hot=True)
        pill(cr, k, "SMALL", cx - S * 0.36, cy - S * 0.12, 40, (0.6, 0.7, 0.85))
        pill(cr, k, "LARGE LITHIUM", cx + S * 0.18, cy - S * 0.3, 40, k.RED, k.WHITE)
        k.cross_badge(cr, cx + S * 0.48, cy + S * 0.22, 1.1)
        return True
    if i == 5:
        S = s * 1.2
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.18)
        coin(cr, k, cx - S * 0.12, cy + S * 0.08, S * 0.27, hot=True)
        gauge(cr, k, cx + S * 0.38, cy - S * 0.26, S * 0.26, S * 0.12, 0.08, k.RED)
        pill(cr, k, "EMPTY?", cx + S * 0.38, cy - S * 0.08, 40, (0.6, 0.7, 0.85))
        # recycle bin
        bx, by = cx + S * 0.45, cy + S * 0.32
        cr.move_to(bx - S * 0.11, by - S * 0.18); cr.line_to(bx + S * 0.11, by - S * 0.18); cr.line_to(bx + S * 0.09, by + S * 0.06); cr.line_to(bx - S * 0.09, by + S * 0.06); cr.close_path()
        grad(cr, bx - S * 0.11, bx + S * 0.11, (0.35, 0.85, 0.6), (0.15, 0.55, 0.38), x=True)
        k.rrect(cr, bx - S * 0.13, by - S * 0.22, S * 0.26, S * 0.04, 4); cr.set_source_rgb(0.2, 0.6, 0.42); cr.fill()
        k.arrow(cr, cx + S * 0.14, cy + S * 0.22, cx + S * 0.3, cy + S * 0.22, k.GREEN, 1, 9, 24)
        return True
    if i == 6:
        S = s * 1.2
        k.hotspot(cr, cx, cy, S * 0.6, k.GREEN, 0.18)
        # back of a remote with battery hatch and screw
        x, y = cx - S * 0.08, cy
        k.rrect(cr, x - S * 0.22, y - S * 0.44, S * 0.44, S * 0.86, S * 0.1); grad(cr, x - S * 0.22, x + S * 0.22, (0.38, 0.42, 0.5), PLASTIC_D, x=True)
        k.rrect(cr, x - S * 0.16, y + S * 0.02, S * 0.32, S * 0.36, S * 0.04); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
        k.rrect(cr, x - S * 0.16, y + S * 0.02, S * 0.32, S * 0.36, S * 0.04); cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(3); cr.stroke()
        screw(cr, k, x, y + S * 0.08, S * 0.04)
        screwdriver(cr, k, x + S * 0.02, y + S * 0.06, S * 0.6, -0.55)
        k.check_badge(cr, x + S * 0.2, y - S * 0.36, 1.1)
        # tape alternative
        k.rrect(cr, cx + S * 0.36, cy + S * 0.06, S * 0.2, S * 0.2, S * 0.1); grad(cr, cy + S * 0.06, cy + S * 0.26, (0.98, 0.9, 0.6), (0.85, 0.7, 0.35))
        k.circle(cr, cx + S * 0.46, cy + S * 0.16, S * 0.05, k.BG)
        pill(cr, k, "OR TAPE", cx + S * 0.46, cy + S * 0.34, 40, k.GREEN)
        return True
    if i == 7:
        S = s * 1.2
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.22)
        hospital(cr, k, cx + S * 0.16, cy + S * 0.36, S * 0.85)
        ambulance(cr, k, cx - S * 0.42, cy + S * 0.38, S * 0.6)
        pill(cr, k, "GO NOW", cx - S * 0.47, cy + S * 0.04, 40, k.RED, k.WHITE)
        return True
    return False
