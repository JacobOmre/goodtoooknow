import math, cairo, random, sys
sys.path.insert(0, "/home/claude/work")
from common import title, pill, burst, panel, glow_disc, send_cta

RAW = ((1.0, 0.86, 0.80), (0.86, 0.62, 0.55))
ROAST = ((0.95, 0.62, 0.30), (0.62, 0.32, 0.12))
ICE = (0.70, 0.88, 1.0)

def turkey(k, cr, x, y, s=1.0, frost=1.0, roast=False, warm=0.0):
    c = ROAST if roast else RAW
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    k.hotspot(cr, 0, 150, 380, (0, 0, 0), 0.0)
    # drumsticks
    for sx in (-1, 1):
        cr.save(); cr.translate(sx * 230, -40); cr.rotate(sx * -0.5)
        k.blob(cr, 0, 0, 90, 120, c[0], c[1])
        k.rrect(cr, -18, -190, 36, 110, 18); cr.set_source_rgb(0.98, 0.95, 0.88); cr.fill()
        k.circle(cr, -16, -190, 20, (0.98, 0.95, 0.88)); k.circle(cr, 16, -190, 20, (0.98, 0.95, 0.88))
        cr.restore()
    k.blob(cr, 0, 40, 330, 190, c[0], c[1])
    k.blob(cr, -60, -10, 160, 90, tuple(min(1, v * 1.05) for v in c[0]), c[0], 0.6)
    if warm > 0:
        cr.save(); cr.translate(0, 40); cr.scale(330, 190); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*k.RED, 0.35 * warm); cr.fill()
    if frost > 0:
        rnd = random.Random(2)
        for j in range(60):
            a = rnd.uniform(0, 6.28); d = rnd.uniform(0, 1)
            fx, fy = math.cos(a) * 310 * d, 40 + math.sin(a) * 175 * d
            k.circle(cr, fx, fy, rnd.uniform(3, 9), (1, 1, 1), 0.7 * frost)
        cr.save(); cr.translate(0, 40); cr.scale(330, 190); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*ICE, 0.30 * frost); cr.fill()
    cr.restore()

def counter_top(k, cr, t, y=1120):
    g = cairo.LinearGradient(0, y, 0, y + 60); g.add_color_stop_rgb(0, 0.82, 0.80, 0.76); g.add_color_stop_rgb(1, 0.60, 0.58, 0.55)
    k.rrect(cr, 20, y, 1040, 60, 14); cr.set_source(g); cr.fill()
    g = cairo.LinearGradient(0, y + 60, 0, 1330); g.add_color_stop_rgb(0, 0.42, 0.30, 0.22); g.add_color_stop_rgb(1, 0.26, 0.18, 0.13)
    cr.rectangle(40, y + 60, 1000, 1330 - y - 60); cr.set_source(g); cr.fill()
    for xx in (290, 540, 790):
        cr.move_to(xx, y + 60); cr.line_to(xx, 1330); cr.set_source_rgba(0, 0, 0, 0.3); cr.set_line_width(4); cr.stroke()
        k.rrect(cr, xx - 150, y + 100, 60, 14, 7); cr.set_source_rgb(0.75, 0.75, 0.78); cr.fill()

def tray(k, cr, x, y, w=820):
    k.rrect(cr, x - w / 2, y - 20, w, 40, 20); cr.set_source_rgb(0.75, 0.78, 0.84); cr.fill()

def fridge(k, cr, x, y, w, h, openp, t):
    g = cairo.LinearGradient(x, 0, x + w, 0); g.add_color_stop_rgb(0, 0.88, 0.91, 0.95); g.add_color_stop_rgb(1, 0.66, 0.71, 0.78)
    k.rrect(cr, x, y, w, h, 34); cr.set_source(g); cr.fill()
    # interior
    k.rrect(cr, x + 26, y + 26, w - 52, h - 52, 20); cr.set_source_rgb(0.80, 0.92, 1.0); cr.fill()
    k.hotspot(cr, x + w / 2, y + 120, w * 0.6, (1, 1, 1), 0.5)
    for f in (0.34, 0.62):
        cr.rectangle(x + 26, y + h * f, w - 52, 10); cr.set_source_rgba(0.5, 0.65, 0.8, 0.8); cr.fill()
    # door swinging open (perspective squeeze)
    dw = w * (1 - 0.85 * openp)
    k.rrect(cr, x, y, dw, h, 30); cr.set_source(g); cr.fill()
    k.rrect(cr, x + dw - 50, y + h * 0.35, 16, 160, 8); cr.set_source_rgb(0.55, 0.58, 0.64); cr.fill()

