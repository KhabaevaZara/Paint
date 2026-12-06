from PIL import Image, ImageDraw, ImageFont
import math


WIDTH, HEIGHT = 1000, 800
COLS, ROWS = 180, 130
CELL_W = WIDTH / COLS
CELL_H = HEIGHT / ROWS
FRAMES = 24
FILENAME = "van_gog.gif"


CHARS = '?'


FONT_SIZE = int(CELL_H) + 2
font = None
for fp in ("cour.ttf", "Courier New.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
           "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
           "/System/Library/Fonts/Menlo.ttc"):
    try:
        font = ImageFont.truetype(fp, FONT_SIZE)
        break
    except (IOError, OSError):
        continue
if font is None:
    font = ImageFont.load_default()



STARS = [
    (0.08, 0.10, 0.032), (0.16, 0.07, 0.026), (0.25, 0.14, 0.030),
    (0.36, 0.08, 0.024), (0.46, 0.12, 0.028), (0.58, 0.06, 0.026),
    (0.68, 0.15, 0.022), (0.72, 0.30, 0.024), (0.88, 0.35, 0.020),
    (0.06, 0.28, 0.026), (0.14, 0.24, 0.024), (0.34, 0.26, 0.022),
    (0.50, 0.22, 0.024), (0.42, 0.38, 0.020), (0.62, 0.42, 0.022),
    (0.20, 0.40, 0.022), (0.75, 0.48, 0.018), (0.90, 0.55, 0.020),
    (0.10, 0.50, 0.022), (0.55, 0.55, 0.018),
]



SWIRLS = [
    (0.42, 0.36, 0.42,  1.0,  1.0),
    (0.22, 0.52, 0.28, -1.0,  1.0),
    (0.62, 0.22, 0.32,  1.0, -1.0),
    (0.85, 0.58, 0.22, -1.0,  1.0),
    (0.52, 0.12, 0.30,  1.0,  1.0),
]





VILLAGE_LIGHTS = [
    (0.28, 0.80), (0.34, 0.83), (0.40, 0.80), (0.45, 0.84),
    (0.51, 0.81), (0.57, 0.84), (0.62, 0.80), (0.68, 0.83),
    (0.32, 0.88), (0.42, 0.89), (0.52, 0.88), (0.60, 0.90),
    (0.66, 0.86), (0.73, 0.85),
]





def cypress(nx, ny, t):
    if ny < 0.05 or nx > 0.38:
        return None
    prog = (ny - 0.05) / 0.95                    
    sway = (math.sin(ny * 7 + t) * 0.02 * prog
            + math.sin(ny * 18 + t) * 0.01
            + prog * 0.02)                        
    center = 0.14 + sway
    half_w = 0.005 + prog * 0.19                 
    if abs(nx - center) > half_w:
        return None
    edge = abs(nx - center) / half_w

    f = (math.sin(ny * 85 + nx * 22 + t) * 0.35
         + math.cos(ny * 50 - nx * 75 + t) * 0.30
         + math.sin(ny * 130 + t) * 0.20
         + math.sin(nx * 55 + t) * 0.15)
    f -= edge * 0.5

    if f > 0.55:    return 7, (65, 95, 45)    
    elif f > 0.15:  return 6, (42, 68, 30)
    elif f > -0.25: return 5, (25, 45, 18)
    elif f > -0.60: return 4, (12, 25, 10)
    else:           return 3, (4, 10, 4)      


def moon(nx, ny, t):
    mx, my = 0.82, 0.16
    mr = 0.075
    d = math.hypot(nx - mx, ny - my)
    if d > mr * 2.8:
        return None
    d_shadow = math.hypot(nx - (mx - 0.025), ny - (my - 0.015))
    if d < mr and d_shadow > mr * 0.72:
        return 9, (255, 248, 180)             
    if d < mr:
        return 6, (240, 205, 110)             
    if d < mr * 1.7:                           
        ang = math.atan2(ny - my, nx - mx)
        s = math.sin(ang * 3 + d * 80 - t)
        return (6, (250, 220, 130)) if s > 0 else (5, (220, 185, 95))
    if d < mr * 2.5:
        return 4, (190, 165, 120)
    return 3, (140, 135, 130)


