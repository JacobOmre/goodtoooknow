import math, cairo

SKIN = (0.96, 0.78, 0.64)
SKIN_D = (0.82, 0.6, 0.48)
SHIRT = (0.42, 0.72, 0.98)
SHIRT_D = (0.25, 0.5, 0.8)


def grad(cr, y0, y1, c1, c2, x=False):
    g = cairo.LinearGradient(y0, 0, y1, 0) if x else cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()


def bust(cr, k, cx, cy, s, shirt=SHIRT):
    """Front-facing head and shoulders; returns throat point."""
    cr.move_to(cx - s * 0.42, cy + s * 0.5); cr.curve_to(cx - s * 0.42, cy + s * 0.12, cx - s * 0.3, cy + s * 0.05, cx, cy + s * 0.05)
    cr.curve_to(cx + s * 0.3, cy + s * 0.05, cx + s * 0.42, cy + s * 0.12, cx + s * 0.42, cy + s * 0.5); cr.close_path()
    grad(cr, cy, cy + s * 0.5, shirt, tuple(c * 0.7 for c in shirt))
    k.rrect(cr, cx - s * 0.07, cy - s * 0.08, s * 0.14, s * 0.16, s * 0.05); cr.set_source_rgb(*SKIN_D); cr.fill()
    cr.arc(cx, cy - s * 0.2, s * 0.17, 0, 2 * math.pi); grad(cr, cy - s * 0.37, cy - s * 0.03, SKIN, SKIN_D)
    cr.arc(cx, cy - s * 0.27, s * 0.17, math.pi, 2 * math.pi); cr.set_source_rgb(0.3, 0.2, 0.15); cr.fill()
    return cx, cy + s * 0.0


def hand(cr, k, x, y, r, ang=0):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    k.rrect(cr, -r, -r * 0.7, r * 2, r * 1.4, r * 0.6); grad(cr, -r * 0.7, r * 0.7, SKIN, SKIN_D)
    cr.restore()


def burst(cr, k, x, y, r, col, n=8, a0=0.0, w=10):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*col); cr.set_line_width(w)
    for j in range(n):
        a = a0 + j * 2 * math.pi / n
        cr.move_to(x + math.cos(a) * r, y + math.sin(a) * r); cr.line_to(x + math.cos(a) * r * 1.35, y + math.sin(a) * r * 1.35)
    cr.stroke()


def side_bent(cr, k, cx, cy, s):
    """Side view: person bent forwards at the waist (facing left)."""
    # legs
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(0.25, 0.3, 0.42); cr.set_line_width(s * 0.11)
    cr.move_to(cx + s * 0.12, cy + s * 0.05); cr.line_to(cx + s * 0.1, cy + s * 0.48); cr.stroke()
    # torso (bent)
    cr.save(); cr.translate(cx + s * 0.12, cy + s * 0.05); cr.rotate(-1.05)
    k.rrect(cr, -s * 0.09, -s * 0.42, s * 0.18, s * 0.46, s * 0.09); grad(cr, -s * 0.09, s * 0.09, SHIRT, SHIRT_D, x=True)
    cr.restore()
    hx, hy = cx + s * 0.12 - math.sin(1.05) * s * 0.5, cy + s * 0.05 - math.cos(1.05) * s * 0.5
    cr.arc(hx - s * 0.02, hy + s * 0.04, s * 0.11, 0, 2 * math.pi); grad(cr, hy - s * 0.08, hy + s * 0.15, SKIN, SKIN_D)
    return hx, hy


