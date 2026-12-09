import math, cairo

GLASS = (0.82, 0.92, 1.0)
GLASS_D = (0.55, 0.70, 0.86)
LID = (0.35, 0.80, 0.62)
LID_D = (0.15, 0.55, 0.40)
FOOD = (0.95, 0.62, 0.30)
FOOD_D = (0.72, 0.36, 0.16)
PEA = (0.45, 0.82, 0.35)
FRIDGE = (0.95, 0.97, 1.0)
FRIDGE_D = (0.70, 0.76, 0.85)
METAL = (0.88, 0.91, 0.95)
METAL_D = (0.58, 0.64, 0.72)
INK = (0.16, 0.20, 0.30)
BOWL = (0.98, 0.98, 1.0)
BOWL_D = (0.72, 0.76, 0.86)
RICE = (1.0, 0.99, 0.95)


def grad(cr, y0, y1, c1, c2, x=False, keep=False):
    g = cairo.LinearGradient(y0, 0, y1, 0) if x else cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g)
    cr.fill_preserve() if keep else cr.fill()


def shadow(cr, x, y, w, h, a=0.45):
    cr.save(); cr.translate(x, y); cr.scale(w, h)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()


def container(cr, k, cx, cy, w, h, lid=True, frost=False):
    shadow(cr, cx, cy + h / 2 + 6, w * 0.55, h * 0.1)
    # food inside
    k.rrect(cr, cx - w / 2 + 10, cy - h * 0.12, w - 20, h * 0.58, 16); grad(cr, cy - h * 0.12, cy + h / 2, FOOD, FOOD_D)
    for j in range(7):
        k.circle(cr, cx - w * 0.36 + j * w * 0.12, cy - h * 0.06 + (j % 2) * h * 0.1, w * 0.035, PEA)
    k.rrect(cr, cx - w * 0.25, cy - h * 0.16, w * 0.22, h * 0.12, 10); cr.set_source_rgb(0.85, 0.45, 0.35); cr.fill()
    # glass
    k.rrect(cr, cx - w / 2, cy - h * 0.3, w, h * 0.8, 22)
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
    g.add_color_stop_rgba(0, *GLASS, 0.45); g.add_color_stop_rgba(0.5, *GLASS, 0.12); g.add_color_stop_rgba(1, *GLASS_D, 0.45)
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(5); cr.stroke()
    k.rrect(cr, cx - w * 0.42, cy - h * 0.22, w * 0.06, h * 0.5, 6); cr.set_source_rgba(1, 1, 1, 0.5); cr.fill()
    if lid:
        k.rrect(cr, cx - w / 2 - 8, cy - h * 0.42, w + 16, h * 0.16, 14); grad(cr, cy - h * 0.42, cy - h * 0.26, LID, LID_D)
        k.rrect(cr, cx - w * 0.12, cy - h * 0.48, w * 0.24, h * 0.08, 8); grad(cr, cy - h * 0.48, cy - h * 0.4, LID, LID_D)
    if frost:
        k.rrect(cr, cx - w / 2, cy - h * 0.42, w, h * 0.92, 22); cr.set_source_rgba(0.85, 0.93, 1.0, 0.35); cr.fill()


def clock(cr, k, cx, cy, r, col, hours=2):
    shadow(cr, cx, cy + r * 1.06, r * 0.8, r * 0.12)
    cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, tuple(min(1, c + 0.25) for c in col), tuple(c * 0.75 for c in col))
    cr.arc(cx, cy, r * 0.84, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 1, 1), (0.85, 0.88, 0.94))
    # highlighted wedge = elapsed time
    cr.move_to(cx, cy); cr.arc(cx, cy, r * 0.8, -math.pi / 2, -math.pi / 2 + hours * math.pi / 6); cr.close_path()
    cr.set_source_rgba(*col, 0.45); cr.fill()
    for j in range(12):
        a = j * math.pi / 6
        cr.move_to(cx + math.cos(a) * r * 0.68, cy + math.sin(a) * r * 0.68); cr.line_to(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78)
    cr.set_source_rgb(*INK); cr.set_line_width(r * 0.04); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * 0.07); cr.set_source_rgb(*INK)
    a = -math.pi / 2 + hours * math.pi / 6
    cr.move_to(cx, cy); cr.line_to(cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42); cr.stroke()
    cr.move_to(cx, cy); cr.line_to(cx, cy - r * 0.62); cr.stroke()
    k.circle(cr, cx, cy, r * 0.07, col)


