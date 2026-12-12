import math, cairo, sys
sys.path.insert(0, "/home/claude/work")
from c12 import scene, end_scene, card, title, ground, particles, pill, burst, glow_disc, send_cta

CAR = (0.95, 0.42, 0.30)
CAR2 = (0.72, 0.22, 0.18)
SKY = ((0.30, 0.48, 0.78), (0.62, 0.74, 0.92))
ASPH = (0.22, 0.24, 0.30)
KERB = (0.80, 0.80, 0.84)

SLOPE = 0.36   # hill angle (rad), road falls to the right

def hill_y(x, base=900):
    return base + math.tan(SLOPE) * (x - 540)

def side_car(k, cr, x, y, ang, s=1.0, wheel_rot=0.0):
    """Generic hatchback, side view, wheels on the line through (x, y)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    k.blob(cr, 0, 8, 260, 22, (0, 0, 0), (0, 0, 0), 0.35)
    # body
    cr.move_to(-250, -40); cr.line_to(-250, -110); cr.curve_to(-240, -140, -200, -150, -150, -150)
    cr.line_to(-110, -230); cr.curve_to(-100, -245, -80, -250, -60, -250); cr.line_to(90, -250)
    cr.curve_to(120, -250, 140, -240, 160, -215); cr.line_to(210, -150)
    cr.curve_to(250, -145, 262, -120, 262, -90); cr.line_to(262, -40); cr.close_path()
    g = cairo.LinearGradient(0, -250, 0, -40); g.add_color_stop_rgb(0, *CAR); g.add_color_stop_rgb(1, *CAR2)
    cr.set_source(g); cr.fill()
    # windows
    cr.move_to(-130, -155); cr.line_to(-95, -225); cr.line_to(-10, -225); cr.line_to(-10, -155); cr.close_path()
    cr.move_to(10, -155); cr.line_to(10, -225); cr.line_to(85, -225); cr.curve_to(105, -225, 120, -215, 135, -195); cr.line_to(180, -155); cr.close_path()
    cr.set_source_rgb(0.62, 0.82, 0.96); cr.fill()
    cr.rectangle(-240, -105, 500, 8); cr.set_source_rgba(1, 1, 1, 0.25); cr.fill()
    k.rrect(cr, 236, -110, 26, 22, 6); cr.set_source_rgb(1, 0.92, 0.6); cr.fill()      # headlight (front = right)
    k.rrect(cr, -250, -110, 18, 24, 5); cr.set_source_rgb(0.9, 0.15, 0.15); cr.fill()
    for wx in (-150, 160):
        k.circle(cr, wx, -40, 58, (0.10, 0.10, 0.12)); k.circle(cr, wx, -40, 30, (0.75, 0.78, 0.84))
        for a in range(5):
            aa = wheel_rot + a * 2 * math.pi / 5
            cr.move_to(wx, -40); cr.line_to(wx + math.cos(aa) * 28, -40 + math.sin(aa) * 28)
        cr.set_source_rgb(0.4, 0.42, 0.48); cr.set_line_width(6); cr.stroke()
    cr.restore()

def hill(k, cr, base=900, kerb=True):
    # road surface as a slanted band
    x0, x1 = 0, 1080
    cr.move_to(x0, hill_y(x0, base)); cr.line_to(x1, hill_y(x1, base)); cr.line_to(x1, 1420); cr.line_to(x0, 1420); cr.close_path()
    g = cairo.LinearGradient(0, base - 200, 0, 1420); g.add_color_stop_rgb(0, 0.30, 0.55, 0.30); g.add_color_stop_rgb(1, 0.14, 0.30, 0.16)
    cr.set_source(g); cr.fill()
    cr.move_to(x0, hill_y(x0, base)); cr.line_to(x1, hill_y(x1, base)); cr.line_to(x1, hill_y(x1, base) + 70); cr.line_to(x0, hill_y(x0, base) + 70); cr.close_path()
    cr.set_source_rgb(*ASPH); cr.fill()
    if kerb:
        cr.move_to(x0, hill_y(x0, base) + 70); cr.line_to(x1, hill_y(x1, base) + 70); cr.line_to(x1, hill_y(x1, base) + 96); cr.line_to(x0, hill_y(x0, base) + 96); cr.close_path()
        cr.set_source_rgb(*KERB); cr.fill()
    # houses on the slope
    for n, hx in enumerate((150, 420, 860)):
        hy = hill_y(hx, base) - 4
        k.rrect(cr, hx - 70, hy - 250, 140, 250, 6); cr.set_source_rgb(0.55 + 0.1 * n, 0.45, 0.42); cr.fill()
        cr.move_to(hx - 85, hy - 245); cr.line_to(hx, hy - 310); cr.line_to(hx + 85, hy - 245); cr.close_path(); cr.set_source_rgb(0.35, 0.22, 0.22); cr.fill()
        for wy in (hy - 200,):
            k.rrect(cr, hx - 45, wy, 34, 44, 4); k.rrect(cr, hx + 11, wy, 34, 44, 4); cr.set_source_rgb(1, 0.88, 0.55); cr.fill()

def top_car(k, cr, x, y, ang, wheel=0.0, s=1.0):
    """Top-down car, nose pointing along ang (0 = up the screen). wheel = front-wheel steer angle."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    k.rrect(cr, -118, -232, 236, 470, 70); cr.set_source_rgba(0, 0, 0, 0.3); cr.fill()
    for wx, wy, st in ((-118, -140, wheel), (118, -140, wheel), (-118, 150, 0), (118, 150, 0)):
        cr.save(); cr.translate(wx, wy); cr.rotate(st)
        k.rrect(cr, -26, -50, 52, 100, 14); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()
        k.rrect(cr, -10, -40, 20, 80, 6); cr.set_source_rgba(1, 1, 1, 0.12); cr.fill()
        cr.restore()
    k.rrect(cr, -110, -240, 220, 480, 64)
    g = cairo.LinearGradient(-110, 0, 110, 0); g.add_color_stop_rgb(0, *CAR2); g.add_color_stop_rgb(0.5, *CAR); g.add_color_stop_rgb(1, *CAR2)
    cr.set_source(g); cr.fill()
    k.rrect(cr, -86, -140, 172, 90, 24); cr.set_source_rgb(0.62, 0.82, 0.96); cr.fill()
    k.rrect(cr, -82, -40, 164, 150, 26); cr.set_source_rgb(0.85, 0.36, 0.26); cr.fill()
    k.rrect(cr, -80, 120, 160, 60, 20); cr.set_source_rgb(0.55, 0.75, 0.9); cr.fill()
    for sx in (-70, 70): k.rrect(cr, sx - 22, -238, 44, 18, 8); cr.set_source_rgb(1, 0.94, 0.65); cr.fill()
    cr.restore()