def phone(cr, k, cx, cy, s):
    w, h = s * 0.42, s * 0.78
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 40); cr.set_source_rgb(0.12, 0.14, 0.2); cr.fill()
    k.rrect(cr, cx - w / 2 + 16, cy - h / 2 + 40, w - 32, h - 80, 22); grad(cr, cy - h / 2, cy + h / 2, (0.98, 0.98, 1.0), (0.84, 0.88, 0.95))
    k.text(cr, "999", cx, cy - h * 0.14, s * 0.1, k.RED)
    k.text(cr, "112", cx, cy + s * 0.0, s * 0.1, k.RED)
    k.text(cr, "911", cx, cy + h * 0.14, s * 0.1, k.RED)
    k.circle(cr, cx, cy + h * 0.33, s * 0.06, k.GREEN)


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.circle(cr, cx, cy - s * 0.05, s * 0.47, k.RED, 0.14)
        k.circle(cr, cx, cy - s * 0.05, s * 0.47, k.RED, 0.7, stroke=10)
        tx, ty = bust(cr, k, cx, cy + s * 0.02, s)
        hand(cr, k, tx - s * 0.1, ty, s * 0.075, 0.5); hand(cr, k, tx + s * 0.1, ty, s * 0.075, -0.5)
        burst(cr, k, cx, cy - s * 0.2, s * 0.3, k.RED, 6, -math.pi / 2 - 0.9, 9)
    elif i == 1:
        bust(cr, k, cx - s * 0.12, cy + s * 0.05, s * 0.9)
        for j, r in enumerate((0.12, 0.2, 0.28)):
            cr.set_source_rgba(*k.GREEN, 1 - j * 0.25); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.arc(cx - s * 0.02, cy - s * 0.12, s * r, -0.6, 0.6); cr.stroke()
        k.tag(cr, "COUGH!", 1, cy - s * 0.42, k.GREEN, size=40)
    elif i == 2:
        # seen from behind, leaning forwards: hit between the shoulder blades
        S = s * 0.95
        bcx, bcy = cx - s * 0.05, cy - s * 0.04
        bust(cr, k, bcx, bcy, S)
        cr.arc(bcx, bcy - S * 0.2, S * 0.175, 0, 2 * math.pi); cr.set_source_rgb(0.3, 0.2, 0.15); cr.fill()   # back of head
        cr.set_source_rgba(*SHIRT_D, 1); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for sg in (-1, 1):
            cr.arc(bcx + sg * S * 0.15, bcy + S * 0.26, S * 0.09, -2.2 if sg < 0 else -1.9, -1.2 if sg < 0 else -0.9); cr.stroke()
        tx, ty = bcx, bcy + S * 0.22
        k.circle(cr, tx, ty, S * 0.07, k.AMBER, 0.35); k.circle(cr, tx, ty, S * 0.07, k.AMBER, 1, stroke=6)
        burst(cr, k, tx, ty, S * 0.1, k.AMBER, 8, 0.2, 8)
        hand(cr, k, tx + S * 0.27, ty - S * 0.12, S * 0.07, 0.5)
        k.arrow(cr, tx + S * 0.22, ty - S * 0.08, tx + S * 0.12, ty - S * 0.03, k.AMBER, 1, 10, 26)
        k.circle(cr, cx + s * 0.4, cy - s * 0.3, s * 0.11, k.AMBER)
        k.text(cr, "x5", cx + s * 0.4, cy - s * 0.3 + s * 0.045, s * 0.12, k.BG)
    elif i == 3:
        S = s * 1.1
        w = S * 0.62
        k.rrect(cr, cx - w / 2, cy - S * 0.12, w, S * 0.6, S * 0.12); grad(cr, cy - S * 0.12, cy + S * 0.48, SHIRT, SHIRT_D)
        bust(cr, k, cx, cy - S * 0.22, S * 0.95)
        k.circle(cr, cx, cy + S * 0.3, S * 0.016, (0.15, 0.3, 0.5))        # belly button
        k.text(cr, "belly button", cx + S * 0.16, cy + S * 0.31, S * 0.035, (0.9, 0.95, 1.0), anchor="l")
        k.circle(cr, cx, cy + S * 0.18, S * 0.075, SKIN)                    # fist just above it
        k.circle(cr, cx, cy + S * 0.18, S * 0.075, SKIN_D, 1, stroke=6)
        k.arrow(cr, cx - S * 0.2, cy + S * 0.32, cx - S * 0.12, cy + S * 0.08, k.AMBER, 1, 14, 34)
        k.text(cr, "IN & UP", cx - S * 0.3, cy + S * 0.42, S * 0.05, k.AMBER)
        k.circle(cr, cx + s * 0.4, cy - s * 0.3, s * 0.11, k.AMBER)
        k.text(cr, "x5", cx + s * 0.4, cy - s * 0.3 + s * 0.045, s * 0.12, k.BG)
    elif i == 4:
        phone(cr, k, cx - s * 0.12, cy, s)
        cr.set_source_rgb(*k.AMBER); cr.set_line_width(14)
        cr.arc(cx + s * 0.3, cy, s * 0.14, 0.3, 2 * math.pi - 0.6); cr.stroke()
        k.arrow(cr, cx + s * 0.42, cy - s * 0.06, cx + s * 0.43, cy + s * 0.02, k.AMBER, 1, 14, 34)
        k.text(cr, "REPEAT", cx + s * 0.3, cy + s * 0.25, s * 0.06, k.AMBER)
    elif i == 5:
        # person lying down + heart for CPR
        cr.set_source_rgba(1, 1, 1, 0.15); k.rrect(cr, cx - s * 0.48, cy + s * 0.2, s * 0.96, 16, 8); cr.fill()
        k.rrect(cr, cx - s * 0.26, cy + s * 0.04, s * 0.5, s * 0.16, s * 0.08); grad(cr, cy, cy + s * 0.2, SHIRT, SHIRT_D)
        k.rrect(cr, cx + s * 0.2, cy + s * 0.08, s * 0.24, s * 0.1, s * 0.05); cr.set_source_rgb(0.25, 0.3, 0.42); cr.fill()
        cr.arc(cx - s * 0.34, cy + s * 0.12, s * 0.09, 0, 2 * math.pi); grad(cr, cy, cy + s * 0.2, SKIN, SKIN_D)
        hx, hy, r = cx, cy - s * 0.18, s * 0.13
        cr.move_to(hx, hy + r * 0.9)
        cr.curve_to(hx - r * 1.6, hy - r * 0.1, hx - r * 0.6, hy - r * 1.3, hx, hy - r * 0.4)
        cr.curve_to(hx + r * 0.6, hy - r * 1.3, hx + r * 1.6, hy - r * 0.1, hx, hy + r * 0.9); cr.close_path()
        grad(cr, hy - r, hy + r, (1.0, 0.5, 0.5), (0.85, 0.2, 0.25))
        k.text(cr, "CPR", hx, hy - r * 1.4, s * 0.08, k.RED)
    elif i == 6:
        for j, (x, lab) in enumerate(((cx - s * 0.24, "BABY < 1"), (cx + s * 0.24, "PREGNANT"))):
            k.circle(cr, x, cy - s * 0.04, s * 0.19, (1, 1, 1), 0.1)
            if j == 0:
                cr.arc(x, cy - s * 0.04, s * 0.11, 0, 2 * math.pi); grad(cr, cy - s * 0.15, cy + s * 0.07, SKIN, SKIN_D)
                k.circle(cr, x, cy - s * 0.15, s * 0.025, (0.3, 0.2, 0.15))
            else:
                bust(cr, k, x, cy + s * 0.0, s * 0.42, (0.95, 0.55, 0.75))
                k.circle(cr, x + s * 0.03, cy + s * 0.13, s * 0.08, (0.95, 0.55, 0.75))
            k.cross_badge(cr, x + s * 0.14, cy - s * 0.18, 1.0)
            k.text(cr, lab, x, cy + s * 0.3, s * 0.065, k.WHITE)
    else:
        return False