def fridge(cr, k, cx, cy, w, h, open_=False):
    shadow(cr, cx, cy + h / 2 + 8, w * 0.6, 16)
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, w * 0.1); grad(cr, cy - h / 2, cy + h / 2, FRIDGE, FRIDGE_D)
    cr.rectangle(cx - w / 2, cy - h * 0.14, w, 6); cr.set_source_rgba(*METAL_D, 0.9); cr.fill()
    for y0, y1 in ((-0.42, -0.24), (-0.05, 0.2)):
        k.rrect(cr, cx + w * 0.3, cy + h * y0, w * 0.07, h * (y1 - y0), 6); grad(cr, 0, 1, METAL_D, METAL_D)
    k.rrect(cr, cx - w * 0.38, cy - h * 0.43, w * 0.18, h * 0.08, 6); cr.set_source_rgb(0.42, 0.72, 0.98); cr.fill()


def calendar(cr, k, cx, cy, w, h, big, small, col):
    shadow(cr, cx, cy + h / 2 + 6, w * 0.55, 14)
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 20); grad(cr, cy - h / 2, cy + h / 2, (1, 1, 1), (0.86, 0.88, 0.93))
    cr.save(); k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 20); cr.clip()
    cr.rectangle(cx - w / 2, cy - h / 2, w, h * 0.26); grad(cr, cy - h / 2, cy - h * 0.24, tuple(min(1, c + 0.15) for c in col), tuple(c * 0.8 for c in col))
    cr.restore()
    for sg in (-1, 1):
        k.rrect(cr, cx + sg * w * 0.25 - 8, cy - h / 2 - 18, 16, 40, 8); grad(cr, 0, 1, METAL_D, METAL_D)
    k.text(cr, small, cx, cy - h * 0.32, h * 0.12, (1, 1, 1))
    k.fit_text(cr, big, cx, cy + h * 0.26, h * 0.5, maxw=w * 0.8, color=INK)


def steam(cr, k, cx, cy, s, n=3, col=(1, 1, 1), a=0.8):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(s * 0.05)
    for j in range(n):
        x = cx + (j - (n - 1) / 2) * s * 0.28
        cr.move_to(x, cy)
        cr.curve_to(x - s * 0.12, cy - s * 0.2, x + s * 0.12, cy - s * 0.35, x, cy - s * 0.55)
        cr.set_source_rgba(*col, a); cr.stroke()


def bowl(cr, k, cx, cy, w, fill=FOOD, fill_d=FOOD_D, grains=False):
    shadow(cr, cx, cy + w * 0.36, w * 0.45, w * 0.05)
    cr.save(); cr.translate(cx, cy - w * 0.02); cr.scale(w / 2, w * 0.12)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    grad(cr, cy - w * 0.14, cy + w * 0.1, fill, fill_d)
    if grains:
        for j in range(26):
            a = j * 2.39; r = (j % 7) / 7
            x = cx + math.cos(a) * w * 0.4 * r; y = cy - w * 0.02 + math.sin(a) * w * 0.09 * r
            cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(w * 0.03, w * 0.012)
            cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgb(0.85, 0.83, 0.76); cr.fill()
    cr.move_to(cx - w / 2, cy); cr.curve_to(cx - w / 2, cy + w * 0.36, cx + w / 2, cy + w * 0.36, cx + w / 2, cy)
    cr.save(); cr.translate(cx, cy); cr.scale(w / 2, w * 0.1); cr.arc(0, 0, 1, 0, math.pi); cr.restore()
    cr.close_path()
    cr.move_to(cx - w / 2, cy); cr.curve_to(cx - w / 2, cy + w * 0.38, cx + w / 2, cy + w * 0.38, cx + w / 2, cy); cr.close_path()
    grad(cr, cy, cy + w * 0.3, BOWL, BOWL_D)
    cr.save(); cr.translate(cx, cy); cr.scale(w / 2, w * 0.1); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(5); cr.stroke()


def thermo(cr, k, cx, cy, h, level, col):
    w = h * 0.16
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h * 0.85, w / 2); grad(cr, cy - h / 2, cy + h / 2, (1, 1, 1), (0.82, 0.86, 0.92))
    k.circle(cr, cx, cy + h * 0.38, w * 0.85, col)
    k.rrect(cr, cx - w * 0.22, cy + h * 0.35 - h * 0.7 * level, w * 0.44, h * 0.7 * level, w * 0.2); cr.set_source_rgb(*col); cr.fill()


