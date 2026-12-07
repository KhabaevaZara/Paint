import math
import os
import random
from PIL import Image, ImageDraw, ImageFont


W, H      = 800, 600
FRAMES    = 60        
FPS       = 20
OUT       = "van__gog.gif"



DEEP    = (10, 16, 48)
MID     = (28, 60, 128)
LIGHT   = (92, 145, 205)
PALE    = (170, 208, 238)
WHITE   = (240, 248, 255)
YELLOW  = (250, 214, 92)
GOLD    = (255, 238, 150)
ORANGE  = (245, 180, 60)
DKGREEN = (14, 34, 30)
GREEN   = (30, 62, 52)
NAVY    = (12, 20, 45)
BLACK   = (6, 9, 20)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))



def load_font(size):
    cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT   = load_font(11)
FONT_S = load_font(9)



_t = Image.new("RGB", (10, 10))
_d = ImageDraw.Draw(_t)
try:
    _d.text((5, 5), "1", font=FONT, fill=(255, 255, 255), anchor="mm")
    ANCHOR = "mm"
except Exception:
    ANCHOR = None



SWIRLS = [
    (0.58 * W, 0.30 * H, 1.25, 150),
    (0.34 * W, 0.20 * H, 0.80, 115),
    (0.80 * W, 0.48 * H, 0.70, 115),
    (0.22 * W, 0.50 * H, 0.90, 130),
    (0.54 * W, 0.58 * H, 0.60, 100),
    (0.92 * W, 0.18 * H, 0.55, 90),
    (0.12 * W, 0.14 * H, 0.55, 95),
]



STARS = [
    (0.20 * W, 0.11 * H, 17, 1),
    (0.33 * W, 0.06 * H, 12, 2),
    (0.44 * W, 0.15 * H, 10, 3),
    (0.55 * W, 0.08 * H, 14, 4),
    (0.68 * W, 0.20 * H, 11, 5),
    (0.77 * W, 0.09 * H, 16, 6),
    (0.90 * W, 0.32 * H, 10, 7),
    (0.60 * W, 0.36 * H, 9, 8),
    (0.28 * W, 0.33 * H, 9, 9),
    (0.48 * W, 0.45 * H, 8, 10),
]


MOON_X, MOON_Y, MOON_R = 0.87 * W, 0.09 * H, 25


def flow(x, y):

    vx, vy = 0.40, 0.0
    for cx, cy, s, r in SWIRLS:
        dx, dy = x - cx, y - cy
        d2 = dx * dx + dy * dy
        d = math.sqrt(d2) + 1e-6
        f = s * math.exp(-d2 / (2 * r * r))
        vx += -dy / d * f
        vy += dx / d * f
    return vx, vy


def energy(x, y):
    e = 0.0
    for cx, cy, s, r in SWIRLS:
        dx, dy = x - cx, y - cy
        e += s * math.exp(-(dx * dx + dy * dy) / (2 * r * r))
    for sx, sy, rad, _ in STARS:
        dx, dy = x - sx, y - sy
        e += 1.3 * math.exp(-(dx * dx + dy * dy) / (2 * (rad * 1.4) ** 2))
    dx, dy = x - MOON_X, y - MOON_Y
    e += 1.6 * math.exp(-(dx * dx + dy * dy) / (2 * (MOON_R * 2.0) ** 2))
    return e


def sky_color(x, y):
    u = max(0.0, min(1.0, y / (H * 0.78)))
    base = lerp(DEEP, MID, u)
    k = max(0.0, min(1.0, energy(x, y) * 1.05))
    base = lerp(base, LIGHT, k * 0.60)
    if k > 0.70:
        base = lerp(base, PALE, (k - 0.70) / 0.30 * 0.85)
    return base



def build_sky():
    random.seed(2024)
    strokes = []
    step_px  = 2.25    
    n_fine   = 52       
    stride   = 4    

    for gy in range(-20, int(0.82 * H), 36):
        for gx in range(-20, W + 20, 36):
            x0 = gx + random.uniform(-13, 13)
            y0 = gy + random.uniform(-13, 13)
            if y0 < -40 or y0 > 0.84 * H:
                continue

            pts, x, y = [], x0, y0
            for _ in range(n_fine):
                pts.append((x, y))
                vx, vy = flow(x, y)
                m = math.hypot(vx, vy) + 1e-9
                x += vx / m * step_px
                y += vy / m * step_px

            n_dig = len(pts) // stride
            cols  = [sky_color(*pts[(i * stride) % len(pts)]) for i in range(n_dig)]
            chars = ["1" if (i + int(x0) + int(y0)) % 3 else "0" for i in range(n_dig)]
            strokes.append((pts, cols, chars, stride))
    return strokes


