import math
import os
import random
from PIL import Image, ImageDraw

W, H     = 800, 600
FRAMES   = 60
FPS      = 20
OUT      = "van_gog.gif"


DEEP     = (12, 22, 58)
MID      = (28, 50, 108)
SKY      = (52, 82, 148)
LIGHT    = (95, 140, 200)
PALE     = (175, 208, 240)
WHITE    = (248, 248, 235)
YELLOW   = (255, 220, 90)
GOLD     = (255, 235, 140)
ORANGE   = (245, 175, 60)
DKGREEN  = (10, 28, 22)
GREEN    = (25, 52, 38)
MIDGREEN = (45, 80, 55)
NAVY     = (15, 22, 48)
VILLAGE  = (18, 28, 55)
BLACK    = (6, 10, 22)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def clamp_color(c):
    return tuple(max(0, min(255, int(v))) for v in c)


def draw_brush(d, x, y, angle, length, width, color, curve=0.0):

    half = length * 0.5
    c, s = math.cos(angle), math.sin(angle)
    x1, y1 = x - half * c, y - half * s
    x2, y2 = x + half * c, y + half * s
    mx = (x1 + x2) * 0.5 - curve * length * s * 0.5
    my = (y1 + y2) * 0.5 + curve * length * c * 0.5
    d.line([(x1, y1), (mx, my), (x2, y2)], fill=color, width=width)


SWIRLS = [
    (0.62 * W, 0.28 * H, 1.5, 170),
    (0.36 * W, 0.20 * H, 1.1, 125),
    (0.82 * W, 0.42 * H, 1.0, 135),
    (0.18 * W, 0.48 * H, 1.2, 145),
    (0.50 * W, 0.55 * H, 0.8, 105),
    (0.92 * W, 0.15 * H, 0.7, 95),
    (0.08 * W, 0.15 * H, 0.7, 105),
    (0.72 * W, 0.60 * H, 0.9, 115),
]

STARS = [
    (0.18 * W, 0.10 * H, 20, 1),
    (0.33 * W, 0.06 * H, 14, 2),
    (0.44 * W, 0.15 * H, 12, 3),
    (0.55 * W, 0.07 * H, 16, 4),
    (0.68 * W, 0.18 * H, 13, 5),
    (0.78 * W, 0.08 * H, 18, 6),
    (0.90 * W, 0.30 * H, 11, 7),
    (0.60 * W, 0.35 * H, 9, 8),
    (0.30 * W, 0.32 * H, 9, 9),
    (0.48 * W, 0.43 * H, 8, 10),
    (0.72 * W, 0.45 * H, 8, 11),
]

MOON_X, MOON_Y, MOON_R = 0.87 * W, 0.10 * H, 26


def flow_angle(x, y):
    vx, vy = 0.35, 0.0
    for cx, cy, s, r in SWIRLS:
        dx, dy = x - cx, y - cy
        d2 = dx * dx + dy * dy
        d = math.sqrt(d2) + 1e-6
        f = s * math.exp(-d2 / (2 * r * r))
        vx += -dy / d * f
        vy += dx / d * f
    return math.atan2(vy, vx)


def energy(x, y):
    e = 0.0
    for cx, cy, s, r in SWIRLS:
        dx, dy = x - cx, y - cy
        e += s * 0.5 * math.exp(-(dx * dx + dy * dy) / (2 * r * r))
    for sx, sy, rad, _ in STARS:
        dx, dy = x - sx, y - sy
        e += 1.4 * math.exp(-(dx * dx + dy * dy) / (2 * (rad * 1.3) ** 2))
    dx, dy = x - MOON_X, y - MOON_Y
    e += 1.8 * math.exp(-(dx * dx + dy * dy) / (2 * (MOON_R * 1.6) ** 2))
    return e


def sky_color_at(x, y):
    u = max(0.0, min(1.0, y / (H * 0.74)))
    base = lerp(DEEP, SKY, u ** 0.85)
    e = energy(x, y)
    k = max(0.0, min(1.0, e))
    base = lerp(base, LIGHT, k * 0.6)
    if k > 0.55:
        base = lerp(base, PALE, (k - 0.55) / 0.45 * 0.85)
    return base

