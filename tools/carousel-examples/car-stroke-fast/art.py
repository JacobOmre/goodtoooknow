import math, cairo

SKIN = (0.98, 0.80, 0.64)
SKIN_D = (0.84, 0.60, 0.46)
HAIR = (0.42, 0.44, 0.52)
HAIR_D = (0.26, 0.28, 0.36)
SHIRT = (0.36, 0.56, 0.92)
SHIRT_D = (0.20, 0.34, 0.66)
INK = (0.16, 0.20, 0.30)
PHONE = (0.20, 0.24, 0.32)
PHONE_D = (0.09, 0.11, 0.16)
SCREEN = (0.93, 0.95, 0.99)
SCREEN_D = (0.80, 0.85, 0.93)
PAPER = (0.98, 0.97, 0.93)
PAPER_D = (0.84, 0.82, 0.76)


def grad(cr, y0, y1, c1, c2, x=False, keep=False):
    g = cairo.LinearGradient(y0, 0, y1, 0) if x else cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g)
    cr.fill_preserve() if keep else cr.fill()


def rgrad(cr, cx, cy, r, c1, c2):
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()


def shadow(cr, x, y, w, h, a=0.45):
    cr.save(); cr.translate(x, y); cr.scale(w, h)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()


def tile(cr, k, x, y, w, letter, col, alpha=1.0):
    k.rrect(cr, x - w / 2, y - w / 2 + 10, w, w, w * 0.2); cr.set_source_rgba(0, 0, 0, 0.35 * alpha); cr.fill()
    k.rrect(cr, x - w / 2, y - w / 2, w, w, w * 0.2)
    g = cairo.LinearGradient(0, y - w / 2, 0, y + w / 2)
    g.add_color_stop_rgba(0, min(1, col[0] + 0.15), min(1, col[1] + 0.15), min(1, col[2] + 0.15), alpha)
    g.add_color_stop_rgba(1, col[0] * 0.75, col[1] * 0.75, col[2] * 0.75, alpha)
    cr.set_source(g); cr.fill()
    k.text(cr, letter, x, y + w * 0.25, w * 0.66, (1, 1, 1), alpha)


