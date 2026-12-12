import math, cairo, sys, random
sys.path.insert(0, "/home/claude/work")
from c12 import scene, end_scene, card, title, ground, particles, pill, burst, glow_disc, send_cta

STEEL = ((0.86, 0.90, 0.96), (0.46, 0.52, 0.62))
WOOD = ((0.86, 0.60, 0.36), (0.55, 0.33, 0.16))
HEAT = (1.0, 0.45, 0.25)
SKIN = ((1.0, 0.80, 0.66), (0.86, 0.58, 0.46))

def block(k, cr, x, y, w, h, metal, t=0.0, frost=0.0, glow=0.0):
    c1, c2 = STEEL if metal else WOOD
    # top face
    cr.move_to(x, y); cr.line_to(x + 60, y - 50); cr.line_to(x + w + 60, y - 50); cr.line_to(x + w, y); cr.close_path()
    cr.set_source_rgb(*[min(1, c * 1.08) for c in c1]); cr.fill()
    cr.move_to(x + w, y); cr.line_to(x + w + 60, y - 50); cr.line_to(x + w + 60, y + h - 50); cr.line_to(x + w, y + h); cr.close_path()
    cr.set_source_rgb(*[c * 0.8 for c in c2]); cr.fill()
    g = cairo.LinearGradient(x, y, x + w, y + h); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    cr.rectangle(x, y, w, h); cr.set_source(g); cr.fill()
    if metal:
        sh = (t * 0.25) % 1.6 - 0.3
        cr.save(); cr.rectangle(x, y, w, h); cr.clip()
        cr.move_to(x + w * sh, y); cr.line_to(x + w * sh + 80, y); cr.line_to(x + w * sh - 60, y + h); cr.line_to(x + w * sh - 140, y + h); cr.close_path()
        cr.set_source_rgba(1, 1, 1, 0.35); cr.fill(); cr.restore()
    else:
        cr.set_source_rgba(0.45, 0.25, 0.10, 0.45); cr.set_line_width(5)
        for j in range(6):
            yy = y + 25 + j * h / 6.0
            cr.move_to(x, yy)
            for xx in range(0, int(w) + 1, 20): cr.line_to(x + xx, yy + 8 * math.sin(xx * 0.03 + j))
            cr.stroke()
    if frost > 0:
        rnd = random.Random(2)
        for j in range(26):
            fx = x + rnd.uniform(10, w - 10); fy = y + rnd.uniform(10, h - 10); r = rnd.uniform(14, 30) * frost
            cr.set_source_rgba(0.85, 0.95, 1.0, 0.85 * frost); cr.set_line_width(4)
            for a in range(3):
                aa = a * math.pi / 3
                cr.move_to(fx - math.cos(aa) * r, fy - math.sin(aa) * r); cr.line_to(fx + math.cos(aa) * r, fy + math.sin(aa) * r)
            cr.stroke()
        k.hotspot(cr, x + w / 2, y + h / 2, w * 0.8, k.BLUE, 0.35 * frost)
    if glow > 0:
        k.hotspot(cr, x + w / 2, y + h / 2, w * 0.85, HEAT, 0.45 * glow)

def thermo(k, cr, x, y, s, val, col, p=1.0):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s * p, s * p)
    k.rrect(cr, -40, -300, 80, 330, 40); cr.set_source_rgb(0.95, 0.96, 0.98); cr.fill()
    k.circle(cr, 0, 40, 62, (0.95, 0.96, 0.98)); k.circle(cr, 0, 40, 46, col)
    k.rrect(cr, -16, -270, 32, 310, 16); cr.set_source_rgba(0, 0, 0, 0.08); cr.fill()
    k.rrect(cr, -16, -130, 32, 170, 16); cr.set_source_rgb(*col); cr.fill()
    cr.restore()
    pill(k, cr, val, x, y - 330 * s * p - 50, col, 52, p)

