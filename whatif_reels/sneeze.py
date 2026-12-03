"""
"What happens if you sneeze twice as hard every time?"
Vertical 1080x1920 reel, rendered with Pillow + ffmpeg.
Output has sound effects only; add the trending audio inside Instagram/TikTok.

Usage: python3 sneeze.py [out.mp4]
"""
import math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "sneeze_whatif.mp4"
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
random.seed(7)

def font(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, sz)

# ---------- script ----------
# (multiplier, top label, punchline, world)
TIERS = [
    ("1x",   "Normal sneeze",            "Bless you.",                                   "room"),
    ("2x",   "Slightly louder",          "Tissue box: gone.",                            "room"),
    ("4x",   "Concerning",               "The cat has left the chat.",                   "room"),
    ("8x",   "Window-rated",             "3 car alarms. 1 crying neighbor.",             "street"),
    ("16x",  "Hurricane tier",           "Neighbor's Wi-Fi disconnected.",               "street"),
    ("32x",  "Structural damage",        "Your roof is in another zip code.",            "city"),
    ("64x",  "Seismic event",            "USGS: magnitude 5.8 'achoo'.",                 "city"),
    ("128x", "Federal problem",          "NASA has entered the chat.",                   "globe"),
    ("256x", "Orbital",                  "You are now a satellite.",                     "space"),
    ("512x", "Planetary",                "Earth's day is now 23h 59m 58s.",              "space"),
]
INTRO, TIER_LEN, OUTRO = 2.0, 2.3, 3.2
TOTAL = INTRO + TIER_LEN * len(TIERS) + OUTRO
NFRAMES = int(TOTAL * FPS)

# ---------- palettes ----------
SKY = {
    "room":   ((255, 214, 170), (255, 170, 140)),
    "street": ((140, 200, 255), (210, 235, 255)),
    "city":   ((255, 150, 90),  (255, 210, 140)),
    "globe":  ((10, 14, 40),    (30, 30, 80)),
    "space":  ((2, 2, 10),      (15, 10, 40)),
}

def gradient(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(c1)[None, None] * (1 - a) + np.array(c2)[None, None] * a)
    return Image.fromarray(np.repeat(g, W, axis=1).astype(np.uint8))

BG_CACHE = {k: gradient(*v) for k, v in SKY.items()}
STARS = [(random.randrange(W), random.randrange(H), random.random()) for _ in range(260)]
BUILDINGS = [(i * 95 + random.randint(-10, 10), random.randint(250, 700), random.choice(
    [(70, 80, 110), (90, 100, 130), (60, 65, 95), (110, 115, 150)])) for i in range(13)]

def ease(t): return 1 - (1 - t) ** 3

def poly_shade(d, pts, base, light=1.0):
    c = tuple(int(min(255, x * light)) for x in base)
    d.polygon(pts, fill=c)