def star(sx, sy, sr, nx, ny, t):
    d = math.hypot(nx - sx, ny - sy)
    if d > sr * 3.0:
        return None
    if d < sr * 0.35:
        return 9, (255, 255, 235)             
    if d < sr * 0.65:
        return 8, (255, 250, 200)            
    if d < sr * 1.0:
        ang = math.atan2(ny - sy, nx - sx)
        r = math.sin(ang * 3 + t + d * 90)
        return (7, (255, 225, 120)) if r > -0.2 else (6, (240, 200, 95))
    if d < sr * 1.6:                           
        ang = math.atan2(ny - sy, nx - sx)
        r = math.sin(ang * 5 - t + d * 70)
        return (5, (215, 195, 130)) if r > 0 else (4, (175, 165, 130))
    if d < sr * 2.3:                           
        ang = math.atan2(ny - sy, nx - sx)
        r = math.sin(ang * 4 + t + d * 50)
        return (3, (120, 145, 195)) if r > 0 else (3, (75, 110, 175))
    return None


def village_light(nx, ny, t):
    for lx, ly in VILLAGE_LIGHTS:
        d = math.hypot(nx - lx, ny - ly)
        if d < 0.006:
            return 8, (255, 220, 90)
        if d < 0.015:
            return 5, (200, 165, 80)
    return None


def hills(nx, ny, t, hill_line):
    l = village_light(nx, ny, t)
    if l:
        return l
    if 0.47 < nx < 0.53:
        top = hill_line - 0.12
        if top < ny < hill_line:
            prog = (ny - top) / 0.12
            half = 0.003 + prog * 0.015
            if abs(nx - 0.50) < half:
                return 5, (18, 25, 40)
        if hill_line < ny < hill_line + 0.08 and abs(nx - 0.50) < 0.03:
            return 4, (22, 32, 50)
    wave = (math.sin(nx * 40 + ny * 25 + t) * 0.35
            + math.sin(nx * 22 - ny * 35 + t) * 0.30
            + math.cos(nx * 65 + ny * 15 - t) * 0.25
            + math.sin(nx * 100 + ny * 55) * 0.10)
    if wave > 0.40:    return 5, (50, 80, 125)
    elif wave > 0.05:  return 4, (35, 58, 100)
    elif wave > -0.35: return 3, (22, 38, 75)
    else:              return 2, (12, 22, 48)


def sky(nx, ny, t):
    v, wt = 0.0, 0.0
    for cx, cy, radius, freq, strength in SWIRLS:
        dx, dy = nx - cx, ny - cy
        r = math.hypot(dx, dy)
        if r < radius:
            ang = math.atan2(dy, dx)
            phase = (r / radius) * 12 * freq - ang * freq * 2.0 + t * strength
            w = (1.0 - r / radius) ** 1.3
            v += math.sin(phase) * w * strength
            wt += w
    if wt > 0:
        v /= wt
    v += 0.25 * math.sin(nx * 22 + ny * 15 - t)
    v += 0.15 * math.sin(nx * 45 - ny * 35 + t)
    v += 0.10 * math.sin(nx * 80 + ny * 60 + t)

    if v > 0.55:    return 7, (215, 235, 255)  
    elif v > 0.25:  return 6, (145, 185, 235)  
    elif v > 0.00:  return 5, (92, 140, 210)   
    elif v > -0.25: return 4, (55, 100, 180)   
    elif v > -0.55: return 3, (32, 65, 145)   
    else:           return 2, (16, 35, 95)    


def get_pixel(nx, ny, t):
    r = cypress(nx, ny, t)
    if r: return r

    hill_line = (0.70 + math.sin(nx * 6.5) * 0.05
                 + math.sin(nx * 17 + 1.2) * 0.025)
    if ny > hill_line:
        return hills(nx, ny, t, hill_line)
    
    r = moon(nx, ny, t)
    if r: return r

    for sx, sy, sr in STARS:
        r = star(sx, sy, sr, nx, ny, t)
        if r: return r

    return sky(nx, ny, t)

frames = []
for f in range(FRAMES):
    t = 2 * math.pi * f / FRAMES           
    img = Image.new('RGB', (WIDTH, HEIGHT), color=(8, 15, 40))
    draw = ImageDraw.Draw(img)
    for y in range(ROWS):
        for x in range(COLS):
            nx = x / COLS
            ny = y / ROWS
            density, color = get_pixel(nx, ny, t)
            ch = CHARS[density]
            if ch != ' ':
                draw.text((int(x * CELL_W), int(y * CELL_H) - 2),
                          ch, font=font, fill=color)
    frames.append(img)
    print(f"Кратинка {f + 1}/{FRAMES} создана")


print("Сохранение GIF...")
frames[0].save(
    FILENAME,
    save_all=True,
    append_images=frames[1:],
    duration=110,
    loop=0,
    optimize=False,
)
print(f"АЙ ЧЕ ЗА КРАСАВА! Фото : {FILENAME} создано.")