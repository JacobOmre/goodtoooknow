import math, cairo

RAD = (0.97, 0.97, 0.99)
RAD_D = (0.66, 0.70, 0.78)
GOLD = (1.0, 0.82, 0.30)
GOLD_D = (0.85, 0.55, 0.10)
SOFA = (0.85, 0.36, 0.36)
SOFA_D = (0.55, 0.18, 0.22)
WALL = (0.20, 0.27, 0.40)
WALL_D = (0.13, 0.18, 0.28)
HEAT = (1.0, 0.55, 0.25)
CURT = (0.45, 0.35, 0.75)
CURT_D = (0.28, 0.20, 0.52)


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


def radiator(cr, k, x, y, w, h, fins=None):
    """Panel radiator with top-left corner (x, y)."""
    shadow(cr, x + w / 2, y + h + 14, w * 0.55, 16)
    n = fins or max(5, int(w / 62))
    fw = w / n
    for j in range(n):
        fx = x + j * fw
        k.rrect(cr, fx + 3, y, fw - 6, h, min(18, fw * 0.4))
        g = cairo.LinearGradient(fx, 0, fx + fw, 0)
        g.add_color_stop_rgb(0, *RAD_D); g.add_color_stop_rgb(0.35, *RAD); g.add_color_stop_rgb(1, *RAD_D)
        cr.set_source(g); cr.fill()
    # pipes + valve
    cr.rectangle(x - 26, y + h - 40, 30, 22); grad(cr, y + h - 40, y + h - 18, RAD, RAD_D)
    cr.rectangle(x - 22, y + h - 18, 18, 60); grad(cr, x - 22, x - 4, RAD, RAD_D, x=True)


def heat_waves(cr, x, y, h, n=3, col=HEAT, a=0.95, w=10):
    cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        xx = x + (j - (n - 1) / 2) * w * 4.5
        cr.set_source_rgba(*col, a)
        cr.move_to(xx, y + h / 2)
        cr.curve_to(xx - w * 2, y + h / 6, xx + w * 2, y - h / 6, xx, y - h / 2); cr.stroke()


def dial(cr, k, x, y, r, frac, label=None, sub=None, needle=None):
    shadow(cr, x, y + r * 1.05, r * 0.9, r * 0.12)
    cr.arc(x, y, r, 0, 2 * math.pi); grad(cr, y - r, y + r, RAD, RAD_D)
    cr.arc(x, y, r * 0.84, 0, 2 * math.pi); grad(cr, y - r, y + r, (0.12, 0.15, 0.24), (0.05, 0.07, 0.13))
    a0, a1 = math.pi * 0.75, math.pi * 2.25
    cr.set_line_width(r * 0.1); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(1, 1, 1, 0.14); cr.arc(x, y, r * 0.66, a0, a1); cr.stroke()
    g = cairo.LinearGradient(x - r, 0, x + r, 0); g.add_color_stop_rgb(0, *k.BLUE); g.add_color_stop_rgb(0.55, *k.AMBER); g.add_color_stop_rgb(1, *k.RED)
    cr.set_source(g); cr.arc(x, y, r * 0.66, a0, a0 + (a1 - a0) * frac); cr.stroke()
    if needle is not None:
        ang = a0 + (a1 - a0) * needle
        cr.arc(x + math.cos(ang) * r * 0.66, y + math.sin(ang) * r * 0.66, r * 0.09, 0, 2 * math.pi)
        cr.set_source_rgb(1, 1, 1); cr.fill()
    if label:
        k.text(cr, label, x, y + r * 0.14, r * 0.38, k.WHITE)
    if sub:
        k.text(cr, sub, x, y + r * 0.45, r * 0.16, k.GREY)