# ---------- characters ----------
def draw_guy(d, cx, cy, s, phase, tier_i):
    """Low-poly guy. phase: 0..1 inhale, >1 sneeze."""
    lean = -0.18 * min(phase, 1) if phase <= 1 else 0.35 * max(0, 1 - (phase - 1) * 2)
    # legs
    for dx in (-0.35, 0.15):
        poly_shade(d, [(cx + dx*s, cy), (cx + (dx+0.25)*s, cy), (cx + (dx+0.22)*s, cy + 1.1*s), (cx + dx*s, cy + 1.1*s)], (40, 50, 90))
    # body (flat shaded two halves)
    ox = lean * s
    body = [(cx - 0.55*s + ox, cy - 1.4*s), (cx + 0.55*s + ox, cy - 1.4*s), (cx + 0.5*s, cy + 0.05*s), (cx - 0.5*s, cy + 0.05*s)]
    poly_shade(d, body, (230, 70, 80))
    poly_shade(d, [body[1], (cx + ox, cy - 1.4*s), (cx, cy + 0.05*s), body[2]], (230, 70, 80), 0.8)
    # head (hexagon)
    hx, hy, r = cx + ox * 1.6, cy - 1.95*s, 0.55*s
    hexa = [(hx + r*math.cos(a), hy + r*math.sin(a)) for a in [math.pi/6 + k*math.pi/3 for k in range(6)]]
    poly_shade(d, hexa, (255, 205, 160))
    poly_shade(d, [hexa[5], hexa[0], hexa[1], (hx, hy)], (255, 205, 160), 0.85)
    # face
    if phase <= 1:  # inhale: eyes squeezing, mouth open growing
        d.line([(hx - 0.25*s, hy - 0.1*s), (hx - 0.08*s, hy - 0.05*s)], fill=(40, 30, 30), width=max(3, int(s*0.06)))
        d.line([(hx + 0.25*s, hy - 0.1*s), (hx + 0.08*s, hy - 0.05*s)], fill=(40, 30, 30), width=max(3, int(s*0.06)))
        m = 0.05 + 0.15 * phase
        d.ellipse([hx - m*s, hy + 0.15*s, hx + m*s, hy + (0.2 + m*1.3)*s], fill=(90, 20, 30))
    else:  # sneeze: X eyes, mouth wide
        for ex in (-0.17, 0.17):
            e = 0.07*s
            d.line([(hx+ex*s-e, hy-0.1*s-e), (hx+ex*s+e, hy-0.1*s+e)], fill=(40, 30, 30), width=max(3, int(s*0.05)))
            d.line([(hx+ex*s-e, hy-0.1*s+e), (hx+ex*s+e, hy-0.1*s-e)], fill=(40, 30, 30), width=max(3, int(s*0.05)))
        d.ellipse([hx + 0.05*s, hy + 0.1*s, hx + 0.4*s, hy + 0.4*s], fill=(90, 20, 30))
    return hx + 0.4*s, hy + 0.25*s  # mouth position

def draw_cat(d, x, y, s, rot):
    pts = [(-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5)]
    c, sn = math.cos(rot), math.sin(rot)
    P = lambda px, py: (x + (px*c - py*sn)*s, y + (px*sn + py*c)*s)
    d.polygon([P(*p) for p in pts], fill=(255, 150, 50))
    d.polygon([P(0.6, -0.5), P(0.8, -1.0), P(1.0, -0.5)], fill=(255, 150, 50))
    d.polygon([P(0.2, -0.5), P(0.4, -1.0), P(0.6, -0.5)], fill=(255, 150, 50))
    d.line([P(-1, 0), P(-1.8, -0.8)], fill=(255, 150, 50), width=int(s*0.25))
    d.ellipse([P(0.45, -0.25)[0]-5, P(0.45, -0.25)[1]-5, P(0.45, -0.25)[0]+5, P(0.45, -0.25)[1]+5], fill=(0, 0, 0))

# ---------- text ----------
def text_center(d, y, txt, sz, fill=(255, 255, 255), stroke=10, bold=False):
    f = font(sz, bold)
    while d.textlength(txt, font=f) > W - 90 and sz > 30:
        sz -= 4; f = font(sz, bold)
    tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

def meter(d, level):
    """Vertical 'SNEEZE POWER' meter on the right, level 0..1."""
    x0, y0, x1, y1 = W - 110, 560, W - 60, 1360
    d.rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], 20, fill=(0, 0, 0))
    hgt = (y1 - y0) * level
    for i in range(int(hgt)):
        f = i / (y1 - y0)
        col = (int(80 + 175 * f), int(230 - 200 * f), 60)
        d.line([(x0, y1 - i), (x1, y1 - i)], fill=col)
    lab = font(30, True)
    d.text((x0 - 20, y1 + 20), "POWER", font=lab, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))