def snowflake(cr, k, cx, cy, r, col):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * 0.16); cr.set_source_rgb(*col)
    for j in range(3):
        a = j * math.pi / 3
        cr.move_to(cx - math.cos(a) * r, cy - math.sin(a) * r); cr.line_to(cx + math.cos(a) * r, cy + math.sin(a) * r)
    for j in range(6):
        a = j * math.pi / 3
        bx, by = cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6
        for d in (-0.6, 0.6):
            cr.move_to(bx, by); cr.line_to(bx + math.cos(a + d) * r * 0.3, by + math.sin(a + d) * r * 0.3)
    cr.stroke()


def microwave(cr, k, cx, cy, w, h):
    shadow(cr, cx, cy + h / 2 + 8, w * 0.55, 16)
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 22); grad(cr, cy - h / 2, cy + h / 2, METAL, METAL_D)
    k.rrect(cr, cx - w * 0.44, cy - h * 0.38, w * 0.62, h * 0.76, 16); grad(cr, cy - h * 0.38, cy + h * 0.38, (0.25, 0.3, 0.4), (0.1, 0.12, 0.18))
    k.hotspot(cr, cx - w * 0.13, cy, w * 0.3, k.AMBER, 0.45)
    k.rrect(cr, cx + w * 0.24, cy - h * 0.36, w * 0.18, h * 0.16, 8); cr.set_source_rgb(0.1, 0.12, 0.18); cr.fill()
    k.text(cr, "1x", cx + w * 0.33, cy - h * 0.24, h * 0.11, k.GREEN)
    for j in range(3):
        k.circle(cr, cx + w * 0.33, cy - h * 0.02 + j * h * 0.13, h * 0.045, (0.45, 0.5, 0.6))


