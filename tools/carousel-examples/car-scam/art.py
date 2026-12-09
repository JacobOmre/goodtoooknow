import math, cairo

PHONE = (0.20, 0.24, 0.32)
PHONE_D = (0.09, 0.11, 0.16)
SCREEN = (0.93, 0.95, 0.99)
SCREEN_D = (0.80, 0.85, 0.93)
BUBBLE = (0.86, 0.89, 0.95)
INK = (0.16, 0.20, 0.30)
METAL = (0.88, 0.91, 0.95)
METAL_D = (0.58, 0.64, 0.72)
PAPER = (0.98, 0.97, 0.93)
PAPER_D = (0.84, 0.82, 0.76)
BOX = (0.82, 0.62, 0.40)
BOX_D = (0.58, 0.40, 0.24)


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


def phone(cr, k, cx, cy, w, h, tilt=0.0):
    """Returns screen rect (x, y, w, h) in the rotated frame; caller draws inside via the returned transform."""
    shadow(cr, cx, cy + h * 0.53, w * 0.7, h * 0.05)
    cr.save(); cr.translate(cx, cy); cr.rotate(tilt)
    k.rrect(cr, -w / 2, -h / 2, w, h, w * 0.14); grad(cr, -h / 2, h / 2, PHONE, PHONE_D)
    k.rrect(cr, -w / 2 + 4, -h / 2 + 4, w - 8, h - 8, w * 0.13); cr.set_source_rgba(1, 1, 1, 0.12); cr.set_line_width(3); cr.stroke()
    sx, sy, sw, sh = -w / 2 + w * 0.06, -h / 2 + w * 0.06, w * 0.88, h - w * 0.12
    k.rrect(cr, sx, sy, sw, sh, w * 0.09); grad(cr, sy, sy + sh, SCREEN, SCREEN_D)
    k.rrect(cr, -w * 0.15, sy + w * 0.03, w * 0.3, w * 0.06, w * 0.03); cr.set_source_rgb(*PHONE_D); cr.fill()
    return sx, sy, sw, sh   # caller must cr.restore()


def bubble(cr, k, x, y, w, h, col=BUBBLE, tail="l"):
    k.rrect(cr, x, y, w, h, min(h * 0.35, 34)); cr.set_source_rgb(*col); cr.fill()
    tx = x + 18 if tail == "l" else x + w - 18
    d = -1 if tail == "l" else 1
    cr.move_to(tx, y + h - 20); cr.line_to(tx + d * 26, y + h + 14); cr.line_to(tx - d * 26, y + h - 4); cr.close_path(); cr.fill()


def link(cr, k, x, y, w, size):
    k.text(cr, "acc-verify-now\u2026", x, y, size, (0.18, 0.45, 0.95), anchor="l")
    cr.set_source_rgb(0.18, 0.45, 0.95); cr.rectangle(x, y + size * 0.18, w, max(2, size * 0.07)); cr.fill()


def lines(cr, k, x, y, w, n, gap, col=(0.62, 0.67, 0.77), th=12):
    for j in range(n):
        ww = w * (1 - 0.28 * (j == n - 1))
        k.rrect(cr, x, y + j * gap, ww, th, th / 2); cr.set_source_rgb(*col); cr.fill()


def bank(cr, k, cx, cy, s):
    """Generic official building (columns + pediment)."""
    shadow(cr, cx, cy + s * 0.5, s * 0.6, s * 0.06)
    cr.move_to(cx - s * 0.55, cy - s * 0.22); cr.line_to(cx, cy - s * 0.5); cr.line_to(cx + s * 0.55, cy - s * 0.22); cr.close_path()
    grad(cr, cy - s * 0.5, cy - s * 0.22, METAL, METAL_D)
    k.rrect(cr, cx - s * 0.5, cy - s * 0.22, s, s * 0.08, 4); grad(cr, cy - s * 0.22, cy - s * 0.14, METAL_D, METAL_D)
    for j in range(5):
        x = cx - s * 0.4 + j * s * 0.2
        cr.rectangle(x - s * 0.055, cy - s * 0.14, s * 0.11, s * 0.52); grad(cr, x - s * 0.055, x + s * 0.055, (1, 1, 1), METAL_D, x=True)
    k.rrect(cr, cx - s * 0.58, cy + s * 0.38, s * 1.16, s * 0.1, 6); grad(cr, cy + s * 0.38, cy + s * 0.48, METAL, METAL_D)