# ---------- scenes ----------
def scene(img, d, world, tier_i, lt):
    """lt: local time 0..1 within the tier. Returns shake magnitude."""
    inhale = min(1, lt / 0.35)
    burst = max(0, (lt - 0.35) / 0.65)
    phase = inhale if lt < 0.35 else 1 + burst
    power = 2 ** tier_i
    shake = 0 if lt < 0.35 else min(60, 3 * power ** 0.55) * max(0, 1 - burst * 1.6)

    if world in ("globe", "space"):
        for sx, sy, b in STARS:
            v = int(120 + 135 * b)
            d.ellipse([sx-2, sy-2, sx+2, sy+2], fill=(v, v, v))

    if world == "room":
        d.rectangle([0, 1350, W, H], fill=(150, 100, 70))
        d.rectangle([0, 1350, W, 1370], fill=(120, 80, 55))
        # window
        cracked = tier_i >= 2 and lt > 0.4
        d.rectangle([90, 520, 430, 900], fill=(170, 220, 255), outline=(255, 255, 255), width=14)
        if cracked:
            for k in range(7):
                a = k * 0.9
                d.line([(260, 710), (260 + 200*math.cos(a), 710 + 200*math.sin(a))], fill=(255, 255, 255), width=4)
        mx, my = draw_guy(d, 380, 1350, 200, phase, tier_i)
        # props
        if tier_i == 1:  # tissue box flies
            bx = 650 + (1500 * ease(burst) if burst > 0 else 0)
            by = 1240 - 300 * math.sin(math.pi * burst)
            d.polygon([(bx, by), (bx+120, by), (bx+120, by+80), (bx, by+80)], fill=(120, 200, 255))
            d.rectangle([bx+40, by-15, bx+80, by+5], fill=(255, 255, 255))
        if tier_i == 2:
            cx = 760 + 1300 * ease(burst)
            cy = 1260 - 900 * math.sin(math.pi * min(1, burst * 0.9))
            draw_cat(d, cx, cy, 70, burst * 12)
        if tier_i == 0:
            d.rectangle([700, 1220, 1000, 1350], fill=(110, 70, 50))  # table
            d.rectangle([780, 1150, 880, 1220], fill=(120, 200, 255))
            d.rectangle([815, 1130, 845, 1150], fill=(255, 255, 255))
    elif world == "street":
        d.rectangle([0, 1450, W, H], fill=(70, 70, 80))
        for i in range(0, W, 160):
            d.rectangle([i + 20, 1640, i + 110, 1660], fill=(255, 230, 120))
        # houses
        for hx, col in ((560, (240, 200, 150)), (840, (200, 160, 220))):
            off = (900 * ease(burst) if tier_i >= 4 else 0)
            roof_up = 600 * ease(burst) if tier_i >= 4 else 0
            d.rectangle([hx, 1080, hx + 240, 1450], fill=col)
            d.polygon([(hx - 20, 1080 - roof_up), (hx + 120, 940 - roof_up), (hx + 260, 1080 - roof_up)], fill=(170, 60, 60))
            # windows (shatter)
            wc = (170, 220, 255) if not (lt > 0.4) else (40, 40, 50)
            d.rectangle([hx + 40, 1160, hx + 110, 1240], fill=wc)
            d.rectangle([hx + 140, 1160, hx + 210, 1240], fill=wc)
        # car with blinking alarm
        d.rounded_rectangle([600, 1500, 900, 1600], 25, fill=(60, 140, 230))
        d.rounded_rectangle([660, 1440, 840, 1510], 20, fill=(60, 140, 230))
        if lt > 0.4 and int(lt * 20) % 2:
            d.ellipse([720, 1400, 780, 1450], fill=(255, 40, 40))
        if tier_i == 4:  # wifi icon with X
            for r in (40, 80, 120):
                d.arc([760 - r, 760 - r, 760 + r, 760 + r], 225, 315, fill=(255, 255, 255), width=14)
            if lt > 0.45:
                d.line([(700, 640), (820, 780)], fill=(255, 40, 40), width=18)
                d.line([(820, 640), (700, 780)], fill=(255, 40, 40), width=18)
        draw_guy(d, 260, 1450, 160, phase, tier_i)
    elif world == "city":
        d.rectangle([0, 1500, W, H], fill=(60, 55, 60))
        for bx, bh, col in BUILDINGS:
            tilt = 0
            fall = ease(burst) if (tier_i == 6 and lt > 0.35) else 0
            top = 1500 - bh + fall * bh * 0.6
            d.rectangle([bx, top, bx + 80, 1500], fill=col)
            for wy in range(int(top) + 20, 1480, 50):
                d.rectangle([bx + 15, wy, bx + 30, wy + 25], fill=(255, 230, 150))
                d.rectangle([bx + 50, wy, bx + 65, wy + 25], fill=(255, 230, 150))
        if tier_i == 5:  # roof flying away
            rx = 300 + 900 * ease(burst); ry = 1300 - 1100 * ease(burst)
            d.polygon([(rx, ry + 60), (rx + 90, ry), (rx + 180, ry + 60)], fill=(170, 60, 60))
            text_center(d, 1680, "zip code: 90210 -> 10001", 44, (255, 255, 255), 6, True)
        draw_guy(d, 540, 1520, 90, phase, tier_i)
        if tier_i == 6 and lt > 0.4:  # seismograph
            pts = [(80 + i * 9, 1760 + math.sin(i * 1.3 + lt * 40) * (8 + 70 * burst * random.random())) for i in range(102)]
            d.line(pts, fill=(255, 60, 60), width=5)
    elif world == "globe":
        R = 380
        gx, gy = W // 2, 1050
        d.ellipse([gx - R, gy - R, gx + R, gy + R], fill=(40, 110, 220))
        for k in range(6):  # low-poly continents
            a = k * 1.1 + lt * 0.3
            px, py = gx + math.cos(a) * 200, gy + math.sin(a * 1.3) * 200
            d.polygon([(px, py), (px + 90, py + 30), (px + 60, py + 110), (px - 40, py + 80)], fill=(70, 180, 90))
        # shockwave ring
        if lt > 0.35:
            rr = 30 + 650 * ease(burst)
            d.ellipse([gx - 100 - rr, gy - 150 - rr, gx - 100 + rr, gy - 150 + rr], outline=(255, 255, 180), width=10)
        d.ellipse([gx - 112, gy - 162, gx - 88, gy - 138], fill=(255, 60, 60))
        # NASA-ish rocket (generic)
        if lt > 0.45:
            ry = 1700 - 900 * ease((lt - 0.45) / 0.55)
            d.polygon([(880, ry), (910, ry - 90), (940, ry)], fill=(240, 240, 250))
            d.rectangle([880, ry, 940, ry + 140], fill=(240, 240, 250))
            d.polygon([(890, ry + 140), (910, ry + 200 + random.randint(0, 40)), (930, ry + 140)], fill=(255, 170, 40))
    elif world == "space":
        R = 260 if tier_i == 8 else 300
        gx, gy = 330, 1350
        d.ellipse([gx - R, gy - R, gx + R, gy + R], fill=(40, 110, 220))
        for k in range(5):
            a = k * 1.3 + lt * (0.5 if tier_i == 8 else 4.0)
            px, py = gx + math.cos(a) * 140, gy + math.sin(a) * 120
            d.polygon([(px, py), (px + 70, py + 20), (px + 40, py + 90), (px - 30, py + 60)], fill=(70, 180, 90))
        if tier_i == 8:  # guy orbiting
            a = -1.2 + lt * 3
            ox, oy = gx + math.cos(a) * 480, gy + math.sin(a) * 420
            draw_guy(d, ox, oy, 60, phase, tier_i)
        else:  # recoil spins Earth, clock
            cx, cy, r = 760, 650, 150
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250), outline=(0, 0, 0), width=10)
            ang = lt * 30
            d.line([(cx, cy), (cx + math.cos(ang) * 120, cy + math.sin(ang) * 120)], fill=(0, 0, 0), width=10)
            d.line([(cx, cy), (cx + math.cos(ang / 12) * 80, cy + math.sin(ang / 12) * 80)], fill=(0, 0, 0), width=14)
            draw_guy(d, gx + 60, gy - R - 10, 45, phase, tier_i)

    # sneeze particles
    if lt > 0.35:
        n = int(10 + 6 * tier_i)
        rnd = random.Random(tier_i)
        for k in range(n):
            ang = rnd.uniform(-0.45, 0.45) - 0.1
            spd = rnd.uniform(300, 1300) * (1 + tier_i * 0.15)
            dist = spd * ease(burst)
            x0 = {"room": 500, "street": 360, "city": 590}.get(world, 560)
            y0 = {"room": 960, "street": 1130, "city": 1340}.get(world, 1000)
            px, py = x0 + math.cos(ang) * dist, y0 + math.sin(ang) * dist
            rr = rnd.uniform(6, 18) * (1 + tier_i * 0.1)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(200, 255, 200))
    return shake