def build_sky_strokes():
    strokes = []
    random.seed(2024)
    step = 6
    for gy in range(-15, int(0.79 * H), step):
        for gx in range(-15, W + 15, step):
            x = gx + random.uniform(-3, 3)
            y = gy + random.uniform(-3, 3)
            if y < -30 or y > 0.79 * H:
                continue
            angle = flow_angle(x, y)
            length = random.uniform(9, 18)
            width = random.choice([1, 1, 2, 2, 2, 3])
            curve = random.uniform(-0.4, 0.4)
            base = sky_color_at(x, y)
            phase = random.random() * 2 * math.pi
            strokes.append((x, y, angle, length, width, curve, base, phase))
    return strokes


print("Построение неба...")
SKY_STROKES = build_sky_strokes()
print(f"  {len(SKY_STROKES)} мазков")


def draw_sky(d, phase):
    wave = phase * 2 * math.pi
    for (x, y, angle, length, width, curve, base, ph) in SKY_STROKES:
        rot = 0.18 * math.sin(wave + x * 0.007 + y * 0.005)
        a = angle + rot
        l = length * (1.0 + 0.08 * math.sin(wave + ph))
        b = 10 * math.sin(wave * 0.7 + ph * 1.3)
        c = clamp_color((base[0] + b, base[1] + b, base[2] + b))
        draw_brush(d, x, y, a, l, width, c, curve)


def draw_star(d, cx, cy, R, phase, seed):
    pulse = 1.0 + 0.16 * math.sin(2 * math.pi * (phase * 1.7 + seed * 0.15))
    rr = R * pulse
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n + seed * 0.35 + phase * math.pi



        x1, y1 = cx + rr * 0.35 * math.cos(a), cy + rr * 0.35 * math.sin(a)
        x2, y2 = cx + rr * 0.90 * math.cos(a), cy + rr * 0.90 * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=lerp(WHITE, GOLD, 0.3), width=3)



        x3, y3 = cx + rr * 1.6 * math.cos(a), cy + rr * 1.6 * math.sin(a)
        d.line([(x2, y2), (x3, y3)], fill=lerp(GOLD, LIGHT, 0.5), width=2)


  
        x4, y4 = cx + rr * 2.2 * math.cos(a), cy + rr * 2.2 * math.sin(a)
        d.line([(x3, y3), (x4, y4)], fill=lerp(LIGHT, SKY, 0.3), width=1)



    d.ellipse([cx - rr * 0.35, cy - rr * 0.35,
               cx + rr * 0.35, cy + rr * 0.35], fill=WHITE)
    d.ellipse([cx - rr * 0.20, cy - rr * 0.20,
               cx + rr * 0.20, cy + rr * 0.20], fill=GOLD)


def draw_moon(d, phase):
    cx, cy, R = MOON_X, MOON_Y, MOON_R
    pulse = 1.0 + 0.06 * math.sin(phase * 2 * math.pi)
    rr = R * pulse

    n = 28
    for i in range(n):
        a = 2 * math.pi * i / n + phase * math.pi * 0.3
        for k, t in enumerate([0.3, 0.6, 0.9, 1.2]):
            x1 = cx + rr * (1.05 + t) * math.cos(a)
            y1 = cy + rr * (1.05 + t) * math.sin(a)
            x2 = cx + rr * (1.05 + t + 0.15) * math.cos(a + 0.1)
            y2 = cy + rr * (1.05 + t + 0.15) * math.sin(a + 0.1)
            if k == 0:   c = GOLD
            elif k == 1: c = ORANGE
            elif k == 2: c = lerp(ORANGE, LIGHT, 0.5)
            else:        c = lerp(LIGHT, SKY, 0.3)
            d.line([(x1, y1), (x2, y2)], fill=c, width=2)

    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=GOLD)

    ox, oy = -0.55 * rr, -0.15 * rr
    d.ellipse([cx - rr + ox, cy - rr + oy,
               cx + rr + ox, cy + rr + oy], fill=ORANGE)

    random.seed(7)
    for _ in range(90):
        a = random.uniform(-math.pi * 0.7, math.pi * 0.7)
        r_in = random.uniform(0.1, 0.85) * rr
        x = cx + r_in * math.cos(a) + rr * 0.25
        y = cy + r_in * math.sin(a)
        d.line([(x, y), (x + random.uniform(2, 5), y + random.uniform(-2, 2))],
               fill=YELLOW, width=1)


