import math, cairo

PINE = (0.22, 0.72, 0.42)
PINE_D = (0.08, 0.38, 0.22)
DRY = (0.70, 0.55, 0.30)
DRY_D = (0.45, 0.32, 0.16)
BARK = (0.55, 0.36, 0.22)
BARK_D = (0.33, 0.2, 0.12)
METAL = (0.90, 0.93, 0.97)
METAL_D = (0.55, 0.62, 0.72)
WATER = (0.42, 0.72, 0.98)
BRICK = (0.62, 0.32, 0.26)
BRICK_D = (0.42, 0.2, 0.16)
WIRE = (0.12, 0.30, 0.18)
BULBS = [(1.0, 0.35, 0.35), (1.0, 0.75, 0.2), (0.42, 0.72, 0.98), (0.3, 0.9, 0.55), (0.95, 0.5, 0.9)]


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


def bulb(cr, x, y, r, col, lit=True):
    if lit:
        g = cairo.RadialGradient(x, y, 0, x, y, r * 3)
        g.add_color_stop_rgba(0, *col, 0.55); g.add_color_stop_rgba(1, *col, 0)
        cr.set_source(g); cr.arc(x, y, r * 3, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(x, y); cr.scale(1, 1.3); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.4, 1, x, y, r * 1.3)
    c2 = tuple(c * (0.8 if lit else 0.45) for c in col)
    g.add_color_stop_rgb(0, *(min(1, c + 0.35) for c in col) if lit else c2); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()
    cr.rectangle(x - r * 0.45, y - r * 1.8, r * 0.9, r * 0.6); cr.set_source_rgb(0.25, 0.3, 0.28); cr.fill()


def tree(cr, k, x, base, h, dry=False, lights=True, lit=True, star=True):
    """Tree whose stand bottom sits at (x, base), total height h."""
    c1, c2 = (DRY, DRY_D) if dry else (PINE, PINE_D)
    shadow(cr, x, base + 6, h * 0.36, h * 0.03)
    # stand
    k.rrect(cr, x - h * 0.13, base - h * 0.1, h * 0.26, h * 0.1, h * 0.02); grad(cr, base - h * 0.1, base, (0.85, 0.25, 0.25), (0.55, 0.12, 0.14))
    cr.rectangle(x - h * 0.035, base - h * 0.17, h * 0.07, h * 0.08); grad(cr, x - h * 0.035, x + h * 0.035, BARK, BARK_D, x=True)
    tiers = [(0.17, 0.46, 0.33), (0.36, 0.38, 0.28), (0.55, 0.28, 0.24)]
    top = base - h * 0.95
    for j, (y0, half, th) in enumerate(tiers):
        yb = base - h * y0
        yt = yb - h * th - h * 0.18
        if j == 2: yt = top
        cr.move_to(x, yt)
        cr.curve_to(x + h * half * 0.3, yt + (yb - yt) * 0.4, x + h * half * 0.8, yb - h * 0.04, x + h * half, yb)
        for m in range(5, -1, -1):
            xx = x - h * half + (2 * h * half) * m / 5
            cr.line_to(xx + h * half * 0.2, yb - h * 0.025 * (m % 2))
        cr.line_to(x - h * half, yb)
        cr.curve_to(x - h * half * 0.8, yb - h * 0.04, x - h * half * 0.3, yt + (yb - yt) * 0.4, x, yt)
        cr.close_path()
        g = cairo.LinearGradient(x - h * half, 0, x + h * half, 0)
        g.add_color_stop_rgb(0, *c2); g.add_color_stop_rgb(0.45, *c1); g.add_color_stop_rgb(1, *c2)
        cr.set_source(g); cr.fill()
    if lights:
        n = 0
        for j, (y0, half, th) in enumerate(tiers):
            yb = base - h * y0 - h * 0.06
            for m in range(4 - j):
                fx = (m + 0.5) / (4 - j) * 2 - 1
                bulb(cr, x + fx * h * half * 0.7, yb - abs(fx) * h * 0.03, h * 0.018, BULBS[n % len(BULBS)], lit); n += 1
    if star:
        sx, sy, r = x, top, h * 0.06
        cr.move_to(sx, sy - r)
        for j in range(1, 10):
            a = -math.pi / 2 + j * math.pi / 5
            rr = r if j % 2 == 0 else r * 0.45
            cr.line_to(sx + math.cos(a) * rr, sy + math.sin(a) * rr)
        cr.close_path(); grad(cr, sy - r, sy + r, (1, 0.9, 0.4), (1, 0.65, 0.1))


