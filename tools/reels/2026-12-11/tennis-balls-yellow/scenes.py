import math, cairo, random, sys
sys.path.insert(0, "/home/claude/work")
from common import title, pill, burst, panel, glow_disc, send_cta

YEL = ((0.92, 1.0, 0.35), (0.62, 0.78, 0.05))
WHT = ((1, 1, 1), (0.75, 0.77, 0.80))
BLK = ((0.35, 0.36, 0.40), (0.08, 0.08, 0.10))
GRASS = ((0.30, 0.62, 0.30), (0.16, 0.42, 0.18))

def ball(k, cr, x, y, r, col=YEL, a=1.0, rot=0.0):
    if r <= 1: return
    glow_disc(k, cr, x, y, r, col[0], col[1])
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.arc(-r * 1.35, 0, r * 0.95, -0.9, 0.9); cr.set_source_rgba(1, 1, 1, 0.85 * a); cr.set_line_width(max(2, r * 0.07)); cr.stroke()
    cr.arc(r * 1.35, 0, r * 0.95, math.pi - 0.9, math.pi + 0.9); cr.stroke()
    cr.restore()

def court(k, cr, x, y, w, h, colour=1.0, t=0.0):
    """Perspective grass court inside a rect; colour 0 = greyscale."""
    c0 = tuple(k.lerp(g, c, colour) for g, c in zip((0.42, 0.44, 0.46), GRASS[0]))
    c1 = tuple(k.lerp(g, c, colour) for g, c in zip((0.26, 0.27, 0.29), GRASS[1]))
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c0)
    cr.rectangle(x, y, w, h); cr.set_source(g); cr.fill()
    # stripes
    for j in range(6):
        cr.rectangle(x, y + h * j / 6, w, h / 12); cr.set_source_rgba(1, 1, 1, 0.05); cr.fill()
    cx = x + w / 2; top = y + h * 0.12; bot = y + h * 0.95
    cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(max(3, w / 160))
    cr.move_to(cx - w * 0.22, top); cr.line_to(cx + w * 0.22, top); cr.line_to(cx + w * 0.42, bot); cr.line_to(cx - w * 0.42, bot); cr.close_path(); cr.stroke()
    cr.move_to(cx, top + (bot - top) * 0.2); cr.line_to(cx, bot - (bot - top) * 0.2); cr.stroke()
    # net
    ny = top + (bot - top) * 0.45
    cr.move_to(cx - w * 0.36, ny); cr.line_to(cx + w * 0.36, ny); cr.set_line_width(max(4, w / 90)); cr.stroke()

def tv(k, cr, x, y, w, h):
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, 0.55, 0.36, 0.20); g.add_color_stop_rgb(1, 0.33, 0.20, 0.10)
    k.rrect(cr, x, y, w, h, 46); cr.set_source(g); cr.fill()
    # antenna
    cr.set_source_rgb(0.7, 0.72, 0.76); cr.set_line_width(8)
    cr.move_to(x + w / 2, y); cr.line_to(x + w / 2 - 90, y - 55); cr.move_to(x + w / 2, y); cr.line_to(x + w / 2 + 85, y - 60); cr.stroke()
    # knobs
    for j in range(2): k.circle(cr, x + w - 70, y + 120 + j * 110, 30, (0.85, 0.75, 0.55))
    return x + 40, y + 40, w - 170, h - 80     # screen rect

def screen(k, cr, sx, sy, sw, sh, colour, t, bx, by, br, bcol, trail=0.0):
    cr.save(); k.rrect(cr, sx, sy, sw, sh, 34); cr.clip()
    court(k, cr, sx, sy, sw, sh, colour, t)
    if trail > 0:
        for j in range(6):
            ball(k, cr, bx - (j + 1) * br * 0.9, by + (j + 1) * br * 0.35, br * (1 - j * 0.12), bcol, 0.3 * trail)
    ball(k, cr, bx, by, br, bcol)
    # scanlines + glass
    for j in range(0, int(sh), 8):
        cr.rectangle(sx, sy + j, sw, 3); cr.set_source_rgba(0, 0, 0, 0.08); cr.fill()
    g = cairo.LinearGradient(sx, sy, sx + sw, sy + sh); g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(0.5, 1, 1, 1, 0)
    cr.rectangle(sx, sy, sw, sh); cr.set_source(g); cr.fill()
    cr.restore()

def mix(a, b, p):
    return (tuple(k_lerp(x, y, p) for x, y in zip(a[0], b[0])), tuple(k_lerp(x, y, p) for x, y in zip(a[1], b[1])))