def bin_(cr, k, cx, cy, w, h):
    shadow(cr, cx, cy + h / 2 + 6, w * 0.6, 14)
    cr.move_to(cx - w / 2, cy - h * 0.35); cr.line_to(cx + w / 2, cy - h * 0.35); cr.line_to(cx + w * 0.4, cy + h / 2); cr.line_to(cx - w * 0.4, cy + h / 2); cr.close_path()
    grad(cr, cx - w / 2, cx + w / 2, (0.45, 0.85, 0.65), (0.15, 0.5, 0.36), x=True)
    for j in (-1, 0, 1):
        k.rrect(cr, cx + j * w * 0.2 - 6, cy - h * 0.22, 12, h * 0.6, 6); cr.set_source_rgba(0, 0, 0, 0.18); cr.fill()
    cr.save(); cr.translate(cx - w * 0.5, cy - h * 0.38); cr.rotate(-0.35)
    k.rrect(cr, 0, -h * 0.08, w * 1.05, h * 0.09, 10); grad(cr, -h * 0.08, h * 0.01, (0.5, 0.9, 0.7), (0.2, 0.6, 0.42))
    k.rrect(cr, w * 0.42, -h * 0.14, w * 0.22, h * 0.07, 8); cr.set_source_rgb(0.2, 0.6, 0.42); cr.fill()
    cr.restore()


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.7, k.GREEN, 0.25)
        container(cr, k, cx - s * 0.1, cy + s * 0.1, s * 0.72, s * 0.5)
        steam(cr, k, cx - s * 0.1, cy - s * 0.16, s * 0.4, 3, (1, 1, 1), 0.55)
        clock(cr, k, cx + s * 0.36, cy - s * 0.26, s * 0.17, k.AMBER)
        thermo(cr, k, cx - s * 0.52, cy - s * 0.02, s * 0.42, 0.8, k.RED)
    elif i == 1:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.5, k.AMBER, 0.2)
        clock(cr, k, cx - S * 0.26, cy - S * 0.03, S * 0.2, k.AMBER, 2)
        k.arrow(cr, cx - S * 0.02, cy, cx + S * 0.1, cy, k.AMBER, 1, 12, 28)
        fridge(cr, k, cx + S * 0.3, cy, S * 0.3, S * 0.6)
        container(cr, k, cx + S * 0.3, cy + S * 0.12, S * 0.2, S * 0.13)
        k.text(cr, "2 HRS", cx - S * 0.26, cy + S * 0.32, S * 0.08, k.AMBER)
    elif i == 2:
        S = s * 1.3
        calendar(cr, k, cx - S * 0.16, cy, S * 0.38, S * 0.42, "2", "DAYS", k.AMBER)
        container(cr, k, cx + S * 0.27, cy + S * 0.1, S * 0.3, S * 0.21)
        snowflake(cr, k, cx + S * 0.3, cy - S * 0.2, S * 0.07, k.BLUE)
        k.text(cr, "or", cx + S * 0.1, cy - S * 0.18, S * 0.06, k.GREY)
    elif i == 3:
        S = s * 1.3
        # warm (cross) vs steaming hot (check)
        lx, rx = cx - S * 0.25, cx + S * 0.25
        bowl(cr, k, lx, cy + S * 0.06, S * 0.36)
        thermo(cr, k, lx - S * 0.2, cy - S * 0.12, S * 0.3, 0.35, k.AMBER)
        k.text(cr, "WARM", lx, cy + S * 0.3, S * 0.065, k.AMBER)
        k.cross_badge(cr, lx + S * 0.15, cy - S * 0.16, 0.6)
        k.hotspot(cr, rx, cy, S * 0.28, k.RED, 0.3)
        bowl(cr, k, rx, cy + S * 0.06, S * 0.36)
        steam(cr, k, rx, cy - S * 0.02, S * 0.36, 3)
        k.text(cr, "STEAMING", rx, cy + S * 0.3, S * 0.065, k.RED)
        k.check_badge(cr, rx + S * 0.2, cy - S * 0.2, 0.6)
    elif i == 4:
        S = s * 1.3
        S = s * 1.5
        microwave(cr, k, cx, cy, S * 0.72, S * 0.46)
        bowl(cr, k, cx - S * 0.1, cy + S * 0.05, S * 0.26)
        steam(cr, k, cx - S * 0.1, cy - S * 0.02, S * 0.22, 3, (1, 1, 1), 0.6)
    elif i == 5:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.45, k.BLUE, 0.3)
        bx, by, bw = cx - S * 0.1, cy + S * 0.1, S * 0.6
        cr.save(); cr.translate(bx, by - bw * 0.04); cr.scale(bw * 0.42, bw * 0.26); cr.arc(0, 0, 1, math.pi, 2 * math.pi); cr.restore()
        grad(cr, by - bw * 0.3, by, (1, 1, 0.97), (0.86, 0.84, 0.78))
        for j in range(40):
            a = j * 2.39; r = ((j * 7) % 11) / 11
            x = bx + math.cos(a) * bw * 0.36 * r; y = by - bw * 0.06 - abs(math.sin(a)) * bw * 0.18 * r - (1 - r) * bw * 0.15
            cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(bw * 0.028, bw * 0.011)
            cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.set_source_rgb(0.82, 0.80, 0.72); cr.fill()
        bowl(cr, k, bx, by, bw, RICE, (0.88, 0.86, 0.80))
        snowflake(cr, k, cx + S * 0.3, cy - S * 0.2, S * 0.1, k.BLUE)
        k.text(cr, "FAST", cx + S * 0.3, cy - S * 0.02, S * 0.07, k.BLUE)
    elif i == 6:
        S = s * 1.3
        # counter (cross) vs fridge (check)
        k.rrect(cr, cx - S * 0.5, cy + S * 0.12, S * 0.4, S * 0.05, 6); grad(cr, 0, 1, (0.6, 0.45, 0.32), (0.6, 0.45, 0.32))
        container(cr, k, cx - S * 0.3, cy + S * 0.0, S * 0.24, S * 0.17, frost=True)
        k.cross_badge(cr, cx - S * 0.3, cy - S * 0.22, 0.6)
        k.text(cr, "COUNTER", cx - S * 0.3, cy + S * 0.3, S * 0.06, k.RED)
        fridge(cr, k, cx + S * 0.26, cy, S * 0.3, S * 0.6)
        container(cr, k, cx + S * 0.26, cy + S * 0.12, S * 0.2, S * 0.13, frost=True)
        k.check_badge(cr, cx + S * 0.45, cy - S * 0.24, 0.6)
    elif i == 7:
        S = s * 1.3
        bin_(cr, k, cx + S * 0.12, cy + S * 0.06, S * 0.34, S * 0.46)
        container(cr, k, cx - S * 0.24, cy - S * 0.06, S * 0.26, S * 0.18)
        k.circle(cr, cx - S * 0.24, cy - S * 0.26, S * 0.07, k.AMBER)
        k.text(cr, "?", cx - S * 0.24, cy - S * 0.23, S * 0.09, k.BG)
        k.arrow(cr, cx - S * 0.1, cy + S * 0.12, cx - S * 0.0, cy + S * 0.12, k.GREEN, 1, 10, 24)
    else:
        return False