# ---------- frame ----------
def frame(i):
    t = i / FPS
    if t < INTRO:
        img = BG_CACHE["room"].copy(); d = ImageDraw.Draw(img)
        d.rectangle([0, 1350, W, H], fill=(150, 100, 70))
        draw_guy(d, 380, 1350, 200, 0.2, 0)
        pop = ease(min(1, t / 0.4))
        text_center(d, 230, "What happens if you", int(72 * pop) + 1)
        text_center(d, 330, "SNEEZE TWICE AS HARD", int(92 * pop) + 1, (255, 230, 60))
        text_center(d, 450, "every time?", int(72 * pop) + 1)
        return img
    t2 = t - INTRO
    ti = int(t2 // TIER_LEN)
    if ti < len(TIERS):
        lt = (t2 - ti * TIER_LEN) / TIER_LEN
        mult, label, punch, world = TIERS[ti]
        img = BG_CACHE[world].copy(); d = ImageDraw.Draw(img)
        shake = scene(img, d, world, ti, lt)
        # flash on impact
        if 0.35 < lt < 0.42:
            a = 1 - (lt - 0.35) / 0.07
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.6 * a * min(1, (ti + 1) / 4))
            d = ImageDraw.Draw(img)
        if shake:
            img = img.transform(img.size, Image.AFFINE, (1, 0, random.uniform(-shake, shake), 0, 1, random.uniform(-shake, shake)), fillcolor=(0, 0, 0))
            d = ImageDraw.Draw(img)
        text_center(d, 150, f"SNEEZE #{ti + 1}", 110, (255, 230, 60))
        text_center(d, 290, f"{mult} power  |  {label}", 50, (255, 255, 255), 7, True)
        if lt > 0.4:
            p = ease(min(1, (lt - 0.4) / 0.12))
            text_center(d, 1720 if world != "city" else 1580, punch, int(66 * p) + 1)
        meter(d, min(1, (ti + (lt if lt > 0.35 else 0)) / len(TIERS)))
        return img
    # outro
    lt = (t2 - len(TIERS) * TIER_LEN) / OUTRO
    img = BG_CACHE["space"].copy(); d = ImageDraw.Draw(img)
    for sx, sy, b in STARS:
        v = int(120 + 135 * b); d.ellipse([sx-2, sy-2, sx+2, sy+2], fill=(v, v, v))
    text_center(d, 700, "SNEEZE #11", 120, (255, 230, 60))
    if lt > 0.25:
        text_center(d, 880, "*inhales*", 70)
    if lt > 0.5:
        # alien UFO
        ux = W / 2 + math.sin(lt * 12) * 30
        d.ellipse([ux - 200, 1200, ux + 200, 1290], fill=(170, 175, 190))
        d.ellipse([ux - 90, 1130, ux + 90, 1240], fill=(140, 255, 160))
        text_center(d, 1360, "Aliens: \"bless you, please stop\"", 54)
    if lt > 0.72:
        text_center(d, 1600, "Follow before #11 happens", 62, (255, 230, 60))
    return img