def coin(cr, k, x, y, r, sym="£"):
    cr.arc(x, y + r * 0.12, r, 0, 2 * math.pi); cr.set_source_rgb(*GOLD_D); cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi); grad(cr, y - r, y + r, GOLD, GOLD_D)
    cr.arc(x, y, r * 0.78, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(r * 0.07); cr.stroke()
    k.text(cr, sym, x, y + r * 0.36, r * 1.0, (0.55, 0.32, 0.02))


def coin_stack(cr, k, x, y, r, n):
    for j in range(n):
        yy = y - j * r * 0.32
        cr.save(); cr.translate(x, yy); cr.scale(1, 0.38)
        cr.arc(0, r * 0.35, r, 0, 2 * math.pi); cr.set_source_rgb(*GOLD_D); cr.fill()
        cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore(); grad(cr, yy - r * 0.4, yy + r * 0.4, GOLD, GOLD_D)


def sofa(cr, k, x, y, w, h, col=SOFA, col_d=SOFA_D):
    """Sofa with bottom-centre at (x, y)."""
    shadow(cr, x, y + 6, w * 0.55, 14)
    k.rrect(cr, x - w * 0.5, y - h, w, h * 0.62, 26); grad(cr, y - h, y - h * 0.38, col, col_d)          # back
    k.rrect(cr, x - w * 0.42, y - h * 0.5, w * 0.84, h * 0.32, 18); grad(cr, y - h * 0.5, y - h * 0.18, col, col_d)  # seat
    for sg in (-1, 1):
        k.rrect(cr, x + sg * w * 0.5 - (w * 0.14 if sg > 0 else 0), y - h * 0.62, w * 0.14, h * 0.5, 22)
        grad(cr, y - h * 0.62, y - h * 0.12, col, col_d)
    k.rrect(cr, x - w * 0.48, y - h * 0.16, w * 0.96, h * 0.1, 10); cr.set_source_rgb(*col_d); cr.fill()
    for sg in (-1, 1):
        cr.rectangle(x + sg * w * 0.4 - 10, y - h * 0.08, 20, h * 0.08); cr.set_source_rgb(0.3, 0.2, 0.15); cr.fill()


def clock(cr, k, x, y, r, h_ang, m_ang, arc=None):
    shadow(cr, x, y + r * 1.05, r * 0.9, r * 0.12)
    cr.arc(x, y, r, 0, 2 * math.pi); grad(cr, y - r, y + r, RAD, RAD_D)
    cr.arc(x, y, r * 0.86, 0, 2 * math.pi); grad(cr, y - r, y + r, (1, 1, 1), (0.88, 0.9, 0.95))
    if arc:
        cr.move_to(x, y); cr.arc(x, y, r * 0.8, arc[0], arc[1]); cr.close_path()
        cr.set_source_rgba(*k.GREEN, 0.45); cr.fill()
    cr.set_source_rgb(0.2, 0.24, 0.32)
    for j in range(12):
        a = j * math.pi / 6
        cr.set_line_width(8 if j % 3 == 0 else 4)
        cr.move_to(x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7); cr.line_to(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_width(r * 0.07); cr.move_to(x, y); cr.line_to(x + math.cos(h_ang) * r * 0.42, y + math.sin(h_ang) * r * 0.42); cr.stroke()
    cr.set_line_width(r * 0.045); cr.move_to(x, y); cr.line_to(x + math.cos(m_ang) * r * 0.62, y + math.sin(m_ang) * r * 0.62); cr.stroke()
    k.circle(cr, x, y, r * 0.06, k.RED)


def house(cr, k, x, y, w, h):
    """House with bottom-centre at (x, y)."""
    shadow(cr, x, y + 6, w * 0.6, 14)
    cr.rectangle(x - w / 2, y - h * 0.62, w, h * 0.62); grad(cr, y - h * 0.62, y, (0.92, 0.85, 0.74), (0.72, 0.62, 0.50))
    cr.move_to(x - w * 0.6, y - h * 0.6); cr.line_to(x, y - h); cr.line_to(x + w * 0.6, y - h * 0.6); cr.close_path()
    grad(cr, y - h, y - h * 0.6, (0.85, 0.38, 0.32), (0.58, 0.2, 0.18))
    for sg in (-1, 1):
        k.rrect(cr, x + sg * w * 0.24 - w * 0.12, y - h * 0.5, w * 0.24, h * 0.2, 6); grad(cr, y - h * 0.5, y - h * 0.3, (1, 0.86, 0.5), (1, 0.66, 0.25))
    k.rrect(cr, x - w * 0.09, y - h * 0.26, w * 0.18, h * 0.26, 6); cr.set_source_rgb(0.45, 0.3, 0.2); cr.fill()


def trv(cr, k, x, y, s, pos):
    """Radiator valve head seen front-on: numbered ring 0-5, pointer at pos."""
    shadow(cr, x, y + s * 0.55, s * 0.45, s * 0.07)
    cr.arc(x, y, s * 0.5, 0, 2 * math.pi); grad(cr, y - s * 0.5, y + s * 0.5, RAD, RAD_D)
    # grip ridges
    cr.set_source_rgba(0.5, 0.55, 0.65, 0.5); cr.set_line_width(5)
    for j in range(36):
        a = j * math.pi / 18
        cr.move_to(x + math.cos(a) * s * 0.44, y + math.sin(a) * s * 0.44); cr.line_to(x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5)
    cr.stroke()
    cr.arc(x, y, s * 0.4, 0, 2 * math.pi); grad(cr, y - s * 0.4, y + s * 0.4, (1, 1, 1), (0.85, 0.88, 0.93))
    labels = ["0", "1", "2", "3", "4", "5"]
    for j, lab in enumerate(labels):
        a = math.pi * 0.8 + j * (math.pi * 1.4 / 5)
        lx, ly = x + math.cos(a) * s * 0.29, y + math.sin(a) * s * 0.29
        hot = j == pos
        if hot:
            k.circle(cr, lx, ly - s * 0.0, s * 0.075, k.GREEN)
        k.text(cr, lab, lx, ly + s * 0.04, s * 0.1, k.BG if hot else (0.3, 0.35, 0.45))
    a = math.pi * 0.8 + pos * (math.pi * 1.4 / 5)
    k.arrow(cr, x, y, x + math.cos(a) * s * 0.17, y + math.sin(a) * s * 0.17, k.GREEN, 1, 9, 20)


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.8, k.RED, 0.22)
        W, H = s * 1.15, s * 0.5
        radiator(cr, k, cx - W / 2 + 20, cy - H / 2 + s * 0.05, W, H)
        for j in range(5):
            heat_waves(cr, cx - W * 0.36 + j * W * 0.18, cy - H * 0.62, s * 0.16, 1, HEAT, 0.9, 11)
        # thermostat cranked to max
        dial(cr, k, cx + s * 0.5, cy - s * 0.38, s * 0.19, 0.97, "30°", needle=0.97)
        # money flying away
        for j, (dx, dy, r) in enumerate(((-0.56, -0.28, 0.075), (-0.3, -0.4, 0.06), (0.08, -0.38, 0.07), (-0.55, 0.36, 0.06), (0.52, 0.34, 0.07))):
            coin(cr, k, cx + dx * s, cy + dy * s, r * s)
        return True
    if i == 1:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.2)
        dial(cr, k, cx - S * 0.2, cy, S * 0.36, 0.95, "30°C", None, needle=0.95)
        k.cross_badge(cr, cx + S * 0.13, cy - S * 0.3, 1.25)
        # snail-ish slow arrow: radiator warming at its own pace
        radiator(cr, k, cx + S * 0.25, cy - S * 0.05, S * 0.36, S * 0.3, fins=4)
        heat_waves(cr, cx + S * 0.43, cy - S * 0.17, S * 0.12, 2, HEAT, 0.9, 9)
        return True
    if i == 2:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.2)
        house(cr, k, cx - S * 0.25, cy + S * 0.3, S * 0.48, S * 0.58)
        # heat escaping all day
        for j, (dx, dy, ang) in enumerate(((-0.55, -0.15, -2.4), (0.04, -0.15, -0.6), (-0.6, 0.15, 3.0), (0.07, 0.15, 0.0))):
            x0, y0 = cx + dx * S, cy + dy * S
            k.arrow(cr, x0, y0, x0 + math.cos(ang) * S * 0.1, y0 + math.sin(ang) * S * 0.1, k.RED, 0.95, 9, 20)
        clock(cr, k, cx + S * 0.34, cy + S * 0.02, S * 0.22, -math.pi / 2 - math.pi / 6 * 5, -math.pi / 2, arc=(-math.pi / 2 - math.pi / 6 * 5.5, -math.pi / 2 - math.pi / 6 * 3))
        k.check_badge(cr, cx + S * 0.52, cy - S * 0.2, 1.1)
        return True
    if i == 3:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.22)
        dial(cr, k, cx - S * 0.16, cy, S * 0.34, 0.62, "21°C", "WAS 22°C", needle=0.62)
        k.arrow(cr, cx - S * 0.62, cy - S * 0.22, cx - S * 0.62, cy + S * 0.14, k.BLUE, 1, 12, 30)
        coin_stack(cr, k, cx + S * 0.34, cy + S * 0.25, S * 0.13, 7)
        coin(cr, k, cx + S * 0.34, cy - S * 0.15, S * 0.13)
        k.rrect(cr, cx + S * 0.18, cy + S * 0.32, S * 0.32, S * 0.11, S * 0.05); cr.set_source_rgb(*k.GREEN); cr.fill()
        k.text(cr, "£120/yr", cx + S * 0.34, cy + S * 0.4, S * 0.065, k.BG)
        return True
    if i == 4:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.62, k.GREEN, 0.18)
        floor_y = cy + S * 0.3
        cr.rectangle(cx - S * 0.62, cy - S * 0.42, S * 1.24, floor_y - (cy - S * 0.42)); grad(cr, cy - S * 0.42, floor_y, WALL, WALL_D)
        cr.rectangle(cx - S * 0.62, floor_y, S * 1.24, 18); cr.set_source_rgb(0.55, 0.4, 0.28); cr.fill()
        radiator(cr, k, cx - S * 0.5, cy - S * 0.18, S * 0.36, S * 0.3, fins=4)
        heat_waves(cr, cx - S * 0.32, cy - S * 0.3, S * 0.14, 3, HEAT, 0.95, 9)
        sofa(cr, k, cx + S * 0.32, floor_y, S * 0.5, S * 0.4)
        # gap marker
        y = cy - S * 0.36
        k.arrow(cr, cx - S * 0.1, y, cx + S * 0.05, y, k.GREEN, 1, 8, 20)
        k.arrow(cr, cx + S * 0.05, y, cx - S * 0.1, y, k.GREEN, 1, 8, 20)
        k.check_badge(cr, cx + S * 0.5, cy - S * 0.3, 1.0)
        return True
    if i == 5:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.6, k.GREEN, 0.18)
        radiator(cr, k, cx - S * 0.62, cy - S * 0.14, S * 0.42, S * 0.36, fins=5)
        trv(cr, k, cx + S * 0.22, cy, S * 0.62, 2)
        k.check_badge(cr, cx + S * 0.5, cy - S * 0.28, 1.0)
        return True
    if i == 6:
        S = s * 1.22
        k.hotspot(cr, cx, cy, S * 0.6, k.GREEN, 0.18)
        x0, y0, w, h = cx - S * 0.38, cy - S * 0.36, S * 0.76, S * 0.66
        k.rrect(cr, x0, y0, w, h, 16); grad(cr, y0, y0 + h, (0.05, 0.08, 0.2), (0.1, 0.16, 0.34))
        # night outside
        mx, my = cx + S * 0.05, cy - S * 0.18
        k.circle(cr, mx, my, S * 0.08, (0.95, 0.93, 0.8)); k.circle(cr, mx + S * 0.04, my - S * 0.03, S * 0.072, (0.05, 0.08, 0.2))
        for (sx, sy) in ((-0.2, -0.25), (0.22, -0.05), (-0.1, 0.05), (0.25, -0.28)):
            k.circle(cr, cx + sx * S, cy + sy * S, 4, (1, 1, 1), 0.8)
        cr.set_source_rgb(*RAD); cr.set_line_width(14)
        k.rrect(cr, x0, y0, w, h, 16); cr.stroke()
        cr.move_to(cx, y0); cr.line_to(cx, y0 + h); cr.stroke()
        # rail + curtains (drawn closing)
        k.rrect(cr, x0 - S * 0.12, y0 - S * 0.06, w + S * 0.24, S * 0.035, 8); cr.set_source_rgb(*RAD_D); cr.fill()
        for sg in (-1, 1):
            ex = cx + sg * S * 0.5
            ix = cx + sg * S * 0.16
            cr.move_to(ex, y0 - S * 0.04); cr.line_to(ix, y0 - S * 0.04)
            cr.curve_to(ix - sg * S * 0.02, cy, ix + sg * S * 0.02, cy + S * 0.2, ix + sg * S * 0.04, y0 + h + S * 0.06)
            cr.line_to(ex, y0 + h + S * 0.06); cr.close_path()
            grad(cr, ex, ix, CURT_D, CURT, x=True)
            cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(4)
            for f in range(1, 4):
                fx = ex + (ix - ex) * f / 4
                cr.move_to(fx, y0); cr.line_to(fx, y0 + h + S * 0.04); cr.stroke()
        k.arrow(cr, cx - S * 0.62, cy + S * 0.36, cx - S * 0.24, cy + S * 0.36, k.GREEN, 1, 9, 22)
        k.arrow(cr, cx + S * 0.62, cy + S * 0.36, cx + S * 0.24, cy + S * 0.36, k.GREEN, 1, 9, 22)
        return True
    return False
