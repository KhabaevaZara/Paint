from PIL import Image, ImageDraw
import math



WIDTH, HEIGHT = 900, 700
COLS, ROWS = 100, 78                
CELL_W = WIDTH / COLS
CELL_H = HEIGHT / ROWS
FRAMES = 20
FILENAME = "van_gogh_starry_night.gif"




STARS = [
    (0.06, 0.08, 0.040), (0.16, 0.10, 0.035), (0.26, 0.06, 0.038),
    (0.38, 0.11, 0.032), (0.48, 0.07, 0.036), (0.58, 0.13, 0.030),
    (0.68, 0.09, 0.034), (0.74, 0.28, 0.030), (0.90, 0.32, 0.028),
    (0.05, 0.30, 0.032), (0.13, 0.22, 0.030), (0.33, 0.24, 0.028),
    (0.52, 0.20, 0.030), (0.44, 0.36, 0.026), (0.63, 0.40, 0.028),
    (0.20, 0.42, 0.028), (0.78, 0.46, 0.024), (0.92, 0.52, 0.026),
    (0.08, 0.52, 0.028), (0.55, 0.53, 0.024),
]




SWIRLS = [
    (0.42, 0.36, 0.45,  1.2,  1.0),
    (0.22, 0.52, 0.30, -1.0,  1.0),
    (0.62, 0.22, 0.35,  1.0, -1.0),
    (0.85, 0.58, 0.25, -1.0,  1.0),
    (0.52, 0.12, 0.32,  1.2,  1.0),
    (0.30, 0.30, 0.25,  1.0, -1.0),
]



VILLAGE_LIGHTS = [
    (0.28, 0.80), (0.34, 0.83), (0.40, 0.80), (0.45, 0.84),
    (0.51, 0.81), (0.57, 0.84), (0.62, 0.80), (0.68, 0.83),
    (0.32, 0.88), (0.42, 0.89), (0.52, 0.88), (0.60, 0.90),
    (0.66, 0.86), (0.73, 0.85),
]



STROKE_LEN = {'sky': 4.5, 'cypress': 6.0, 'hills': 4.0, 'star': 3.0, 'moon': 3.5}
STROKE_W   = {'sky': 4,   'cypress': 6,   'hills': 4,   'star': 3,   'moon': 4}

MOON_X, MOON_Y, MOON_R = 0.82, 0.16, 0.075


def vary(c, seed, amt=18):

    r, g, b = c
    v1 = math.sin(seed * 12.9898) * amt
    v2 = math.cos(seed * 78.233) * amt
    v3 = math.sin(seed * 45.164 + 1.7) * amt
    return (max(0, min(255, int(r + v1))),
            max(0, min(255, int(g + v2))),
            max(0, min(255, int(b + v3))))


