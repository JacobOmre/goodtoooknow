import math, cairo, random, sys
sys.path.insert(0, "/home/claude/work")
from common import title, pill, burst, panel, glow_disc, send_cta

FL = (0.35, 0.80, 1.0)      # fluoride blue

def tooth_path(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-150, -120)
    cr.curve_to(-160, -200, -80, -220, -40, -180)
    cr.curve_to(-10, -160, 10, -160, 40, -180)
    cr.curve_to(80, -220, 160, -200, 150, -120)
    cr.curve_to(150, -40, 120, 20, 110, 80)
    cr.curve_to(100, 180, 80, 230, 55, 230)
    cr.curve_to(30, 230, 25, 150, 0, 120)
    cr.curve_to(-25, 150, -30, 230, -55, 230)
    cr.curve_to(-80, 230, -100, 180, -110, 80)
    cr.curve_to(-120, 20, -150, -40, -150, -120)
    cr.close_path(); cr.restore()

def tooth(k, cr, x, y, s=1.0, coat=0.0, t=0.0, dull=0.0):
    tooth_path(cr, x, y, s)
    g = cairo.LinearGradient(x - 150 * s, y - 200 * s, x + 150 * s, y + 200 * s)
    c0 = (1, 1, 0.97); c1 = (0.80, 0.83, 0.88)
    if dull: c0 = (0.92, 0.88, 0.78); c1 = (0.72, 0.68, 0.60)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1)
    cr.set_source(g); cr.fill()
    # highlight
    cr.save(); cr.translate(x - 70 * s, y - 120 * s); cr.scale(28 * s, 60 * s); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(1, 1, 1, 0.7); cr.fill()
    if coat > 0:
        # fluoride layer: glowing outline on the crown + sparkles
        cr.save(); k.hotspot(cr, x, y - 120 * s, 260 * s, FL, 0.35 * coat); cr.restore()
        tooth_path(cr, x, y, s * 1.04); cr.set_source_rgba(*FL, 0.9 * coat); cr.set_line_width(16 * s); cr.stroke()
        rnd = random.Random(1)
        for j in range(12):
            a = rnd.uniform(math.pi, 2 * math.pi); d = rnd.uniform(140, 190) * s
            tw = 0.5 + 0.5 * math.sin(t * 6 + j)
            k.circle(cr, x + math.cos(a) * d, y - 60 * s + math.sin(a) * d * 0.9, 7 * s, (1, 1, 1), coat * tw)

def gum(k, cr, y=1180):
    g = cairo.LinearGradient(0, y, 0, 1330); g.add_color_stop_rgb(0, 0.95, 0.50, 0.55); g.add_color_stop_rgb(1, 0.70, 0.28, 0.35)
    cr.move_to(40, y + 30)
    for j in range(11): cr.line_to(40 + j * 100, y + 20 * math.sin(j * 1.7))
    cr.line_to(1040, 1330); cr.line_to(40, 1330); cr.close_path(); cr.set_source(g); cr.fill()

