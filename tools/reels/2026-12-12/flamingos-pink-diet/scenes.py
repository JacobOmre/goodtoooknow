import math, cairo, sys, random
sys.path.insert(0, "/home/claude/work")
from c12 import scene, end_scene, card, title, ground, particles, wavy, pill, burst, glow_disc, send_cta

PINK = (1.0, 0.45, 0.62)
PINK2 = (0.86, 0.25, 0.45)
GREY = (0.80, 0.80, 0.82)
GREY2 = (0.58, 0.58, 0.62)
LAKE = ((0.98, 0.62, 0.45), (0.42, 0.20, 0.38))
SHRIMP = (1.0, 0.42, 0.30)

def mix(a, b, f): return tuple(x + (y - x) * f for x, y in zip(a, b))

def flamingo(k, cr, x, y, s=1.0, pink=1.0, t=0.0, head_dip=0.0):
    """Standing flamingo; (x, y) = feet on the water line."""
    c1 = mix(GREY, PINK, pink); c2 = mix(GREY2, PINK2, pink)
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    # legs
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*mix((0.6, 0.6, 0.62), (0.95, 0.45, 0.5), pink)); cr.set_line_width(14)
    cr.move_to(-10, -330); cr.line_to(-14, -170); cr.line_to(-10, 0); cr.stroke()
    cr.move_to(20, -330); cr.line_to(70, -230); cr.line_to(10, -180); cr.stroke()     # tucked leg
    k.circle(cr, -14, -170, 12, mix((0.6, 0.6, 0.62), (0.95, 0.45, 0.5), pink))
    # body
    k.blob(cr, 10, -400, 150, 95, mix((0.95, 0.95, 0.96), (1, 0.62, 0.72), pink), c2)
    cr.move_to(110, -420); cr.curve_to(190, -430, 230, -380, 250, -340); cr.curve_to(180, -350, 140, -340, 100, -340); cr.close_path()
    cr.set_source_rgb(*c2); cr.fill()                                       # tail feathers
    cr.move_to(-60, -430); cr.curve_to(20, -470, 120, -440, 150, -390); cr.curve_to(80, -400, 0, -390, -60, -380); cr.close_path()
    cr.set_source_rgba(*mix(GREY2, (0.75, 0.15, 0.35), pink), 0.9); cr.fill()  # wing
    # neck (S-curve)
    dip = head_dip
    hx, hy = -150 + 40 * dip, -760 + 420 * dip
    cr.move_to(-110, -430); cr.curve_to(-220, -500, -40, -600, -120 + 30 * dip, -680 + 300 * dip); cr.curve_to(-170, -720 + 380 * dip, hx, hy, hx, hy)
    cr.set_source_rgb(*c1); cr.set_line_width(34); cr.stroke()
    # head + beak
    k.blob(cr, hx, hy, 46, 40, mix((0.95, 0.95, 0.96), (1, 0.65, 0.75), pink), c1)
    cr.move_to(hx - 30, hy - 10); cr.curve_to(hx - 110, hy - 10, hx - 130, hy + 30, hx - 110, hy + 70)
    cr.curve_to(hx - 95, hy + 40, hx - 70, hy + 25, hx - 20, hy + 25); cr.close_path()
    cr.set_source_rgb(0.98, 0.92, 0.85); cr.fill()
    cr.move_to(hx - 100, hy + 5); cr.curve_to(hx - 130, hy + 30, hx - 125, hy + 55, hx - 110, hy + 70); cr.line_to(hx - 92, hy + 40); cr.close_path()
    cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
    k.circle(cr, hx + 6, hy - 8, 9, (0.1, 0.1, 0.1)); k.circle(cr, hx + 9, hy - 11, 3, (1, 1, 1))
    cr.restore()

