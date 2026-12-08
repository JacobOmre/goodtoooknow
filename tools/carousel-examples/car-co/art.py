import math, cairo

SKIN = (0.96, 0.78, 0.64)
SKIN_D = (0.80, 0.58, 0.46)
WALL = (0.93, 0.90, 0.84)
WALL_D = (0.74, 0.70, 0.64)
ROOF = (0.80, 0.33, 0.30)
ROOF_D = (0.56, 0.20, 0.20)
METAL = (0.88, 0.91, 0.95)
METAL_D = (0.58, 0.64, 0.72)
GAS = (0.70, 0.74, 0.80)


def grad(cr, y0, y1, c1, c2, x=False, keep=False):
    g = cairo.LinearGradient(y0, 0, y1, 0) if x else cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g)
    cr.fill_preserve() if keep else cr.fill()


def shadow(cr, x, y, w, h):
    cr.save(); cr.translate(x, y); cr.scale(w, h)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()


def cloud(cr, cx, cy, r, alpha=0.55, col=GAS):
    """Soft grey gas cloud made of blobs."""
    blobs = [(-0.55, 0.1, 0.45), (-0.15, -0.2, 0.55), (0.35, -0.05, 0.5), (0.7, 0.2, 0.35), (0.1, 0.25, 0.45), (-0.8, 0.3, 0.3)]
    for bx, by, br in blobs:
        x, y, rr = cx + bx * r, cy + by * r, br * r
        g = cairo.RadialGradient(x - rr * 0.3, y - rr * 0.3, rr * 0.1, x, y, rr)
        g.add_color_stop_rgba(0, *(min(1, c + 0.15) for c in col), alpha)
        g.add_color_stop_rgba(1, *col, alpha * 0.55)
        cr.set_source(g); cr.arc(x, y, rr, 0, 2 * math.pi); cr.fill()


def flame(cr, x, y, h, blue=True):
    c1, c2 = ((0.55, 0.8, 1.0), (0.2, 0.4, 0.95)) if blue else ((1.0, 0.9, 0.4), (1.0, 0.45, 0.1))
    cr.move_to(x, y - h)
    cr.curve_to(x + h * 0.45, y - h * 0.45, x + h * 0.4, y, x, y)
    cr.curve_to(x - h * 0.4, y, x - h * 0.45, y - h * 0.45, x, y - h)
    grad(cr, y - h, y, c1, c2)


def boiler(cr, k, cx, cy, w, h):
    shadow(cr, cx, cy + h / 2 + 8, w * 0.6, 18)
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, w * 0.1); grad(cr, cy - h / 2, cy + h / 2, METAL, METAL_D)
    k.rrect(cr, cx - w * 0.32, cy - h * 0.05, w * 0.64, h * 0.34, w * 0.06); cr.set_source_rgb(0.12, 0.15, 0.22); cr.fill()
    for j in range(3):
        flame(cr, cx - w * 0.18 + j * w * 0.18, cy + h * 0.25, h * 0.2)
    k.circle(cr, cx - w * 0.2, cy - h * 0.28, w * 0.07, (0.35, 0.42, 0.55))
    k.rrect(cr, cx, cy - h * 0.33, w * 0.28, h * 0.1, 8); cr.set_source_rgb(0.3, 0.8, 0.6); cr.fill()
    for sx in (-0.2, 0.2):  # pipes
        k.rrect(cr, cx + sx * w - 9, cy + h / 2, 18, h * 0.2, 4); grad(cr, 0, 1, METAL_D, METAL_D)


def house(cr, k, cx, cy, s, tint=None):
    w, h = s * 0.82, s * 0.5
    top = cy - h * 0.25
    shadow(cr, cx, top + h + 10, w * 0.6, 24)
    cr.rectangle(cx - w / 2, top, w, h); grad(cr, top, top + h, WALL, WALL_D)
    cr.move_to(cx - w / 2 - s * 0.06, top + 4); cr.line_to(cx, top - s * 0.32); cr.line_to(cx + w / 2 + s * 0.06, top + 4); cr.close_path()
    grad(cr, top - s * 0.32, top, ROOF, ROOF_D)
    k.rrect(cr, cx + w * 0.22, top - s * 0.3, s * 0.09, s * 0.2, 6); grad(cr, 0, 1, ROOF_D, ROOF_D)  # chimney
    if tint:
        cr.rectangle(cx - w / 2, top, w, h); cr.set_source_rgba(*tint, 0.22); cr.fill()
    return cx - w / 2, top, w, h