def k_lerp(a, b, x): return a + (b - a) * x

def draw(cr, t, i, lt, k):
    W = k.W
    if i in (0, 9):
        sx, sy, sw, sh = tv(k, cr, 50, 620, 980, 680)
        col = k.eo(k.prog(lt, 0.4, 0.75)) if i == 0 else 1
        bx = 300 + ((t * 160) % 520); by = 960 - 120 * abs(math.sin(t * 2.2))
        screen(k, cr, sx, sy, sw, sh, col, t, bx, by, 46 + 20 * col, mix(WHT, YEL, col), trail=col)
        if i == 0:
            burst(k, cr, bx, by, k.prog(lt, 0.45, 1.05), k.AMBER, 480)
            title(k, cr, "TENNIS BALLS ARE YELLOW", "BECAUSE OF COLOUR TV", k.AMBER, 9, 430, 120)
        else:
            title(k, cr, "SEND THIS TO WHOEVER", "NEVER MISSES A FINAL", k.AMBER, 9, 430, 120)
            send_cta(k, cr, lt, 940, 1250)
    elif i == 1:
        title(k, cr, "UNTIL 1972:", "WHITE OR BLACK", k.WHITE, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip(); court(k, cr, 40, 1060, 1000, 260, 0.0); cr.restore()
        p1 = k.pop(lt - 0.1, 0.35); p2 = k.pop(lt - 1.6, 0.35)
        ball(k, cr, 300, 900 + 8 * math.sin(t * 3), 190 * max(0, p1), WHT, rot=t * 0.5)
        ball(k, cr, 780, 900 + 8 * math.sin(t * 3 + 1), 190 * max(0, p2), BLK, rot=-t * 0.5)
        pill(k, cr, "1972", 540, 680, k.AMBER, 60, k.pop(lt - 0.4, 0.3))
    elif i in (2, 3):
        if i == 2:
            title(k, cr, "TENNIS BOOMED", "ON COLOUR TV", k.GREEN, lt, 430)
            sx, sy, sw, sh = tv(k, cr, 50, 660, 600, 520)
            screen(k, cr, sx, sy, sw, sh, 1.0, t, sx + sw * (0.3 + 0.4 * ((t * 0.5) % 1)), sy + sh * 0.5, 22, WHT)
            # rising audience chart
            p = k.eo(k.prog(lt, 0.2, 1.6))
            for j in range(4):
                hgt = 90 + j * 90 * p
                k.rrect(cr, 700 + j * 80, 1260 - hgt, 60, hgt, 12); cr.set_source_rgb(*k.GREEN); cr.fill()
            k.arrow(cr, 700, 1150, 700 + 300 * p, 1150 - 380 * p, k.AMBER, 1, 14, 34)
            pill(k, cr, "VIEWERS", 840, 1300, k.GREEN, 44, k.pop(lt - 0.6, 0.3))
        else:
            title(k, cr, "ON SCREEN, A WHITE BALL", "COULD VANISH", k.RED, lt, 430)
            panel(k, cr, 40, 600, 1000, 720)
            cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip()
            court(k, cr, 40, 600, 1000, 720, 1.0, t)
            fade = k.prog(lt, 0.3, 1.6)
            stain = ((k_lerp(1, 0.62, fade), k_lerp(1, 0.80, fade), k_lerp(1, 0.55, fade)), (k_lerp(0.75, 0.30, fade), k_lerp(0.77, 0.55, fade), k_lerp(0.80, 0.30, fade)))
            ball(k, cr, 540 + 140 * math.sin(t * 1.5), 980, 80, stain, 1 - fade)
            cr.restore()
            pill(k, cr, "WHERE'S THE BALL?", 540, 1250, k.RED, 50, k.pop(lt - 1.2, 0.3), dark_text=False)
    elif i == 4:
        title(k, cr, "YELLOW WAS", "EASIER TO SEE", k.GREEN, lt, 430)
        for n in range(2):
            x0 = 40 + n * 510
            panel(k, cr, x0, 600, 490, 720)
            cr.save(); k.rrect(cr, x0, 600, 490, 720, 36); cr.clip(); court(k, cr, x0, 600, 490, 720, 1.0); cr.restore()
            ball(k, cr, x0 + 245, 900, 110, WHT if n == 0 else YEL, rot=t)
            p = k.eo(k.prog(lt, 0.3 + 0.3 * n, 1.3 + 0.3 * n)) * (0.35 if n == 0 else 0.95)
            k.rrect(cr, x0 + 50, 1110, 390, 44, 22); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
            k.rrect(cr, x0 + 50, 1110, 390 * p, 44, 22); cr.set_source_rgb(*(k.RED if n == 0 else k.GREEN)); cr.fill()
            pill(k, cr, "WHITE" if n == 0 else "YELLOW", x0 + 245, 690, k.WHITE if n == 0 else k.AMBER, 48, k.pop(lt - 0.1 - 0.3 * n, 0.3))
            pill(k, cr, "HARD" if n == 0 else "EASY", x0 + 245, 1235, k.RED if n == 0 else k.GREEN, 46, k.pop(lt - 1.0 - 0.3 * n, 0.3), dark_text=(n == 1))
    elif i == 5:
        title(k, cr, "1972: THE RULES", "BRING IN YELLOW", k.AMBER, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        # open rule book
        op = k.eo(k.prog(lt, 0.1, 0.6))
        for side in (-1, 1):
            cr.save(); cr.translate(540, 1240); cr.scale(side * (0.3 + 0.7 * op) if side == 1 else -1, 1)
            cr.move_to(0, 0); cr.curve_to(150, -30, 300, -20, 430, 0); cr.line_to(430, -560); cr.curve_to(300, -580, 150, -590, 0, -560); cr.close_path()
            cr.set_source_rgb(0.97, 0.96, 0.92); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(4); cr.stroke()
            for j in range(6):
                cr.rectangle(50, -500 + j * 70, 320 if j % 3 else 220, 16); cr.set_source_rgba(0.3, 0.35, 0.45, 0.5); cr.fill()
            cr.restore()
        k.text(cr, "RULES", 330, 760, 58, k.BG)
        ball(k, cr, 760, 960, 150 * max(0, k.pop(lt - 0.6, 0.35)), YEL, rot=t)
        burst(k, cr, 760, 960, k.prog(lt, 0.6, 1.2), k.AMBER, 360)
        pill(k, cr, "1972", 760, 1170, k.AMBER, 56, k.pop(lt - 0.9, 0.3))
    elif i in (6, 7):
        title(k, cr, "WIMBLEDON STUCK", "WITH WHITE..." if i == 6 else "UNTIL 1986", k.WHITE if i == 6 else k.AMBER, lt if i == 6 else 9, 430)
        panel(k, cr, 40, 600, 1000, 720)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip()
        court(k, cr, 40, 600, 1000, 720, 1.0, t)
        # calendar year counter
        if i == 6:
            yr = 1972 + int(k.prog(lt, 0.2, 1.8) * 13.99)
            ball(k, cr, 540, 1050, 95, WHT, rot=t)
        else:
            yr = 1986
            sw = k.eo(k.prog(lt, 0.15, 0.45))
            ball(k, cr, 540, 1050, 95 + 25 * k.pop(lt - 0.15, 0.3), mix(WHT, YEL, sw), rot=t)
            burst(k, cr, 540, 1050, k.prog(lt, 0.2, 0.8), k.AMBER, 420)
        cr.restore()
        k.rrect(cr, 330, 640, 420, 230, 30); cr.set_source_rgb(0.97, 0.97, 1.0); cr.fill()
        k.rrect(cr, 330, 640, 420, 70, 30); cr.set_source_rgb(*k.RED); cr.fill()
        k.text(cr, str(yr), 540, 845, 120, k.BG)
    elif i == 8:
        title(k, cr, "ALL SO YOU CAN", "FOLLOW THE BALL", k.GREEN, lt, 430)
        panel(k, cr, 40, 600, 1000, 720, (0.30, 0.22, 0.30), (0.18, 0.12, 0.18))
        sx, sy, sw, sh = tv(k, cr, 170, 640, 740, 460)
        bx = sx + 60 + ((t * 200) % (sw - 120)); by = sy + sh * 0.55 - 80 * abs(math.sin(t * 3))
        screen(k, cr, sx, sy, sw, sh, 1.0, t, bx, by, 34, YEL, trail=1.0)
        # sofa
        k.rrect(cr, 120, 1150, 840, 160, 50); cr.set_source_rgb(0.55, 0.25, 0.30); cr.fill()
        k.rrect(cr, 160, 1110, 760, 90, 40); cr.set_source_rgb(0.68, 0.32, 0.38); cr.fill()
        k.check_badge(cr, 900, 700, k.pop(lt - 0.8, 0.3))