def flame(cr, fx, fy, fs):
    cr.move_to(fx, fy - fs * 0.9)
    cr.curve_to(fx + fs * 0.5, fy - fs * 0.3, fx + fs * 0.6, fy + fs * 0.2, fx + fs * 0.4, fy + fs * 0.45)
    cr.curve_to(fx + fs * 0.2, fy + fs * 0.7, fx - fs * 0.2, fy + fs * 0.7, fx - fs * 0.4, fy + fs * 0.45)
    cr.curve_to(fx - fs * 0.6, fy + fs * 0.1, fx - fs * 0.3, fy - fs * 0.2, fx - fs * 0.1, fy - fs * 0.4)
    cr.curve_to(fx - fs * 0.05, fy - fs * 0.6, fx, fy - fs * 0.7, fx, fy - fs * 0.9); cr.close_path()
    grad(cr, fy - fs, fy + fs * 0.7, (1, 0.85, 0.3), (1, 0.3, 0.15))
    cr.save(); cr.translate(fx, fy + fs * 0.3); cr.scale(fs * 0.22, fs * 0.32); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgb(1, 0.95, 0.6); cr.fill()


def no_sign(cr, k, x, y, r):
    cr.set_source_rgb(*k.RED); cr.set_line_width(r * 0.16)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    cr.move_to(x - r * 0.7, y - r * 0.7); cr.line_to(x + r * 0.7, y + r * 0.7); cr.stroke()