def head(cr, k, cx, cy, r, hair=(0.3, 0.2, 0.15)):
    k.rrect(cr, cx - r * 0.4, cy + r * 0.7, r * 0.8, r * 0.6, r * 0.2); cr.set_source_rgb(*SKIN_D); cr.fill()
    cr.move_to(cx - r * 1.5, cy + r * 2.3); cr.curve_to(cx - r * 1.5, cy + r * 1.3, cx - r * 0.8, cy + r * 1.1, cx, cy + r * 1.1)
    cr.curve_to(cx + r * 0.8, cy + r * 1.1, cx + r * 1.5, cy + r * 1.3, cx + r * 1.5, cy + r * 2.3); cr.close_path()
    grad(cr, cy + r, cy + r * 2.3, (0.42, 0.72, 0.98), (0.25, 0.5, 0.8))
    cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, SKIN, SKIN_D)
    cr.arc(cx, cy - r * 0.25, r * 1.02, math.pi * 1.05, math.pi * 1.95); cr.set_source_rgb(*hair); cr.fill()


def alarm(cr, k, cx, cy, r, waves=True):
    shadow(cr, cx, cy + r * 1.05, r * 0.9, r * 0.18)
    cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 1, 1), (0.72, 0.77, 0.85))
    cr.arc(cx, cy, r * 0.8, 0, 2 * math.pi); cr.set_source_rgba(0.55, 0.6, 0.7, 0.5); cr.set_line_width(4); cr.stroke()
    for j in range(-2, 3):
        k.rrect(cr, cx + j * r * 0.16 - r * 0.04, cy + r * 0.3, r * 0.08, r * 0.3, r * 0.04); cr.set_source_rgb(0.5, 0.55, 0.65); cr.fill()
    k.text(cr, "CO", cx, cy + r * 0.05, r * 0.42, (0.15, 0.2, 0.3))
    k.hotspot(cr, cx + r * 0.45, cy - r * 0.45, r * 0.3, k.GREEN, 0.9)
    k.circle(cr, cx + r * 0.45, cy - r * 0.45, r * 0.09, k.GREEN)
    if waves:
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(3):
            cr.set_source_rgba(*k.AMBER, 1 - j * 0.28); cr.set_line_width(12)
            for sg in (-1, 1):
                a0 = -0.5 if sg > 0 else math.pi - 0.5
                cr.arc(cx, cy, r * (1.25 + j * 0.25), a0, a0 + 1.0); cr.stroke()


def grill(cr, k, cx, cy, s):
    shadow(cr, cx, cy + s * 0.42, s * 0.3, 16)
    cr.set_source_rgb(0.35, 0.38, 0.45); cr.set_line_width(s * 0.03); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-0.16, 0.16):
        cr.move_to(cx + dx * s * 0.5, cy + s * 0.05); cr.line_to(cx + dx * s * 1.3, cy + s * 0.4); cr.stroke()
    cr.arc(cx, cy - s * 0.02, s * 0.25, 0, math.pi); cr.close_path(); grad(cr, cy, cy + s * 0.25, (0.35, 0.36, 0.42), (0.12, 0.13, 0.18))
    k.rrect(cr, cx - s * 0.27, cy - s * 0.04, s * 0.54, s * 0.04, 6); cr.set_source_rgb(0.75, 0.78, 0.84); cr.fill()
    for j in range(4):
        flame(cr, cx - s * 0.15 + j * s * 0.1, cy - s * 0.04, s * (0.12 + 0.04 * (j % 2)), blue=False)


def car(cr, k, cx, cy, s):
    shadow(cr, cx, cy + s * 0.2, s * 0.45, 16)
    cr.move_to(cx - s * 0.45, cy + s * 0.12); cr.line_to(cx - s * 0.45, cy - s * 0.02)
    cr.curve_to(cx - s * 0.4, cy - s * 0.06, cx - s * 0.3, cy - s * 0.08, cx - s * 0.22, cy - s * 0.09)
    cr.line_to(cx - s * 0.12, cy - s * 0.22); cr.line_to(cx + s * 0.18, cy - s * 0.22); cr.line_to(cx + s * 0.3, cy - s * 0.09)
    cr.curve_to(cx + s * 0.42, cy - s * 0.08, cx + s * 0.46, cy - s * 0.04, cx + s * 0.46, cy + s * 0.12); cr.close_path()
    grad(cr, cy - s * 0.22, cy + s * 0.12, (0.45, 0.75, 1.0), (0.2, 0.42, 0.78))
    cr.move_to(cx - s * 0.1, cy - s * 0.19); cr.line_to(cx + s * 0.16, cy - s * 0.19); cr.line_to(cx + s * 0.25, cy - s * 0.09); cr.line_to(cx - s * 0.18, cy - s * 0.09); cr.close_path()
    cr.set_source_rgba(0.85, 0.95, 1.0, 0.85); cr.fill()
    for wx in (-0.27, 0.28):
        k.circle(cr, cx + wx * s, cy + s * 0.12, s * 0.085, (0.12, 0.13, 0.18)); k.circle(cr, cx + wx * s, cy + s * 0.12, s * 0.04, METAL_D)
    cloud(cr, cx - s * 0.58, cy + s * 0.06, s * 0.1, 0.6)


