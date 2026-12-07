import math, cairo

RED_L = (1.0, 0.42, 0.42)


def grad_fill(cr, k, x0, y0, x1, y1, c1, c2):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()


def label(cr, k, x, y, w, h, title, date, col, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    k.rrect(cr, -w / 2, -h / 2, w, h, 26)
    grad_fill(cr, k, 0, -h / 2, 0, h / 2, (0.98, 0.98, 1.0), (0.84, 0.87, 0.93))
    k.rrect(cr, -w / 2, -h / 2, w, h * 0.42, 26); cr.set_source_rgb(*col); cr.fill()
    cr.rectangle(-w / 2, -h / 2 + h * 0.3, w, h * 0.12); cr.fill()
    k.fit_text(cr, title, 0, -h / 2 + h * 0.3, h * 0.2, maxw=w - 50, color=k.WHITE)
    k.text(cr, date, 0, h * 0.33, h * 0.26, k.BG)
    cr.restore()


def tray_meat(cr, k, cx, cy, s):
    w, h = s * 0.9, s * 0.55
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 30); grad_fill(cr, k, 0, cy - h / 2, 0, cy + h / 2, (0.92, 0.93, 0.96), (0.7, 0.73, 0.8))
    cr.save(); cr.translate(cx - 20, cy); cr.scale(1.0, 0.62)
    cr.arc(0, 0, s * 0.3, 0, 2 * math.pi); grad_fill(cr, k, 0, -s * 0.3, 0, s * 0.3, (0.95, 0.45, 0.45), (0.72, 0.22, 0.25))
    cr.restore()
    cr.save(); cr.translate(cx - 20, cy); cr.scale(1.0, 0.62)
    cr.set_source_rgba(1, 1, 1, 0.75); cr.set_line_width(9)
    cr.arc(-s * 0.06, 0, s * 0.16, 2.2, 5.6); cr.stroke(); cr.restore()


def drumstick(cr, k, cx, cy, s):
    cr.save(); cr.translate(cx, cy); cr.rotate(-0.6)
    k.rrect(cr, -s * 0.05, s * 0.05, s * 0.1, s * 0.32, s * 0.05); cr.set_source_rgb(0.96, 0.94, 0.88); cr.fill()
    k.circle(cr, -s * 0.05, s * 0.38, s * 0.06, (0.96, 0.94, 0.88)); k.circle(cr, s * 0.05, s * 0.38, s * 0.06, (0.96, 0.94, 0.88))
    cr.save(); cr.scale(1, 1.25); cr.arc(0, -s * 0.06, s * 0.2, 0, 2 * math.pi); cr.restore()
    grad_fill(cr, k, 0, -s * 0.3, 0, s * 0.15, (0.95, 0.68, 0.38), (0.72, 0.42, 0.18))
    cr.restore()


def bowl(cr, k, cx, cy, s):
    for j, (dx, dy, r, c) in enumerate([(-0.18, -0.05, 0.13, (0.35, 0.8, 0.4)), (0.0, -0.11, 0.15, (0.45, 0.88, 0.45)),
                                        (0.18, -0.05, 0.12, (0.3, 0.72, 0.38)), (-0.06, -0.02, 0.07, (0.95, 0.35, 0.3)),
                                        (0.1, -0.03, 0.06, (0.95, 0.35, 0.3))]):
        k.circle(cr, cx + dx * s, cy + dy * s, r * s, c)
    cr.move_to(cx - s * 0.34, cy); cr.line_to(cx + s * 0.34, cy)
    cr.curve_to(cx + s * 0.32, cy + s * 0.3, cx - s * 0.32, cy + s * 0.3, cx - s * 0.34, cy); cr.close_path()
    grad_fill(cr, k, 0, cy, 0, cy + s * 0.25, (0.98, 0.98, 1.0), (0.75, 0.8, 0.9))