def hand(k, cr, x, y, s=1.0, ang=0.0, tint=None, tf=0.0):
    """Generic flat hand, palm down, fingers pointing along +x."""
    c1, c2 = SKIN
    if tint: c1 = tuple(a + (b - a) * tf for a, b in zip(c1, tint)); c2 = tuple(a + (b - a) * tf for a, b in zip(c2, tint))
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    k.rrect(cr, -330, -70, 220, 140, 40); cr.set_source_rgb(*c2); cr.fill()       # wrist
    k.blob(cr, -100, 0, 150, 95, c1, c2)
    for j, (dy, ln) in enumerate(((-62, 190), (-20, 220), (22, 210), (62, 170))):
        k.rrect(cr, -10, dy - 20, ln, 40, 20); cr.set_source_rgb(*c1); cr.fill()
        k.rrect(cr, ln - 30, dy - 14, 22, 28, 10); cr.set_source_rgba(1, 1, 1, 0.35); cr.fill()
    k.rrect(cr, -150, -120, 150, 46, 23); cr.set_source_rgb(*c2); cr.fill()           # thumb
    cr.restore()

def heat_arrows(k, cr, t, x, y0, y1, n, speed, col, spread=300):
    for j in range(n):
        f = (j / n + t * speed) % 1.0
        xx = x - spread / 2 + spread * ((j * 0.618) % 1.0)
        yy = y0 + (y1 - y0) * f
        a = math.sin(math.pi * f)
        k.arrow(cr, xx, yy - 30, xx, yy + 30, col, a, 9, 22)

def bench(k, cr, x, y, w, metal, glow=0.0, t=0.0):
    c1, c2 = STEEL if metal else WOOD
    for leg in (x + 60, x + w - 60):
        k.rrect(cr, leg - 16, y, 32, 220, 8); cr.set_source_rgb(0.2, 0.2, 0.24); cr.fill()
    for j in range(3):
        g = cairo.LinearGradient(0, y - 40 - j * 70, 0, y - j * 70); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
        k.rrect(cr, x, y - 46 - j * 70, w, 46, 12); cr.set_source(g); cr.fill()
    if glow > 0:
        k.hotspot(cr, x + w / 2, y - 80, w * 0.7, HEAT, 0.5 * glow)
        for j in range(5):
            f = (j / 5 + t * 0.6) % 1
            xx = x + 40 + j * (w - 80) / 4.0
            cr.move_to(xx, y - 200 - f * 120)
            for q in range(6): cr.line_to(xx + 12 * math.sin(q + t * 6), y - 200 - f * 120 - q * 18)
            cr.set_source_rgba(*HEAT, 0.7 * math.sin(math.pi * f) * glow); cr.set_line_width(6); cr.stroke()

def table_scene(k, cr, t):
    scene(k, cr, (0.20, 0.26, 0.38), (0.10, 0.13, 0.20))
    ground(k, cr, 1150, (0.45, 0.32, 0.22), (0.25, 0.16, 0.10))

