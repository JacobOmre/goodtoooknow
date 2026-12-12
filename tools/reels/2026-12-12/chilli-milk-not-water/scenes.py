import math, cairo, sys, random
sys.path.insert(0, "/home/claude/work")
from c12 import scene, end_scene, card, title, ground, particles, wavy, pill, burst, glow_disc, send_cta

CHILLI = ((1.0, 0.30, 0.22), (0.70, 0.08, 0.08))
WATER = (0.45, 0.75, 1.0)
MILK = (0.97, 0.97, 0.95)
CAPS = (1.0, 0.55, 0.12)

def chilli(k, cr, x, y, s=1.0, ang=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    cr.move_to(-260, -40); cr.curve_to(-200, -150, 150, -130, 230, -20); cr.curve_to(260, 30, 250, 80, 230, 90)
    cr.curve_to(150, 10, -60, 120, -250, 60); cr.curve_to(-290, 40, -290, -10, -260, -40); cr.close_path()
    g = cairo.LinearGradient(0, -130, 0, 110); g.add_color_stop_rgb(0, *CHILLI[0]); g.add_color_stop_rgb(1, *CHILLI[1]); cr.set_source(g); cr.fill()
    cr.move_to(-180, -60); cr.curve_to(-80, -110, 60, -100, 160, -40); cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.move_to(-265, -10); cr.curve_to(-330, -30, -350, -90, -330, -150); cr.set_source_rgb(0.25, 0.6, 0.25); cr.set_line_width(26); cr.stroke()
    k.blob(cr, -270, -10, 50, 40, (0.35, 0.75, 0.35), (0.18, 0.45, 0.2))
    cr.restore()

def flames(k, cr, x, y, w, h, t, a=1.0):
    for j in range(7):
        fx = x - w / 2 + w * j / 6.0
        hh = h * (0.6 + 0.4 * math.sin(t * 9 + j * 1.7)) * (0.7 + 0.3 * math.sin(j * 2.3))
        for col, sc in (((1.0, 0.35, 0.1), 1.0), ((1.0, 0.75, 0.2), 0.6)):
            cr.move_to(fx - 45 * sc, y); cr.curve_to(fx - 50 * sc, y - hh * 0.5 * sc, fx + 10 * math.sin(t * 7 + j), y - hh * sc, fx, y - hh * sc)
            cr.curve_to(fx + 10, y - hh * 0.6 * sc, fx + 50 * sc, y - hh * 0.4 * sc, fx + 45 * sc, y); cr.close_path()
            cr.set_source_rgba(*col, 0.9 * a); cr.fill()

def glass(k, cr, x, y, s, fill_col, level=0.75, label=None):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-110, -200); cr.line_to(110, -200); cr.line_to(90, 200); cr.line_to(-90, 200); cr.close_path()
    cr.set_source_rgba(1, 1, 1, 0.18); cr.fill()
    top = 200 - 400 * level
    cr.move_to(-110 + 20 * (top + 200) / 400, top); cr.line_to(110 - 20 * (top + 200) / 400, top); cr.line_to(90, 200); cr.line_to(-90, 200); cr.close_path()
    cr.set_source_rgba(*fill_col, 0.92); cr.fill()
    cr.move_to(-110, -200); cr.line_to(-90, 200); cr.line_to(90, 200); cr.line_to(110, -200); cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(7); cr.stroke()
    k.rrect(cr, -80, -170, 26, 300, 13); cr.set_source_rgba(1, 1, 1, 0.3); cr.fill()
    cr.restore()

def carton(k, cr, x, y, s, col, label, p=1.0):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s * p, s * p)
    cr.move_to(-100, -160); cr.line_to(0, -240); cr.line_to(100, -160); cr.close_path(); cr.set_source_rgb(*[c * 0.85 for c in col]); cr.fill()
    k.rrect(cr, -100, -160, 200, 360, 10); g = cairo.LinearGradient(-100, 0, 100, 0); g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, *[c * 0.8 for c in col]); cr.set_source(g); cr.fill()
    k.rrect(cr, -80, -40, 160, 110, 14); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()
    k.fit_text(cr, label, 0, 30, 54, 150, color=(0.2, 0.2, 0.25))
    cr.restore()

def bar_chart(k, cr, lt, items, x0=110, base=1270, maxh=560, w=110, gap=14):
    for n, (lab, val, col) in enumerate(items):
        p = k.eo(k.prog(lt, 0.1 + 0.08 * n, 0.7 + 0.08 * n))
        x = x0 + n * (w + gap); h = maxh * val * p
        k.rrect(cr, x, base - h, w, h, 14); cr.set_source_rgb(*col); cr.fill()
        cr.save(); cr.translate(x + w / 2 + 14, base + 20); cr.rotate(-math.pi / 2)
        cr.restore()
        k.fit_text(cr, lab, x + w / 2, base + 56, 34, w + 8, color=(1, 1, 1))