def bug(k, cr, x, y, r, col=(0.55, 0.85, 0.35), t=0, seed=0):
    k.blob(cr, x, y, r * 1.4, r, tuple(min(1, c * 1.2) for c in col), tuple(c * 0.6 for c in col))
    cr.set_source_rgba(*col, 0.9); cr.set_line_width(3)
    for j in range(6):
        a = j * 1.05 + math.sin(t * 6 + seed + j) * 0.2
        cr.move_to(x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 0.9); cr.line_to(x + math.cos(a) * r * 1.8, y + math.sin(a) * r * 1.3)
    cr.stroke()


def draw(cr, t, i, lt, k):
    W = k.W
    if i in (0, 9):
        counter_top(k, cr, t)
        tray(k, cr, 540, 1105)
        bad = k.eo(k.prog(lt, 0.4, 0.75)) if i == 0 else 1
        k.hotspot(cr, 540, 900, 620, k.RED, 0.55 * bad)
        for j in range(5):
            hx = 330 + j * 105; hy = 700 - ((t * 140 + j * 50) % 160)
            cr.move_to(hx, hy + 120)
            cr.curve_to(hx + 25, hy + 80, hx - 25, hy + 40, hx, hy)
            cr.set_source_rgba(*k.RED, 0.85 * bad); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        turkey(k, cr, 540, 930 + 6 * math.sin(t * 2), 1.15, frost=1 - 0.6 * bad, warm=bad)
        if i == 0:
            burst(k, cr, 540, 930, k.prog(lt, 0.4, 1.05), k.RED, 560)
            # drip puddle grows
            if bad > 0.01: k.blob(cr, 540, 1135, 320 * bad, 22 * bad, (0.6, 0.8, 1.0), (0.35, 0.55, 0.85), 0.7)
            k.cross_badge(cr, 860, 760, k.pop(lt - 0.45, 0.3) * 1.3)
            pill(k, cr, "COUNTER", 270, 1230, k.RED, 50, k.pop(lt - 1.6, 0.3))
            title(k, cr, "STOP THAWING YOUR TURKEY", "ON THE COUNTER", k.RED, 9, 430)
        else:
            # festive: string lights across the top
            for j in range(9):
                xx = 100 + j * 110; yy = 640 + 30 * math.sin(j * 0.9)
                k.hotspot(cr, xx, yy, 40, (k.AMBER, k.RED, k.GREEN)[j % 3], 0.6 + 0.4 * math.sin(t * 5 + j))
                k.circle(cr, xx, yy, 14, (k.AMBER, k.RED, k.GREEN)[j % 3])
            k.cross_badge(cr, 860, 780, 1.0)
            title(k, cr, "SEND THIS TO WHOEVER'S COOKING", "CHRISTMAS DINNER", k.GREEN, 9, 430)
            send_cta(k, cr, lt, 900, 1235)
    elif i == 1:
        title(k, cr, "OUTSIDE WARMS,", "MIDDLE STAYS FROZEN", k.BLUE, lt, 430, 110)
        panel(k, cr, 40, 600, 1000, 720)
        # cut-away: concentric layers
        p = k.eo(k.prog(lt, 0.1, 1.2))
        cx, cy = 540, 960
        for rx, ry, col in ((440, 280, (0.95, 0.45, 0.35)), (360, 225, (0.95, 0.70, 0.60)), (250, 160, (0.75, 0.88, 1.0)), (170, 110, (0.60, 0.80, 1.0))):
            cr.save(); cr.translate(cx, cy); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(*col); cr.fill()
        # heat waves on outside
        for j in range(10):
            a = j * 0.628 + t * 0.4
            x0, y0 = cx + math.cos(a) * 470, cy + math.sin(a) * 305
            k.hotspot(cr, x0, y0, 60, k.RED, 0.5 * p)
        # snowflake core
        cr.save(); cr.translate(cx, cy); cr.rotate(t * 0.4)
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(6):
            a = j * math.pi / 3; cr.move_to(0, 0); cr.line_to(math.cos(a) * 70, math.sin(a) * 70)
        cr.stroke(); cr.restore()
        pill(k, cr, "WARM OUTSIDE", 300, 690, k.RED, 46, k.pop(lt - 0.5, 0.3))
        pill(k, cr, "FROZEN MIDDLE", 760, 1260, k.BLUE, 46, k.pop(lt - 1.3, 0.3))
    elif i == 2:
        title(k, cr, "4–60°C:", "BACTERIA MULTIPLY", k.RED, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        # big thermometer bar
        x0, x1, y = 110, 970, 760
        k.rrect(cr, x0, y - 40, x1 - x0, 80, 40); cr.set_source_rgb(0.85, 0.88, 0.93); cr.fill()
        a = x0 + (x1 - x0) * 0.18; b = x0 + (x1 - x0) * 0.78
        p = k.eo(k.prog(lt, 0.2, 0.8))
        k.rrect(cr, a, y - 30, (b - a) * p, 60, 30); cr.set_source_rgb(*k.RED); cr.fill()
        k.rrect(cr, x0 + 10, y - 30, a - x0 - 10, 60, 30); cr.set_source_rgb(*k.BLUE); cr.fill()
        pill(k, cr, "4°C", a, y + 90, k.BLUE, 50, k.pop(lt - 0.3, 0.3))
        pill(k, cr, "60°C", b, y + 90, k.AMBER, 50, k.pop(lt - 0.6, 0.3))
        pill(k, cr, "DANGER ZONE", (a + b) / 2, y - 95, k.RED, 46, k.pop(lt - 0.8, 0.3), dark_text=False)
        # multiplying bacteria
        n = min(32, 2 ** int(1 + k.prog(lt, 0.9, 3.4) * 5))
        rnd = random.Random(8)
        for j in range(n):
            bx = rnd.uniform(130, 950); by = rnd.uniform(960, 1260)
            bug(k, cr, bx + 6 * math.sin(t * 3 + j), by, 24, t=t, seed=j)
        pill(k, cr, f"×{n}", 900, 900, k.GREEN, 56, k.pop(lt - 1.0, 0.3))
    elif i == 3:
        title(k, cr, "SOME MAKE TOXINS THAT", "COOKING MAY NOT DESTROY", k.RED, lt, 430, 120)
        panel(k, cr, 40, 600, 1000, 720)
        # pan on flame with bacteria-made toxin specks that survive the heat
        cx, cy = 540, 1060
        for j in range(9):
            fx = 300 + j * 60; fh = 80 + 40 * math.sin(t * 9 + j)
            k.hotspot(cr, fx, 1230, fh, (1.0, 0.5, 0.1), 0.8)
        k.rrect(cr, 180, 1080, 720, 70, 30); cr.set_source_rgb(0.25, 0.27, 0.32); cr.fill()
        k.rrect(cr, 880, 1095, 200, 34, 17); cr.set_source_rgb(0.15, 0.15, 0.18); cr.fill()
        rnd = random.Random(3)
        for j in range(5):
            bx = 260 + j * 130; by = 860 + 40 * math.sin(j)
            bug(k, cr, bx, by, 34, t=t, seed=j)
            for q in range(4):
                ang = rnd.uniform(0, 6.28); d = 60 + 120 * k.prog(lt, 0.2 + 0.1 * j, 1.6)
                k.circle(cr, bx + math.cos(ang) * d * 0.5, by + 40 + abs(math.sin(ang)) * d, 12, (0.75, 0.35, 0.95), 0.95)
        pill(k, cr, "TOXINS", 270, 700, (0.75, 0.35, 0.95), 50, k.pop(lt - 0.4, 0.3), dark_text=False)
        pill(k, cr, "SURVIVE HEAT", 760, 700, k.RED, 50, k.pop(lt - 1.6, 0.3), dark_text=False)
    elif i == 4:
        title(k, cr, "THAW IT IN", "THE FRIDGE", k.GREEN, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        fridge(k, cr, 210, 620, 660, 690, k.eo(k.prog(lt, 0.1, 0.6)), t)
        sp = k.pop(lt - 0.35, 0.35)
        if sp > 0: turkey(k, cr, 540, 1000, 0.62 * sp, frost=1.0)
        k.check_badge(cr, 860, 700, k.pop(lt - 1.3, 0.3))
    elif i == 5:
        title(k, cr, "ABOUT 1 DAY", "PER 2 KG", k.AMBER, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        # calendar pages flipping
        k.rrect(cr, 100, 660, 400, 440, 30); cr.set_source_rgb(0.96, 0.96, 0.98); cr.fill()
        k.rrect(cr, 100, 660, 400, 110, 30); cr.set_source_rgb(*k.RED); cr.fill()
        k.text(cr, "DAY", 300, 740, 60, k.WHITE)
        d = 1 + int(k.prog(lt, 0.3, 2.0) * 2.99)
        k.text(cr, str(d), 300, 1010, 220, k.BG)
        # scale with weight blocks
        k.rrect(cr, 580, 1040, 400, 60, 20); cr.set_source_rgb(0.75, 0.78, 0.84); cr.fill()
        k.rrect(cr, 640, 1100, 280, 110, 20); cr.set_source_rgb(0.55, 0.58, 0.64); cr.fill()
        k.rrect(cr, 700, 1130, 160, 60, 12); cr.set_source_rgb(0.15, 0.2, 0.25); cr.fill()
        kg = 2 * d
        k.text(cr, f"{kg} KG", 780, 1178, 44, k.GREEN)
        turkey(k, cr, 780, 950, 0.38 + 0.04 * d, frost=0.6)
        pill(k, cr, "1 DAY = 2 KG", 540, 1260, k.AMBER, 50, k.pop(lt - 0.5, 0.3))
    elif i in (6, 7):
        title(k, cr, "IN A RUSH?" if i == 6 else "CHANGE THE WATER", "COLD WATER" if i == 6 else "EVERY 30 MIN", k.BLUE if i == 6 else k.AMBER, lt if i == 6 else 9, 430)
        panel(k, cr, 40, 600, 1000, 720)
        # sink basin
        k.rrect(cr, 90, 760, 900, 520, 50); cr.set_source_rgb(0.72, 0.76, 0.82); cr.fill()
        k.rrect(cr, 120, 790, 840, 460, 40); cr.set_source_rgb(0.45, 0.50, 0.58); cr.fill()
        fill = k.eo(k.prog(lt, 0.0, 0.8)) if i == 6 else 1
        wy = 1240 - 380 * fill
        cr.save(); k.rrect(cr, 120, 790, 840, 460, 40); cr.clip()
        g = cairo.LinearGradient(0, wy, 0, 1250); g.add_color_stop_rgba(0, 0.45, 0.75, 1.0, 0.85); g.add_color_stop_rgba(1, 0.20, 0.45, 0.85, 0.95)
        cr.move_to(120, wy)
        for j in range(21): cr.line_to(120 + j * 42, wy + 10 * math.sin(t * 4 + j * 0.8))
        cr.line_to(960, 1260); cr.line_to(120, 1260); cr.close_path(); cr.set_source(g); cr.fill()
        sink = k.eo(k.prog(lt, 0.6, 1.4)) if i == 6 else 1
        # wrapped bird (bag outline)
        ty = k.lerp(700, 1060, sink)
        turkey(k, cr, 540, ty, 0.6, frost=0.8)
        cr.save(); cr.translate(540, ty + 20); cr.scale(250, 150); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1, 1, 1, 0.25); cr.fill()
        for j in range(8):
            bx = 200 + j * 90; by = 1230 - ((t * 120 + j * 70) % 380)
            if by > wy: k.circle(cr, bx, by, 9, (1, 1, 1), 0.6)
        cr.restore()
        # tap
        k.rrect(cr, 760, 640, 40, 140, 16); cr.set_source_rgb(0.8, 0.82, 0.86); cr.fill()
        k.rrect(cr, 680, 640, 120, 40, 18); cr.fill()
        if i == 6:
            pill(k, cr, "KEEP IT WRAPPED", 300, 700, k.BLUE, 46, k.pop(lt - 1.5, 0.3))
        else:
            # 30-minute clock
            cx, cy, r = 260, 720, 105
            k.circle(cr, cx, cy, r + 10, k.AMBER); k.circle(cr, cx, cy, r, (0.98, 0.98, 1.0))
            fr = k.prog(lt, 0.1, 1.8) * 0.5
            cr.move_to(cx, cy); cr.arc(cx, cy, r - 10, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fr); cr.close_path()
            cr.set_source_rgba(*k.AMBER, 0.8); cr.fill()
            k.text(cr, "30", cx, cy + 22, 64, k.BG)
            # refresh arrows
            cr.save(); cr.translate(860, 720); cr.rotate(t * 3)
            cr.arc(0, 0, 60, 0, 4.5); cr.set_source_rgb(*k.BLUE); cr.set_line_width(14); cr.stroke(); cr.restore()
    elif i == 8:
        title(k, cr, "THEN COOK IT", "STRAIGHT AWAY", k.GREEN, lt, 430)
        # oven
        g = cairo.LinearGradient(0, 600, 0, 1320); g.add_color_stop_rgb(0, 0.82, 0.84, 0.88); g.add_color_stop_rgb(1, 0.58, 0.60, 0.66)
        k.rrect(cr, 70, 600, 940, 720, 40); cr.set_source(g); cr.fill()
        for j in range(4): k.circle(cr, 200 + j * 120, 660, 26, (0.3, 0.32, 0.36))
        k.rrect(cr, 130, 730, 820, 520, 30); cr.set_source_rgb(0.12, 0.10, 0.10); cr.fill()
        glow = k.eo(k.prog(lt, 0.1, 0.6))
        k.hotspot(cr, 540, 1000, 520, (1.0, 0.55, 0.15), 0.75 * glow)
        turkey(k, cr, 540, 1020, 0.72, frost=0, roast=True)
        k.rrect(cr, 300, 760, 480, 24, 12); cr.set_source_rgb(0.8, 0.8, 0.82); cr.fill()
        k.check_badge(cr, 860, 820, k.pop(lt - 0.6, 0.3))