def classify(nx, ny, t):

    if nx <= 0.38 and ny >= 0.05:
        prog = (ny - 0.05) / 0.95
        sway = (math.sin(ny * 7 + t * 0.5) * 0.025 * prog
                + math.sin(ny * 18 + t * 0.3) * 0.012 + prog * 0.02)
        center = 0.14 + sway
        half_w = 0.005 + prog * 0.19
        if abs(nx - center) <= half_w:
            edge = abs(nx - center) / half_w
            f = (math.sin(ny * 65 + nx * 18 + t * 0.5) * 0.40
                 + math.cos(ny * 40 - nx * 55 + t * 0.4) * 0.32
                 + math.sin(ny * 110 + t * 0.3) * 0.22
                 + math.sin(nx * 45 + t * 0.2) * 0.18) - edge * 0.55
            if   f >  0.50: c = ( 75, 105,  55)
            elif f >  0.10: c = ( 48,  78,  35)
            elif f > -0.30: c = ( 28,  52,  22)
            elif f > -0.65: c = ( 15,  30,  12)
            else:           c = (  5,  12,   5)
            return c, 'cypress', None



    hill_line = (0.70 + math.sin(nx * 6.5) * 0.06
                 + math.sin(nx * 17 + 1.2) * 0.03)
    if ny > hill_line:
        for lx, ly in VILLAGE_LIGHTS:
            d = math.hypot(nx - lx, ny - ly)
            if d < 0.008: return (255, 220, 90), 'hills', None
            if d < 0.018: return (220, 170, 70), 'hills', None
        # церковь
        if 0.47 < nx < 0.53:
            top = hill_line - 0.14
            if top < ny < hill_line:
                prog = (ny - top) / 0.14
                if abs(nx - 0.50) < 0.004 + prog * 0.018:
                    return (22, 30, 48), 'hills', None
        wave = (math.sin(nx * 38 + ny * 22 + t * 0.6) * 0.38
                + math.sin(nx * 20 - ny * 32 + t * 0.5) * 0.32
                + math.cos(nx * 60 + ny * 14 - t * 0.5) * 0.28
                + math.sin(nx * 95 + ny * 50) * 0.12)
        if   wave >  0.40: c = (55, 85, 130)
        elif wave >  0.05: c = (38, 62, 105)
        elif wave > -0.35: c = (25, 42,  78)
        else:              c = (14, 24,  52)
        return c, 'hills', None


    d = math.hypot(nx - MOON_X, ny - MOON_Y)
    if d <= MOON_R * 3.2:
        d_sh = math.hypot(nx - (MOON_X - 0.028), ny - (MOON_Y - 0.018))
        if d < MOON_R and d_sh > MOON_R * 0.70:
            return (255, 252, 200), 'moon', None
        if d < MOON_R:
            return (245, 210, 90), 'moon', None
        ring = d / MOON_R
        ang = math.atan2(ny - MOON_Y, nx - MOON_X)
        s = math.sin(ang * 4 + d * 60 - t * 0.8)
        if ring < 1.4: return ((255, 230, 130) if s > -0.3 else (240, 200, 100)), 'moon', None
        if ring < 1.9: return ((235, 205, 120) if s >  0   else (205, 175,  95)), 'moon', None
        if ring < 2.5: return ((200, 175, 125) if s > -0.2 else (165, 155, 130)), 'moon', None
        if ring < 3.0: return ((155, 155, 155) if s >  0   else (125, 135, 155)), 'moon', None



    for sx, sy, sr in STARS:
        d = math.hypot(nx - sx, ny - sy)
        if d > sr * 4.0: continue
        if d < sr * 0.30: return (255, 255, 245), 'star', (sx, sy)
        if d < sr * 0.55: return (255, 255, 210), 'star', (sx, sy)
        ang = math.atan2(ny - sy, nx - sx)
        ring = d / sr
        r = math.sin(ang * 3 + t + d * 80)
        if ring < 1.0: return ((255, 240, 130) if r > -0.3 else (250, 220, 100)), 'star', (sx, sy)
        if ring < 1.6: return ((250, 220, 110) if r >  0   else (230, 195,  85)), 'star', (sx, sy)
        if ring < 2.3: return ((215, 200, 130) if r > -0.2 else (175, 175, 130)), 'star', (sx, sy)
        if ring < 3.1: return ((140, 165, 200) if r >  0   else ( 85, 125, 180)), 'star', (sx, sy)
        if ring < 4.0: return (( 80, 120, 180) if r >  0   else ( 45,  85, 155)), 'star', (sx, sy)



    v, wt = 0.0, 0.0
    for cx, cy, radius, freq, strength in SWIRLS:
        dx, dy = nx - cx, ny - cy
        r2 = dx * dx + dy * dy
        if r2 < radius * radius:
            ang = math.atan2(dy, dx)
            phase = (math.sqrt(r2) / radius) * 14 * freq - ang * freq * 2.2 + t * strength
            w = (1.0 - math.sqrt(r2) / radius) ** 1.2
            v += math.sin(phase) * w * strength
            wt += w
    if wt > 0: v /= wt
    v += 0.22 * math.sin(nx * 20 + ny * 14 - t * 0.8)
    v += 0.14 * math.sin(nx * 42 - ny * 32 + t * 0.7)
    v += 0.08 * math.sin(nx * 75 + ny * 55 + t * 0.6)
    if   v >  0.60: c = (225, 240, 255)
    elif v >  0.30: c = (160, 195, 240)
    elif v >  0.05: c = (105, 155, 215)
    elif v > -0.20: c = ( 65, 110, 185)
    elif v > -0.50: c = ( 40,  75, 155)
    else:           c = ( 20,  42, 105)
    return c, 'sky', None