SKY = build_sky()


def in_poly(x, y, poly):
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            if x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
        j = i
    return inside


def land_color(base, var=10, seed=0):
    def f(x, y):
        n = (math.sin(x * 12.9898 + y * 78.233 + seed) * 43758.5453) % 1.0
        k = (n - 0.5) * 2 * var
        return tuple(int(max(0, min(255, base[i] + k))) for i in range(3))
    return f


def fill_poly(d, poly, color_fn, step=9):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0, x1 = int(min(xs)), int(max(xs))
    y0, y1 = int(min(ys)), int(max(ys))
    for y in range(y0, y1 + 1, step):
        for x in range(x0, x1 + 1, step):
            if in_poly(x, y, poly):
                ch = "1" if (x // step + y // step) % 2 else "0"
                d.text((x, y), ch, font=FONT, fill=color_fn(x, y), anchor=ANCHOR)


def draw_star(d, cx, cy, R, phase, seed):
    pulse = 1.0 + 0.13 * math.sin(2 * math.pi * (2 * phase + seed * 0.13))
    rr = R * pulse
    rings = 5
    for ring in range(rings):
        r = rr * (0.15 + 0.85 * ring / (rings - 1))
        n = max(7, int(2 * math.pi * r / 7))
        rot = seed * 0.7 + ring * 0.45 + phase * 2 * math.pi
        for i in range(n):
            a = 2 * math.pi * i / n + rot
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            t = ring / (rings - 1)
            c = lerp(WHITE, YELLOW, min(1.0, t * 1.4))
            if t > 0.60:
                c = lerp(c, (110, 155, 215), (t - 0.60) / 0.40 * 0.75)
            ch = "1" if (i + ring + seed) % 2 else "0"
            d.text((x, y), ch, font=FONT_S, fill=c, anchor=ANCHOR)
    d.text((cx, cy), "1", font=FONT, fill=WHITE, anchor=ANCHOR)


def draw_moon(d, phase):
    cx, cy, R = MOON_X, MOON_Y, MOON_R
    for ring in range(3):
        r = R * (1.35 + ring * 0.35)
        n = max(10, int(2 * math.pi * r / 8))
        for i in range(n):
            a = 2 * math.pi * i / n + phase * 2 * math.pi
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            c = lerp(YELLOW, MID, 0.45 + ring * 0.2)
            d.text((x, y), "0" if i % 2 else "1", font=FONT_S, fill=c, anchor=ANCHOR)
    for yy in range(int(cy - R - 4), int(cy + R + 4), 6):
        for xx in range(int(cx - R - 4), int(cx + R + 4), 6):
            dx, dy = xx - cx, yy - cy
            dd = math.hypot(dx, dy)
            if dd > R:
                continue
            dx2, dy2 = xx - (cx + R * 0.45), yy - (cy - R * 0.25)
            if math.hypot(dx2, dy2) < R * 0.85:
                continue
            c = lerp(GOLD, ORANGE, dd / R)
            ch = "1" if (xx // 6 + yy // 6) % 2 else "0"
            d.text((xx, yy), ch, font=FONT, fill=c, anchor=ANCHOR)

HILLS = [
    (0, 0.68 * H), (0.12 * W, 0.63 * H), (0.25 * W, 0.67 * H),
    (0.38 * W, 0.62 * H), (0.52 * W, 0.66 * H), (0.68 * W, 0.61 * H),
    (0.82 * W, 0.65 * H), (W, 0.60 * H), (W, H), (0, H),
]

HOUSES = [
    (0.32 * W, 0.80 * H, 46, 34, 16),
    (0.39 * W, 0.82 * H, 38, 28, 13),
    (0.47 * W, 0.79 * H, 52, 40, 18),
    (0.56 * W, 0.83 * H, 40, 30, 14),
    (0.63 * W, 0.80 * H, 44, 34, 15),
    (0.70 * W, 0.84 * H, 36, 26, 12),
    (0.26 * W, 0.84 * H, 34, 24, 11),
]

CYP = [
    (0.135 * W, 0.03 * H), (0.158 * W, 0.15 * H), (0.183 * W, 0.30 * H),
    (0.203 * W, 0.50 * H), (0.213 * W, 0.70 * H), (0.218 * W, 0.94 * H),
    (0.098 * W, 0.94 * H), (0.102 * W, 0.70 * H), (0.107 * W, 0.50 * H),
    (0.112 * W, 0.30 * H), (0.117 * W, 0.15 * H),
]


def draw_land(d):
    fill_poly(d, HILLS, land_color((22, 44, 92), 12, 1), step=9)
    for (cx, by, w, h, rh) in HOUSES:
        wall = [(cx - w / 2, by - h), (cx + w / 2, by - h),
                (cx + w / 2, by + 6), (cx - w / 2, by + 6)]
        fill_poly(d, wall, land_color(NAVY, 8, int(cx)), step=6)
        roof = [(cx - w / 2 - 4, by - h), (cx, by - h - rh),
                (cx + w / 2 + 4, by - h)]
        fill_poly(d, roof, land_color((20, 30, 58), 8, int(by)), step=6)
        # жёлтые окна
        for k in range(2):
            wx = cx - w / 4 + k * w / 2
            wy = by - h * 0.55
            d.text((wx, wy), "1", font=FONT_S, fill=YELLOW, anchor=ANCHOR)

    cx, by = 0.44 * W, 0.80 * H
    spire = [(cx - 6, by - 26), (cx, by - 62), (cx + 6, by - 26)]
    fill_poly(d, spire, land_color((16, 26, 50), 6, 3), step=5)
    fill_poly(d, [(cx - 12, by - 26), (cx + 12, by - 26),
                  (cx + 12, by + 6), (cx - 12, by + 6)],
              land_color((18, 30, 56), 6, 4), step=5)

    fg = [(0, 0.90 * H), (0.25 * W, 0.88 * H), (0.5 * W, 0.92 * H),
          (0.75 * W, 0.89 * H), (W, 0.93 * H), (W, H), (0, H)]
    fill_poly(d, fg, land_color((10, 18, 36), 8, 5), step=9)

    fill_poly(d, CYP, land_color(DKGREEN, 10, 7), step=7)

    random.seed(99)
    for _ in range(120):
        t = random.random()
        y = H * (0.95 - 0.90 * t)
        x = (0.098 + 0.120 * t) * W + random.uniform(-1, 1) * (18 * (1 - t) + 6)
        if in_poly(x, y, CYP):
            c = lerp(DKGREEN, GREEN, random.random())
            d.text((x, y), "1" if random.random() > 0.5 else "0",
                   font=FONT_S, fill=c, anchor=ANCHOR)


def draw_frame(phase):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)

    for pts, cols, chars, stride in SKY:
        m = len(pts)
        k = int(phase * m) % m
        for i in range(len(cols)):
            j = (i * stride + k) % m
            x, y = pts[j]
            d.text((x, y), chars[i], font=FONT, fill=cols[i], anchor=ANCHOR)

    for sx, sy, rad, seed in STARS:
        draw_star(d, sx, sy, rad, phase, seed)

    draw_moon(d, phase)
    draw_land(d)

    return img

def main():
    print("КАРТИНКИ БОТАЮТСЯ...")
    frames = []
    for f in range(FRAMES):
        phase = f / FRAMES        
        frames.append(draw_frame(phase))
        if (f + 1) % 10 == 0:
            print(f"  {f + 1}/{FRAMES}")

    print("ЧТО-ТО ДЕЛАЕТСЯ...")
    pal_src = Image.new("RGB", (W, H * 4))
    for i, idx in enumerate([0, FRAMES // 4, FRAMES // 2, 3 * FRAMES // 4]):
        pal_src.paste(frames[idx], (0, i * H))
    pal_img = pal_src.quantize(colors=255, method=Image.MEDIANCUT)

    pframes = [fr.quantize(palette=pal_img, dither=Image.FLOYDSTEINBERG)
               for fr in frames]

    print("Сохранение GIF...")
    pframes[0].save(
        OUT,
        save_all=True,
        append_images=pframes[1:],
        duration=int(1000 / FPS),
        loop=0,
        optimize=False,
        disposal=2,
    )
    print(f"ЖИЕСТЬ БРАТИШКА: {os.path.abspath(OUT)}")


if __name__ == "__main__":
    main()