HILL_PTS_BACK = [
    (0, 0.68 * H), (0.14 * W, 0.63 * H), (0.28 * W, 0.66 * H),
    (0.42 * W, 0.62 * H), (0.56 * W, 0.65 * H), (0.72 * W, 0.61 * H),
    (0.86 * W, 0.64 * H), (W, 0.60 * H), (W, H), (0, H),
]
HILL_PTS_FRONT = [
    (0, 0.74 * H), (0.10 * W, 0.70 * H), (0.25 * W, 0.72 * H),
    (0.40 * W, 0.69 * H), (0.55 * W, 0.73 * H), (0.70 * W, 0.70 * H),
    (0.85 * W, 0.73 * H), (W, 0.71 * H), (W, H), (0, H),
]


def build_hill_strokes():
    strokes = []
    random.seed(77)
    for _ in range(1600):
        x = random.uniform(0, W)
        y = random.uniform(0.62 * H, H)
        depth = (y - 0.62 * H) / (0.38 * H)
        base = lerp((30, 45, 80), (12, 20, 42), depth)
        v = random.randint(-10, 10)
        c = clamp_color((base[0] + v, base[1] + v, base[2] + v))
        angle = random.uniform(-0.25, 0.25) + math.sin(x * 0.02) * 0.15
        length = random.uniform(8, 18)
        width = random.choice([1, 2, 2, 3])
        strokes.append((x, y, angle, length, width, c, random.uniform(-0.3, 0.3)))
    return strokes


HILL_STROKES = build_hill_strokes()


def draw_hills(d, phase):
    d.polygon(HILL_PTS_BACK, fill=(30, 45, 80))
    d.polygon(HILL_PTS_FRONT, fill=(18, 28, 55))
    wave = phase * 2 * math.pi
    for (x, y, angle, length, width, c, curve) in HILL_STROKES:
        b = 4 * math.sin(wave + x * 0.01)
        cc = clamp_color((c[0] + b, c[1] + b, c[2] + b))
        draw_brush(d, x, y, angle, length, width, cc, curve)

HOUSES = [
    (0.30 * W, 0.78 * H, 50, 30, 16),
    (0.37 * W, 0.80 * H, 40, 24, 13),
    (0.45 * W, 0.77 * H, 54, 38, 19),
    (0.55 * W, 0.81 * H, 42, 28, 14),
    (0.62 * W, 0.78 * H, 46, 32, 16),
    (0.70 * W, 0.82 * H, 38, 26, 13),
    (0.24 * W, 0.82 * H, 36, 22, 11),
    (0.78 * W, 0.80 * H, 40, 28, 14),
]


def draw_village(d, phase):
    cx, base_y = 0.48 * W, 0.79 * H
    body = [(cx - 22, base_y - 55), (cx + 22, base_y - 55),
            (cx + 22, base_y + 6), (cx - 22, base_y + 6)]
    d.polygon(body, fill=VILLAGE)
    spire = [(cx - 22, base_y - 55), (cx, base_y - 115), (cx + 22, base_y - 55)]
    d.polygon(spire, fill=NAVY)

    random.seed(33)
    for _ in range(500):
        yy = random.uniform(base_y - 115, base_y)
        if yy < base_y - 55:
            t = (yy - (base_y - 115)) / 60
            hw = 22 * t
        else:
            hw = 22
        xx = cx + random.uniform(-hw, hw)
        v = random.randint(-8, 8)
        c = clamp_color((VILLAGE[0] + v, VILLAGE[1] + v, VILLAGE[2] + v))
        draw_brush(d, xx, yy, random.uniform(-0.2, 0.2),
                   random.uniform(5, 12), 1, c)

    random.seed(44)
    for (hx, hy, w, h, rh) in HOUSES:
        body = [(hx - w / 2, hy - h), (hx + w / 2, hy - h),
                (hx + w / 2, hy + 8), (hx - w / 2, hy + 8)]
        d.polygon(body, fill=VILLAGE)
        roof = [(hx - w / 2 - 4, hy - h), (hx, hy - h - rh),
                (hx + w / 2 + 4, hy - h)]
        d.polygon(roof, fill=NAVY)

        for _ in range(120):
            by = random.uniform(hy - h, hy + 6)
            bx = hx + random.uniform(-w / 2, w / 2)
            v = random.randint(-8, 8)
            c = clamp_color((VILLAGE[0] + v, VILLAGE[1] + v, VILLAGE[2] + v))
            draw_brush(d, bx, by, random.uniform(-0.2, 0.2),
                       random.uniform(4, 10), 1, c)

        for wx_off in (-w / 3.5, w / 3.5):
            wx = hx + wx_off
            wy = hy - h * 0.5
            flick = 0.75 + 0.25 * math.sin(phase * 2 * math.pi * 3 + hx * 0.05)
            gcol = lerp(ORANGE, YELLOW, flick)
            d.rectangle([wx - 3, wy - 3, wx + 3, wy + 3], fill=gcol)
            d.line([(wx - 3, wy), (wx + 3, wy)], fill=DEEP, width=1)
            d.line([(wx, wy - 3), (wx, wy + 3)], fill=DEEP, width=1)