def head(cr, k, cx, cy, r, droop=0.0, mouth_open=0.0):
    """Generic cartoon head. droop>0 lowers the viewer's-right side of the mouth and eye."""
    shadow(cr, cx, cy + r * 1.95, r * 0.9, r * 0.12, 0.4)
    # neck + shoulders
    cr.move_to(cx - r * 1.25, cy + r * 1.9); cr.curve_to(cx - r * 1.2, cy + r * 1.2, cx - r * 0.6, cy + r * 1.05, cx, cy + r * 1.05)
    cr.curve_to(cx + r * 0.6, cy + r * 1.05, cx + r * 1.2, cy + r * 1.2, cx + r * 1.25, cy + r * 1.9); cr.close_path()
    grad(cr, cy + r, cy + r * 1.9, SHIRT, SHIRT_D)
    cr.rectangle(cx - r * 0.25, cy + r * 0.7, r * 0.5, r * 0.4); grad(cr, cy + r * 0.7, cy + r * 1.1, SKIN_D, SKIN_D)
    # ears
    for sg in (-1, 1):
        cr.save(); cr.translate(cx + sg * r * 0.92, cy + r * 0.08); cr.scale(r * 0.16, r * 0.24); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*SKIN_D); cr.fill()
    # face
    cr.save(); cr.translate(cx, cy); cr.scale(r * 0.92, r * 1.05); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    rgrad(cr, cx, cy, r * 1.1, (1.0, 0.88, 0.75), SKIN_D)
    # hair cap
    cr.save(); cr.translate(cx, cy - r * 0.18); cr.scale(r * 0.98, r * 0.95)
    cr.arc(0, 0, 1, math.pi * 1.0, math.pi * 2.0); cr.restore()
    cr.curve_to(cx + r * 0.9, cy - r * 0.05, cx + r * 0.5, cy - r * 0.55, cx, cy - r * 0.55)
    cr.curve_to(cx - r * 0.5, cy - r * 0.55, cx - r * 0.9, cy - r * 0.05, cx - r * 0.98, cy - r * 0.18)
    cr.close_path(); grad(cr, cy - r * 1.15, cy - r * 0.1, HAIR, HAIR_D)
    # eyes + brows
    for sg in (-1, 1):
        d = droop if sg > 0 else 0
        ex, ey = cx + sg * r * 0.36, cy + r * 0.05 + d * r * 0.08
        k.circle(cr, ex, ey, r * 0.085, INK)
        k.circle(cr, ex - r * 0.025, ey - r * 0.03, r * 0.025, (1, 1, 1))
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * 0.06); cr.set_source_rgb(*HAIR_D)
        cr.move_to(ex - r * 0.15, ey - r * 0.2 + (d * r * 0.1)); cr.line_to(ex + r * 0.15, ey - r * 0.22 + (d * r * 0.16)); cr.stroke()
        if d > 0:  # heavy eyelid
            cr.arc(ex, ey, r * 0.1, math.pi, 2 * math.pi); cr.set_source_rgb(*SKIN_D); cr.fill()
    # nose
    cr.move_to(cx, cy + r * 0.12); cr.curve_to(cx - r * 0.08, cy + r * 0.32, cx - r * 0.06, cy + r * 0.38, cx + r * 0.05, cy + r * 0.38)
    cr.set_source_rgb(*SKIN_D); cr.set_line_width(r * 0.05); cr.stroke()
    # mouth
    lx, rx = cx - r * 0.32, cx + r * 0.32
    ly, ry = cy + r * 0.56, cy + r * 0.56 + droop * r * 0.22
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * 0.075); cr.set_source_rgb(0.62, 0.22, 0.25)
    cr.move_to(lx, ly - r * 0.06)
    cr.curve_to(cx - r * 0.12, ly + r * 0.18, cx + r * 0.08, ly + r * 0.18 - droop * r * 0.05, rx, ry - (1 - droop) * r * 0.06)
    if mouth_open:
        cr.close_path(); cr.fill()
    else:
        cr.stroke()
    # cheek
    k.circle(cr, cx - r * 0.55, cy + r * 0.38, r * 0.12, (1, 0.55, 0.55), 0.35)
    if droop == 0:
        k.circle(cr, cx + r * 0.55, cy + r * 0.38, r * 0.12, (1, 0.55, 0.55), 0.35)


def phone(cr, k, cx, cy, w, h, tilt=0.0):
    shadow(cr, cx, cy + h * 0.53, w * 0.7, h * 0.05)
    cr.save(); cr.translate(cx, cy); cr.rotate(tilt)
    k.rrect(cr, -w / 2, -h / 2, w, h, w * 0.14); grad(cr, -h / 2, h / 2, PHONE, PHONE_D)
    sx, sy, sw, sh = -w / 2 + w * 0.06, -h / 2 + w * 0.06, w * 0.88, h - w * 0.12
    k.rrect(cr, sx, sy, sw, sh, w * 0.09); grad(cr, sy, sy + sh, SCREEN, SCREEN_D)
    k.rrect(cr, -w * 0.15, sy + w * 0.03, w * 0.3, w * 0.06, w * 0.03); cr.set_source_rgb(*PHONE_D); cr.fill()
    return sx, sy, sw, sh   # caller restores


def call_button(cr, k, x, y, r):
    k.circle(cr, x, y, r * 1.0, k.GREEN)
    cr.save(); cr.translate(x, y); cr.rotate(-0.6)
    cr.set_source_rgb(1, 1, 1)
    k.rrect(cr, -r * 0.5, -r * 0.16, r * 1.0, r * 0.32, r * 0.16); cr.fill()
    k.rrect(cr, -r * 0.55, -r * 0.16, r * 0.28, r * 0.5, r * 0.12); cr.fill()
    k.rrect(cr, r * 0.27, -r * 0.16, r * 0.28, r * 0.5, r * 0.12); cr.fill()
    cr.restore()


