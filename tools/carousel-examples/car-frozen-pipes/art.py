import math, cairo

METAL = (0.90, 0.93, 0.97)
METAL_D = (0.55, 0.62, 0.72)
COPPER = (0.98, 0.66, 0.42)
COPPER_D = (0.70, 0.36, 0.18)
ICE = (0.86, 0.95, 1.0)
ICE_D = (0.55, 0.78, 0.98)
WOOD = (0.86, 0.66, 0.44)
WOOD_D = (0.60, 0.42, 0.26)
INK = (0.16, 0.20, 0.30)
FOAM = (0.45, 0.48, 0.56)
FOAM_D = (0.25, 0.27, 0.34)
HOSE = (0.30, 0.78, 0.45)
HOSE_D = (0.14, 0.52, 0.28)
WALL = (0.20, 0.27, 0.40)
WALL_D = (0.13, 0.18, 0.28)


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


def hpipe(cr, x0, x1, y, d, c1=COPPER, c2=COPPER_D):
    cr.rectangle(x0, y - d / 2, x1 - x0, d)
    g = cairo.LinearGradient(0, y - d / 2, 0, y + d / 2)
    g.add_color_stop_rgb(0, *c2); g.add_color_stop_rgb(0.3, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()


def vpipe(cr, x, y0, y1, d, c1=COPPER, c2=COPPER_D):
    cr.rectangle(x - d / 2, y0, d, y1 - y0)
    g = cairo.LinearGradient(x - d / 2, 0, x + d / 2, 0)
    g.add_color_stop_rgb(0, *c2); g.add_color_stop_rgb(0.3, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()


def elbow(cr, x, y, d, c1=COPPER, c2=COPPER_D):
    cr.arc(x, y, d * 0.62, 0, 2 * math.pi)
    g = cairo.RadialGradient(x - d * 0.2, y - d * 0.2, 2, x, y, d * 0.62)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2); cr.set_source(g); cr.fill()


def snowflake(cr, x, y, r, col=(1, 1, 1), a=1.0, w=6):
    cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(6):
        ang = j * math.pi / 3
        ex, ey = x + math.cos(ang) * r, y + math.sin(ang) * r
        cr.move_to(x, y); cr.line_to(ex, ey)
        for sg in (-1, 1):
            mx, my = x + math.cos(ang) * r * 0.6, y + math.sin(ang) * r * 0.6
            cr.move_to(mx, my); cr.line_to(mx + math.cos(ang + sg * 0.8) * r * 0.3, my + math.sin(ang + sg * 0.8) * r * 0.3)
    cr.stroke()


def frost(cr, x0, x1, y, d):
    """Ice crust on a horizontal pipe section."""
    cr.move_to(x0, y - d * 0.62)
    n = 8
    for j in range(n + 1):
        xx = x0 + (x1 - x0) * j / n
        cr.line_to(xx, y - d * (0.62 + 0.12 * (j % 2)))
    cr.line_to(x1, y + d * 0.62)
    for j in range(n, -1, -1):
        xx = x0 + (x1 - x0) * j / n
        cr.line_to(xx, y + d * (0.62 + 0.18 * ((j + 1) % 2)))
    cr.close_path()
    grad(cr, y - d, y + d, ICE, ICE_D)
    # icicles
    for j in range(5):
        xx = x0 + (x1 - x0) * (0.12 + 0.19 * j)
        L = d * (0.6 + 0.35 * ((j * 7) % 3))
        cr.move_to(xx - d * 0.12, y + d * 0.6); cr.line_to(xx, y + d * 0.6 + L); cr.line_to(xx + d * 0.12, y + d * 0.6); cr.close_path()
        grad(cr, y, y + d + L, ICE, ICE_D)


def tap(cr, k, x, y, s, col1=METAL, col2=METAL_D):
    """Wall tap: body at (x,y), spout pointing down-right. Returns spout tip."""
    k.rrect(cr, x - s * 0.18, y - s * 0.12, s * 0.36, s * 0.24, s * 0.06); grad(cr, y - s * 0.12, y + s * 0.12, col1, col2)
    k.rrect(cr, x - s * 0.06, y - s * 0.36, s * 0.12, s * 0.26, s * 0.04); grad(cr, x - s * 0.06, x + s * 0.06, col1, col2, x=True)
    k.rrect(cr, x - s * 0.2, y - s * 0.42, s * 0.4, s * 0.09, s * 0.045); grad(cr, y - s * 0.42, y - s * 0.33, col1, col2)
    cr.move_to(x + s * 0.12, y - s * 0.07); cr.line_to(x + s * 0.42, y - s * 0.07)
    cr.curve_to(x + s * 0.52, y - s * 0.07, x + s * 0.56, y, x + s * 0.56, y + s * 0.12)
    cr.line_to(x + s * 0.44, y + s * 0.12); cr.curve_to(x + s * 0.44, y + s * 0.06, x + s * 0.42, y + s * 0.05, x + s * 0.38, y + s * 0.05)
    cr.line_to(x + s * 0.12, y + s * 0.05); cr.close_path(); grad(cr, y - s * 0.07, y + s * 0.12, col1, col2)
    return x + s * 0.5, y + s * 0.13


def drop(cr, x, y, r, col=(0.55, 0.82, 1.0)):
    cr.move_to(x, y - r * 1.6); cr.curve_to(x + r * 0.3, y - r * 0.9, x + r, y - r * 0.4, x + r, y + r * 0.1)
    cr.arc(x, y + r * 0.1, r, 0, math.pi); cr.curve_to(x - r, y - r * 0.4, x - r * 0.3, y - r * 0.9, x, y - r * 1.6); cr.close_path()
    g = cairo.LinearGradient(x - r, y - r, x + r, y + r); g.add_color_stop_rgb(0, 0.85, 0.95, 1); g.add_color_stop_rgb(1, *col)
    cr.set_source(g); cr.fill()
    cr.arc(x - r * 0.35, y, r * 0.22, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.8); cr.fill()


def warm_waves(cr, x, y, h, n=3, col=(1.0, 0.6, 0.25), a=0.9, w=10):
    cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        xx = x + (j - (n - 1) / 2) * w * 4.5
        cr.set_source_rgba(*col, a)
        cr.move_to(xx, y + h / 2)
        cr.curve_to(xx - w * 2, y + h / 6, xx + w * 2, y - h / 6, xx, y - h / 2); cr.stroke()


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.75, k.BLUE, 0.28)
        d = s * 0.16
        y = cy - s * 0.02
        # wall
        k.rrect(cr, cx - s * 0.62, cy - s * 0.42, s * 1.24, s * 0.84, 30); grad(cr, cy - s * 0.42, cy + s * 0.42, WALL, WALL_D)
        hpipe(cr, cx - s * 0.62, cx + s * 0.32, y, d)
        vpipe(cr, cx + s * 0.32, y, cy + s * 0.42, d)
        elbow(cr, cx + s * 0.32, y, d)
        frost(cr, cx - s * 0.5, cx + s * 0.15, y, d)
        # crack
        cr.set_source_rgb(*k.RED); cr.set_line_width(9); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(cx - s * 0.12, y - d * 0.7); cr.line_to(cx - s * 0.08, y - d * 0.1); cr.line_to(cx - s * 0.14, y + d * 0.2); cr.line_to(cx - s * 0.09, y + d * 0.75); cr.stroke()
        # spray
        for j in range(5):
            drop(cr, cx - s * 0.1 + (j - 2) * s * 0.07, y - d * 1.3 - (j % 2) * s * 0.06, s * 0.025)
        snowflake(cr, cx - s * 0.42, cy - s * 0.28, s * 0.08, a=0.9)
        snowflake(cr, cx + s * 0.48, cy - s * 0.26, s * 0.06, a=0.7)
        snowflake(cr, cx + s * 0.05, cy + s * 0.3, s * 0.05, a=0.6)
        # thermometer
        tx, ty = cx + s * 0.5, cy + s * 0.12
        k.rrect(cr, tx - s * 0.04, ty - s * 0.24, s * 0.08, s * 0.32, s * 0.04); cr.set_source_rgb(1, 1, 1); cr.fill()
        k.circle(cr, tx, ty + s * 0.1, s * 0.065, k.BLUE)
        cr.rectangle(tx - s * 0.018, ty - s * 0.02, s * 0.036, s * 0.12); cr.set_source_rgb(*k.BLUE); cr.fill()
        return True
    if i == 1:
        S = s * 1.1
        k.hotspot(cr, cx, cy, S * 0.55, k.BLUE, 0.22)
        k.rrect(cr, cx - S * 0.5, cy - S * 0.38, S * 0.7, S * 0.36, 20); grad(cr, cy - S * 0.38, cy, WALL, WALL_D)
        vpipe(cr, cx - S * 0.36, cy - S * 0.38, cy - S * 0.14, S * 0.07)
        tx, ty = tap(cr, k, cx - S * 0.36, cy - S * 0.14, S * 0.5)
        for j, yy in enumerate((0.08, 0.2, 0.34)):
            drop(cr, tx, ty + S * yy, S * 0.025 + j * S * 0.004)
        # basin
        bx, by = tx, cy + S * 0.38
        cr.move_to(bx - S * 0.32, by - S * 0.06); cr.line_to(bx + S * 0.32, by - S * 0.06); cr.curve_to(bx + S * 0.3, by + S * 0.12, bx - S * 0.3, by + S * 0.12, bx - S * 0.32, by - S * 0.06); cr.close_path()
        grad(cr, by - S * 0.06, by + S * 0.12, (0.95, 0.97, 1), (0.6, 0.68, 0.8))
        cr.save(); cr.translate(bx, by - S * 0.06); cr.scale(S * 0.32, S * 0.04); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.45, 0.55, 0.7); cr.fill()
        # cold night: moon + snowflakes
        mx, my = cx + S * 0.36, cy - S * 0.28
        k.circle(cr, mx, my, S * 0.1, (0.95, 0.93, 0.8)); k.circle(cr, mx + S * 0.045, my - S * 0.03, S * 0.09, k.BG)
        snowflake(cr, cx + S * 0.38, cy + S * 0.05, S * 0.06, a=0.85)
        snowflake(cr, cx + S * 0.25, cy + S * 0.25, S * 0.04, a=0.6)
        return True
    if i == 2:
        S = s * 1.25
        k.hotspot(cr, cx, cy, S * 0.55, k.AMBER, 0.2)
        x0, y0, w, h = cx - S * 0.3, cy - S * 0.22, S * 0.6, S * 0.5
        shadow(cr, cx, y0 + h + 10, w * 0.6, 18)
        k.rrect(cr, x0 - S * 0.03, y0 - S * 0.07, w + S * 0.06, S * 0.07, 8); grad(cr, y0 - S * 0.07, y0, (0.92, 0.92, 0.9), (0.7, 0.7, 0.68))
        k.rrect(cr, x0, y0, w, h, 10); grad(cr, y0, y0 + h, (0.10, 0.12, 0.18), (0.05, 0.06, 0.1))
        # pipes inside
        vpipe(cr, cx - S * 0.08, y0, y0 + h * 0.55, S * 0.05, METAL, METAL_D)
        vpipe(cr, cx + S * 0.08, y0, y0 + h * 0.75, S * 0.05)
        cr.move_to(cx - S * 0.08, y0 + h * 0.55); cr.curve_to(cx - S * 0.08, y0 + h * 0.75, cx - S * 0.2, y0 + h * 0.65, cx - S * 0.22, y0 + h * 0.85)
        cr.set_line_width(S * 0.05); cr.set_source_rgb(*METAL_D); cr.stroke()
        warm_waves(cr, cx, y0 + h * 0.45, h * 0.5, 3, (1.0, 0.62, 0.25), 0.95, 9)
        # open doors (perspective)
        for sg in (-1, 1):
            hx = cx + sg * w / 2
            cr.move_to(hx, y0); cr.line_to(hx + sg * S * 0.2, y0 + S * 0.06); cr.line_to(hx + sg * S * 0.2, y0 + h - S * 0.04); cr.line_to(hx, y0 + h); cr.close_path()
            grad(cr, hx, hx + sg * S * 0.2, WOOD, WOOD_D, x=True)
            k.rrect(cr, hx + sg * S * 0.16 - S * 0.012, y0 + h * 0.3, S * 0.024, S * 0.1, 5); cr.set_source_rgb(*METAL_D); cr.fill()
        # warm air arrows from room
        k.arrow(cr, cx - S * 0.52, cy - S * 0.36, cx - S * 0.2, cy - S * 0.08, k.AMBER, 1, 10, 26)
        k.arrow(cr, cx + S * 0.52, cy - S * 0.36, cx + S * 0.2, cy - S * 0.08, k.AMBER, 1, 10, 26)
        return True
    if i == 3:
        S = s * 1.25
        k.hotspot(cr, cx, cy, S * 0.55, k.AMBER, 0.25)
        r = S * 0.3
        shadow(cr, cx, cy + r * 1.1, r * 0.9, r * 0.12)
        cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, METAL, METAL_D)
        cr.arc(cx, cy, r * 0.82, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (0.12, 0.15, 0.24), (0.06, 0.08, 0.14))
        # arc dial
        cr.set_line_width(r * 0.09); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(1, 1, 1, 0.15); cr.arc(cx, cy, r * 0.66, math.pi * 0.75, math.pi * 2.25); cr.stroke()
        g = cairo.LinearGradient(cx - r, 0, cx + r, 0); g.add_color_stop_rgb(0, *k.BLUE); g.add_color_stop_rgb(1, *k.AMBER)
        cr.set_source(g); cr.arc(cx, cy, r * 0.66, math.pi * 0.75, math.pi * 1.55); cr.stroke()
        k.text(cr, "55°F", cx, cy + r * 0.12, r * 0.36, k.WHITE)
        k.text(cr, "≈ 13°C", cx, cy + r * 0.42, r * 0.17, k.AMBER)
        # sun & moon for day/night
        k.circle(cr, cx - S * 0.42, cy - S * 0.22, S * 0.07, k.AMBER)
        cr.set_source_rgb(*k.AMBER); cr.set_line_width(6)
        for j in range(8):
            a = j * math.pi / 4
            cr.move_to(cx - S * 0.42 + math.cos(a) * S * 0.09, cy - S * 0.22 + math.sin(a) * S * 0.09)
            cr.line_to(cx - S * 0.42 + math.cos(a) * S * 0.12, cy - S * 0.22 + math.sin(a) * S * 0.12)
        cr.stroke()
        mx, my = cx + S * 0.42, cy - S * 0.22
        k.circle(cr, mx, my, S * 0.075, (0.95, 0.93, 0.8)); k.circle(cr, mx + S * 0.035, my - S * 0.025, S * 0.068, k.BG)
        return True
    if i == 4:
        S = s * 1.25
        k.hotspot(cr, cx, cy, S * 0.55, k.BLUE, 0.2)
        d = S * 0.11
        y = cy - d * 1.3
        hpipe(cr, cx - S * 0.55, cx + S * 0.55, y, d)
        # foam sleeve covering right 2/3, cut-open at left end
        x0, x1 = cx - S * 0.22, cx + S * 0.55
        D = d * 2.2
        k.rrect(cr, x0, y - D / 2, x1 - x0, D, D * 0.25)
        g = cairo.LinearGradient(0, y - D / 2, 0, y + D / 2)
        g.add_color_stop_rgb(0, *FOAM_D); g.add_color_stop_rgb(0.3, *FOAM); g.add_color_stop_rgb(1, *FOAM_D)
        cr.set_source(g); cr.fill()
        cr.save(); cr.translate(x0, y); cr.scale(D * 0.22, D / 2); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(0.62, 0.65, 0.72); cr.fill()
        cr.save(); cr.translate(x0, y); cr.scale(d * 0.22, d / 2); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*COPPER_D); cr.fill()
        # sliding arrow
        k.arrow(cr, cx + S * 0.15, y - D * 1.1, cx - S * 0.2, y - D * 1.1, k.WHITE, 1, 10, 26)
        # bare section frosted
        frost(cr, cx - S * 0.55, cx - S * 0.3, y, d)
        k.check_badge(cr, cx + S * 0.5, y - D * 0.85, 1.0)
        snowflake(cr, cx - S * 0.42, y - S * 0.25, S * 0.06, a=0.8)
        # second (cold) pipe below, also sleeved
        y2 = y + D * 1.5
        k.rrect(cr, x0, y2 - D / 2, x1 - x0, D, D * 0.25)
        g = cairo.LinearGradient(0, y2 - D / 2, 0, y2 + D / 2)
        g.add_color_stop_rgb(0, *FOAM_D); g.add_color_stop_rgb(0.3, *FOAM); g.add_color_stop_rgb(1, *FOAM_D)
        cr.set_source(g); cr.fill()
        k.text(cr, "HOT", cx + S * 0.17, y + d * 0.35, S * 0.06, (1.0, 0.6, 0.45))
        k.text(cr, "COLD", cx + S * 0.17, y2 + d * 0.35, S * 0.06, k.BLUE)
        return True
    if i == 5:
        S = s * 1.25
        k.hotspot(cr, cx, cy, S * 0.55, k.BLUE, 0.2)
        # brick wall
        x0, y0, w, h = cx - S * 0.55, cy - S * 0.35, S * 0.5, S * 0.7
        k.rrect(cr, x0, y0, w, h, 16); grad(cr, y0, y0 + h, (0.62, 0.32, 0.26), (0.42, 0.2, 0.16))
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4)
        for r_ in range(1, 8):
            yy = y0 + h * r_ / 8; cr.move_to(x0, yy); cr.line_to(x0 + w, yy); cr.stroke()
        tx, ty = tap(cr, k, x0 + w * 0.55, cy - S * 0.08, S * 0.45)
        # disconnected hose coil
        hx, hy = cx + S * 0.28, cy + S * 0.12
        shadow(cr, hx, hy + S * 0.22, S * 0.24, S * 0.03)
        cr.set_line_width(S * 0.045); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(4):
            rr = S * (0.1 + j * 0.04)
            cr.save(); cr.translate(hx, hy); cr.scale(1, 0.75); cr.arc(0, 0, rr, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(*(HOSE if j % 2 == 0 else HOSE_D)); cr.stroke()
        cr.move_to(hx - S * 0.24, hy); cr.curve_to(hx - S * 0.3, hy - S * 0.1, hx - S * 0.25, hy - S * 0.2, hx - S * 0.16, hy - S * 0.22)
        cr.set_source_rgb(*HOSE); cr.stroke()
        k.rrect(cr, hx - S * 0.19, hy - S * 0.25, S * 0.07, S * 0.06, 6); cr.set_source_rgb(*METAL_D); cr.fill()
        k.check_badge(cr, hx + S * 0.2, hy - S * 0.25, 0.9)
        snowflake(cr, cx + S * 0.05, cy - S * 0.33, S * 0.06, a=0.8)
        return True
    if i == 6:
        S = s * 1.0
        k.hotspot(cr, cx, cy, S * 0.55, k.GREEN, 0.18)
        d = S * 0.1
        y = cy + S * 0.02
        hpipe(cr, cx - S * 0.55, cx + S * 0.3, y, d)
        frost(cr, cx - S * 0.3, cx + S * 0.0, y, d)
        vpipe(cr, cx + S * 0.3, y - S * 0.3, y, d)
        elbow(cr, cx + S * 0.3, y, d)
        tx, ty = tap(cr, k, cx + S * 0.3, y - S * 0.3, S * 0.42)
        drop(cr, tx, ty + S * 0.07, S * 0.022)
        k.text(cr, "OPEN", tx + S * 0.2, ty + S * 0.05, S * 0.07, k.GREEN)
        # hair dryer blowing at frozen part
        hx, hy = cx - S * 0.18, cy + S * 0.3
        cr.save(); cr.translate(hx, hy); cr.rotate(-0.35)
        k.rrect(cr, -S * 0.17, -S * 0.07, S * 0.3, S * 0.14, S * 0.06); grad(cr, -S * 0.07, S * 0.07, (0.95, 0.5, 0.6), (0.7, 0.25, 0.38))
        k.rrect(cr, S * 0.12, -S * 0.05, S * 0.08, S * 0.1, S * 0.02); grad(cr, -S * 0.05, S * 0.05, (0.4, 0.42, 0.5), (0.2, 0.22, 0.28))
        k.rrect(cr, -S * 0.1, S * 0.03, S * 0.07, S * 0.18, S * 0.03); grad(cr, -S * 0.1, -S * 0.03, (0.9, 0.45, 0.55), (0.65, 0.22, 0.35), x=True)
        cr.restore()
        warm_waves(cr, hx + S * 0.12, hy - S * 0.2, S * 0.14, 3, (1.0, 0.62, 0.25), 0.95, 8)
        return True
    if i == 7:
        S = s * 1.25
        k.hotspot(cr, cx, cy, S * 0.55, k.RED, 0.25)
        # flame
        fx, fy, fs = cx - S * 0.2, cy + S * 0.05, S * 0.32
        cr.move_to(fx, fy - fs * 0.9)
        cr.curve_to(fx + fs * 0.5, fy - fs * 0.3, fx + fs * 0.6, fy + fs * 0.2, fx + fs * 0.4, fy + fs * 0.45)
        cr.curve_to(fx + fs * 0.2, fy + fs * 0.7, fx - fs * 0.2, fy + fs * 0.7, fx - fs * 0.4, fy + fs * 0.45)
        cr.curve_to(fx - fs * 0.6, fy + fs * 0.1, fx - fs * 0.3, fy - fs * 0.2, fx - fs * 0.1, fy - fs * 0.4)
        cr.curve_to(fx - fs * 0.05, fy - fs * 0.6, fx, fy - fs * 0.7, fx, fy - fs * 0.9); cr.close_path()
        grad(cr, fy - fs, fy + fs * 0.7, (1, 0.85, 0.3), (1, 0.3, 0.15))
        cr.save(); cr.translate(fx, fy + fs * 0.3); cr.scale(fs * 0.22, fs * 0.32); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(1, 0.95, 0.6); cr.fill()
        # prohibition ring
        cr.set_source_rgb(*k.RED); cr.set_line_width(S * 0.04)
        cr.arc(fx, fy, S * 0.28, 0, 2 * math.pi); cr.stroke()
        cr.move_to(fx - S * 0.2, fy - S * 0.2); cr.line_to(fx + S * 0.2, fy + S * 0.2); cr.stroke()
        # wrench (plumber)
        wx, wy = cx + S * 0.3, cy + S * 0.02
        cr.save(); cr.translate(wx, wy); cr.rotate(0.7)
        k.rrect(cr, -S * 0.035, -S * 0.05, S * 0.07, S * 0.36, S * 0.03); grad(cr, -S * 0.035, S * 0.035, METAL, METAL_D, x=True)
        cr.arc(0, -S * 0.1, S * 0.1, 0, 2 * math.pi); grad(cr, -S * 0.2, 0, METAL, METAL_D)
        cr.rectangle(-S * 0.035, -S * 0.22, S * 0.07, S * 0.1); cr.set_source_rgb(*k.BG); cr.fill()
        cr.restore()
        k.check_badge(cr, wx + S * 0.15, wy - S * 0.2, 0.9)
        return True
    return False