def topdown_road(k, cr, t, kerb_left, downhill):
    """Road seen from above; kerb strip and pavement on one side, slope arrows."""
    scene(k, cr, (0.25, 0.27, 0.33), (0.16, 0.17, 0.22))
    px = 40 if kerb_left else 860
    cr.rectangle(px, 330, 180, 1070); cr.set_source_rgb(0.55, 0.57, 0.62); cr.fill()       # pavement
    for yy in range(330, 1400, 90):
        cr.rectangle(px, yy, 180, 4); cr.set_source_rgba(0, 0, 0, 0.15); cr.fill()
    kx = 220 if kerb_left else 840
    cr.rectangle(kx - 20, 330, 40, 1070); cr.set_source_rgb(*KERB); cr.fill()
    # centre line, moving to show the slope direction
    off = (t * 140) % 160 * (1 if downhill else -1)
    for yy in range(200, 1500, 160):
        k.rrect(cr, (900 if kerb_left else 180) - 10, yy + off, 20, 80, 6); cr.set_source_rgba(1, 1, 1, 0.75); cr.fill()

def gear_knob(k, cr, x, y, label, col, p=1.0):
    if p <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(p, p)
    k.rrect(cr, -18, 0, 36, 220, 14); cr.set_source_rgb(0.25, 0.26, 0.3); cr.fill()
    glow_disc(k, cr, 0, -10, 110, (0.35, 0.36, 0.42), (0.12, 0.12, 0.15))
    k.text(cr, label, 0, 28, 110, col)
    cr.restore()