def art(cr, i, k, cx, cy, s, slide):
    if i in (1, 3, 6, 7): s = s * 1.3
    elif i in (2, 4, 5): s = s * 1.15
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.6, k.RED, 0.25)
        x0, top, w, h = house(cr, k, cx, cy + s * 0.08, s * 1.05)
        boiler(cr, k, cx - w * 0.22, top + h * 0.52, w * 0.26, h * 0.62)
        cloud(cr, cx + w * 0.12, top + h * 0.6, s * 0.16, 0.6)
        k.text(cr, "CO", cx + w * 0.12, top + h * 0.64, s * 0.1, (0.2, 0.25, 0.35))
        k.hotspot(cr, cx + w * 0.33, top + h * 0.2, s * 0.14, k.RED, 0.7)
        alarm(cr, k, cx + w * 0.33, top + h * 0.2, s * 0.07, waves=False)
    elif i == 1:
        cloud(cr, cx, cy + s * 0.02, s * 0.36, 0.5)
        cr.set_dash([18, 14]); cr.set_line_width(5); cr.set_source_rgba(1, 1, 1, 0.5)
        cr.arc(cx, cy + s * 0.02, s * 0.44, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
        k.text(cr, "CO", cx, cy + s * 0.08, s * 0.2, (1, 1, 1), 0.85)
        for j, (dx, lab) in enumerate(((-0.36, "SEE"), (0.36, "SMELL"))):
            x, y = cx + dx * s, cy - s * 0.36
            k.rrect(cr, x - s * 0.17, y - s * 0.065, s * 0.36, s * 0.13, s * 0.065); cr.set_source_rgba(*k.BG, 0.92); cr.fill()
            k.rrect(cr, x - s * 0.17, y - s * 0.065, s * 0.36, s * 0.13, s * 0.065); cr.set_source_rgba(*k.RED, 0.8); cr.set_line_width(4); cr.stroke()
            k.text(cr, lab, x + s * 0.05, y + s * 0.022, s * 0.055, k.WHITE)
            k.cross_badge(cr, x - s * 0.1, y, 0.55)
    elif i == 2:
        head(cr, k, cx, cy - s * 0.1, s * 0.2)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for sg in (-1, 1):   # headache zigzags
            cr.set_source_rgb(*k.RED); cr.set_line_width(11)
            x = cx + sg * s * 0.27
            cr.move_to(x, cy - s * 0.38); cr.line_to(x + sg * s * 0.05, cy - s * 0.32); cr.line_to(x, cy - s * 0.26); cr.line_to(x + sg * s * 0.05, cy - s * 0.2); cr.stroke()
        cr.set_source_rgba(*k.AMBER, 0.95); cr.set_line_width(9)  # dizzy swirl
        for j in range(3):
            cr.arc(cx, cy - s * 0.38, s * (0.05 + j * 0.035), j * 1.2, j * 1.2 + 4.2); cr.stroke()
        k.rrect(cr, cx + s * 0.3, cy - s * 0.08, s * 0.08, s * 0.32, s * 0.04); cr.set_source_rgb(1, 1, 1); cr.fill()  # thermometer
        k.circle(cr, cx + s * 0.34, cy + s * 0.26, s * 0.06, k.RED)
        k.rrect(cr, cx + s * 0.325, cy + s * 0.02, s * 0.03, s * 0.24, s * 0.015); cr.set_source_rgb(*k.RED); cr.fill()
    elif i == 3:
        S = s * 0.6
        hx, ox = cx - s * 0.25, cx + s * 0.27
        x0, top, w, h = house(cr, k, hx, cy + s * 0.02, S, tint=k.RED)
        cloud(cr, hx, top + h * 0.45, S * 0.2, 0.6)
        k.cross_badge(cr, hx + w * 0.42, top - S * 0.12, 0.62)
        # outside: tree + sun
        k.hotspot(cr, ox, cy - s * 0.05, s * 0.3, k.GREEN, 0.25)
        k.circle(cr, ox + s * 0.12, cy - s * 0.25, s * 0.07, (1.0, 0.85, 0.35))
        k.rrect(cr, ox - s * 0.025, cy, s * 0.05, s * 0.18, 6); cr.set_source_rgb(0.5, 0.33, 0.2); cr.fill()
        for bx, by, br in ((0, -0.06, 0.12), (-0.08, 0.0, 0.09), (0.08, 0.0, 0.09)):
            cr.arc(ox + bx * s, cy + by * s, br * s, 0, 2 * math.pi); grad(cr, cy - s * 0.18, cy + s * 0.1, (0.45, 0.9, 0.6), (0.15, 0.6, 0.38))
        k.check_badge(cr, ox + s * 0.17, cy + s * 0.14, 0.62)
        k.arrow(cr, cx - s * 0.04, cy + s * 0.02, cx + s * 0.08, cy + s * 0.02, k.AMBER, 1, 12, 28)
        cr.set_source_rgba(1, 1, 1, 0.18); k.rrect(cr, cx - s * 0.5, cy + s * 0.2, s, 10, 5); cr.fill()
    elif i == 4:
        alarm(cr, k, cx, cy, s * 0.26)
    elif i == 5:
        boiler(cr, k, cx - s * 0.05, cy, s * 0.42, s * 0.62)
        cr.save(); cr.translate(cx + s * 0.25, cy - s * 0.05); cr.rotate(-0.7)   # spanner
        k.rrect(cr, -s * 0.03, -s * 0.03, s * 0.36, s * 0.06, s * 0.03); grad(cr, -s * 0.03, s * 0.03, METAL, METAL_D)
        cr.arc(0, 0, s * 0.07, 0, 2 * math.pi); grad(cr, -s * 0.07, s * 0.07, METAL, METAL_D)
        cr.rectangle(-s * 0.08, -s * 0.025, s * 0.06, s * 0.05); cr.set_source_rgb(*k.BG); cr.fill()
        cr.restore()
        k.check_badge(cr, cx + s * 0.26, cy + s * 0.22, 0.9)
    elif i == 6:
        grill(cr, k, cx - s * 0.24, cy - s * 0.02, s * 0.5)
        car(cr, k, cx + s * 0.25, cy + s * 0.04, s * 0.5)
        k.cross_badge(cr, cx - s * 0.08, cy - s * 0.24, 0.75)
        k.cross_badge(cr, cx + s * 0.42, cy - s * 0.2, 0.75)
    elif i == 7:
        # open door with person walking out, open window
        dx, dy, dw, dh = cx - s * 0.32, cy - s * 0.3, s * 0.26, s * 0.55
        cr.rectangle(dx - 14, dy - 14, dw + 28, dh + 14); grad(cr, dy, dy + dh, WALL, WALL_D)
        cr.rectangle(dx, dy, dw, dh); cr.set_source_rgb(0.75, 0.9, 1.0); cr.fill()
        cr.move_to(dx, dy); cr.line_to(dx - s * 0.1, dy + s * 0.04); cr.line_to(dx - s * 0.1, dy + dh + s * 0.03); cr.line_to(dx, dy + dh); cr.close_path()
        grad(cr, dx - s * 0.1, dx, (0.55, 0.35, 0.22), (0.75, 0.5, 0.3), x=True)
        cloud(cr, dx + dw * 0.4, dy + dh * 0.25, s * 0.07, 0.55)
        # window
        wx, wy, ww = cx + s * 0.27, cy - s * 0.28, s * 0.26
        cr.rectangle(wx - ww / 2 - 10, wy - 10, ww + 20, ww + 20); grad(cr, wy, wy + ww, WALL, WALL_D)
        cr.rectangle(wx - ww / 2, wy, ww, ww); cr.set_source_rgb(0.75, 0.9, 1.0); cr.fill()
        cr.move_to(wx + ww / 2, wy); cr.line_to(wx + ww / 2 + s * 0.08, wy - s * 0.03); cr.line_to(wx + ww / 2 + s * 0.08, wy + ww + s * 0.03); cr.line_to(wx + ww / 2, wy + ww); cr.close_path()
        cr.set_source_rgba(0.85, 0.95, 1, 0.8); cr.fill()
        for j in range(3):
            k.arrow(cr, wx - s * 0.06, wy + ww * (0.25 + j * 0.25), wx + s * 0.06, wy + ww * (0.25 + j * 0.25), k.BLUE, 0.9, 8, 18)
        k.arrow(cr, cx - s * 0.12, cy + s * 0.18, cx + s * 0.2, cy + s * 0.18, k.GREEN, 1, 16, 40)
        k.text(cr, "OUTSIDE", cx + s * 0.03, cy + s * 0.32, s * 0.07, k.GREEN)
    else:
        return False
