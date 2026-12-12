import math, cairo

WHITE1 = (0.98, 0.98, 1.0)
WHITE2 = (0.78, 0.82, 0.88)
WALL = (0.20, 0.28, 0.42)
WALL_D = (0.13, 0.19, 0.30)
METAL = (0.9, 0.93, 0.97)
METAL_D = (0.5, 0.56, 0.65)
SMOKE = (0.62, 0.66, 0.72)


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


def pill(cr, k, s, x, y, size, col, fg=None):
    cr.new_path()
    cr.select_font_face(k.FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    w = cr.text_extents(s).x_advance + size * 1.1
    k.rrect(cr, x - w / 2, y - size * 0.85, w, size * 1.4, size * 0.7); cr.set_source_rgb(*col); cr.fill()
    k.text(cr, s, x, y + size * 0.27, size, fg or k.BG)


def waves(cr, x, y, r, col, n=3, up=False, a0=0.25, a1=math.pi - 0.25, width=None):
    cr.new_path(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        rr = r * (1 + j * 0.45)
        cr.set_source_rgba(*col, 1 - j * 0.25); cr.set_line_width(width or max(5, r * 0.12))
        if up:
            cr.arc(x, y, rr, math.pi + a0, 2 * math.pi - a0)
        else:
            cr.arc(x, y, rr, a0, a1)
        cr.stroke()


def alarm(cr, k, x, y, r, led=None, beep=None):
    """Ceiling smoke alarm seen from slightly below: (x, y) = centre of its face."""
    cr.new_path()
    if beep:
        glow(cr, x, y + r * 0.3, r * 2.2, beep, 0.35)
    # base plate
    cr.save(); cr.translate(x, y - r * 0.18); cr.scale(1.08, 0.32); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
    grad(cr, y - r * 0.5, y, (0.85, 0.88, 0.93), (0.62, 0.66, 0.74))
    # dome body
    cr.save(); cr.translate(x, y - r * 0.1); cr.scale(1, 0.55); cr.arc(0, 0, r, 0, math.pi); cr.restore()
    cr.close_path()
    g = cairo.LinearGradient(x - r, 0, x + r, 0)
    g.add_color_stop_rgb(0, *WHITE2); g.add_color_stop_rgb(0.4, *WHITE1); g.add_color_stop_rgb(1, 0.7, 0.74, 0.8)
    cr.set_source(g); cr.fill()
    # vent slots
    cr.set_source_rgba(0.35, 0.4, 0.5, 0.55); cr.set_line_width(max(2, r * 0.035))
    for j in range(-4, 5):
        xx = x + j * r * 0.2
        h = math.sqrt(max(0, 1 - (j * 0.2) ** 2)) * r * 0.55
        cr.move_to(xx, y - r * 0.02); cr.line_to(xx, y - r * 0.02 + h * 0.45); cr.stroke()
    # test button
    cr.save(); cr.translate(x, y + r * 0.36); cr.scale(1, 0.4); cr.arc(0, 0, r * 0.26, 0, 2 * math.pi); cr.restore()
    grad(cr, y + r * 0.26, y + r * 0.46, (0.95, 0.96, 1), (0.6, 0.65, 0.72))
    # LED
    lx, ly = x + r * 0.52, y + r * 0.18
    c = led or (0.3, 0.9, 0.5)
    glow(cr, lx, ly, r * 0.18, c, 0.8)
    k.circle(cr, lx, ly, r * 0.06, c)


def smoke_puff(cr, x, y, r, a=0.75):
    for (dx, dy, rr) in ((0, 0, 1), (-0.8, 0.25, 0.75), (0.8, 0.2, 0.8), (-0.35, -0.55, 0.7), (0.45, -0.5, 0.65)):
        g = cairo.RadialGradient(x + dx * r - rr * r * 0.3, y + dy * r - rr * r * 0.3, 1, x + dx * r, y + dy * r, rr * r)
        g.add_color_stop_rgba(0, 0.85, 0.87, 0.9, a); g.add_color_stop_rgba(1, *SMOKE, a * 0.8)
        cr.set_source(g); cr.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); cr.fill()


def finger(cr, x, y, s):
    """Finger pointing up, tip at (x, y)."""
    cr.new_path()
    k_ = (0.98, 0.8, 0.66); kd = (0.85, 0.62, 0.48)
    cr.move_to(x - s * 0.09, y + s * 0.6); cr.line_to(x - s * 0.09, y + s * 0.08)
    cr.curve_to(x - s * 0.09, y - s * 0.03, x + s * 0.09, y - s * 0.03, x + s * 0.09, y + s * 0.08)
    cr.line_to(x + s * 0.09, y + s * 0.6); cr.close_path(); grad(cr, x - s * 0.09, x + s * 0.09, k_, kd, x=True)
    k_rect = (x - s * 0.16, y + s * 0.42, s * 0.34, s * 0.5)
    cr.rectangle(*k_rect); grad(cr, x - s * 0.16, x + s * 0.18, k_, kd, x=True)
    cr.save(); cr.translate(x, y + s * 0.06); cr.scale(s * 0.055, s * 0.04); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(1, 0.9, 0.85); cr.fill()
    # sleeve
    cr.rectangle(x - s * 0.2, y + s * 0.86, s * 0.42, s * 0.2); grad(cr, y + s * 0.86, y + s * 1.06, (0.3, 0.5, 0.85), (0.18, 0.32, 0.6))


def ceiling(cr, k, x0, x1, y, h=26):
    cr.new_path()
    cr.rectangle(x0, y - h, x1 - x0, h); grad(cr, y - h, y, (0.55, 0.62, 0.74), (0.38, 0.45, 0.58))


def calendar(cr, k, x, y, s, big, small):
    cr.new_path()
    shadow(cr, x, y + s * 0.5, s * 0.5, s * 0.06)
    k.rrect(cr, x - s * 0.42, y - s * 0.42, s * 0.84, s * 0.88, s * 0.08); grad(cr, y - s * 0.42, y + s * 0.46, WHITE1, WHITE2)
    k.rrect(cr, x - s * 0.42, y - s * 0.42, s * 0.84, s * 0.24, s * 0.08); cr.set_source_rgb(*k.RED); cr.fill()
    cr.rectangle(x - s * 0.42, y - s * 0.26, s * 0.84, s * 0.08); cr.set_source_rgb(*k.RED); cr.fill()
    for dx in (-0.22, 0.22):
        k.rrect(cr, x + s * dx - s * 0.03, y - s * 0.5, s * 0.06, s * 0.16, s * 0.03); cr.set_source_rgb(*METAL_D); cr.fill()
    k.text(cr, small, x, y - s * 0.24, s * 0.12, k.WHITE)
    k.text(cr, big, x, y + s * 0.28, s * 0.38, k.BG)


def house(cr, k, x, y, s):
    """Cut-away house, (x, y) = bottom centre. Returns ceiling y of each floor."""
    cr.new_path()
    w = s * 0.9; fh = s * 0.28
    shadow(cr, x, y + 8, w * 0.6, s * 0.04)
    # roof
    cr.move_to(x - w / 2 - s * 0.06, y - 3 * fh); cr.line_to(x, y - 3 * fh - s * 0.26); cr.line_to(x + w / 2 + s * 0.06, y - 3 * fh); cr.close_path()
    grad(cr, y - 3 * fh - s * 0.26, y - 3 * fh, (0.85, 0.35, 0.3), (0.6, 0.2, 0.18))
    cr.rectangle(x - w / 2, y - 3 * fh, w, 3 * fh); grad(cr, y - 3 * fh, y, WALL, WALL_D)
    cr.set_source_rgb(0.78, 0.82, 0.88); cr.set_line_width(s * 0.03)
    cr.rectangle(x - w / 2, y - 3 * fh, w, 3 * fh); cr.stroke()
    ceils = []
    for f in range(3):
        cy = y - (f + 1) * fh
        if f < 2:
            cr.rectangle(x - w / 2, y - (f + 1) * fh - s * 0.012, w, s * 0.024); cr.set_source_rgb(0.78, 0.82, 0.88); cr.fill()
        ceils.append(cy + s * 0.015)
    # stairs
    cr.set_source_rgba(0.6, 0.66, 0.76, 0.6)
    for f in range(2):
        for j in range(5):
            cr.rectangle(x + w * 0.18 + j * s * 0.04, y - f * fh - (j + 1) * fh / 5, s * 0.04 * (5 - j), fh / 5 - 2); cr.fill()
    # door + windows
    k.rrect(cr, x - w * 0.36, y - fh * 0.7, s * 0.1, fh * 0.7, 6); cr.set_source_rgb(0.72, 0.5, 0.32); cr.fill()
    for f in (1, 2):
        k.rrect(cr, x - w * 0.36, y - f * fh - fh * 0.72, s * 0.14, fh * 0.42, 6); grad(cr, 0, 1, (0.6, 0.8, 1), (0.4, 0.6, 0.9))
    return ceils


def hob(cr, k, x, y, s):
    """Cooker top with a pan and steam, (x, y) = top of counter centre."""
    cr.new_path()
    cr.rectangle(x - s * 0.5, y, s * 1.0, s * 0.42); grad(cr, y, y + s * 0.42, (0.85, 0.88, 0.93), (0.6, 0.65, 0.73))
    k.rrect(cr, x - s * 0.3, y + s * 0.12, s * 0.6, s * 0.22, s * 0.03); cr.set_source_rgb(0.15, 0.17, 0.22); cr.fill()
    cr.rectangle(x - s * 0.55, y - s * 0.03, s * 1.1, s * 0.05); cr.set_source_rgb(0.4, 0.44, 0.52); cr.fill()
    # pan
    k.rrect(cr, x - s * 0.25, y - s * 0.17, s * 0.5, s * 0.15, s * 0.03); grad(cr, y - s * 0.17, y - s * 0.02, (0.4, 0.42, 0.48), (0.2, 0.22, 0.26))
    cr.rectangle(x + s * 0.25, y - s * 0.14, s * 0.25, s * 0.035); cr.set_source_rgb(0.2, 0.22, 0.26); cr.fill()
    # steam
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(s * 0.03)
    for j, dx in enumerate((-0.14, 0.0, 0.14)):
        cr.set_source_rgba(0.9, 0.93, 1, 0.7)
        xx = x + s * dx; cr.move_to(xx, y - s * 0.22)
        cr.curve_to(xx + s * 0.06, y - s * 0.3, xx - s * 0.06, y - s * 0.38, xx, y - s * 0.46); cr.stroke()


def heat_alarm(cr, k, x, y, r):
    alarm(cr, k, x, y, r, led=k.AMBER)


def toaster(cr, k, x, y, s):
    """(x, y) = bottom centre."""
    cr.new_path()
    shadow(cr, x, y + 6, s * 0.4, s * 0.04)
    k.rrect(cr, x - s * 0.36, y - s * 0.42, s * 0.72, s * 0.42, s * 0.12); grad(cr, x - s * 0.36, x + s * 0.36, METAL_D, METAL, x=True)
    for dx in (-0.14, 0.1):
        k.rrect(cr, x + s * dx - s * 0.03, y - s * 0.46, s * 0.1, s * 0.12, s * 0.02); grad(cr, 0, 1, (0.3, 0.2, 0.12), (0.15, 0.08, 0.05))
    k.rrect(cr, x + s * 0.36, y - s * 0.28, s * 0.07, s * 0.06, s * 0.02); cr.set_source_rgb(0.2, 0.22, 0.26); cr.fill()


def battery9v(cr, k, x, y, s, ang=0):
    cr.new_path()
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    k.rrect(cr, -s * 0.18, -s * 0.28, s * 0.36, s * 0.56, s * 0.05); grad(cr, -s * 0.18, s * 0.18, (0.2, 0.22, 0.28), (0.1, 0.11, 0.15), x=True)
    cr.rectangle(-s * 0.18, -s * 0.02, s * 0.36, s * 0.3); grad(cr, -s * 0.02, s * 0.28, (1, 0.7, 0.2), (0.85, 0.5, 0.1))
    for dx in (-0.08, 0.08):
        k.rrect(cr, s * dx - s * 0.04, -s * 0.36, s * 0.08, s * 0.08, s * 0.02); cr.set_source_rgb(*METAL); cr.fill()
    cr.restore()


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        ceiling(cr, k, cx - s * 0.85, cx + s * 0.85, cy - s * 0.32, 30)
        k.hotspot(cr, cx, cy, s * 0.8, k.RED, 0.25)
        alarm(cr, k, cx, cy - s * 0.2, s * 0.36, led=k.RED, beep=k.RED)
        waves(cr, cx, cy - s * 0.12, s * 0.27, k.RED, 3, a0=0.3, a1=math.pi - 0.3)
        smoke_puff(cr, cx - s * 0.62, cy + s * 0.18, s * 0.12, 0.7)
        smoke_puff(cr, cx + s * 0.62, cy + s * 0.12, s * 0.1, 0.6)
        return True
    if i == 1:
        S = s * 1.15
        ceiling(cr, k, cx - S * 0.7, cx + S * 0.7, cy - S * 0.3, 26)
        alarm(cr, k, cx - S * 0.12, cy - S * 0.18, S * 0.27, beep=k.AMBER)
        waves(cr, cx - S * 0.12, cy - S * 0.1, S * 0.32, k.AMBER, 2, a0=0.25, a1=math.pi * 0.42)
        waves(cr, cx - S * 0.12, cy - S * 0.1, S * 0.32, k.AMBER, 2, a0=math.pi * 0.58, a1=math.pi - 0.25)
        finger(cr, cx - S * 0.12, cy + S * 0.02, S * 0.36)
        calendar(cr, k, cx + S * 0.45, cy + S * 0.12, S * 0.32, "1×", "MONTH")
        return True
    if i == 2:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.BLUE, 0.2)
        ceils = house(cr, k, cx - S * 0.12, cy + S * 0.4, S * 0.74)
        for c in ceils:
            alarm(cr, k, cx - S * 0.12, c + S * 0.035, S * 0.06)
            k.check_badge(cr, cx + S * 0.38, c + S * 0.1, 0.7)
        return True
    if i == 3:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.18)
        x0, x1, top = cx - S * 0.62, cx + S * 0.62, cy - S * 0.25
        ceiling(cr, k, x0, x1, top, 30)
        cr.rectangle(x0, top, S * 0.05, S * 0.66); grad(cr, 0, 1, (0.55, 0.62, 0.74), (0.38, 0.45, 0.58))
        cr.rectangle(x1 - S * 0.05, top, S * 0.05, S * 0.66); grad(cr, 0, 1, (0.55, 0.62, 0.74), (0.38, 0.45, 0.58))
        cr.rectangle(x0, top + S * 0.62, x1 - x0, S * 0.04); cr.set_source_rgb(0.38, 0.45, 0.58); cr.fill()
        alarm(cr, k, cx, top + S * 0.1, S * 0.2)
        k.check_badge(cr, cx + S * 0.27, top + S * 0.1, 0.9)
        # distance arrows to both walls
        y = top + S * 0.34
        k.arrow(cr, cx - S * 0.06, y, x0 + S * 0.08, y, k.AMBER, 1, 8, 22)
        k.arrow(cr, cx + S * 0.06, y, x1 - S * 0.08, y, k.AMBER, 1, 8, 22)
        pill(cr, k, "MIDDLE", cx, y + S * 0.13, 40, k.AMBER)
        return True
    if i == 4:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.18)
        ceiling(cr, k, cx - S * 0.7, cx + S * 0.7, cy - S * 0.3, 26)
        hob(cr, k, cx, cy + S * 0.12, S * 0.72)
        alarm(cr, k, cx - S * 0.36, cy - S * 0.22, S * 0.13)
        k.cross_badge(cr, cx - S * 0.36, cy - S * 0.02, 0.85)
        heat_alarm(cr, k, cx + S * 0.36, cy - S * 0.22, S * 0.13)
        k.check_badge(cr, cx + S * 0.56, cy - S * 0.2, 0.85)
        pill(cr, k, "HEAT ALARM", cx + S * 0.44, cy - S * 0.02, 36, k.GREEN)
        return True
    if i == 5:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.18)
        ceiling(cr, k, cx - S * 0.7, cx + S * 0.7, cy - S * 0.3, 26)
        alarm(cr, k, cx - S * 0.2, cy - S * 0.22, S * 0.17, led=k.RED, beep=k.RED)
        waves(cr, cx - S * 0.2, cy - S * 0.15, S * 0.22, k.RED, 2, a0=0.25, a1=math.pi - 0.25)
        toaster(cr, k, cx - S * 0.25, cy + S * 0.42, S * 0.5)
        smoke_puff(cr, cx - S * 0.27, cy + S * 0.08, S * 0.08, 0.7)
        battery9v(cr, k, cx + S * 0.38, cy - S * 0.02, S * 0.5, 0.25)
        k.cross_badge(cr, cx + S * 0.54, cy - S * 0.2, 1.0)
        pill(cr, k, "PRESS HUSH", cx + S * 0.38, cy + S * 0.34, 40, k.GREEN)
        return True
    if i == 6:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.18)
        alarm(cr, k, cx - S * 0.33, cy - S * 0.04, S * 0.3)
        k.arrow(cr, cx + S * 0.0, cy, cx + S * 0.12, cy, k.WHITE, 1, 9, 24)
        calendar(cr, k, cx + S * 0.4, cy, S * 0.52, "10", "YEARS")
        return True
    if i == 7:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.65, k.GREEN, 0.18)
        ceiling(cr, k, cx - S * 0.75, cx + S * 0.75, cy - S * 0.2, 26)
        xs = (cx - S * 0.5, cx, cx + S * 0.5)
        # wire linking them
        cr.new_path(); cr.set_source_rgb(*k.GREEN); cr.set_line_width(8); cr.set_dash([18, 12])
        cr.move_to(xs[0], cy - S * 0.24); cr.line_to(xs[2], cy - S * 0.24); cr.stroke(); cr.set_dash([])
        for x in xs:
            alarm(cr, k, x, cy - S * 0.12, S * 0.17, led=k.RED, beep=k.RED)
            waves(cr, x, cy - S * 0.06, S * 0.16, k.RED, 2, a0=0.35, a1=math.pi - 0.35)
        pill(cr, k, "ONE GOES OFF = ALL GO OFF", cx, cy + S * 0.38, 38, k.GREEN)
        return True
    return False