def draw(cr, t, i, lt, k):
    if i in (0, 8):
        table_scene(k, cr, t)
        fr = k.eo(k.prog(lt, 0.55, 1.1)) if i == 0 else 1.0
        block(k, cr, 90, 830, 400, 340, True, t, frost=fr)
        block(k, cr, 560, 830, 400, 340, False, t)
        if i == 0:
            burst(k, cr, 300, 980, k.prog(lt, 0.55, 1.15), k.BLUE, 460)
            if lt < 2.0:
                pill(k, cr, "COLD?", 300, 1260, k.BLUE, 60, k.pop(lt - 0.8, 0.3))
                pill(k, cr, "WARM?", 770, 1260, k.AMBER, 60, k.pop(lt - 1.1, 0.3))
            else:
                p = k.pop(lt - 2.0, 0.35)
                pill(k, cr, "20°C", 300, 1260, k.AMBER, 72, p); pill(k, cr, "20°C", 770, 1260, k.AMBER, 72, p)
                k.text(cr, "=", 535, 1285, 120, k.GREEN, outline=10, alpha=k.prog(lt, 2.1, 2.3))
            end_scene(k, cr)
            title(k, cr, "METAL FEELS COLDER", "BUT IT ISN'T", k.BLUE, 9, s2=134)
        else:
            k.check_badge(cr, 540, 1260, k.pop(lt - 0.4, 0.3))
            end_scene(k, cr)
            title(k, cr, "SEND THIS TO WHOEVER SWEARS", "METAL IS COLDER", k.BLUE, 9, s2=118)
            send_cta(k, cr, lt, 900, 700)
    elif i == 1:
        scene(k, cr, (0.30, 0.36, 0.50), (0.16, 0.18, 0.26))
        ground(k, cr, 1180, (0.40, 0.30, 0.22), (0.22, 0.15, 0.10))
        block(k, cr, 90, 1020, 300, 180, True, t)
        block(k, cr, 600, 1020, 300, 180, False, t)
        p1 = k.pop(lt - 0.2, 0.35); p2 = k.pop(lt - 0.5, 0.35)
        thermo(k, cr, 260, 1000, 0.9, "20°C", k.AMBER, p1)
        thermo(k, cr, 770, 1000, 0.9, "20°C", k.AMBER, p2)
        k.text(cr, "=", 515, 900, 200, k.GREEN, outline=12, alpha=k.prog(lt, 0.8, 1.1))
        end_scene(k, cr)
        title(k, cr, "SAME ROOM,", "SAME TEMPERATURE", k.AMBER, lt, s2=120)
    elif i == 2:
        scene(k, cr, (0.24, 0.20, 0.34), (0.12, 0.10, 0.18))
        hand(k, cr, 470, 960, 1.55, -0.15 + 0.04 * math.sin(t * 3))
        thermo(k, cr, 860, 1250, 0.8, "?", k.GREY, k.pop(lt - 0.2, 0.3))
        k.cross_badge(cr, 860, 760, k.pop(lt - 0.7, 0.3) * 1.2)
        end_scene(k, cr)
        title(k, cr, "YOUR HAND DOESN'T", "FEEL TEMPERATURE", k.RED, lt, s2=118)
    elif i == 3:
        # skin close-up: heat dots leaving through the surface, speed gauge
        scene(k, cr, (0.12, 0.14, 0.22), (0.06, 0.07, 0.12))
        cr.rectangle(40, 980, 1000, 420); g = cairo.LinearGradient(0, 980, 0, 1400); g.add_color_stop_rgb(0, *SKIN[0]); g.add_color_stop_rgb(1, *SKIN[1]); cr.set_source(g); cr.fill()
        for j in range(30):
            f = (j / 30.0 + t * 0.55) % 1.0
            x = 80 + (j * 97) % 920; y = 1300 - f * 700
            k.circle(cr, x, y, 16, HEAT, math.sin(math.pi * f))
        cx, cy = 540, 760
        cr.arc(cx, cy, 200, math.pi, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.2); cr.set_line_width(36); cr.stroke()
        v = k.eo(k.prog(lt, 0.2, 1.4))
        cr.arc(cx, cy, 200, math.pi, math.pi + math.pi * 0.85 * v); cr.set_source_rgb(*HEAT); cr.stroke()
        a = math.pi + math.pi * 0.85 * v
        cr.move_to(cx, cy); cr.line_to(cx + math.cos(a) * 170, cy + math.sin(a) * 170); cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.stroke()
        k.circle(cr, cx, cy, 22, (1, 1, 1))
        pill(k, cr, "HEAT FLOW", 540, 880, HEAT, 56, k.pop(lt - 0.4, 0.3))
        pill(k, cr, "SKIN", 900, 1320, SKIN[1], 46, 1.0)
        end_scene(k, cr)
        title(k, cr, "IT FEELS HOW FAST", "HEAT LEAVES", HEAT, lt, s2=132)
    elif i == 4:
        scene(k, cr, (0.14, 0.16, 0.22), (0.07, 0.08, 0.12))
        for n, metal in enumerate((True, False)):
            x0 = 70 + n * 480
            card(k, cr, x0, 620, 460, 760, (0.20, 0.30, 0.45) if metal else (0.36, 0.26, 0.18), (0.10, 0.15, 0.24) if metal else (0.18, 0.12, 0.08))
            block(k, cr, x0 + 50, 1140, 300, 200, metal, t)
            hand(k, cr, x0 + 250, 1040, 0.72, -0.05)
            cr.save(); k.rrect(cr, x0, 620, 460, 760, 36); cr.clip()
            heat_arrows(k, cr, t, x0 + 230, 760, 1080, 9 if metal else 3, 1.4 if metal else 0.35, HEAT, 300)
            cr.restore()
            pill(k, cr, "FAST" if metal else "SLOW", x0 + 230, 700, k.RED if metal else k.AMBER, 56, k.pop(lt - 0.3 - 0.4 * n, 0.3), dark_text=not metal)
        end_scene(k, cr)
        title(k, cr, "METAL PULLS HEAT", "MUCH FASTER", HEAT, lt, s2=128)
    elif i == 5:
        scene(k, cr, (0.18, 0.28, 0.44), (0.08, 0.12, 0.22))
        cool = k.eo(k.prog(lt, 0.2, 1.6))
        hand(k, cr, 380, 1100, 1.3, -0.1, tint=(0.55, 0.75, 1.0), tf=0.6 * cool)
        # brain thought bubble with a snowflake
        bx, by = 760, 760
        k.circle(cr, 560, 960, 22, (1, 1, 1), cool); k.circle(cr, 620, 890, 34, (1, 1, 1), cool)
        k.blob(cr, bx, by, 220 * (0.4 + 0.6 * k.pop(lt - 0.3, 0.4)), 170 * (0.4 + 0.6 * k.pop(lt - 0.3, 0.4)), (1, 1, 1), (0.85, 0.9, 1.0))
        cr.save(); cr.translate(bx, by - 10); cr.rotate(t * 0.8)
        cr.set_source_rgb(*k.BLUE); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in range(3):
            aa = a * math.pi / 3; cr.move_to(-math.cos(aa) * 90, -math.sin(aa) * 90); cr.line_to(math.cos(aa) * 90, math.sin(aa) * 90)
        cr.stroke(); cr.restore()
        pill(k, cr, "COLD!", bx, by + 130, k.BLUE, 52, k.pop(lt - 0.9, 0.3))
        end_scene(k, cr)
        title(k, cr, "YOUR HAND COOLS,", "BRAIN SAYS COLD", k.BLUE, lt, s2=118)
    elif i == 6:
        # flip to a hot sunny day
        f = k.eo(k.prog(lt, 0.3, 0.9))
        hot = f > 0.5
        scene(k, cr, (1.0, 0.72, 0.30) if hot else (0.30, 0.40, 0.60), (0.95, 0.40, 0.20) if hot else (0.14, 0.18, 0.30))
        sc = abs(math.cos(f * math.pi))
        cr.save(); cr.translate(540, 900); cr.scale(max(0.02, sc), 1); cr.translate(-540, -900)
        if hot:
            glow_disc(k, cr, 540, 860, 230, (1, 0.98, 0.75), (1, 0.75, 0.2), halo=(1, 0.85, 0.3), ha=0.6)
            cr.set_source_rgba(1, 0.9, 0.4, 0.8); cr.set_line_width(18); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for a in range(12):
                aa = a * math.pi / 6 + t * 0.3
                cr.move_to(540 + math.cos(aa) * 280, 860 + math.sin(aa) * 280); cr.line_to(540 + math.cos(aa) * 360, 860 + math.sin(aa) * 360)
            cr.stroke()
        else:
            glow_disc(k, cr, 540, 860, 200, (0.95, 0.96, 1.0), (0.6, 0.65, 0.75))
        cr.restore()
        burst(k, cr, 540, 860, k.prog(lt, 0.5, 1.1), HEAT, 500)
        pill(k, cr, "HOT DAY", 540, 1280, HEAT, 60, k.pop(lt - 0.9, 0.3), dark_text=False)
        end_scene(k, cr)
        title(k, cr, "ON A HOT DAY,", "IT FLIPS", HEAT, lt, s2=150)
    elif i == 7:
        scene(k, cr, (0.98, 0.70, 0.35), (0.80, 0.42, 0.22))
        ground(k, cr, 1240, (0.40, 0.62, 0.30), (0.22, 0.40, 0.18))
        glow_disc(k, cr, 900, 640, 80, (1, 0.98, 0.8), (1, 0.8, 0.3), halo=(1, 0.9, 0.4), ha=0.5)
        bench(k, cr, 80, 1180, 420, True, k.eo(k.prog(lt, 0.2, 1.0)), t)
        bench(k, cr, 580, 1180, 420, False, 0, t)
        pill(k, cr, "FEELS HOTTER", 290, 1330, k.RED, 48, k.pop(lt - 0.8, 0.3), dark_text=False)
        pill(k, cr, "SAME TEMP", 790, 1330, k.AMBER, 48, k.pop(lt - 1.3, 0.3))
        end_scene(k, cr)
        title(k, cr, "SUN-BAKED METAL", "FEELS HOTTER", k.RED, lt, s2=134)