def clock(cr, k, cx, cy, r, col):
    shadow(cr, cx, cy + r * 1.08, r * 0.8, r * 0.12)
    for sg in (-1, 1):   # bells
        cr.arc(cx + sg * r * 0.62, cy - r * 0.82, r * 0.3, math.pi, 2 * math.pi); cr.close_path(); grad(cr, cy - r * 1.1, cy - r * 0.8, (1, 0.6, 0.6), col)
    cr.arc(cx, cy, r, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 0.55, 0.55), (0.75, 0.15, 0.18))
    cr.arc(cx, cy, r * 0.84, 0, 2 * math.pi); grad(cr, cy - r, cy + r, (1, 1, 1), (0.85, 0.88, 0.94))
    for j in range(12):
        a = j * math.pi / 6
        cr.move_to(cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7); cr.line_to(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78)
    cr.set_source_rgb(*INK); cr.set_line_width(r * 0.04); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * 0.07)
    cr.move_to(cx, cy); cr.line_to(cx + r * 0.0, cy - r * 0.55); cr.stroke()
    cr.move_to(cx, cy); cr.line_to(cx + r * 0.42, cy + r * 0.12); cr.stroke()
    k.circle(cr, cx, cy, r * 0.07, k.RED)


def ticket(cr, k, cx, cy, w, h, rot, c1, c2):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    shadow(cr, 0, h * 0.62, w * 0.5, h * 0.12, 0.35)
    k.rrect(cr, -w / 2, -h / 2, w, h, 16); grad(cr, -h / 2, h / 2, c1, c2)
    for sg in (-1, 1):
        cr.arc(sg * w / 2, 0, h * 0.14, 0, 2 * math.pi); cr.set_source_rgb(*k.BG); cr.fill()
    cr.set_dash([10, 10]); cr.set_line_width(4); cr.set_source_rgba(1, 1, 1, 0.6)
    cr.move_to(w * 0.22, -h / 2 + 12); cr.line_to(w * 0.22, h / 2 - 12); cr.stroke(); cr.set_dash([])
    k.text(cr, "TICKET", -w * 0.13, h * 0.12, h * 0.26, (1, 1, 1))
    k.circle(cr, w * 0.36, 0, h * 0.11, (1, 1, 1), 0.85)
    cr.restore()


def parcel(cr, k, cx, cy, s):
    shadow(cr, cx, cy + s * 0.36, s * 0.5, s * 0.06)
    cr.move_to(cx - s * 0.4, cy - s * 0.1); cr.line_to(cx, cy + s * 0.05); cr.line_to(cx, cy + s * 0.36); cr.line_to(cx - s * 0.4, cy + s * 0.2); cr.close_path()
    grad(cr, cy - s * 0.1, cy + s * 0.36, BOX, BOX_D)
    cr.move_to(cx + s * 0.4, cy - s * 0.1); cr.line_to(cx, cy + s * 0.05); cr.line_to(cx, cy + s * 0.36); cr.line_to(cx + s * 0.4, cy + s * 0.2); cr.close_path()
    grad(cr, cy - s * 0.1, cy + s * 0.36, BOX_D, (0.45, 0.30, 0.18))
    cr.move_to(cx - s * 0.4, cy - s * 0.1); cr.line_to(cx, cy - s * 0.25); cr.line_to(cx + s * 0.4, cy - s * 0.1); cr.line_to(cx, cy + s * 0.05); cr.close_path()
    grad(cr, cy - s * 0.25, cy + s * 0.05, (0.95, 0.78, 0.55), BOX)
    cr.move_to(cx - s * 0.2, cy - s * 0.175); cr.line_to(cx + s * 0.2, cy - s * 0.025); cr.set_source_rgba(0.95, 0.9, 0.8, 0.9); cr.set_line_width(s * 0.05); cr.stroke()