def draw(cr, t, i, lt, k):
    if i in (0, 9):
        scene(k, cr, (0.30, 0.10, 0.10), (0.14, 0.04, 0.05))
        ground(k, cr, 1180, (0.40, 0.25, 0.18), (0.22, 0.12, 0.08))
        if i == 0:
            big = 1 + 0.8 * k.eo(k.prog(lt, 0.55, 1.2))        # water makes the fire flare, and it stays big
            flames(k, cr, 420, 1060, 520, 220 * big, t)
            chilli(k, cr, 420, 1080, 1.35, -0.12)
            tip = k.eo(k.prog(lt, 0.0, 0.55))
            cr.save(); cr.translate(840, 980); cr.rotate(-0.9 * tip); cr.translate(-840, -980)
            glass(k, cr, 840, 980, 0.95, WATER, 0.75 - 0.3 * tip)
            cr.restore()
            for j in range(10):
                f = k.prog(lt, 0.3 + j * 0.03, 0.8 + j * 0.03)
                if 0 < f < 1: k.circle(cr, k.lerp(720, 480 + 30 * j, f), k.lerp(820, 980 - 60 * math.sin(f * math.pi), f), 16, WATER, 1 - f * 0.5)
            burst(k, cr, 440, 920, k.prog(lt, 0.6, 1.2), k.RED, 520)
            k.cross_badge(cr, 860, 1250, k.pop(lt - 1.6, 0.3) * 1.2)
            end_scene(k, cr)
            title(k, cr, "STOP DRINKING WATER", "AFTER SPICY FOOD", k.RED, 9, s2=116)
        else:
            flames(k, cr, 380, 1060, 480, 60, t, 0.6)
            chilli(k, cr, 380, 1080, 1.2, -0.12)
            glass(k, cr, 830, 1030, 0.95, MILK, 0.8)
            k.check_badge(cr, 830, 760, k.pop(lt - 0.3, 0.3))
            end_scene(k, cr)
            title(k, cr, "SEND THIS TO THE FRIEND", "WHO ORDERS EXTRA HOT", k.RED, 9, s2=100)
            send_cta(k, cr, lt, 960, 1250)
    elif i == 1:
        # capsaicin droplets float on water and refuse to mix
        scene(k, cr, (0.20, 0.45, 0.70), (0.08, 0.20, 0.40))
        for n in range(6):
            wavy(cr, 40, 1040, 700 + n * 120, 10, t * 2 + n)
            cr.set_source_rgba(1, 1, 1, 0.12); cr.set_line_width(5); cr.stroke()
        rnd = random.Random(7)
        for j in range(14):
            x = rnd.uniform(120, 960); y = rnd.uniform(700, 1300); r = rnd.uniform(36, 70)
            p = k.pop(lt - 0.1 - j * 0.05, 0.3)
            if p <= 0: continue
            xx = x + 16 * math.sin(t * 2 + j); yy = y + 12 * math.cos(t * 1.7 + j)
            k.blob(cr, xx, yy, r * p, r * 0.85 * p, (1, 0.8, 0.35), CAPS)
            k.circle(cr, xx - r * 0.3, yy - r * 0.35, r * 0.18 * p, (1, 1, 1), 0.7)
        pill(k, cr, "CAPSAICIN", 540, 1000, CAPS, 64, k.pop(lt - 0.7, 0.3))
        k.cross_badge(cr, 860, 1280, k.pop(lt - 2.2, 0.3))
        end_scene(k, cr)
        title(k, cr, "THE BURN IS CAPSAICIN:", "IT WON'T DISSOLVE", CAPS, lt, s2=118)
    elif i == 2:
        # tongue close-up: water washes over, hot spots stay
        scene(k, cr, (0.40, 0.10, 0.14), (0.20, 0.04, 0.07))
        cr.move_to(140, 1400); cr.curve_to(120, 700, 960, 700, 940, 1400); cr.close_path()
        g = cairo.LinearGradient(0, 750, 0, 1400); g.add_color_stop_rgb(0, 1.0, 0.55, 0.60); g.add_color_stop_rgb(1, 0.80, 0.30, 0.38); cr.set_source(g); cr.fill()
        cr.move_to(540, 800); cr.line_to(540, 1350); cr.set_source_rgba(0.6, 0.2, 0.25, 0.5); cr.set_line_width(10); cr.stroke()
        rnd = random.Random(3)
        for j in range(12):
            x = rnd.uniform(260, 820); y = rnd.uniform(880, 1300)
            k.hotspot(cr, x, y, 70, k.RED, 0.6 + 0.2 * math.sin(t * 6 + j))
            k.circle(cr, x, y, 14, CAPS)
        wx = k.lerp(-300, 1300, k.prog(lt, 0.2, 1.4))
        gw = cairo.LinearGradient(wx - 250, 0, wx + 250, 0)
        gw.add_color_stop_rgba(0, *WATER, 0); gw.add_color_stop_rgba(0.5, *WATER, 0.7); gw.add_color_stop_rgba(1, *WATER, 0)
        cr.rectangle(40, 700, 1000, 700); cr.set_source(gw); cr.fill()
        pill(k, cr, "STILL BURNING", 540, 760, k.RED, 56, k.pop(lt - 1.2, 0.3), dark_text=False)
        end_scene(k, cr)
        title(k, cr, "SO WATER", "BARELY HELPS", k.RED, lt, s2=140)
    elif i == 3:
        # 72 people, 7 drinks
        scene(k, cr, (0.16, 0.20, 0.30), (0.08, 0.10, 0.16))
        n_on = int(72 * k.eo(k.prog(lt, 0.1, 1.6)))
        for j in range(72):
            cx = 120 + (j % 12) * 76; cy = 650 + (j // 12) * 70
            col = (1, 1, 1) if j < n_on else (0.3, 0.34, 0.42)
            k.circle(cr, cx, cy - 16, 14, col); k.rrect(cr, cx - 18, cy, 36, 30, 12); cr.set_source_rgb(*col); cr.fill()
        k.text(cr, f"{n_on}", 300, 1170, 150, k.AMBER, outline=10)
        k.text(cr, "PEOPLE", 300, 1250, 50, k.WHITE, outline=6)
        cols = [WATER, (0.45, 0.25, 0.15), (0.9, 0.2, 0.35), (0.8, 0.9, 1.0), (0.85, 0.65, 0.2), MILK, (0.92, 0.95, 1.0)]
        for n, c in enumerate(cols):
            p = k.pop(lt - 1.4 - n * 0.12, 0.3)
            if p > 0: glass(k, cr, 570 + n * 68, 1170, 0.33 * p, c, 0.75)
        k.text(cr, "7 DRINKS", 775, 1330, 56, k.WHITE, outline=6, alpha=k.prog(lt, 1.6, 2.0))
        end_scene(k, cr)
        title(k, cr, "PENN STATE STUDY:", "72 PEOPLE, 7 DRINKS", k.AMBER, lt, s2=112)
    elif i == 4:
        # podium: whole + skim milk on top, the other drinks below (no invented scores)
        scene(k, cr, (0.12, 0.26, 0.22), (0.05, 0.12, 0.10))
        rise = k.eo(k.prog(lt, 0.1, 0.7))
        k.rrect(cr, 200, 1100 - 260 * rise + 260, 680, 400, 20); cr.set_source_rgb(0.25, 0.62, 0.45); cr.fill()
        k.text(cr, "1", 540, 1300 - 260 * rise + 260 + 0, 120, (0.12, 0.30, 0.22))
        top = 1100 - 260 * rise + 260
        glass(k, cr, 400, top - 200, 0.95, MILK, 0.8); glass(k, cr, 680, top - 200, 0.95, (0.90, 0.93, 1.0), 0.8)
        pill(k, cr, "WHOLE", 400, top - 450, k.WHITE, 46, k.pop(lt - 0.6, 0.3)); pill(k, cr, "SKIM", 680, top - 450, k.WHITE, 46, k.pop(lt - 0.8, 0.3))
        burst(k, cr, 540, top - 220, k.prog(lt, 0.6, 1.2), k.GREEN, 460)
        for n, c in enumerate((WATER, (0.45, 0.25, 0.15), (0.85, 0.65, 0.2), (0.7, 0.85, 0.95))):
            glass(k, cr, 110 + n * 70 if n < 2 else 900 + (n - 2) * 70, 1330, 0.25, c, 0.75)
        end_scene(k, cr)
        title(k, cr, "MILK CAME OUT ON TOP,", "WHOLE OR SKIM", k.GREEN, lt, s2=128)
    elif i == 5:
        scene(k, cr, (0.22, 0.12, 0.30), (0.10, 0.05, 0.14))
        for n, c in enumerate(((0.45, 0.25, 0.15), (0.85, 0.65, 0.2), (0.7, 0.85, 0.95))):
            x = 230 + n * 310
            glass(k, cr, x, 1060, 0.95, c, 0.8)
            for j in range(10):
                f = (j / 10 + t * 0.8 + n * 0.3) % 1.0
                k.circle(cr, x - 60 + (j * 37) % 120, 1220 - f * 330, 9, (1, 1, 1), 0.7 * math.sin(math.pi * f))
            k.cross_badge(cr, x, 760, k.pop(lt - 0.3 - 0.2 * n, 0.3))
        end_scene(k, cr)
        title(k, cr, "FIZZY DRINKS", "DID POORLY", k.RED, lt, s2=140)
    elif i == 6:
        # casein proteins in milk grab the capsaicin droplets
        scene(k, cr, (0.92, 0.92, 0.90), (0.72, 0.74, 0.76))
        rnd = random.Random(11)
        grab = k.eo(k.prog(lt, 0.4, 2.2))
        for j in range(7):
            x = 160 + (j % 4) * 250 + (125 if j >= 4 else 0); y = 820 + (j // 4) * 300
            ox = x + 170 * (1 - grab) * math.cos(j * 2.1); oy = y + 120 * (1 - grab) * math.sin(j * 1.7)
            for q in range(8):
                a = q * math.pi / 4 + t * 0.6
                k.circle(cr, x + math.cos(a) * 62, y + math.sin(a) * 62, 26, (0.55, 0.78, 1.0))
            k.blob(cr, ox, oy, 42, 36, (1, 0.8, 0.35), CAPS)
        pill(k, cr, "CASEIN", 300, 1320, (0.40, 0.65, 1.0), 56, k.pop(lt - 0.6, 0.3))
        pill(k, cr, "CAPSAICIN", 760, 1320, CAPS, 56, k.pop(lt - 0.9, 0.3))
        end_scene(k, cr)
        title(k, cr, "MILK'S PROTEIN, CASEIN,", "MAY BREAK IT DOWN", (0.40, 0.65, 1.0), lt, s2=118)
    elif i == 7:
        # washing-up liquid drop scatters grease on a pan
        scene(k, cr, (0.20, 0.28, 0.36), (0.10, 0.14, 0.20))
        k.circle(cr, 540, 1000, 380, (0.22, 0.22, 0.26)); k.circle(cr, 540, 1000, 330, (0.36, 0.37, 0.42))
        k.rrect(cr, 900, 960, 160, 80, 30); cr.set_source_rgb(0.22, 0.22, 0.26); cr.fill()
        sp = k.eo(k.prog(lt, 0.4, 1.4))
        rnd = random.Random(5)
        for j in range(22):
            a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, 140)
            dd = d + 160 * sp
            k.blob(cr, 540 + math.cos(a) * dd, 1000 + math.sin(a) * dd, 30, 24, (1, 0.85, 0.4), (0.85, 0.6, 0.15), 0.9)
        drop = k.prog(lt, 0.0, 0.4)
        if drop < 1: k.blob(cr, 540, k.lerp(620, 980, drop), 34, 44, (0.6, 1, 0.7), (0.2, 0.75, 0.4))
        k.hotspot(cr, 540, 1000, 160 * sp + 10, k.GREEN, 0.4 * (1 - sp * 0.5))
        pill(k, cr, "LIKE SOAP ON GREASE", 540, 1330, k.GREEN, 50, k.pop(lt - 0.8, 0.3))
        end_scene(k, cr)
        title(k, cr, "LIKE WASHING-UP", "LIQUID ON GREASE", k.AMBER, lt, s2=120)
    elif i == 8:
        scene(k, cr, (0.16, 0.18, 0.26), (0.08, 0.09, 0.14))
        ground(k, cr, 1260, (0.30, 0.32, 0.40), (0.16, 0.17, 0.22))
        carton(k, cr, 300, 1060, 1.35, (0.86, 0.74, 0.50), "OAT", k.pop(lt - 0.1, 0.35))
        carton(k, cr, 780, 1060, 1.35, (0.75, 0.55, 0.38), "ALMOND", k.pop(lt - 0.3, 0.35))
        k.cross_badge(cr, 300, 690, k.pop(lt - 0.9, 0.3))
        k.cross_badge(cr, 780, 690, k.pop(lt - 1.1, 0.3))
        pill(k, cr, "NO CASEIN", 540, 1340, k.RED, 56, k.pop(lt - 1.3, 0.3), dark_text=False)
        end_scene(k, cr)
        title(k, cr, "OAT OR ALMOND MILK", "WON'T DO IT", k.RED, lt, s2=134)