def clock(cr, k, cx, cy, r, ring=(0.95, 0.65, 0.15), hand_h=2, hand_m=5):
    shadow(cr, cx, cy + r * 1.08, r * 0.8, r * 0.12)
    cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 0.82, 0.4), (0.8, 0.5, 0.08))
    cr.arc(cx, cy, r * 0.85, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 1, 1), (0.85, 0.88, 0.94))
    for j in range(12):
        a = j * math.pi / 6
        cr.move_to(cx + math.cos(a) * r * 0.68, cy + math.sin(a) * r * 0.68); cr.line_to(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78)
    cr.set_source_rgb(*INK); cr.set_line_width(r * 0.045); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    am = hand_m / 60 * 2 * math.pi - math.pi / 2
    ah = (hand_h % 12 + hand_m / 60) / 12 * 2 * math.pi - math.pi / 2
    cr.set_line_width(r * 0.08); cr.move_to(cx, cy); cr.line_to(cx + math.cos(ah) * r * 0.42, cy + math.sin(ah) * r * 0.42); cr.stroke()
    cr.set_line_width(r * 0.055); cr.move_to(cx, cy); cr.line_to(cx + math.cos(am) * r * 0.66, cy + math.sin(am) * r * 0.66); cr.stroke()
    k.circle(cr, cx, cy, r * 0.07, k.RED)


def note(cr, k, cx, cy, w, h, rot, lines_txt, col):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    shadow(cr, 0, h * 0.55, w * 0.5, h * 0.06, 0.35)
    k.rrect(cr, -w / 2, -h / 2, w, h, 14); grad(cr, -h / 2, h / 2, PAPER, PAPER_D)
    k.rrect(cr, -w / 2, -h / 2, w, h * 0.16, 14); cr.set_source_rgb(*col); cr.fill()
    cr.rectangle(-w / 2, -h / 2 + h * 0.08, w, h * 0.08); cr.fill()
    ys = [-h * 0.12, h * 0.14, h * 0.34]
    for (t, sz, c), y in zip(lines_txt, ys):
        k.text(cr, t, 0, y, sz, c)
    cr.restore()