def build_cypress_strokes():
    strokes = []
    random.seed(55)
    cx = 0.16 * W
    top_y = -0.05 * H
    base_y = 1.02 * H
    for _ in range(3500):
        t = random.random()
        y = top_y + t * (base_y - top_y)
        if t < 0.10:
            hw = 3 + t * 100
        elif t < 0.75:
            hw = 13 + (t - 0.10) * 45
        else:
            hw = max(15, 13 + 0.65 * 45 - (t - 0.75) * 30)
        x = cx + random.uniform(-hw, hw)

        t2 = random.random()
        if t2 < 0.5:
            c = lerp(DKGREEN, GREEN, random.random())
        elif t2 < 0.85:
            c = lerp(GREEN, MIDGREEN, random.random())
        else:
            c = lerp(DKGREEN, BLACK, random.random())

        angle = -math.pi / 2 + random.uniform(-0.30, 0.30)
        length = random.uniform(8, 20)
        width = random.choice([1, 2, 2, 2, 3])
        curve = random.uniform(-0.5, 0.5)
        ph = random.random() * 2 * math.pi
        strokes.append((x, y, angle, length, width, c, curve, ph))
    return strokes


print("Кипарисик...")
CYP_STR = build_cypress_strokes()


def draw_cypress(d, phase):
    wave = phase * 2 * math.pi
    for (x, y, angle, length, width, c, curve, ph) in CYP_STR:
        sway = 0.10 * math.sin(wave + y * 0.02 + ph * 0.5)
        draw_brush(d, x, y, angle + sway, length, width, c, curve)



def draw_frame(phase):
    img = Image.new("RGB", (W, H), DEEP)
    d = ImageDraw.Draw(img)


    
    for y in range(0, int(0.80 * H)):
        u = max(0.0, min(1.0, y / (H * 0.74)))
        c = lerp(DEEP, SKY, u ** 0.85)
        d.line([(0, y), (W, y)], fill=c)

    draw_sky(d, phase)
    for sx, sy, rad, seed in STARS:
        draw_star(d, sx, sy, rad, phase, seed)
    draw_moon(d, phase)
    draw_hills(d, phase)
    draw_village(d, phase)
    draw_cypress(d, phase)
    return img


def main():
    print("Картинки...")
    frames = []
    for f in range(FRAMES):
        phase = f / FRAMES
        frames.append(draw_frame(phase))
        if (f + 1) % 5 == 0:
            print(f"  {f + 1}/{FRAMES}")

    pal_src = Image.new("RGB", (W, H * 4))
    for i, idx in enumerate([0, FRAMES // 4, FRAMES // 2, 3 * FRAMES // 4]):
        pal_src.paste(frames[idx], (0, i * H))
    pal_img = pal_src.quantize(colors=255, method=Image.MEDIANCUT)

    pframes = [fr.quantize(palette=pal_img, dither=Image.FLOYDSTEINBERG)
               for fr in frames]

    print("Сохранение картинки...")
    pframes[0].save(
        OUT, save_all=True, append_images=pframes[1:],
        duration=int(1000 / FPS), loop=0, optimize=False, disposal=2,
    )
    print(f"Готово: {os.path.abspath(OUT)}")


if __name__ == "__main__":
    main()