def invoice(cr, k, cx, cy, w, h, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    shadow(cr, 0, h * 0.55, w * 0.5, h * 0.06, 0.35)
    k.rrect(cr, -w / 2, -h / 2, w, h, 12); grad(cr, -h / 2, h / 2, PAPER, PAPER_D)
    k.text(cr, "INVOICE", -w * 0.38, -h * 0.32, w * 0.13, INK, anchor="l")
    lines(cr, k, -w * 0.38, -h * 0.18, w * 0.76, 4, h * 0.1, th=h * 0.035)
    k.text(cr, "£489.99", w * 0.38, h * 0.38, w * 0.14, k.RED, anchor="r")
    cr.restore()


def art(cr, i, k, cx, cy, s, slide):
    if i == 0:
        k.hotspot(cr, cx, cy, s * 0.7, k.RED, 0.28)
        pw, ph = s * 0.62, s * 1.0
        sx, sy, sw, sh = phone(cr, k, cx - s * 0.06, cy + s * 0.02, pw, ph, -0.08)
        bx, by = sx + sw * 0.06, sy + sh * 0.14
        bubble(cr, k, bx, by, sw * 0.86, sh * 0.5)
        k.text(cr, "URGENT:", bx + 22, by + sh * 0.1, sw * 0.105, k.RED, anchor="l")
        k.text(cr, "Your account", bx + 22, by + sh * 0.18, sw * 0.08, INK, anchor="l")
        k.text(cr, "is locked.", bx + 22, by + sh * 0.25, sw * 0.08, INK, anchor="l")
        k.text(cr, "Verify now:", bx + 22, by + sh * 0.33, sw * 0.08, INK, anchor="l")
        link(cr, k, bx + 22, by + sh * 0.42, sw * 0.62, sw * 0.075)
        # finger about to tap
        fx, fy = sx + sw * 0.55, sy + sh * 0.85
        cr.restore()
        cr.save(); cr.translate(cx + s * 0.16, cy + s * 0.2); cr.rotate(-0.6)
        k.rrect(cr, -s * 0.06, -s * 0.12, s * 0.12, s * 0.36, s * 0.06); grad(cr, -s * 0.06, s * 0.06, (0.98, 0.82, 0.68), (0.82, 0.6, 0.48), x=True)
        k.rrect(cr, -s * 0.04, -s * 0.11, s * 0.08, s * 0.07, s * 0.03); cr.set_source_rgba(1, 1, 1, 0.55); cr.fill()
        cr.restore()
        # warning badge
        cx2, cy2 = cx + s * 0.3, cy - s * 0.42
        k.hotspot(cr, cx2, cy2, s * 0.2, k.RED, 0.6)
        cr.move_to(cx2, cy2 - s * 0.11); cr.line_to(cx2 + s * 0.12, cy2 + s * 0.09); cr.line_to(cx2 - s * 0.12, cy2 + s * 0.09); cr.close_path()
        cr.set_source_rgb(*k.RED); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_width(14); cr.stroke_preserve(); cr.fill()
        k.text(cr, "!", cx2, cy2 + s * 0.07, s * 0.14, (1, 1, 1))
    elif i == 1:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.55, k.RED, 0.2)
        bank(cr, k, cx - S * 0.12, cy + S * 0.02, S * 0.6)
        # fake badge: a mask-like question tag
        bx, by = cx + S * 0.3, cy - S * 0.22
        bubble(cr, k, bx - S * 0.15, by - S * 0.09, S * 0.3, S * 0.16, (1, 1, 1), "l")
        k.text(cr, "DETAILS?", bx, by + S * 0.02, S * 0.05, k.RED)
        k.cross_badge(cr, cx + S * 0.33, cy + S * 0.2, 0.8)
    elif i == 2:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.5, k.RED, 0.25)
        clock(cr, k, cx - S * 0.14, cy + S * 0.02, S * 0.27, k.RED)
        # shake lines
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(*k.RED, 0.9); cr.set_line_width(10)
        for sg in (-1, 1):
            for j in range(2):
                r = S * (0.36 + j * 0.06)
                a0 = (-0.4 if sg > 0 else math.pi - 0.4)
                cr.arc(cx - S * 0.14, cy + S * 0.02, r, a0, a0 + 0.8); cr.stroke()
        k.rrect(cr, cx + S * 0.12, cy - S * 0.36, S * 0.36, S * 0.14, S * 0.07); grad(cr, cy - S * 0.36, cy - S * 0.22, (1, 0.45, 0.45), (0.8, 0.15, 0.2))
        k.text(cr, "24 HRS", cx + S * 0.3, cy - S * 0.265, S * 0.065, (1, 1, 1))
    elif i == 3:
        S = s * 1.3
        # two bubbles: fear vs hope
        for j, (dx, dy, col, word, sub) in enumerate(((-0.2, -0.18, k.RED, "LOCKED!", "Your account"), (0.16, 0.16, k.GREEN, "YOU WON!", "Claim your prize"))):
            bx, by, bw, bh = cx + dx * S - S * 0.27, cy + dy * S - S * 0.12, S * 0.54, S * 0.24
            shadow(cr, bx + bw / 2, by + bh + 14, bw * 0.45, 12, 0.35)
            bubble(cr, k, bx, by, bw, bh, (1, 1, 1), "l" if j == 0 else "r")
            k.rrect(cr, bx, by, 14, bh, 7); cr.set_source_rgb(*col); cr.fill()
            k.text(cr, word, bx + bw / 2 + 6, by + bh * 0.46, S * 0.075, col)
            k.text(cr, sub, bx + bw / 2 + 6, by + bh * 0.78, S * 0.045, INK)
        # pulse emoji-like faces (generic circles)
        k.circle(cr, cx + S * 0.36, cy - S * 0.3, S * 0.07, k.AMBER)
        k.text(cr, "!", cx + S * 0.36, cy - S * 0.27, S * 0.09, k.BG)
        k.circle(cr, cx - S * 0.38, cy + S * 0.28, S * 0.07, k.AMBER)
        k.text(cr, "?", cx - S * 0.38, cy + S * 0.31, S * 0.09, k.BG)
    elif i == 4:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.5, k.AMBER, 0.22)
        ticket(cr, k, cx - S * 0.05, cy - S * 0.1, S * 0.62, S * 0.24, -0.15, (0.55, 0.45, 1.0), (0.35, 0.25, 0.8))
        ticket(cr, k, cx + S * 0.04, cy + S * 0.1, S * 0.62, S * 0.24, 0.08, (1.0, 0.75, 0.3), (0.9, 0.5, 0.1))
        k.rrect(cr, cx + S * 0.1, cy - S * 0.42, S * 0.38, S * 0.13, S * 0.065); grad(cr, cy - S * 0.42, cy - S * 0.29, (1, 0.45, 0.45), (0.8, 0.15, 0.2))
        k.text(cr, "ONLY 2 LEFT", cx + S * 0.29, cy - S * 0.335, S * 0.05, (1, 1, 1))
    elif i == 5:
        S = s * 1.3
        parcel(cr, k, cx - S * 0.2, cy + S * 0.06, S * 0.55)
        invoice(cr, k, cx + S * 0.2, cy - S * 0.02, S * 0.36, S * 0.48, 0.1)
        k.circle(cr, cx - S * 0.2, cy - S * 0.3, S * 0.1, k.AMBER)
        k.text(cr, "?", cx - S * 0.2, cy - S * 0.255, S * 0.13, k.BG)
    elif i == 6:
        S = s * 1.55
        # left: link crossed; right: phone with official site + check
        k.rrect(cr, cx - S * 0.52, cy - S * 0.08, S * 0.46, S * 0.16, S * 0.08); cr.set_source_rgb(1, 1, 1); cr.fill()
        link(cr, k, cx - S * 0.48, cy + S * 0.02, S * 0.36, S * 0.042)
        k.cross_badge(cr, cx - S * 0.28, cy - S * 0.2, 0.75)
        k.arrow(cr, cx - S * 0.02, cy, cx + S * 0.1, cy, k.AMBER, 1, 12, 26)
        sx, sy, sw, sh = phone(cr, k, cx + S * 0.3, cy, S * 0.28, S * 0.52)
        lines(cr, k, sx + sw * 0.12, sy + sh * 0.2, sw * 0.76, 3, sh * 0.1, th=sh * 0.04)
        k.rrect(cr, sx + sw * 0.12, sy + sh * 0.56, sw * 0.76, sh * 0.14, sh * 0.07); cr.set_source_rgb(*k.GREEN); cr.fill()
        k.text(cr, "CALL", sx + sw / 2, sy + sh * 0.655, sw * 0.16, k.BG)
        cr.restore()
        k.check_badge(cr, cx + S * 0.44, cy + S * 0.22, 0.75)
    elif i == 7:
        S = s * 1.3
        k.hotspot(cr, cx, cy, S * 0.5, k.GREEN, 0.22)
        sx, sy, sw, sh = phone(cr, k, cx - S * 0.12, cy, S * 0.38, S * 0.68, -0.05)
        k.text(cr, "To:", sx + sw * 0.1, sy + sh * 0.14, sw * 0.1, INK, anchor="l")
        k.rrect(cr, sx + sw * 0.08, sy + sh * 0.18, sw * 0.84, sh * 0.15, 16); cr.set_source_rgb(1, 1, 1); cr.fill()
        k.fit_text(cr, "7726", sx + sw / 2, sy + sh * 0.295, sw * 0.26, maxw=sw * 0.75, color=(0.1, 0.55, 0.35))
        bubble(cr, k, sx + sw * 0.1, sy + sh * 0.45, sw * 0.8, sh * 0.26, BUBBLE, "r")
        lines(cr, k, sx + sw * 0.18, sy + sh * 0.5, sw * 0.6, 3, sh * 0.06, th=sh * 0.025)
        cr.restore()
        # forward arrow
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*k.GREEN); cr.set_line_width(S * 0.045)
        ax, ay = cx + S * 0.3, cy - S * 0.02
        cr.arc(ax, ay + S * 0.12, S * 0.14, math.pi * 1.0, math.pi * 1.5); cr.line_to(ax + S * 0.16, ay - S * 0.02); cr.stroke()
        cr.move_to(ax + S * 0.1, ay - S * 0.09); cr.line_to(ax + S * 0.17, ay - S * 0.02); cr.line_to(ax + S * 0.1, ay + S * 0.05); cr.stroke()
        k.check_badge(cr, cx + S * 0.33, cy + S * 0.24, 0.7)
    else:
        return False