def arm(cr, x0, y0, ang, L, wdt, c1, c2):
    cr.save(); cr.translate(x0, y0); cr.rotate(ang)
    cr.move_to(0, -wdt / 2); cr.line_to(L, -wdt * 0.42); cr.arc(L, 0, wdt * 0.42, -math.pi / 2, math.pi / 2); cr.line_to(0, wdt / 2); cr.close_path()
    g = cairo.LinearGradient(0, -wdt / 2, 0, wdt / 2); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.set_source(g); cr.fill()
    cr.arc(L + wdt * 0.3, 0, wdt * 0.45, 0, 2 * math.pi); cr.set_source_rgb(*SKIN); cr.fill()
    cr.restore()


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.75, k.RED, 0.25)
        cols = [k.RED, k.RED, k.RED, k.GREEN]
        w = s * 0.4
        for j, L in enumerate("FAST"):
            x = cx + (j - 1.5) * w * 1.12
            y = cy - s * 0.18 + (0.0 if j % 2 == 0 else s * 0.03)
            tile(cr, k, x, y, w, L, cols[j])
        words = ["FACE", "ARMS", "SPEECH", "TIME"]
        for j, wd in enumerate(words):
            x = cx + (j - 1.5) * w * 1.12
            k.text(cr, wd, x, cy + s * 0.12, s * 0.06, k.WHITE)
        # phone with call
        pw, ph, py = s * 0.9, s * 0.2, cy + s * 0.36
        shadow(cr, cx, py + ph * 0.62, pw * 0.5, ph * 0.12, 0.4)
        k.rrect(cr, cx - pw / 2, py - ph / 2, pw, ph, ph / 2); grad(cr, py - ph / 2, py + ph / 2, (0.45, 0.95, 0.7), (0.12, 0.62, 0.4))
        call_button(cr, k, cx - pw / 2 + ph * 0.55, py, ph * 0.34)
        cr.set_source_rgb(1, 1, 1)
        k.text(cr, "CALL 999 / 911", cx + ph * 0.3, py + ph * 0.17, ph * 0.42, (1, 1, 1))
        return True
    if i == 1:
        S = s * 1.12
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.2)
        head(cr, k, cx - S * 0.02, cy - S * 0.06, S * 0.3, droop=1.0)
        # droop arrow on the viewer's right
        k.arrow(cr, cx + S * 0.38, cy - S * 0.02, cx + S * 0.38, cy + S * 0.2, k.RED, 1, 12, 30)
        tile(cr, k, cx - S * 0.45, cy - S * 0.33, S * 0.2, "F", k.RED)
        return True
    if i == 2:
        S = s * 1.12
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.2)
        hx, hy, r = cx, cy - S * 0.08, S * 0.18
        # arms behind body: left up, right drifting down
        arm(cr, hx - r * 1.05, hy + r * 1.35, -math.pi / 2 - 0.35, S * 0.36, r * 0.42, SHIRT, SHIRT_D)
        arm(cr, hx + r * 1.05, hy + r * 1.35, -math.pi / 2 + 0.95, S * 0.36, r * 0.42, SHIRT, SHIRT_D)
        # ghost of where it should be
        cr.save(); cr.set_dash([14, 12]); cr.set_line_width(6); cr.set_source_rgba(1, 1, 1, 0.45)
        cr.translate(hx + r * 1.05, hy + r * 1.35); cr.rotate(-math.pi / 2 + 0.35)
        k.rrect(cr, 0, -r * 0.21, S * 0.36 + r * 0.5, r * 0.42, r * 0.2); cr.stroke(); cr.restore()
        head(cr, k, hx, hy, r)
        # drift arrow
        cr.set_source_rgb(*k.RED); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.arc(hx + r * 1.05, hy + r * 1.35, S * 0.47, -math.pi / 2 + 0.45, -math.pi / 2 + 0.95); cr.stroke()
        a = -math.pi / 2 + 1.0
        tx, ty = hx + r * 1.05 + math.cos(a) * S * 0.47, hy + r * 1.35 + math.sin(a) * S * 0.47
        cr.move_to(tx + 18, ty - 34); cr.line_to(tx + 6, ty + 12); cr.line_to(tx - 30, ty - 14); cr.close_path(); cr.fill()
        tile(cr, k, cx - S * 0.45, cy - S * 0.33, S * 0.2, "A", k.RED)
        return True
    if i == 3:
        S = s * 1.12
        k.hotspot(cr, cx, cy, S * 0.6, k.RED, 0.2)
        head(cr, k, cx - S * 0.25, cy + S * 0.06, S * 0.22, droop=0.6)
        # speech bubble with scrambled words
        bx, by, bw, bh = cx - S * 0.05, cy - S * 0.38, S * 0.56, S * 0.3
        shadow(cr, bx + bw / 2, by + bh + 16, bw * 0.45, 12, 0.35)
        k.rrect(cr, bx, by, bw, bh, 34); cr.set_source_rgb(1, 1, 1); cr.fill()
        cr.move_to(bx + 30, by + bh - 10); cr.line_to(bx - 20, by + bh + 50); cr.line_to(bx + 80, by + bh - 10); cr.close_path(); cr.fill()
        k.text(cr, "Th skyy iz", bx + bw / 2, by + bh * 0.42, bw * 0.12, INK)
        k.text(cr, "bluuh...", bx + bw / 2, by + bh * 0.78, bw * 0.12, k.RED)
        # wavy slur lines
        cr.set_source_rgba(*k.RED, 0.9); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(3):
            y = by + bh + S * 0.12 + j * 26
            x0 = bx + bw * 0.35
            cr.move_to(x0, y)
            for q in range(6):
                cr.rel_curve_to(12, -14, 24, 14, 36, 0)
            cr.stroke()
        tile(cr, k, cx - S * 0.45, cy - S * 0.33, S * 0.2, "S", k.RED)
        return True
    if i == 4:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.6, k.GREEN, 0.18)
        sx, sy, sw, sh = phone(cr, k, cx - S * 0.12, cy, S * 0.42, S * 0.76, -0.06)
        k.text(cr, "CALLING", 0, sy + sh * 0.2, sw * 0.12, (0.4, 0.45, 0.55))
        k.text(cr, "999", 0, sy + sh * 0.42, sw * 0.3, INK)
        k.text(cr, "or 911", 0, sy + sh * 0.56, sw * 0.13, INK)
        cr.restore()
        call_button(cr, k, cx - S * 0.12 + S * 0.0, cy + S * 0.25, S * 0.07)
        # signal waves
        cr.set_source_rgb(*k.GREEN); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(3):
            cr.arc(cx + S * 0.1, cy - S * 0.2, S * (0.1 + j * 0.08), -0.7, 0.7); cr.stroke()
        # car with cross badge (don't drive)
        car_x, car_y = cx + S * 0.33, cy + S * 0.22
        shadow(cr, car_x, car_y + S * 0.08, S * 0.16, S * 0.025)
        k.rrect(cr, car_x - S * 0.15, car_y - S * 0.04, S * 0.3, S * 0.1, S * 0.03); grad(cr, car_y - S * 0.04, car_y + S * 0.06, (0.75, 0.8, 0.9), (0.45, 0.5, 0.62))
        cr.move_to(car_x - S * 0.09, car_y - S * 0.04); cr.line_to(car_x - S * 0.05, car_y - S * 0.11); cr.line_to(car_x + S * 0.07, car_y - S * 0.11); cr.line_to(car_x + S * 0.11, car_y - S * 0.04); cr.close_path()
        grad(cr, car_y - S * 0.11, car_y - S * 0.04, (0.85, 0.9, 1), (0.55, 0.62, 0.75))
        for sg in (-1, 1):
            k.circle(cr, car_x + sg * S * 0.09, car_y + S * 0.06, S * 0.035, (0.12, 0.14, 0.2))
        k.cross_badge(cr, car_x + S * 0.14, car_y - S * 0.12, 0.85)
        tile(cr, k, cx - S * 0.45, cy - S * 0.33, S * 0.2, "T", k.GREEN)
        return True
    if i == 5:
        S = s * 1.22
        items = [("BALANCE", "bal"), ("VISION", "eye"), ("NUMB SIDE", "numb"), ("HEADACHE", "head")]
        for j, (lab, kind) in enumerate(items):
            x = cx + (-1 if j % 2 == 0 else 1) * S * 0.25
            y = cy + (-1 if j < 2 else 1) * S * 0.22
            w = S * 0.44
            shadow(cr, x, y + w * 0.43, w * 0.42, w * 0.05, 0.35)
            k.rrect(cr, x - w / 2, y - w * 0.4, w, w * 0.8, 30); grad(cr, y - w * 0.4, y + w * 0.4, (0.20, 0.27, 0.42), (0.12, 0.17, 0.28))
            iy = y - w * 0.08
            if kind == "eye":
                cr.save(); cr.translate(x, iy); cr.scale(w * 0.26, w * 0.14); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
                cr.set_source_rgb(1, 1, 1); cr.fill()
                k.circle(cr, x, iy, w * 0.1, k.BLUE); k.circle(cr, x, iy, w * 0.05, INK)
                for q in range(3):  # blur strokes
                    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(6)
                    cr.move_to(x + w * 0.1, iy - w * 0.12 + q * w * 0.12); cr.line_to(x + w * 0.32, iy - w * 0.12 + q * w * 0.12); cr.stroke()
            elif kind == "bal":
                cr.set_source_rgb(*k.AMBER); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
                cr.move_to(x - w * 0.28, iy + w * 0.08); cr.line_to(x + w * 0.28, iy - w * 0.06); cr.stroke()
                cr.move_to(x, iy + w * 0.01); cr.line_to(x - w * 0.07, iy + w * 0.18); cr.line_to(x + w * 0.07, iy + w * 0.18); cr.close_path(); cr.fill()
                k.circle(cr, x - w * 0.2, iy - w * 0.02, w * 0.07, k.WHITE)
                cr.set_source_rgb(*k.AMBER); cr.set_line_width(6)
                cr.arc(x + w * 0.05, iy - w * 0.18, w * 0.1, math.pi * 1.1, math.pi * 1.9); cr.stroke()
            elif kind == "numb":
                k.circle(cr, x, iy - w * 0.13, w * 0.07, SKIN)
                k.rrect(cr, x - w * 0.12, iy - w * 0.04, w * 0.24, w * 0.24, w * 0.06); cr.set_source_rgb(*SHIRT); cr.fill()
                cr.rectangle(x, iy - w * 0.22, w * 0.15, w * 0.48); cr.set_source_rgba(*k.RED, 0.45); cr.fill()
                cr.set_source_rgb(*k.RED); cr.set_line_width(5); cr.set_dash([8, 6])
                cr.move_to(x, iy - w * 0.22); cr.line_to(x, iy + w * 0.26); cr.stroke(); cr.set_dash([])
            else:
                k.circle(cr, x, iy, w * 0.15, SKIN)
                cr.set_source_rgb(*k.RED)
                cr.move_to(x + w * 0.12, iy - w * 0.25); cr.line_to(x + w * 0.02, iy - w * 0.06); cr.line_to(x + w * 0.09, iy - w * 0.06)
                cr.line_to(x - w * 0.02, iy + w * 0.12); cr.line_to(x + w * 0.04, iy - w * 0.02); cr.line_to(x - w * 0.03, iy - w * 0.02); cr.close_path(); cr.fill()
            k.text(cr, lab, x, y + w * 0.3, w * 0.1, k.WHITE)
        return True
    if i == 6:
        S = s * 1.4
        k.hotspot(cr, cx, cy, S * 0.55, k.AMBER, 0.2)
        clock(cr, k, cx - S * 0.2, cy - S * 0.02, S * 0.26, hand_h=2, hand_m=5)
        note(cr, k, cx + S * 0.26, cy + S * 0.04, S * 0.36, S * 0.42, 0.08,
             [("FIRST SIGN", S * 0.04, (0.45, 0.48, 0.55)), ("14:05", S * 0.1, INK), ("face droop", S * 0.035, k.RED)], k.AMBER)
        return True
    if i == 7:
        S = s * 1.45
        k.hotspot(cr, cx, cy, S * 0.55, k.GREEN, 0.18)
        # small clock with "few minutes" sweep
        ccx, ccy, r = cx - S * 0.22, cy, S * 0.22
        clock(cr, k, ccx, ccy, r, hand_h=12, hand_m=10)
        cr.move_to(ccx, ccy); cr.arc(ccx, ccy, r * 0.8, -math.pi / 2, -math.pi / 2 + math.pi / 3); cr.close_path()
        cr.set_source_rgba(*k.AMBER, 0.45); cr.fill()
        k.arrow(cr, cx - S * 0.0, cy, cx + S * 0.12, cy, k.WHITE, 1, 10, 26)
        sx, sy, sw, sh = phone(cr, k, cx + S * 0.3, cy, S * 0.26, S * 0.46, 0.05)
        k.text(cr, "999", 0, sy + sh * 0.4, sw * 0.26, INK)
        k.text(cr, "911", 0, sy + sh * 0.62, sw * 0.26, INK)
        cr.restore()
        k.check_badge(cr, cx + S * 0.44, cy - S * 0.22, 1.0)
        return True
    return False