def tin(cr, k, cx, cy, s, col, word):
    w, h = s * 0.36, s * 0.5
    k.rrect(cr, cx - w / 2, cy - h / 2, w, h, 16); grad_fill(cr, k, cx - w / 2, 0, cx + w / 2, 0, (0.9, 0.92, 0.95), (0.55, 0.6, 0.68))
    cr.rectangle(cx - w / 2, cy - h * 0.28, w, h * 0.56); grad_fill(cr, k, cx - w / 2, 0, cx + w / 2, 0, col, tuple(c * 0.7 for c in col))
    k.fit_text(cr, word, cx, cy + h * 0.06, s * 0.07, maxw=w - 20, color=k.WHITE)


def jar(cr, k, cx, cy, s):
    w, h = s * 0.32, s * 0.56
    k.rrect(cr, cx - w * 0.4, cy - h / 2 - 20, w * 0.8, 40, 10); cr.set_source_rgb(*k.AMBER); cr.fill()
    k.rrect(cr, cx - w / 2, cy - h / 2 + 15, w, h, 30); cr.set_source_rgba(0.75, 0.88, 1.0, 0.35); cr.fill()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(0.98, 0.82, 0.45); cr.set_line_width(9)
    for j in range(14):
        y = cy - h * 0.3 + j * h * 0.055
        cr.move_to(cx - w * 0.36, y + (j % 3) * 4); cr.line_to(cx + w * 0.36, y - (j % 2) * 6)
    cr.stroke()
    k.rrect(cr, cx - w / 2 + 14, cy - h / 2 + 40, 16, h - 60, 8); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()


def bread(cr, k, cx, cy, s):
    cr.move_to(cx - s * 0.3, cy + s * 0.32); cr.line_to(cx - s * 0.3, cy - s * 0.08)
    cr.curve_to(cx - s * 0.42, cy - s * 0.38, cx + s * 0.42, cy - s * 0.38, cx + s * 0.3, cy - s * 0.08)
    cr.line_to(cx + s * 0.3, cy + s * 0.32); cr.close_path()
    cr.set_source_rgb(0.72, 0.45, 0.2); cr.fill()
    cr.move_to(cx - s * 0.25, cy + s * 0.27); cr.line_to(cx - s * 0.25, cy - s * 0.06)
    cr.curve_to(cx - s * 0.35, cy - s * 0.31, cx + s * 0.35, cy - s * 0.31, cx + s * 0.25, cy - s * 0.06)
    cr.line_to(cx + s * 0.25, cy + s * 0.27); cr.close_path()
    grad_fill(cr, k, 0, cy - s * 0.3, 0, cy + s * 0.3, (0.99, 0.93, 0.78), (0.93, 0.82, 0.6))
    for dx, dy, r in [(-0.1, -0.08, 0.05), (-0.04, -0.05, 0.03), (0.08, 0.1, 0.045), (0.13, 0.05, 0.025), (-0.12, 0.14, 0.03)]:
        k.circle(cr, cx + dx * s, cy + dy * s, r * s, (0.35, 0.6, 0.42))
        k.circle(cr, cx + dx * s - r * s * 0.3, cy + dy * s - r * s * 0.3, r * s * 0.4, (0.55, 0.8, 0.6))


def magnifier(cr, k, cx, cy, s):
    k.circle(cr, cx, cy, s * 0.15, (0.8, 0.9, 1.0), 0.2)
    k.circle(cr, cx, cy, s * 0.15, k.WHITE, 1, stroke=16)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*k.AMBER); cr.set_line_width(30)
    cr.move_to(cx + s * 0.11, cy + s * 0.11); cr.line_to(cx + s * 0.26, cy + s * 0.26); cr.stroke()


