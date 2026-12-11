import math, cairo, random, sys
sys.path.insert(0, "/home/claude/work")
from common import title, pill, burst, panel, glow_disc, stars, send_cta

PX, PY, PWD, PH = 40, 600, 1000, 720          # night-sky panel (full stage width)
HZ = 1130                                      # horizon line inside panel
MOON_O = ((1.0, 0.86, 0.55), (0.93, 0.55, 0.22))
MOON_W = ((1.0, 1.0, 0.95), (0.80, 0.84, 0.92))

def moon(k, cr, x, y, r, warm=True, a=1.0):
    c = MOON_O if warm else MOON_W
    k.hotspot(cr, x, y, r * 2.0, c[1], 0.35 * a)
    glow_disc(k, cr, x, y, r, c[0], c[1])
    rnd = random.Random(4)
    for j in range(7):
        ang = rnd.uniform(0, 6.28); d = rnd.uniform(0.1, 0.65) * r
        k.circle(cr, x + math.cos(ang) * d, y + math.sin(ang) * d, r * rnd.uniform(0.07, 0.16), (0.55, 0.35, 0.2) if warm else (0.55, 0.6, 0.7), 0.25)

def sky(k, cr, t, x=PX, y=PY, w=PWD, h=PH, warm=True):
    cr.save(); k.rrect(cr, x, y, w, h, 40); cr.clip()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, 0.05, 0.08, 0.20); g.add_color_stop_rgb(0.75, 0.16, 0.16, 0.36) if warm else g.add_color_stop_rgb(0.75, 0.08, 0.14, 0.30)
    g.add_color_stop_rgb(1, 0.30, 0.20, 0.38) if warm else g.add_color_stop_rgb(1, 0.10, 0.18, 0.34)
    cr.rectangle(x, y, w, h); cr.set_source(g); cr.fill()
    stars(k, cr, t, y + 20, y + h * 0.6, 26, 5, 0.7)
    cr.restore()

def land(k, cr, x=PX, y=PY, w=PWD, h=PH, hz=HZ):
    cr.save(); k.rrect(cr, x, y, w, h, 40); cr.clip()
    # far hills
    cr.move_to(x, hz)
    for j in range(0, 11): cr.line_to(x + w * j / 10, hz - 30 - 25 * math.sin(j * 1.3))
    cr.line_to(x + w, y + h); cr.line_to(x, y + h); cr.close_path(); cr.set_source_rgb(0.10, 0.13, 0.22); cr.fill()
    # near ground
    g = cairo.LinearGradient(0, hz, 0, y + h); g.add_color_stop_rgb(0, 0.07, 0.10, 0.17); g.add_color_stop_rgb(1, 0.04, 0.06, 0.11)
    cr.move_to(x, hz + 20); cr.curve_to(x + w * 0.3, hz - 10, x + w * 0.7, hz + 40, x + w, hz + 10)
    cr.line_to(x + w, y + h); cr.line_to(x, y + h); cr.close_path(); cr.set_source(g); cr.fill()
    # houses + trees silhouettes with lit windows
    for hx, hw, hh in ((150, 110, 80), (300, 90, 70), (760, 130, 95)):
        by = hz + 30
        cr.rectangle(hx, by - hh, hw, hh); cr.move_to(hx - 12, by - hh); cr.line_to(hx + hw / 2, by - hh - 55); cr.line_to(hx + hw + 12, by - hh)
        cr.set_source_rgb(0.03, 0.05, 0.09); cr.fill()
        cr.rectangle(hx + hw * 0.3, by - hh * 0.65, 22, 22); cr.set_source_rgb(1.0, 0.8, 0.4); cr.fill()
    for tx in (470, 520, 900, 960):
        cr.move_to(tx, hz + 40); cr.line_to(tx - 30, hz + 40); cr.line_to(tx, hz - 90); cr.line_to(tx + 30, hz + 40); cr.close_path()
        cr.set_source_rgb(0.03, 0.05, 0.09); cr.fill()
    cr.restore()
    cr.save(); k.rrect(cr, x, y, w, h, 40); cr.set_source_rgba(1, 1, 1, 0.15); cr.set_line_width(4); cr.stroke(); cr.restore()

def big_scene(k, cr, t, r, mx=560, my=None):
    sky(k, cr, t)
    my = my if my is not None else HZ - r * 0.55
    cr.save(); k.rrect(cr, PX, PY, PWD, PH, 40); cr.clip(); moon(k, cr, mx, my, r); cr.restore()
    land(k, cr)