# ---------- audio (SFX only) ----------
SR = 44100
def sfx():
    n = int(TOTAL * SR); a = np.zeros(n)
    rng = np.random.default_rng(1)
    def add(start, sig):
        s = int(start * SR); e = min(n, s + len(sig)); a[s:e] += sig[: e - s]
    for ti in range(len(TIERS)):
        t0 = INTRO + ti * TIER_LEN
        # "ahh" inhale: rising filtered noise
        L = int(0.35 * TIER_LEN * SR)
        env = np.linspace(0, 1, L) ** 2
        noise = np.convolve(rng.standard_normal(L), np.ones(30) / 30, "same")
        add(t0, 0.25 * env * noise)
        # "CHOO": noise burst + low boom scaled by tier
        L2 = int(0.9 * SR)
        tt = np.arange(L2) / SR
        burst = rng.standard_normal(L2) * np.exp(-tt * 9)
        boom = np.sin(2 * np.pi * (70 - 30 * tt) * tt) * np.exp(-tt * (5 - ti * 0.35))
        gain = 0.25 + 0.07 * ti
        add(t0 + 0.35 * TIER_LEN, gain * (0.6 * burst + (ti / 3) * boom))
    a = np.tanh(a * 1.2)
    a = (a / max(1e-9, np.abs(a).max()) * 0.8 * 32767).astype(np.int16)
    with wave.open("_sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())

if __name__ == "__main__":
    sfx()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "_sfx.wav",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        p.stdin.write(frame(i).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("wrote", OUT, f"{TOTAL:.1f}s")