def drop(cr, x, y, r, col=WATER):
    cr.move_to(x, y - r * 1.6); cr.curve_to(x + r * 0.3, y - r * 0.9, x + r, y - r * 0.4, x + r, y + r * 0.1)
    cr.arc(x, y + r * 0.1, r, 0, math.pi); cr.curve_to(x - r, y - r * 0.4, x - r * 0.3, y - r * 0.9, x, y - r * 1.6); cr.close_path()
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r); g.add_color_stop_rgb(0, 0.85, 0.95, 1); g.add_color_stop_rgb(1, *col)
    cr.set_source(g); cr.fill()
    cr.arc(x - r * 0.35, y, r * 0.22, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()


def plug(cr, k, x, y, s, ang=0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    k.rrect(cr, -s * 0.5, -s * 0.32, s, s * 0.64, s * 0.14); grad(cr, -s * 0.32, s * 0.32, METAL, METAL_D)
    for sg in (-1, 1):
        cr.rectangle(s * 0.5, sg * s * 0.14 - s * 0.05, s * 0.35, s * 0.1); cr.set_source_rgb(0.85, 0.7, 0.3); cr.fill()
    cr.restore()


def light_string(cr, k, x0, x1, y, amp, n, lit=True, start=0):
    cr.set_source_rgb(*WIRE); cr.set_line_width(7)
    cr.move_to(x0, y)
    pts = []
    for j in range(n):
        xa = x0 + (x1 - x0) * j / n; xb = x0 + (x1 - x0) * (j + 1) / n
        cr.curve_to(xa + (xb - xa) * 0.3, y + amp, xa + (xb - xa) * 0.7, y + amp, xb, y)
        pts.append((xa + (xb - xa) * 0.5, y + amp * 0.75))
    cr.stroke()
    for j, (px, py) in enumerate(pts):
        bulb(cr, px, py + 22, 14, BULBS[(j + start) % len(BULBS)], lit)


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.8, k.RED, 0.3)
        tree(cr, k, cx - s * 0.12, cy + s * 0.42, s * 1.0)
        # heater too close + flames licking the lower branches
        hx, hy = cx + s * 0.52, cy + s * 0.22
        k.rrect(cr, hx - s * 0.12, hy - s * 0.2, s * 0.24, s * 0.38, 18); grad(cr, hy - s * 0.2, hy + s * 0.18, METAL, METAL_D)
        for j in range(3):
            k.rrect(cr, hx - s * 0.08, hy - s * 0.14 + j * s * 0.09, s * 0.16, s * 0.045, 8); grad(cr, 0, 1, (1, 0.5, 0.2), (1, 0.3, 0.15))
        flame(cr, cx + s * 0.3, cy + s * 0.12, s * 0.16)
        flame(cr, cx + s * 0.38, cy + s * 0.22, s * 0.11)
        return True
    if i == 1:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.BLUE, 0.25)
        # big stand, cut-away to show water
        bx, by, bw, bh = cx - S * 0.1, cy + S * 0.36, S * 0.56, S * 0.3
        cr.rectangle(bx - S * 0.035, cy - S * 0.1, S * 0.07, bh + S * 0.3); grad(cr, bx - S * 0.035, bx + S * 0.035, BARK, BARK_D, x=True)
        # lower branches
        for (t0, t1, hw) in ((-0.5, -0.3, 0.22), (-0.4, -0.18, 0.32), (-0.3, -0.06, 0.42)):
            cr.move_to(bx, cy + S * t0); cr.line_to(bx + S * hw, cy + S * t1); cr.line_to(bx - S * hw, cy + S * t1); cr.close_path()
            g = cairo.LinearGradient(bx - S * hw, 0, bx + S * hw, 0)
            g.add_color_stop_rgb(0, *PINE_D); g.add_color_stop_rgb(0.45, *PINE); g.add_color_stop_rgb(1, *PINE_D); cr.set_source(g); cr.fill()
        k.rrect(cr, bx - bw / 2, by - bh, bw, bh, 22); grad(cr, by - bh, by, (0.85, 0.25, 0.25), (0.55, 0.12, 0.14))
        k.rrect(cr, bx - bw / 2 + 18, by - bh * 0.78, bw - 36, bh * 0.66, 14); grad(cr, by - bh * 0.78, by, (0.6, 0.85, 1.0), WATER)
        cr.rectangle(bx - S * 0.035, by - bh * 0.78, S * 0.07, bh * 0.66); grad(cr, bx - S * 0.035, bx + S * 0.035, BARK, BARK_D, x=True)
        # watering can pouring
        wx, wy = cx + S * 0.38, cy - S * 0.2
        cr.save(); cr.translate(wx, wy); cr.rotate(-0.4)
        k.rrect(cr, -S * 0.12, -S * 0.1, S * 0.24, S * 0.2, S * 0.04); grad(cr, -S * 0.1, S * 0.1, (0.4, 0.8, 0.55), (0.2, 0.5, 0.32))
        cr.move_to(-S * 0.12, -S * 0.02); cr.line_to(-S * 0.3, -S * 0.12); cr.line_to(-S * 0.3, -S * 0.08); cr.line_to(-S * 0.12, S * 0.03); cr.close_path()
        cr.set_source_rgb(0.25, 0.6, 0.38); cr.fill()
        cr.set_source_rgb(0.2, 0.5, 0.32); cr.set_line_width(S * 0.025)
        cr.arc(S * 0.02, -S * 0.12, S * 0.09, math.pi, 2 * math.pi); cr.stroke()
        cr.restore()
        for j in range(3):
            drop(cr, cx + S * 0.12 - j * S * 0.03, cy - S * 0.08 + j * S * 0.1, S * 0.025)
        k.rrect(cr, cx + S * 0.25, cy + S * 0.12, S * 0.3, S * 0.1, S * 0.05); cr.set_source_rgb(*k.BLUE); cr.fill()
        k.text(cr, "DAILY", cx + S * 0.4, cy + S * 0.195, S * 0.065, k.BG)
        return True
    if i == 2:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.2)
        tree(cr, k, cx - S * 0.36, cy + S * 0.4, S * 0.72)
        # fireplace
        fx, fy, fw, fh = cx + S * 0.32, cy + S * 0.4, S * 0.42, S * 0.5
        cr.rectangle(fx - fw / 2, fy - fh, fw, fh); grad(cr, fy - fh, fy, BRICK, BRICK_D)
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(3)
        for r_ in range(1, 6):
            yy = fy - fh + fh * r_ / 6; cr.move_to(fx - fw / 2, yy); cr.line_to(fx + fw / 2, yy); cr.stroke()
        k.rrect(cr, fx - fw / 2 - S * 0.03, fy - fh - S * 0.04, fw + S * 0.06, S * 0.05, 6); grad(cr, 0, 1, (0.9, 0.9, 0.88), (0.7, 0.7, 0.68))
        k.rrect(cr, fx - fw * 0.32, fy - fh * 0.6, fw * 0.64, fh * 0.6, fw * 0.3); cr.set_source_rgb(0.08, 0.06, 0.06); cr.fill()
        flame(cr, fx, fy - fh * 0.2, S * 0.1)
        # distance
        y = cy - S * 0.22
        k.arrow(cr, cx - S * 0.08, y, cx + S * 0.12, y, k.WHITE, 1, 9, 24)
        k.arrow(cr, cx + S * 0.08, y, cx - S * 0.12, y, k.WHITE, 1, 9, 24)
        k.rrect(cr, cx - S * 0.17, y - S * 0.2, S * 0.34, S * 0.11, S * 0.05); cr.set_source_rgb(*k.RED); cr.fill()
        k.text(cr, "3 FT ≈ 1 M", cx, y - S * 0.12, S * 0.06, k.WHITE)
        return True
    if i == 3:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.2)
        light_string(cr, k, cx - S * 0.62, cx + S * 0.62, cy - S * 0.3, S * 0.08, 6)
        # damaged section of a second string
        y = cy + S * 0.05
        cr.set_source_rgb(*WIRE); cr.set_line_width(9)
        cr.move_to(cx - S * 0.6, y); cr.curve_to(cx - S * 0.4, y + S * 0.1, cx - S * 0.2, y + S * 0.1, cx - S * 0.06, y + S * 0.02); cr.stroke()
        cr.move_to(cx + S * 0.06, y + S * 0.02); cr.curve_to(cx + S * 0.2, y + S * 0.1, cx + S * 0.4, y + S * 0.1, cx + S * 0.6, y); cr.stroke()
        cr.set_source_rgb(0.85, 0.55, 0.25); cr.set_line_width(3)
        for j in range(5):
            a = -0.8 + j * 0.4
            cr.move_to(cx - S * 0.06, y + S * 0.02); cr.line_to(cx - S * 0.06 + math.cos(a) * S * 0.04, y + S * 0.02 + math.sin(a) * S * 0.04); cr.stroke()
            cr.move_to(cx + S * 0.06, y + S * 0.02); cr.line_to(cx + S * 0.06 - math.cos(a) * S * 0.04, y + S * 0.02 + math.sin(a) * S * 0.04); cr.stroke()
        # spark
        cr.set_source_rgb(1, 0.9, 0.3); cr.set_line_width(6)
        for j in range(8):
            a = j * math.pi / 4
            cr.move_to(cx + math.cos(a) * S * 0.04, y + S * 0.02 + math.sin(a) * S * 0.04)
            cr.line_to(cx + math.cos(a) * S * 0.12, y + S * 0.02 + math.sin(a) * S * 0.12); cr.stroke()
        bulb(cr, cx - S * 0.34, y + S * 0.12, 14, BULBS[0], False)
        bulb(cr, cx + S * 0.34, y + S * 0.12, 14, BULBS[2], False)
        k.cross_badge(cr, cx + S * 0.12, y + S * 0.22, 1.2)
        return True
    if i == 4:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.6, k.AMBER, 0.2)
        # wall socket
        k.rrect(cr, cx - S * 0.66, cy - S * 0.1, S * 0.18, S * 0.2, 12); grad(cr, cy - S * 0.1, cy + S * 0.1, METAL, METAL_D)
        # 3 strings in a row
        xs = [cx - S * 0.48, cx - S * 0.2, cx + S * 0.08, cx + S * 0.36]
        for j in range(3):
            light_string(cr, k, xs[j], xs[j + 1], cy - S * 0.05, S * 0.06, 2, True, j * 2)
            k.rrect(cr, xs[j + 1] - 14, cy - S * 0.05 - 14, 28, 28, 6); cr.set_source_rgb(*METAL_D); cr.fill()
        for j in range(3):
            x = (xs[j] + xs[j + 1]) / 2
            k.circle(cr, x, cy - S * 0.24, S * 0.06, k.AMBER)
            k.text(cr, str(j + 1), x, cy - S * 0.215, S * 0.07, k.BG)
        # 4th string: crossed out
        plug(cr, k, cx + S * 0.5, cy - S * 0.05, S * 0.12, math.pi)
        k.cross_badge(cr, cx + S * 0.54, cy - S * 0.24, 1.0)
        k.rrect(cr, cx - S * 0.3, cy + S * 0.22, S * 0.6, S * 0.12, S * 0.06); cr.set_source_rgb(*k.AMBER); cr.fill()
        k.text(cr, "READ THE LABEL", cx, cy + S * 0.305, S * 0.06, k.BG)
        return True
    if i == 5:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.BLUE, 0.2)
        tree(cr, k, cx - S * 0.25, cy + S * 0.42, S * 0.8, lit=False)
        # unplugged plug + socket
        sx, sy = cx + S * 0.42, cy + S * 0.15
        k.rrect(cr, sx - S * 0.09, sy - S * 0.1, S * 0.18, S * 0.2, 12); grad(cr, sy - S * 0.1, sy + S * 0.1, METAL, METAL_D)
        for sg in (-1, 1):
            k.rrect(cr, sx + sg * S * 0.035 - 5, sy - S * 0.03, 10, S * 0.06, 4); cr.set_source_rgb(0.2, 0.22, 0.28); cr.fill()
        plug(cr, k, sx - S * 0.22, sy + S * 0.02, S * 0.12, 0)
        cr.set_source_rgb(*WIRE); cr.set_line_width(7)
        cr.move_to(sx - S * 0.28, sy + S * 0.02); cr.curve_to(sx - S * 0.36, sy + S * 0.15, cx - S * 0.1, cy + S * 0.4, cx - S * 0.15, cy + S * 0.3); cr.stroke()
        # moon
        mx, my = cx + S * 0.4, cy - S * 0.25
        k.circle(cr, mx, my, S * 0.1, (0.95, 0.93, 0.8)); k.circle(cr, mx + S * 0.045, my - S * 0.03, S * 0.09, k.BG)
        k.text(cr, "Z", mx - S * 0.18, my - S * 0.02, S * 0.07, k.BLUE)
        k.text(cr, "Z", mx - S * 0.24, my + S * 0.07, S * 0.05, k.BLUE, 0.7)
        return True
    if i == 6:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.25)
        # candle with flame, crossed out
        x, y = cx - S * 0.22, cy
        k.rrect(cr, x - S * 0.07, y - S * 0.05, S * 0.14, S * 0.3, 10); grad(cr, x - S * 0.07, x + S * 0.07, (1, 0.97, 0.9), (0.85, 0.8, 0.7), x=True)
        cr.move_to(x, y - S * 0.05); cr.line_to(x, y - S * 0.09); cr.set_source_rgb(0.2, 0.2, 0.2); cr.set_line_width(4); cr.stroke()
        flame(cr, x, y - S * 0.15, S * 0.07)
        no_sign(cr, k, x, y + S * 0.03, S * 0.27)
        # flameless candle, ticked
        x2 = cx + S * 0.3
        k.rrect(cr, x2 - S * 0.07, y - S * 0.05, S * 0.14, S * 0.3, 10); grad(cr, x2 - S * 0.07, x2 + S * 0.07, (1, 0.97, 0.9), (0.85, 0.8, 0.7), x=True)
        g = cairo.RadialGradient(x2, y - S * 0.12, 0, x2, y - S * 0.12, S * 0.12)
        g.add_color_stop_rgba(0, 1, 0.8, 0.3, 0.7); g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
        cr.set_source(g); cr.arc(x2, y - S * 0.12, S * 0.12, 0, 2 * math.pi); cr.fill()
        cr.save(); cr.translate(x2, y - S * 0.11); cr.scale(S * 0.03, S * 0.055); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1, 0.85, 0.4); cr.fill()
        k.rrect(cr, x2 - S * 0.05, y + S * 0.15, S * 0.1, S * 0.04, 6); cr.set_source_rgb(*METAL_D); cr.fill()
        k.check_badge(cr, x2 + S * 0.14, y - S * 0.2, 1.0)
        return True
    if i == 7:
        S = s * 1.15
        k.hotspot(cr, cx, cy, S * 0.6, k.GREEN, 0.18)
        tree(cr, k, cx - S * 0.22, cy + S * 0.42, S * 0.82, dry=True, lights=False, star=False)
        # falling needles
        cr.set_source_rgb(*DRY); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(14):
            x = cx - S * 0.5 + (j * 37 % 100) / 100 * S * 0.6
            y = cy + S * 0.05 + (j * 53 % 100) / 100 * S * 0.35
            a = j * 0.9
            cr.move_to(x, y); cr.line_to(x + math.cos(a) * 16, y + math.sin(a) * 16); cr.stroke()
        k.arrow(cr, cx + S * 0.12, cy, cx + S * 0.42, cy, k.GREEN, 1, 12, 30)
        # door
        dx, dy = cx + S * 0.52, cy + S * 0.42
        k.rrect(cr, dx - S * 0.1, dy - S * 0.62, S * 0.2, S * 0.62, 10); grad(cr, dx - S * 0.1, dx + S * 0.1, (0.72, 0.52, 0.34), (0.48, 0.32, 0.2), x=True)
        k.circle(cr, dx - S * 0.06, dy - S * 0.3, 8, k.AMBER)
        return True
    return False