def draw(cr, t, i, lt, k):
    if i in (0, 9):
        scene(k, cr, *SKY)
        glow_disc(k, cr, 860, 560, 70, (1, 0.96, 0.75), (1, 0.8, 0.35), halo=(1, 0.85, 0.4), ha=0.5)
        hill(k, cr, 930)
        if i == 0:
            roll = k.eo(k.prog(lt, 0.55, 2.4)) * 260          # car starts rolling at the hook event and keeps going
            cx = 470 + roll * math.cos(SLOPE)
            side_car(k, cr, cx, hill_y(cx, 930) + 66, SLOPE, 1.25, roll / 58.0)
            if lt > 0.55:
                for n in range(4):
                    yy = hill_y(cx, 930) - 120 - n * 50
                    cr.move_to(cx - 360 - n * 20, yy - 60); cr.line_to(cx - 470 - n * 30, yy - 60 - 40)
                cr.set_source_rgba(1, 1, 1, 0.6 * k.prog(lt, 0.55, 0.8)); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            burst(k, cr, cx, hill_y(cx, 930) - 80, k.prog(lt, 0.55, 1.15), k.RED, 480)
            pill(k, cr, "ROLLING AWAY", 560, 1290, k.RED, 56, k.pop(lt - 1.2, 0.3), dark_text=False)
            end_scene(k, cr)
            title(k, cr, "YOU'RE PARKING", "ON HILLS WRONG", k.RED, 9)
        else:
            cx = 470
            side_car(k, cr, cx, hill_y(cx, 930) + 66, SLOPE, 1.25)
            k.check_badge(cr, 300, 1230, k.pop(lt - 0.4, 0.3) * 1.2)
            pill(k, cr, "WHEELS TO THE KERB", 640, 1290, k.GREEN, 50, k.pop(lt - 0.6, 0.3))
            end_scene(k, cr)
            title(k, cr, "SEND THIS TO THE FRIEND", "ON STEEP STREETS", k.AMBER, 9)
            send_cta(k, cr, lt, 900, 700)
    elif i == 1:
        # top-down: the parked car drifts off the kerb into the road
        topdown_road(k, cr, 0, True, True)
        d = k.eo(k.prog(lt, 0.2, 2.6))
        top_car(k, cr, 380 + 260 * d, 820 + 300 * d, math.pi + 0.45 * d, 0, 1.05)
        k.arrow(cr, 420, 900, 760, 1260, k.RED, 0.9 * k.prog(lt, 0.4, 0.8), 14, 40)
        pill(k, cr, "INTO THE ROAD", 640, 1320, k.RED, 54, k.pop(lt - 1.0, 0.3), dark_text=False)
        end_scene(k, cr)
        title(k, cr, "IF THE BRAKE SLIPS,", "IT ROLLS AWAY", k.RED, lt)
    elif i == 2:
        # big close-up of a front wheel turning against a kerb
        scene(k, cr, (0.20, 0.22, 0.28), (0.12, 0.13, 0.17))
        ground(k, cr, 1150, (0.30, 0.31, 0.36), (0.18, 0.18, 0.22))
        cr.rectangle(40, 1080, 1000, 70); cr.set_source_rgb(*KERB); cr.fill()
        rot = k.eo(k.prog(lt, 0.2, 1.2))
        cr.save(); cr.translate(540, 860); cr.scale(0.85, 0.85)
        # steering wheel (top) turning
        cr.save(); cr.rotate(-1.2 * rot)
        k.circle(cr, 0, 0, 300, (0.12, 0.12, 0.15), 1, 46)
        for a in (math.pi / 2, math.pi * 7 / 6, -math.pi / 6):
            cr.move_to(0, 0); cr.line_to(math.cos(a) * 280, math.sin(a) * 280)
        cr.set_source_rgb(0.12, 0.12, 0.15); cr.set_line_width(40); cr.stroke()
        k.circle(cr, 0, 0, 80, (0.25, 0.26, 0.32))
        k.circle(cr, 0, -300, 22, k.AMBER)
        cr.restore(); cr.restore()
        k.arrow(cr, 300, 640, 200, 760, k.GREEN, k.prog(lt, 0.3, 0.6), 14, 40)
        pill(k, cr, "TURN THE WHEEL", 540, 1260, k.GREEN, 54, k.pop(lt - 0.6, 0.3))
        end_scene(k, cr)
        title(k, cr, "TURN YOUR WHEELS SO", "THE KERB CATCHES IT", k.GREEN, lt, s2=112)
    elif i in (3, 5):
        down = (i == 3)
        # UK: kerb on the car's left. Nose down-screen -> kerb on screen right; nose up -> kerb on screen left
        topdown_road(k, cr, t, not down, down)
        steer = k.eo(k.prog(lt, 0.3, 1.1)) * 0.5
        if down:
            top_car(k, cr, 640, 830, math.pi, -steer, 1.2)       # front at bottom, wheels toward the kerb (screen right)
            for n in range(3):
                k.arrow(cr, 140, 520 + n * 260, 140, 640 + n * 260, k.BLUE, 0.85, 12, 32)
            pill(k, cr, "DOWNHILL", 250, 1300, k.BLUE, 56, k.pop(lt - 0.1, 0.3))
            pill(k, cr, "TOWARDS", 720, 1300, k.GREEN, 56, k.pop(lt - 1.0, 0.3))
            k.arrow(cr, 620, 1130, 780, 1190, k.GREEN, k.prog(lt, 0.9, 1.2), 14, 36)
        else:
            top_car(k, cr, 440, 900, 0, steer, 1.2)              # front at top, wheels away from the kerb (screen right)
            for n in range(3):
                k.arrow(cr, 930, 1180 - n * 260, 930, 1060 - n * 260, k.AMBER, 0.85, 12, 32)
            pill(k, cr, "UPHILL", 800, 1300, k.AMBER, 56, k.pop(lt - 0.1, 0.3))
            pill(k, cr, "AWAY", 380, 1300, k.GREEN, 56, k.pop(lt - 1.0, 0.3))
            k.arrow(cr, 480, 700, 650, 650, k.GREEN, k.prog(lt, 0.9, 1.2), 14, 36)
        end_scene(k, cr)
        title(k, cr, "FACING DOWNHILL?" if down else "FACING UPHILL?", "WHEEL TOWARDS KERB" if down else "WHEEL AWAY FROM KERB",
              k.BLUE if down else k.AMBER, lt, s2=110)
    elif i in (4, 6):
        # close-up side view: tyre meets the kerb and stops
        scene(k, cr, (0.30, 0.48, 0.78), (0.55, 0.68, 0.88))
        ground(k, cr, 1130, (0.30, 0.31, 0.36), (0.16, 0.16, 0.2))
        kx = 820 if i == 4 else 260
        k.rrect(cr, kx - 110, 950, 220, 190, 10); cr.set_source_rgb(*KERB); cr.fill()
        cr.rectangle(kx - 110, 950, 220, 18); cr.set_source_rgba(1, 1, 1, 0.5); cr.fill()
        d = k.eo(k.prog(lt, 0.0, 0.75))
        if i == 4: wx = k.lerp(260, kx - 340, d)
        else: wx = k.lerp(820, kx + 340, d)
        # big tyre
        rot = (wx / 180.0)
        k.circle(cr, wx, 900, 230, (0.09, 0.09, 0.11)); k.circle(cr, wx, 900, 130, (0.72, 0.75, 0.82))
        for a in range(6):
            aa = rot + a * math.pi / 3
            cr.move_to(wx, 900); cr.line_to(wx + math.cos(aa) * 120, 900 + math.sin(aa) * 120)
        cr.set_source_rgb(0.45, 0.47, 0.53); cr.set_line_width(22); cr.stroke()
        k.circle(cr, wx, 900, 40, (0.3, 0.32, 0.38))
        # body arch above the tyre
        cr.arc(wx, 900, 270, math.pi, 2 * math.pi); cr.set_source_rgb(*CAR); cr.set_line_width(40); cr.stroke()
        hit = k.prog(lt, 0.7, 1.3)
        burst(k, cr, kx + (-110 if i == 4 else 110), 980, hit, k.GREEN, 360)
        k.check_badge(cr, kx, 880, k.pop(lt - 0.9, 0.3) * 1.1)
        pill(k, cr, "WEDGED" if i == 4 else "STOPPED", 540, 1280, k.GREEN, 60, k.pop(lt - 0.8, 0.3))
        end_scene(k, cr)
        title(k, cr, "THE TYRE WEDGES", "AGAINST THE KERB", k.GREEN, lt) if i == 4 else title(k, cr, "ROLL BACK, AND IT", "STOPS ON THE KERB", k.GREEN, lt)
    elif i == 7:
        # handbrake close-up
        scene(k, cr, (0.18, 0.18, 0.22), (0.08, 0.08, 0.10))
        k.rrect(cr, 120, 1000, 840, 400, 60); cr.set_source_rgb(0.22, 0.22, 0.26); cr.fill()
        up = k.eo(k.prog(lt, 0.3, 0.9))
        cr.save(); cr.translate(380, 1120); cr.rotate(-0.15 - 0.55 * up)
        k.rrect(cr, -40, -40, 520, 80, 40); g = cairo.LinearGradient(0, -40, 0, 40); g.add_color_stop_rgb(0, 0.35, 0.36, 0.42); g.add_color_stop_rgb(1, 0.15, 0.15, 0.18)
        cr.set_source(g); cr.fill()
        k.rrect(cr, 380, -30, 60, 60, 20); cr.set_source_rgb(0.6, 0.62, 0.7); cr.fill()
        cr.restore()
        k.circle(cr, 380, 1120, 60, (0.1, 0.1, 0.12))
        pill(k, cr, "IN GEAR", 780, 900, k.GREEN, 56, k.pop(lt - 1.4, 0.3))
        k.hotspot(cr, 600, 860, 320, k.AMBER, 0.25 * up)
        pill(k, cr, "HANDBRAKE ON", 420, 700, k.AMBER, 56, k.pop(lt - 0.8, 0.3))
        end_scene(k, cr)
        title(k, cr, "HANDBRAKE ON FIRMLY", "+ LEAVE IT IN GEAR", k.AMBER, lt, s2=110)
    elif i == 8:
        scene(k, cr, (0.14, 0.16, 0.22), (0.08, 0.09, 0.12))
        for n in range(2):
            x0 = 70 + n * 480
            card(k, cr, x0, 640, 460, 720, (0.30, 0.26, 0.12) if n == 0 else (0.12, 0.22, 0.34), (0.16, 0.12, 0.05) if n == 0 else (0.05, 0.10, 0.18))
            p = k.pop(lt - 0.1 - 0.5 * n, 0.35)
            gear_knob(k, cr, x0 + 230, 960, "1" if n == 0 else "R", k.AMBER if n == 0 else k.BLUE, p)
            pill(k, cr, "UPHILL" if n == 0 else "DOWNHILL", x0 + 230, 720, k.AMBER if n == 0 else k.BLUE, 50, p)
            pill(k, cr, "FORWARD" if n == 0 else "REVERSE", x0 + 230, 1280, k.GREEN, 48, k.pop(lt - 0.5 - 0.5 * n, 0.3))
        end_scene(k, cr)
        title(k, cr, "FORWARD GEAR UPHILL,", "REVERSE DOWNHILL", k.GREEN, lt, s2=116)