def snowflake(cr, k, cx, cy, r, col, w=14):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*col); cr.set_line_width(w)
    for j in range(6):
        a = j * math.pi / 3
        cr.move_to(cx, cy); cr.line_to(cx + math.cos(a) * r, cy + math.sin(a) * r)
        for f in (0.55, 0.8):
            bx, by = cx + math.cos(a) * r * f, cy + math.sin(a) * r * f
            for sg in (-1, 1):
                cr.move_to(bx, by); cr.line_to(bx + math.cos(a + sg * 0.8) * r * 0.22, by + math.sin(a + sg * 0.8) * r * 0.22)
    cr.stroke()


def pot(cr, k, cx, cy, s):
    for j in range(3):
        x = cx - s * 0.12 + j * s * 0.12
        cr.set_source_rgba(1, 1, 1, 0.55); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(x, cy - s * 0.2)
        cr.curve_to(x - 25, cy - s * 0.28, x + 25, cy - s * 0.34, x, cy - s * 0.42); cr.stroke()
    k.rrect(cr, cx - s * 0.36, cy - s * 0.16, s * 0.72, 30, 14); cr.set_source_rgb(0.55, 0.6, 0.7); cr.fill()
    k.rrect(cr, cx - s * 0.32, cy - s * 0.12, s * 0.64, s * 0.36, 30)
    grad_fill(cr, k, cx - s * 0.3, 0, cx + s * 0.3, 0, (0.95, 0.4, 0.35), (0.7, 0.2, 0.2))
    for sg in (-1, 1):
        k.rrect(cr, cx + sg * s * 0.36 - 30, cy - s * 0.06, 60, 26, 13); cr.set_source_rgb(0.25, 0.27, 0.32); cr.fill()


def clock(cr, k, cx, cy, r, text_):
    k.circle(cr, cx, cy, r, (0.98, 0.98, 1.0))
    k.circle(cr, cx, cy, r, k.AMBER, 1, stroke=14)
    k.text(cr, text_, cx, cy + r * 0.2, r * 0.55, k.BG)


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        label(cr, k, cx - 170, cy - 20, 340, 300, "USE BY", "07 DEC", k.RED, -0.12)
        label(cr, k, cx + 170, cy + 30, 340, 300, "BEST BEFORE", "07 DEC", k.GREEN, 0.1)
    elif i == 1:
        tray_meat(cr, k, cx - 40, cy + 20, s)
        label(cr, k, cx + s * 0.38, cy - s * 0.22, 230, 200, "USE BY", "07 DEC", k.RED, 0.12)
        k.cross_badge(cr, cx + s * 0.38, cy + s * 0.2, 1.0)
    elif i == 2:
        drumstick(cr, k, cx - s * 0.33, cy, s * 0.95)
        bowl(cr, k, cx + s * 0.3, cy + s * 0.02, s * 0.95)
    elif i == 3:
        tin(cr, k, cx - s * 0.36, cy + s * 0.05, s, (0.95, 0.4, 0.3), "TOMATOES")
        jar(cr, k, cx, cy, s)
        tin(cr, k, cx + s * 0.36, cy + s * 0.05, s, (0.3, 0.6, 0.95), "BEANS")
        k.check_badge(cr, cx + s * 0.46, cy - s * 0.3, 1.0)
    elif i == 4:
        bread(cr, k, cx - s * 0.08, cy, s * 1.05)
        magnifier(cr, k, cx + s * 0.08, cy - s * 0.02, s * 1.05)
    elif i == 5:
        k.circle(cr, cx, cy, s * 0.42, k.BLUE, 0.12)
        snowflake(cr, k, cx, cy, s * 0.36, (0.75, 0.9, 1.0), 16)
        k.rrect(cr, cx - 120, cy + s * 0.36, 240, 80, 40); cr.set_source_rgb(*k.BLUE); cr.fill()
        k.text(cr, "-18°C", cx, cy + s * 0.36 + 56, 50, k.BG)
    elif i == 6:
        pot(cr, k, cx - s * 0.16, cy + s * 0.1, s)
        clock(cr, k, cx + s * 0.32, cy - s * 0.18, s * 0.17, "48H")
    else:
        return False