def brush_angle(nx, ny, t, region, extra):
    if region == 'cypress':
        return math.pi / 2 + math.sin(ny * 28 + t * 0.5) * 0.18
    if region == 'hills':
        return math.sin(nx * 10 + t * 0.4) * 0.30
    if region == 'moon':
        return math.atan2(ny - MOON_Y, nx - MOON_X) + math.pi / 2
    if region == 'star':
        sx, sy = extra
        return math.atan2(ny - sy, nx - sx) + math.pi / 2
    vx, vy = 0.0, 0.0
    for cx, cy, radius, freq, strength in SWIRLS:
        dx, dy = nx - cx, ny - cy
        r2 = dx * dx + dy * dy
        if 1e-9 < r2 < radius * radius:
            r = math.sqrt(r2)
            w = (1.0 - r / radius) ** 1.4 * strength
            vx += (-dy / r) * w
            vy += ( dx / r) * w
    if vx * vx + vy * vy < 1e-9:
        return 0.0
    return math.atan2(vy, vx)


def draw_curved_stroke(draw, x, y, angle, length, width, color, curvature=0.0):
    segs = 5
    seg_len = length / segs
    pts = [(x, y)]
    cx, cy, a = x, y, angle
    for _ in range(segs):
        a += curvature
        cx += math.cos(a) * seg_len
        cy += math.sin(a) * seg_len
        pts.append((cx, cy))
    sx = x - (pts[0][0] + pts[-1][0]) / 2
    sy = y - (pts[0][1] + pts[-1][1]) / 2
    pts = [(p[0] + sx, p[1] + sy) for p in pts]
    draw.line(pts, fill=color, width=width, joint='curve')





print("Рендер мазков...")
frames = []
for f in range(FRAMES):
    t = 2 * math.pi * f / FRAMES
    img = Image.new('RGB', (WIDTH, HEIGHT), color=(10, 20, 50))
    draw = ImageDraw.Draw(img)

    for y in range(ROWS):
        for x in range(COLS):
            nx = (x + 0.5) / COLS
            ny = (y + 0.5) / ROWS
            color, region, extra = classify(nx, ny, t)
            angle = brush_angle(nx, ny, t, region, extra)



            seed = x * 1000 + y + f * 0.1
            jitter = (math.sin(seed * 12.9898) * 0.6
                      + math.cos(seed * 4.1) * 0.4)
            angle += jitter * 0.20

            L = STROKE_LEN[region] * CELL_W * (1.0 + jitter * 0.18)
            w = STROKE_W[region]
            col = vary(color, seed, 15)            



            if   region == 'sky':     curv = math.sin(seed * 0.7) * 0.15
            elif region == 'cypress': curv = math.sin(seed * 0.5) * 0.20
            elif region in ('star', 'moon'): curv = 0.10
            else:                     curv = 0.0

            px = nx * WIDTH  + jitter * 2
            py = ny * HEIGHT + math.cos(seed * 3.3) * 2
            draw_curved_stroke(draw, px, py, angle, L, w, col, curv)

    frames.append(img)
    print(f"  Картинка {f+1}/{FRAMES}")

print("Сохранение GIF...")
frames[0].save(FILENAME, save_all=True, append_images=frames[1:],
               duration=130, loop=0, optimize=False)
print(f"ЖИЕСТЬ БРАТИШКА: {FILENAME}")