def hand(k, cr, x, y, s=1.0):
    """Forearm from below with index finger up; fingernail tip at (x, y)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    skin = cairo.LinearGradient(-80, 0, 80, 0); skin.add_color_stop_rgb(0, 0.86, 0.64, 0.50); skin.add_color_stop_rgb(1, 0.70, 0.48, 0.36)
    # finger
    k.rrect(cr, -26, -6, 52, 230, 26); cr.set_source(skin); cr.fill()
    # fist
    k.rrect(cr, -70, 180, 150, 170, 50); cr.set_source(skin); cr.fill()
    for j in range(3):
        k.rrect(cr, 30, 200 + j * 45, 70, 40, 20); cr.set_source_rgb(0.78, 0.55, 0.42); cr.fill()
    # forearm
    k.rrect(cr, -60, 320, 130, 420, 50); cr.set_source(skin); cr.fill()
    # nail
    k.rrect(cr, -18, 2, 36, 46, 16); cr.set_source_rgba(1, 0.9, 0.85, 0.9); cr.fill()
    cr.restore()

def camera(k, cr, x, y, w, h, t, lt):
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, 0.30, 0.33, 0.40); g.add_color_stop_rgb(1, 0.14, 0.16, 0.21)
    k.rrect(cr, x + w * 0.62, y - 50, w * 0.22, 70, 16); cr.set_source_rgb(0.22, 0.24, 0.30); cr.fill()
    k.rrect(cr, x, y, w, h, 46); cr.set_source(g); cr.fill()
    k.circle(cr, x + w * 0.16, y - 8, 22, k.RED)

def draw(cr, t, i, lt, k):
    W = k.W
    if i == 0:
        # hook: huge moon -> snaps to its real size at 0.7 s -> swells back (illusion) by 2.2 s
        s = k.eo(k.prog(lt, 0.4, 0.8)); back = k.eo(k.prog(lt, 2.0, 2.6))
        r = k.lerp(300, 120, s * (1 - back))
        big_scene(k, cr, t, r, 560, HZ - 150 - (1 - s * (1 - back)) * 40)
        if 0.4 <= lt < 2.0:
            cr.set_dash([22, 16]); cr.arc(560, HZ - 190, 300, 0, 2 * math.pi); cr.set_source_rgba(*k.RED, 0.9); cr.set_line_width(8); cr.stroke(); cr.set_dash([])
            pill(k, cr, "REAL SIZE", 560, HZ - 190 + 175, k.GREEN, 48, k.pop(lt - 0.5, 0.3))
        burst(k, cr, 560, HZ - 190, k.prog(lt, 0.4, 1.0), k.AMBER, 560)
        title(k, cr, "THE HUGE HORIZON MOON", "IS AN ILLUSION", k.RED, 9, 430)
    elif i == 1:
        title(k, cr, "LOW OR HIGH:", "SAME SIZE", k.GREEN, lt, 430)
        for n, (x0, my) in enumerate(((40, 1040), (550, 760))):
            sky(k, cr, t, x0, PY, 490, PH, warm=(n == 0))
            cr.save(); k.rrect(cr, x0, PY, 490, PH, 40); cr.clip()
            moon(k, cr, x0 + 245, my, 120 * k.pop(lt - 0.1 - 0.2 * n, 0.35), warm=(n == 0))
            cr.restore()
            land(k, cr, x0, PY, 490, PH, HZ + 40)
            pill(k, cr, "LOW" if n == 0 else "HIGH", x0 + 245, PY + 70, k.AMBER if n == 0 else k.BLUE, 46, k.pop(lt - 0.3, 0.3))
        # equal-width brackets
        p = k.eo(k.prog(lt, 0.8, 1.4))
        for x0, my in ((285, 1040), (795, 760)):
            cr.set_source_rgba(*k.GREEN, p); cr.set_line_width(8)
            cr.move_to(x0 - 120, my + 150); cr.line_to(x0 - 120 + 240 * p, my + 150); cr.stroke()
        pill(k, cr, "0.52°  BOTH TIMES", W / 2, 1250, k.GREEN, 50, k.pop(lt - 1.2, 0.3))
    elif i == 2:
        title(k, cr, "SAME ZOOM,", "SAME WIDTH", k.GREEN, lt, 430)
        camera(k, cr, 70, 640, 940, 600, t, lt)
        # two photos on the camera screen
        for n in range(2):
            x0 = 120 + n * 430; y0 = 700
            sky(k, cr, t, x0, y0, 410, 400, warm=(n == 0))
            cr.save(); k.rrect(cr, x0, y0, 410, 400, 40); cr.clip()
            moon(k, cr, x0 + 205, 990 if n == 0 else 830, 85, warm=(n == 0)); cr.restore()
            land(k, cr, x0, y0, 410, 400, 1040)
            pill(k, cr, "PHOTO " + str(n + 1), x0 + 205, y0 + 60, k.AMBER, 44, k.pop(lt - 0.2 - 0.5 * n, 0.3))
        # shutter blink only inside the screen
        if 0.45 < lt < 0.6:
            k.rrect(cr, 110, 690, 860, 420, 30); cr.set_source_rgba(1, 1, 1, 0.3); cr.fill()
        k.check_badge(cr, 540, 1180, k.pop(lt - 1.4, 0.3))
    elif i == 3:
        title(k, cr, "YOUR FINGERNAIL", "COVERS IT", k.AMBER, lt, 430)
        second = lt > 1.9
        my = 760 if second else 1050
        sky(k, cr, t, warm=not second)
        cr.save(); k.rrect(cr, PX, PY, PWD, PH, 40); cr.clip()
        moon(k, cr, 540, my, 34, warm=not second)
        cr.restore()
        land(k, cr)
        rise = k.eo(k.prog(lt - (1.9 if second else 0), 0.1, 0.6))
        cr.save(); k.rrect(cr, PX, PY, PWD, PH, 40); cr.clip()
        hand(k, cr, 540, k.lerp(1500, my - 24, rise), 1.25)
        cr.restore()
        pp = k.pop(lt - (2.4 if second else 0.7), 0.3)
        pill(k, cr, "HIGH" if second else "LOW", 800, 690, k.GREEN, 50, pp)
        k.check_badge(cr, 940, 690, pp * 0.7)
    elif i in (4, 5):
        title(k, cr, "BRAIN: HORIZON IS" if i == 4 else "SO IT SCALES", "FURTHER AWAY" if i == 4 else "THE MOON UP", k.AMBER if i == 4 else k.RED, lt if i == 4 else 9, 430)
        panel(k, cr, 40, 600, 1000, 720, (0.10, 0.15, 0.30), (0.06, 0.09, 0.18))
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip(); k.floor(cr, t, 1180, y1=1320); cr.restore()
        ox, oy = 600, 1180
        # flattened dome
        p = k.eo(k.prog(lt, 0.1, 0.8)) if i == 4 else 1
        cr.save(); cr.translate(ox, oy); cr.scale(1, 0.48)
        cr.arc(0, 0, 420, math.pi, math.pi + math.pi * p); cr.restore()
        cr.set_source_rgba(*k.BLUE, 0.9); cr.set_line_width(10); cr.set_dash([26, 14]); cr.stroke(); cr.set_dash([])
        # observer
        k.circle(cr, ox, oy - 70, 26, (0.9, 0.9, 0.95)); k.rrect(cr, ox - 22, oy - 46, 44, 46, 14); cr.set_source_rgb(0.9, 0.9, 0.95); cr.fill()
        q = k.eo(k.prog(lt, 0.6, 1.2)) if i == 4 else 1
        k.arrow(cr, ox, oy - 110, ox, oy - 110 - 100 * q, k.GREEN, 1, 12, 30)
        k.arrow(cr, ox - 40, oy - 40, ox - 40 - 300 * q, oy - 40, k.AMBER, 1, 12, 30)
        pill(k, cr, "NEAR", ox + 110, oy - 200, k.GREEN, 46, k.pop(lt - 0.9, 0.3) if i == 4 else 1)
        pill(k, cr, "FAR", ox - 220, oy + 70, k.AMBER, 46, k.pop(lt - 1.2, 0.3) if i == 4 else 1)
        mr = 60
        if i == 5:
            g = k.eo(k.prog(lt, 0.2, 0.9)); mr = 60 + 120 * g
            for a in range(8):
                ang = a * math.pi / 4
                k.arrow(cr, 250 + math.cos(ang) * (mr + 10), 990 + math.sin(ang) * (mr + 10),
                        250 + math.cos(ang) * (mr + 50), 990 + math.sin(ang) * (mr + 50), k.RED, g, 8, 18)
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 36); cr.clip()
        moon(k, cr, 250 if i == 5 else 200, 990 if i == 5 else 1090, mr); cr.restore()
        if i == 4: moon(k, cr, ox, oy - 300, 60, warm=False)
    elif i == 6:
        title(k, cr, "EVEN IN ORBIT,", "ASTRONAUTS SEE IT", k.BLUE, lt, 430)
        panel(k, cr, 40, 600, 1000, 720, (0.02, 0.03, 0.08), (0.01, 0.02, 0.05))
        cr.save(); k.rrect(cr, 40, 600, 1000, 720, 40); cr.clip()
        stars(k, cr, t, 620, 1000, 50, 9)
        # earth limb
        g = cairo.RadialGradient(540, 2300, 900, 540, 2300, 1250)
        g.add_color_stop_rgb(0, 0.10, 0.35, 0.70); g.add_color_stop_rgb(0.92, 0.25, 0.60, 0.95); g.add_color_stop_rgb(1, 0.6, 0.85, 1.0)
        cr.arc(540, 2300, 1250, 0, 2 * math.pi); cr.set_source(g); cr.fill()
        k.hotspot(cr, 540, 1070, 700, (0.5, 0.8, 1.0), 0.25)
        moon(k, cr, 300 + 40 * k.eo(k.prog(lt, 0, 2.5)), 1010, 150, warm=False)
        # generic capsule drifting
        cx = 790 - 30 * math.sin(t * 0.8); cy = 780
        cr.save(); cr.translate(cx, cy); cr.rotate(-0.25)
        cr.rectangle(-210, -30, 120, 60); cr.rectangle(90, -30, 120, 60); cr.set_source_rgb(0.25, 0.45, 0.85); cr.fill()
        k.rrect(cr, -80, -55, 160, 110, 30); cr.set_source_rgb(0.88, 0.9, 0.95); cr.fill()
        k.circle(cr, 30, -5, 22, (0.3, 0.6, 0.95))
        cr.restore()
        cr.restore()
        pill(k, cr, "STILL LOOKS BIG", 300, 1210, k.AMBER, 46, k.pop(lt - 1.0, 0.3))
    elif i == 7:
        title(k, cr, "SCIENTISTS STILL", "CAN'T EXPLAIN IT", k.RED, lt, 430)
        panel(k, cr, 60, 620, 960, 600, (0.13, 0.30, 0.24), (0.08, 0.20, 0.16), rim=(0.6, 0.45, 0.25))
        k.floor(cr, t, 1240, y1=1320)
        ideas = ["DISTANCE?", "SKY DOME?", "SIZE CUES?"]
        for n, s in enumerate(ideas):
            p = k.pop(lt - 0.2 - 0.45 * n, 0.3)
            if p > 0:
                k.text(cr, s, 120, 740 + n * 150, 66 * min(1, p), (0.95, 0.97, 0.9), anchor="l")
                if lt > 0.5 + 0.45 * n:
                    pill(k, cr, "MAYBE", 660, 718 + n * 150, k.AMBER, 44, k.pop(lt - 0.5 - 0.45 * n, 0.3))
        q = k.pop(lt - 1.8, 0.35)
        if q > 0:
            cr.save(); cr.translate(900, 900 + 10 * math.sin(t * 3)); cr.scale(q, q)
            k.text(cr, "?", 0, 120, 380, k.RED, outline=14); cr.restore()
    elif i == 8:
        big_scene(k, cr, t, 300, 560, HZ - 190)
        # phone taking the shot
        ph = k.eo(k.prog(lt, 0.15, 0.6))
        px, py = 760, k.lerp(1500, 1050, ph)
        k.rrect(cr, px - 110, py - 190, 220, 380, 30); cr.set_source_rgb(0.12, 0.13, 0.16); cr.fill()
        k.rrect(cr, px - 95, py - 170, 190, 330, 18); cr.set_source_rgb(0.06, 0.09, 0.2); cr.fill()
        k.circle(cr, px, py - 30, 18, (1.0, 0.8, 0.5))   # tiny moon in the photo
        k.circle(cr, px, py + 130, 18, (0.9, 0.9, 0.9))
        title(k, cr, "SEND THIS TO WHOEVER", "SHOOTS THE MOON", k.AMBER, 9, 430)
        send_cta(k, cr, lt, 890, 680)