def glass(k, cr, x, y, ang, fill=0.75, s=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    k.rrect(cr, -80, -120, 160, 240, 22); cr.set_source_rgba(1, 1, 1, 0.22); cr.fill()
    cr.rectangle(-70, 110 - 220 * fill, 140, 220 * fill); cr.set_source_rgba(0.45, 0.75, 1.0, 0.85); cr.fill()
    k.rrect(cr, -80, -120, 160, 240, 22); cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(5); cr.stroke()
    cr.restore()

def tube(k, cr, x, y, s=1.0, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-90, -220); cr.line_to(90, -220); cr.line_to(70, 180); cr.line_to(-70, 180); cr.close_path()
    g = cairo.LinearGradient(-90, 0, 90, 0); g.add_color_stop_rgb(0, 0.95, 0.97, 1.0); g.add_color_stop_rgb(1, 0.75, 0.80, 0.90)
    cr.set_source(g); cr.fill()
    cr.rectangle(-90, -150, 180, 90); cr.set_source_rgb(*FL); cr.fill()
    k.rrect(cr, -40, 180, 80, 60, 12); cr.set_source_rgb(0.2, 0.5, 0.9); cr.fill()
    cr.restore()

def brush(k, cr, x, y, ang, s=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    k.rrect(cr, -40, -20, 420, 40, 20); cr.set_source_rgb(0.3, 0.75, 0.6); cr.fill()
    k.rrect(cr, -150, -30, 120, 60, 14); cr.set_source_rgb(0.3, 0.75, 0.6); cr.fill()
    for j in range(8):
        k.rrect(cr, -145 + j * 14, -90, 10, 62, 4); cr.set_source_rgb(0.95, 0.97, 1.0); cr.fill()
    k.rrect(cr, -150, -110, 120, 30, 14); cr.set_source_rgb(*FL); cr.fill()
    cr.restore()

def draw(cr, t, i, lt, k):
    W = k.W
    if i in (0, 8):
        panel(k, cr, 40, 600, 1000, 720, (0.30, 0.10, 0.16), (0.18, 0.05, 0.10))
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip()
        gum(k, cr, 1150)
        wash = k.eo(k.prog(lt, 0.4, 0.9)) if i == 0 else 0
        tooth(k, cr, 440, 1030, 1.8, coat=1 - wash if i == 0 else 0.0, t=t)
        if i == 0:
            # water wave sweeping across the tooth
            wx = k.lerp(1150, -200, wash)
            if 0 < wash < 1:
                g = cairo.LinearGradient(wx - 250, 0, wx + 250, 0)
                g.add_color_stop_rgba(0, 0.45, 0.75, 1.0, 0); g.add_color_stop_rgba(0.5, 0.45, 0.75, 1.0, 0.85); g.add_color_stop_rgba(1, 0.45, 0.75, 1.0, 0)
                cr.rectangle(40, 600, 1000, 720); cr.set_source(g); cr.fill()
            for j in range(14):
                dx = wx + (j % 4) * 50 - 120; dy = 700 + j * 40
                if 0 < wash < 1: k.circle(cr, dx, dy, 14, (0.8, 0.92, 1.0), 0.9)
        cr.restore()
        tip = k.eo(k.prog(lt, 0.1, 0.45)) if i == 0 else 0.9 + 0.1 * math.sin(t * 4)
        glass(k, cr, 880, 800, -1.1 * tip, 0.75 - 0.4 * tip)
        if i == 0:
            burst(k, cr, 470, 840, k.prog(lt, 0.45, 1.05), k.RED, 520)
            k.cross_badge(cr, 820, 1160, k.pop(lt - 0.55, 0.3) * 1.3)
            title(k, cr, "STOP RINSING", "AFTER BRUSHING", k.RED, 9, 430)
        else:
            for n in range(3):
                glass(k, cr, 720 + n * 100, 1150, -0.2, 0.6, 0.5 * k.pop(lt - 0.2 - 0.15 * n, 0.3))
            pill(k, cr, "×3", 820, 990, k.AMBER, 56, k.pop(lt - 0.7, 0.3))
            title(k, cr, "SEND THIS TO WHOEVER", "RINSES 3 TIMES", k.AMBER, 9, 430)
            send_cta(k, cr, lt, 920, 680)
    elif i == 1:
        title(k, cr, "TOOTHPASTE LEAVES", "A FLUORIDE LAYER", k.BLUE, lt, 430, 124)
        panel(k, cr, 40, 600, 1000, 720)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip(); gum(k, cr, 1180); cr.restore()
        coat = k.eo(k.prog(lt, 0.2, 1.2))
        tooth(k, cr, 380, 940, 1.25, coat=coat, t=t)
        tube(k, cr, 820, 930, 0.95, 0.15)
        pill(k, cr, "FLUORIDE", 820, 820, FL, 46, k.pop(lt - 0.3, 0.3))
        pill(k, cr, "1,350+ PPM", 820, 1230, k.AMBER, 46, k.pop(lt - 0.9, 0.3))
    elif i == 2:
        title(k, cr, "RINSE, AND IT GOES", "DOWN THE SINK", k.RED, lt, 430)
        panel(k, cr, 40, 600, 1000, 720, (0.78, 0.82, 0.88), (0.55, 0.60, 0.68))
        cx, cy = 540, 980
        cr.save(); cr.translate(cx, cy); cr.scale(1, 0.62)
        g = cairo.RadialGradient(0, 0, 30, 0, 0, 440); g.add_color_stop_rgb(0, 0.15, 0.25, 0.40); g.add_color_stop_rgb(1, 0.45, 0.70, 0.95)
        cr.arc(0, 0, 440, 0, 2 * math.pi); cr.set_source(g); cr.fill()
        # swirl of fluoride specks spiralling into the drain
        for j in range(60):
            ph = (j / 60.0 + t * 0.35) % 1.0
            r = 420 * (1 - ph); a = j * 2.4 + ph * 9
            k.circle(cr, math.cos(a) * r, math.sin(a) * r, 10 + 6 * (1 - ph), FL, 0.9 * (1 - ph * 0.7))
        k.circle(cr, 0, 0, 60, (0.08, 0.08, 0.10))
        for a in range(6):
            cr.move_to(0, 0); cr.line_to(math.cos(a) * 60, math.sin(a) * 60)
        cr.set_source_rgb(0.6, 0.62, 0.66); cr.set_line_width(6); cr.stroke()
        cr.restore()
        pill(k, cr, "FLUORIDE GONE", 540, 690, k.RED, 50, k.pop(lt - 0.8, 0.3), dark_text=False)
    elif i == 3:
        title(k, cr, "SPIT OUT THE EXTRA,", "LEAVE THE REST", k.GREEN, lt, 430)
        for n in range(2):
            x0 = 40 + n * 510
            panel(k, cr, x0, 600, 490, 720, (0.30, 0.12, 0.16) if n == 0 else (0.10, 0.28, 0.22), (0.16, 0.06, 0.10) if n == 0 else (0.05, 0.16, 0.12))
            cr.save(); k.rrect(cr, x0, 600, 490, 720, 36); cr.clip(); gum(k, cr, 1190); cr.restore()
            tooth(k, cr, x0 + 245, 960, 1.0, coat=0 if n == 0 else k.eo(k.prog(lt, 0.3, 0.9)), t=t)
            pill(k, cr, "RINSE" if n == 0 else "SPIT", x0 + 245, 680, k.RED if n == 0 else k.GREEN, 54, k.pop(lt - 0.1 - 0.4 * n, 0.3), dark_text=(n == 1))
            if n == 0: k.cross_badge(cr, x0 + 245, 1230, k.pop(lt - 0.6, 0.3))
            else: k.check_badge(cr, x0 + 245, 1230, k.pop(lt - 1.0, 0.3))
    elif i == 4:
        title(k, cr, "IT KEEPS WORKING:", "STRONGER TEETH", k.GREEN, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip(); gum(k, cr, 1190); cr.restore()
        tooth(k, cr, 360, 950, 1.2, coat=1.0, t=t)
        # shield + strength meter
        p = k.eo(k.prog(lt, 0.2, 1.6))
        sx, sy = 780, 860
        cr.save(); cr.translate(sx, sy); cr.scale(0.6 + 0.4 * k.pop(lt, 0.4), 0.6 + 0.4 * k.pop(lt, 0.4))
        cr.move_to(0, -150); cr.curve_to(110, -110, 150, -110, 150, -110); cr.line_to(150, 10); cr.curve_to(150, 110, 60, 170, 0, 200)
        cr.curve_to(-60, 170, -150, 110, -150, 10); cr.line_to(-150, -110); cr.curve_to(-150, -110, -110, -110, 0, -150); cr.close_path()
        cr.set_source_rgb(*k.GREEN); cr.fill()
        cr.set_source_rgb(*k.BG); cr.set_line_width(18); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(-55, 10); cr.line_to(-10, 60); cr.line_to(65, -40); cr.stroke()
        cr.restore()
        k.rrect(cr, 640, 1110, 300, 46, 23); cr.set_source_rgba(1, 1, 1, 0.2); cr.fill()
        k.rrect(cr, 640, 1110, 300 * p, 46, 23); cr.set_source_rgb(*k.GREEN); cr.fill()
        pill(k, cr, "STRONGER", 790, 1235, k.GREEN, 46, k.pop(lt - 1.2, 0.3))
    elif i == 5:
        title(k, cr, "MOUTHWASH?", "NOT RIGHT AFTER", k.RED, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip(); k.floor(cr, t, 1200, y1=1320); cr.restore()
        # bottle
        bx, by = 330, 940
        k.rrect(cr, bx - 150, by - 200, 300, 460, 60); g = cairo.LinearGradient(bx - 150, 0, bx + 150, 0)
        g.add_color_stop_rgb(0, 0.25, 0.85, 0.80); g.add_color_stop_rgb(1, 0.10, 0.55, 0.55); cr.set_source(g); cr.fill()
        k.rrect(cr, bx - 70, by - 300, 140, 110, 20); cr.set_source_rgb(0.92, 0.94, 0.98); cr.fill()
        k.rrect(cr, bx - 110, by - 60, 220, 150, 20); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill()
        k.text(cr, "RINSE", bx, by + 30, 52, (0.1, 0.45, 0.45))
        brush(k, cr, 760, 980, -0.3 + 0.1 * math.sin(t * 8), 0.9)
        k.arrow(cr, 520, 800, 640, 800, k.WHITE, 0.6, 10, 26)
        k.cross_badge(cr, 330, 1150, k.pop(lt - 0.9, 0.3) * 1.3)
        pill(k, cr, "SAME TIME", 760, 1200, k.RED, 46, k.pop(lt - 1.2, 0.3), dark_text=False)
    elif i == 6:
        title(k, cr, "USE IT ANOTHER TIME,", "LIKE AFTER LUNCH", k.GREEN, lt, 430)
        panel(k, cr, 40, 600, 1000, 720, (0.20, 0.36, 0.60), (0.12, 0.22, 0.40))
        # day timeline: sun arc with three stops
        cx, cy = 540, 1180
        cr.save(); cr.translate(cx, cy); cr.scale(1, 0.85)
        cr.arc(0, 0, 400, math.pi, 2 * math.pi); cr.restore()
        cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(8); cr.set_dash([18, 14]); cr.stroke(); cr.set_dash([])
        p = k.eo(k.prog(lt, 0.1, 1.4))
        a = math.pi + math.pi * (0.15 + 0.35 * p)
        glow_disc(k, cr, cx + math.cos(a) * 400, cy + math.sin(a) * 340, 70, (1, 0.95, 0.6), (1, 0.7, 0.2), halo=(1, 0.8, 0.3))
        stops = (("BRUSH", 0.15, k.AMBER), ("LUNCH", 0.5, k.GREEN), ("BRUSH", 0.88, k.AMBER))
        for n, (s, f, col) in enumerate(stops):
            aa = math.pi + math.pi * f
            pill(k, cr, s, cx + math.cos(aa) * 400, cy + math.sin(aa) * 340 + 125, col, 44, k.pop(lt - 0.2 - 0.3 * n, 0.3))
        k.check_badge(cr, 540, 720, k.pop(lt - 1.3, 0.3))
    elif i == 7:
        title(k, cr, "TWICE A DAY,", "ABOUT 2 MINUTES", k.AMBER, lt, 430)
        panel(k, cr, 40, 600, 1000, 720)
        cx, cy, r = 360, 960, 230
        k.circle(cr, cx, cy, r + 16, k.AMBER); k.circle(cr, cx, cy, r, (0.98, 0.98, 1.0))
        fr = k.prog(lt, 0.1, 2.4)
        cr.move_to(cx, cy); cr.arc(cx, cy, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fr); cr.close_path()
        cr.set_source_rgba(*k.AMBER, 0.75); cr.fill()
        sec = int(fr * 120)
        k.text(cr, f"{sec // 60}:{sec % 60:02d}", cx, cy + 32, 96, k.BG)
        brush(k, cr, 800, 900 + 25 * math.sin(t * 14), -1.2, 0.9)
        pill(k, cr, "×2 A DAY", 780, 1230, k.GREEN, 52, k.pop(lt - 0.6, 0.3))