def chick(k, cr, x, y, s=1.0, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for j in range(18):   # fluffy outline
        a = j * 2 * math.pi / 18; r = 150 + 10 * math.sin(j * 3 + t * 4)
        k.circle(cr, math.cos(a) * r * 0.95, -150 + math.sin(a) * r * 0.85, 46, GREY2)
    k.blob(cr, 0, -150, 160, 140, (0.92, 0.92, 0.94), GREY2)
    k.blob(cr, -40, -330, 90, 82, (0.92, 0.92, 0.94), GREY2)
    k.circle(cr, -70, -345, 12, (0.1, 0.1, 0.1)); k.circle(cr, -66, -349, 4, (1, 1, 1))
    cr.move_to(-120, -330); cr.line_to(-185, -318); cr.line_to(-120, -300); cr.close_path(); cr.set_source_rgb(0.25, 0.25, 0.28); cr.fill()  # straight bill
    cr.set_source_rgb(0.45, 0.45, 0.5); cr.set_line_width(12); cr.move_to(-40, -20); cr.line_to(-40, 40); cr.move_to(40, -20); cr.line_to(40, 40); cr.stroke()
    cr.restore()

def shrimp(k, cr, x, y, s=1.0, ang=0.0, t=0.0, dots=False):
    cr.save(); cr.translate(x, y); cr.rotate(ang + 0.1 * math.sin(t * 5)); cr.scale(s, s)
    for j in range(7):
        r = 34 - j * 3.5
        k.circle(cr, -j * 30, 8 * math.sin(j * 0.7 + t * 6), r, mix(SHRIMP, (0.85, 0.25, 0.2), j / 7))
    cr.move_to(-200, 0); cr.line_to(-250, -30); cr.line_to(-245, 30); cr.close_path(); cr.set_source_rgb(0.85, 0.25, 0.2); cr.fill()
    cr.set_source_rgba(1, 0.6, 0.45, 0.9); cr.set_line_width(4)
    for j in range(5):
        cr.move_to(-20 - j * 30, 20); cr.line_to(-25 - j * 30, 55); cr.stroke()
    cr.move_to(20, -10); cr.curve_to(70, -60, 120, -50, 150, -70); cr.move_to(20, 0); cr.curve_to(80, -20, 120, 0, 160, -10); cr.stroke()
    k.circle(cr, 18, -14, 7, (0.1, 0.1, 0.1))
    if dots:
        rnd = random.Random(4)
        for j in range(14):
            k.circle(cr, rnd.uniform(-190, 20), rnd.uniform(-25, 25), 7, k.AMBER, 0.9)
    cr.restore()

def algae(k, cr, x, y, h, t, col, ph=0.0):
    cr.move_to(x, y)
    for j in range(1, 11):
        f = j / 10.0
        cr.line_to(x + 30 * math.sin(f * 4 + t * 2 + ph) * f, y - h * f)
    cr.set_source_rgb(*col); cr.set_line_width(18); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def lake_scene(k, cr, t, pinkness=0.0, water_y=1150):
    scene(k, cr, mix((0.98, 0.70, 0.45), (1.0, 0.55, 0.65), pinkness), mix((0.55, 0.32, 0.45), (0.65, 0.25, 0.45), pinkness))
    glow_disc(k, cr, 780, 700, 110, (1, 0.95, 0.75), (1, 0.7, 0.4), halo=(1, 0.8, 0.5), ha=0.5)
    # far hills
    cr.move_to(40, 1000); cr.curve_to(300, 900, 500, 960, 700, 920); cr.curve_to(850, 890, 1000, 950, 1040, 930); cr.line_to(1040, 1150); cr.line_to(40, 1150); cr.close_path()
    cr.set_source_rgba(0.35, 0.18, 0.32, 0.8); cr.fill()
    g = cairo.LinearGradient(0, water_y, 0, 1400)
    g.add_color_stop_rgb(0, *mix((0.55, 0.65, 0.80), (1.0, 0.55, 0.70), pinkness)); g.add_color_stop_rgb(1, *mix((0.25, 0.32, 0.50), (0.60, 0.22, 0.45), pinkness))
    cr.rectangle(0, water_y, 1080, 300); cr.set_source(g); cr.fill()
    for n in range(5):
        wavy(cr, 40, 1040, water_y + 30 + n * 50, 6, t * 2 + n)
        cr.set_source_rgba(1, 1, 1, 0.15); cr.set_line_width(4); cr.stroke()

def draw(cr, t, i, lt, k):
    if i in (0, 9):
        if i == 0:
            pk = 0.45 + 0.55 * k.eo(k.prog(lt, 0.6, 1.6))    # bird flushes pink after the gulp, and stays pink
            lake_scene(k, cr, t, pk * 0.6)
            gulp = k.prog(lt, 0.2, 0.6)
            if gulp < 1: shrimp(k, cr, k.lerp(260, 330, gulp), k.lerp(1000, 870, gulp), 0.8 * (1 - gulp) + 0.2, -0.4, t)
            flamingo(k, cr, 600, 1390, 1.0, pk, t)
            burst(k, cr, 460, 900, k.prog(lt, 0.6, 1.2), PINK, 500)
            particles(k, cr, t, 350, 600, 800, 1150, 26, PINK, 12, 3, 0.6, 0.9 * k.prog(lt, 0.7, 1.0))
            chick_p = k.pop(lt - 1.9, 0.35)
            if chick_p > 0:
                cr.save(); cr.translate(880, 1260); cr.scale(chick_p, chick_p); cr.translate(-880, -1260)
                chick(k, cr, 880, 1260, 0.6, t); cr.restore()
                pill(k, cr, "BORN GREY", 860, 1010, GREY, 46, chick_p)
            end_scene(k, cr)
            title(k, cr, "FLAMINGOS ARE PINK", "BECAUSE OF FOOD", PINK, 9)
        else:
            lake_scene(k, cr, t, 0.6)
            flamingo(k, cr, 600, 1390, 1.0, 1.0, t)
            shrimp(k, cr, 260, 1300, 0.5, 0.2, t)
            end_scene(k, cr)
            title(k, cr, "SEND THIS TO THE FRIEND", "YOU ARE WHAT YOU EAT", PINK, 9, s2=104)
            send_cta(k, cr, lt, 900, 760)
    elif i == 1:
        scene(k, cr, (0.55, 0.45, 0.38), (0.30, 0.22, 0.18))
        # mud-mound nest
        cr.move_to(140, 1400); cr.curve_to(220, 1120, 860, 1120, 940, 1400); cr.close_path()
        g = cairo.LinearGradient(0, 1120, 0, 1400); g.add_color_stop_rgb(0, 0.62, 0.48, 0.36); g.add_color_stop_rgb(1, 0.35, 0.25, 0.18); cr.set_source(g); cr.fill()
        p = k.eo(k.prog(lt, 0.0, 0.6))
        for n, (dx, a) in enumerate(((-260, -0.6), (250, 0.5))):     # eggshell halves fly apart
            cr.save(); cr.translate(540 + dx * p, 1150 - 120 * p); cr.rotate(a * p)
            cr.arc(0, 0, 90, 0, math.pi); cr.close_path(); cr.set_source_rgb(0.98, 0.97, 0.94); cr.fill(); cr.restore()
        chick(k, cr, 540, 1180, 1.45 * (0.7 + 0.3 * k.pop(lt, 0.4)), t)
        pill(k, cr, "GREY", 830, 760, GREY, 60, k.pop(lt - 0.8, 0.3))
        end_scene(k, cr)
        title(k, cr, "THEY HATCH", "FLUFFY AND GREY", GREY, lt)
    elif i == 2:
        # underwater: algae + brine shrimp, beak dipping in from the top
        scene(k, cr, (0.22, 0.48, 0.55), (0.06, 0.20, 0.28))
        for n in range(9):
            algae(k, cr, 90 + n * 110, 1420, 260 + 80 * (n % 3), t, (0.25, 0.70, 0.40) if n % 2 else (0.75, 0.25, 0.30), n)
        for n in range(4):
            sx = 200 + ((n * 230 + t * 60) % 800); sy = 850 + 110 * math.sin(n * 2 + t)
            shrimp(k, cr, sx, sy, 0.75, 0.05 * n, t + n)
        dip = k.eo(k.prog(lt, 0.1, 0.8))
        cr.save(); cr.translate(560, 330 + 250 * dip); cr.rotate(math.pi * 0.95)
        cr.move_to(-20, 0); cr.curve_to(-120, 0, -150, 60, -120, 130); cr.curve_to(-90, 80, -60, 50, 30, 40); cr.close_path(); cr.set_source_rgb(0.98, 0.9, 0.85); cr.fill()
        cr.restore()
        particles(k, cr, t, 100, 600, 1000, 1350, 30, (0.8, 0.95, 1.0), 6, 5, 0.4, 0.5)
        pill(k, cr, "ALGAE", 260, 1320, k.GREEN, 50, k.pop(lt - 0.6, 0.3))
        pill(k, cr, "BRINE SHRIMP", 720, 1320, SHRIMP, 50, k.pop(lt - 1.4, 0.3))
        end_scene(k, cr)
        title(k, cr, "THEY EAT ALGAE AND", "TINY BRINE SHRIMP", SHRIMP, lt, s2=118)
    elif i == 3:
        # magnifier: shrimp full of orange pigment dots
        scene(k, cr, (0.10, 0.16, 0.26), (0.05, 0.08, 0.14))
        z = 0.7 + 0.5 * k.eo(k.prog(lt, 0.0, 0.8))
        k.circle(cr, 540, 920, 400, (0.16, 0.30, 0.40))
        cr.save(); cr.arc(540, 920, 400, 0, 2 * math.pi); cr.clip()
        shrimp(k, cr, 640, 920, 2.0 * z, 0.0, t, dots=True)
        cr.restore()
        k.circle(cr, 540, 920, 400, (0.85, 0.88, 0.95), 1, 26)
        cr.save(); cr.translate(820, 1200); cr.rotate(0.8); k.rrect(cr, 0, -30, 260, 60, 30); cr.set_source_rgb(0.3, 0.3, 0.35); cr.fill(); cr.restore()
        pill(k, cr, "CAROTENOIDS", 540, 1330, k.AMBER, 56, k.pop(lt - 1.0, 0.3))
        end_scene(k, cr)
        title(k, cr, "PACKED WITH", "CAROTENOIDS", k.AMBER, lt, s2=132)
    elif i == 4:
        scene(k, cr, (0.14, 0.20, 0.30), (0.07, 0.10, 0.17))
        ground(k, cr, 1180, (0.22, 0.30, 0.42), (0.12, 0.16, 0.24))
        # carrot (left) = shrimp (right), linked by the same pigment
        p = k.pop(lt - 0.1, 0.35)
        cr.save(); cr.translate(290, 950); cr.scale(p, p); cr.rotate(0.35)
        cr.move_to(-90, -220); cr.curve_to(-80, 40, -20, 260, 0, 300); cr.curve_to(20, 260, 80, 40, 90, -220); cr.close_path()
        g = cairo.LinearGradient(-90, 0, 90, 0); g.add_color_stop_rgb(0, 1, 0.62, 0.15); g.add_color_stop_rgb(1, 0.88, 0.42, 0.05); cr.set_source(g); cr.fill()
        for j in range(5): cr.move_to(-70 + j * 6, -150 + j * 80); cr.line_to(-20 + j * 6, -140 + j * 80)
        cr.set_source_rgba(0.6, 0.3, 0.05, 0.6); cr.set_line_width(6); cr.stroke()
        for a in (-0.5, 0, 0.5):
            cr.save(); cr.translate(0, -220); cr.rotate(a); k.rrect(cr, -18, -170, 36, 170, 18); cr.set_source_rgb(0.25, 0.70, 0.35); cr.fill(); cr.restore()
        cr.restore()
        shrimp(k, cr, 870, 930, 1.3 * k.pop(lt - 0.4, 0.35), -0.5, t, dots=True)
        k.text(cr, "=", 560, 990, 200, k.AMBER, outline=12)
        pill(k, cr, "SAME PIGMENT FAMILY", 540, 1300, k.AMBER, 50, k.pop(lt - 0.9, 0.3))
        end_scene(k, cr)
        title(k, cr, "THE SAME FAMILY THAT", "MAKES CARROTS ORANGE", k.AMBER, lt, s2=108)
    elif i == 5:
        # inside the bird: liver turns orange dots pink
        scene(k, cr, (0.30, 0.10, 0.20), (0.14, 0.04, 0.10))
        cr.save(); cr.translate(540, 900); cr.scale(1.0, 0.9)
        k.blob(cr, 0, 0, 420, 300, (0.55, 0.20, 0.35), (0.32, 0.08, 0.20)); cr.restore()
        k.blob(cr, 540, 920, 230, 150, (0.75, 0.25, 0.25), (0.48, 0.10, 0.14))     # liver
        k.text(cr, "LIVER", 540, 945, 64, (1, 0.85, 0.85), outline=8)
        for j in range(10):
            f = (j / 10.0 + t * 0.35) % 1.0
            x = 120 + 820 * f; y = 920 + 140 * math.sin(f * math.pi * 2 + j)
            col = k.AMBER if x < 540 else PINK
            k.circle(cr, x, y, 22, col)
        k.arrow(cr, 150, 700, 330, 760, k.AMBER, 0.9, 12, 32); k.arrow(cr, 750, 760, 930, 700, PINK, 0.9, 12, 32)
        pill(k, cr, "PINK PIGMENT", 540, 1270, PINK, 56, k.pop(lt - 0.8, 0.3))
        end_scene(k, cr)
        title(k, cr, "THE LIVER TURNS THEM", "INTO PINK PIGMENT", PINK, lt, s2=118)
    elif i == 6:
        # one big feather growing in, pink rising from the base
        scene(k, cr, (0.18, 0.20, 0.30), (0.08, 0.09, 0.15))
        g = k.eo(k.prog(lt, 0.0, 1.8))
        cr.save(); cr.translate(540, 1340); cr.rotate(-0.25); cr.scale(0.85, 0.85 * (0.35 + 0.65 * g))
        cr.move_to(0, 0); cr.curve_to(-260, -300, -200, -800, 0, -920); cr.curve_to(200, -800, 260, -300, 0, 0); cr.close_path()
        gr = cairo.LinearGradient(0, 0, 0, -920)
        gr.add_color_stop_rgb(0, *PINK2); gr.add_color_stop_rgb(max(0.01, min(0.99, g)), *PINK); gr.add_color_stop_rgb(min(1, g + 0.01), *GREY); gr.add_color_stop_rgb(1, *GREY)
        cr.set_source(gr); cr.fill()
        cr.move_to(0, 60); cr.line_to(0, -900); cr.set_source_rgb(0.98, 0.9, 0.92); cr.set_line_width(12); cr.stroke()
        for j in range(12):
            yy = -80 - j * 70
            cr.move_to(0, yy); cr.line_to(-150 * math.sin((j + 1) / 13 * math.pi), yy - 60); cr.move_to(0, yy); cr.line_to(150 * math.sin((j + 1) / 13 * math.pi), yy - 60)
        cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(4); cr.stroke()
        cr.restore()
        pill(k, cr, "NEW FEATHER", 820, 1180, k.GREEN, 50, k.pop(lt - 0.5, 0.3))
        end_scene(k, cr)
        title(k, cr, "IT BUILDS UP IN", "EVERY NEW FEATHER", k.GREEN, lt, s2=118)
    elif i == 7:
        # growth line: chick -> pale juvenile -> pink adult
        lake_scene(k, cr, t, 0.2, 1230)
        p = k.prog(lt, 0.1, 2.2)
        chick(k, cr, 210, 1300, 0.55, t)
        if p > 0.3: flamingo(k, cr, 500, 1300, 0.62, 0.35, t)
        if p > 0.65: flamingo(k, cr, 820, 1300, 0.85, 1.0, t)
        k.rrect(cr, 120, 760, 840 * p, 26, 13); cr.set_source_rgb(*k.AMBER); cr.fill()
        pill(k, cr, "SEVERAL YEARS", 540, 690, k.AMBER, 56, k.pop(lt - 0.3, 0.3))
        end_scene(k, cr)
        title(k, cr, "SEVERAL YEARS TO", "TURN FULLY PINK", PINK, lt)
    elif i == 8:
        scene(k, cr, (0.20, 0.22, 0.30), (0.10, 0.11, 0.16))
        for n in range(2):
            x0 = 70 + n * 480
            card(k, cr, x0, 640, 460, 740, (0.32, 0.14, 0.24) if n == 0 else (0.26, 0.28, 0.32), (0.16, 0.05, 0.12) if n == 0 else (0.12, 0.13, 0.16))
        flamingo(k, cr, 330, 1340, 0.62, 1.0, t)
        flamingo(k, cr, 810, 1340, 0.62, 1.0 - 0.8 * k.eo(k.prog(lt, 0.4, 1.8)), t)
        shrimp(k, cr, 380, 720, 0.5, 0, t)
        k.cross_badge(cr, 860, 730, k.pop(lt - 0.3, 0.3))
        pill(k, cr, "PIGMENT", 300, 1330, PINK, 46, 1.0)
        pill(k, cr, "NO PIGMENT", 780, 1330, GREY, 46, k.pop(lt - 0.3, 0.3))
        end_scene(k, cr)
        title(k, cr, "NO PIGMENT, AND NEW", "FEATHERS GROW PALE", GREY, lt, s2=108)
