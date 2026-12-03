"""Upscales rendered frames to 1080x1920, draws the text overlays, muxes audio.

python3 compose.py <frames_dir> <audio_dir> <out.mp4> [--only i,j,k --png outdir]
"""
import argparse, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import BEATS, FPS, TOTAL

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
YELLOW = (242, 183, 5)


def lora(size, italic=False, weight="SemiBold"):
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Lora-Italic.ttf" if italic else "Lora.ttf"), size)
    names = [n.decode() if isinstance(n, bytes) else n for n in f.get_variation_names()]
    f.set_variation_by_name(weight if weight in names else f"{weight} Italic")
    return f


def inter(size, w="Bold"):
    return ImageFont.truetype(INTER.format(w), size)


F = dict(label=inter(30, "Bold"), big=lora(124), cmp=inter(30, "Bold"), sub=inter(25, "SemiBold"),
         pill=inter(24, "Black"), cap=lora(54, True, "Medium"), subt=inter(60, "Black"),
         hook=lora(82, False, "Bold"), end=lora(76, True, "SemiBold"), endsm=inter(34, "Bold"),
         ui=inter(30, "SemiBold"), uib=inter(34, "Bold"), uis=inter(24, "Medium"), news=inter(44, "Black"),
         newss=inter(28, "Bold"), title=lora(72, True, "SemiBold"), callname=inter(56, "Bold"), zz=lora(64, True, "Bold"))
RED = (225, 29, 72)


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def spaced(d, xy, text, font, fill, spacing=3):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing
    return x


def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def speed_lines(d, amount, seed=0):
    import random
    r = random.Random(seed)
    cx, cy = W / 2, H * .45
    for k in range(int(70 * amount)):
        a = r.uniform(0, 6.283)
        r0 = r.uniform(330, 520); r1 = r0 + r.uniform(250, 700)
        wdt = r.choice([2, 3, 4, 6])
        import math
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 1.4), (cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 1.4)],
               fill=(255, 255, 255, int(150 * amount)), width=wdt)


def phone_ui(d, lt):
    # camera-app recording UI
    for (x, y, sx, sy) in [(70, 520, 1, 1), (W - 70, 520, -1, 1), (70, H - 300, 1, -1), (W - 70, H - 300, -1, -1)]:
        d.line([(x, y), (x + 70 * sx, y)], fill=(255, 255, 255, 230), width=5)
        d.line([(x, y), (x, y + 70 * sy)], fill=(255, 255, 255, 230), width=5)
    secs = int(lt + 7)
    d.rounded_rectangle([W / 2 - 110, 500, W / 2 + 110, 556], 12, fill=(225, 29, 72, 235))
    d.ellipse([W / 2 - 90, 517, W / 2 - 68, 539], fill=(255, 255, 255, 255) if int(lt * 2) % 2 == 0 else (255, 255, 255, 90))
    d.text((W / 2 - 55, 509), f"00:00:{secs:02d}", font=F["ui"], fill=(255, 255, 255, 255))
    z = min(10.0, 1 + 9 * max(0, min(1, (lt - .35) / .9)))
    zs = f"{z:.1f}x" if z < 9.95 else "10x"
    d.ellipse([W / 2 - 46, H - 420, W / 2 + 46, H - 328], fill=(0, 0, 0, 110), outline=(255, 210, 60, 255), width=3)
    tw = d.textlength(zs, font=F["ui"])
    d.text((W / 2 - tw / 2, H - 392), zs, font=F["ui"], fill=(255, 210, 60, 255))
    if lt > 1.1:
        d.rectangle([W / 2 - 110, 760, W / 2 + 110, 980], outline=(255, 210, 60, 230), width=3)


def news_ui(d, lt):
    a = ease(lt / .3)
    x0 = int(-W * (1 - a))
    d.rectangle([x0 + 40, 1060, x0 + 300, 1112], fill=RED + (255,))
    d.text((x0 + 58, 1068), "BREAKING NEWS", font=F["newss"], fill=(255, 255, 255, 255))
    d.rectangle([x0 + 40, 1112, x0 + 1040, 1222], fill=(250, 250, 250, 245))
    d.text((x0 + 62, 1132), "LOCAL MAN STILL GOING UP", font=F["news"], fill=(15, 23, 42, 255))
    d.rectangle([0, 1232, W, 1282], fill=(15, 23, 42, 235))
    tick = "NASA \"VERY CONFUSED\"  •  HOOP STILL STANDING  •  FRIEND: \"HE SAID HE'D TOUCH THE RIM\"  •  WEATHER: SUNNY, 1 MAN  •  "
    off = int(lt * 220) % int(d.textlength(tick, font=F["uis"]))
    d.text((20 - off, 1243), tick * 3, font=F["uis"], fill=(255, 255, 255, 255))
    d.rectangle([0, 1232, 150, 1282], fill=RED + (255,))
    d.text((22, 1242), "LIVE", font=F["newss"], fill=(255, 255, 255, 255))


def call_ui(d, lt):
    if lt > 1.35: return
    a = ease(lt / .2) * (1 - ease((lt - 1.15) / .2))
    A = int(255 * a)
    y0 = 1010 + int(30 * (1 - ease(lt / .2)))
    d.rounded_rectangle([90, y0, W - 90, y0 + 300], 46, fill=(28, 28, 30, int(235 * a)))
    d.ellipse([130, y0 + 40, 230, y0 + 140], fill=(240, 160, 170, A))
    d.text((158, y0 + 58), "M", font=F["callname"], fill=(255, 255, 255, A))
    d.text((260, y0 + 42), "Mom \u2764", font=F["callname"], fill=(255, 255, 255, A))
    d.text((262, y0 + 108), "incoming call...", font=F["ui"], fill=(170, 170, 175, A))
    pressed = 1.0 <= lt
    rr = 46 if not pressed else 54
    d.ellipse([W / 2 - 170 - rr, y0 + 225 - rr, W / 2 - 170 + rr, y0 + 225 + rr], fill=(235, 64, 52, A))
    d.ellipse([W / 2 + 170 - 46, y0 + 225 - 46, W / 2 + 170 + 46, y0 + 225 + 46], fill=(52, 199, 89, A))
    cx, cy = W / 2 - 170, y0 + 225
    for sx in (1, -1):
        d.line([(cx - 16, cy - 16 * sx), (cx + 16, cy + 16 * sx)], fill=(255, 255, 255, A), width=7)
    d.line([(W / 2 + 170 - 14, y0 + 225), (W / 2 + 170 - 3, y0 + 237), (W / 2 + 170 + 17, y0 + 211)], fill=(255, 255, 255, A), width=7)


def nav_ui(d, lt):
    a = ease((lt - .25) / .25)
    if a <= 0: return
    y0 = 1040
    d.rounded_rectangle([70, y0, W - 70, y0 + 150], 30, fill=(22, 101, 52, int(240 * a)))
    d.text((115, y0 + 25), "\u21bb", font=F["callname"], fill=(255, 255, 255, int(255 * a)))
    d.text((200, y0 + 30), "Recalculating...", font=F["uib"], fill=(255, 255, 255, int(255 * a)))
    d.text((200, y0 + 82), "Make a U-turn in 16,700 km", font=F["ui"], fill=(200, 235, 210, int(255 * a)))


TOP_GRAD = None
VIG = None


def grade(img):
    """Bloom + warm filmic grade + vignette (numpy)."""
    global VIG
    import numpy as np
    a = np.asarray(img, dtype=np.float32) / 255.0
    lum = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
    bright = np.clip((lum - .72) / .28, 0, 1)[..., None] * a
    bl = Image.fromarray((bright * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    bl = bl.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    a = a + .25 * np.asarray(bl, dtype=np.float32) / 255.0
    # warm highlights, slightly cool shadows, gentle S-curve
    a = a * np.array([1.03, 1.0, .965], dtype=np.float32) + (1 - lum[..., None]) * np.array([-.006, .0, .012], dtype=np.float32)
    a = np.clip(a, 0, 1)
    a = a + .55 * (a - .5) * (a * (1 - a))
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
        VIG = (1 - .32 * np.clip(r - .35, 0, 1) ** 1.6 / .65 ** 1.6)[..., None].astype(np.float32)
    a = np.clip(a * VIG, 0, 1)
    return Image.fromarray((a * 255 + .5).astype(np.uint8))


def top_gradient():
    global TOP_GRAD
    if TOP_GRAD is None:
        g = Image.new("L", (1, H))
        for y in range(H):
            a = 0
            if y < 620: a = int(150 * (1 - y / 620) ** 1.4)
            if y > 1250: a = max(a, int(110 * ((y - 1250) / 670) ** 1.6))
            g.putpixel((0, y), a)
        TOP_GRAD = Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [g.resize((W, H))])
    return TOP_GRAD


def overlay(img, t, lines):
    bi = max(i for i, b in enumerate(BEATS) if b["start"] <= t + 1e-6)
    b = BEATS[bi]
    lt = t - b["start"]
    img = Image.alpha_composite(grade(img.convert("RGB")).convert("RGBA"), top_gradient())
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    SPEED = {"crater": (.25, .78), "boom": (.68, 1.3), "moon_throw": (3.4, 4.1), "land": (0, .47), "epilogue": (1.3, 2.0)}
    if b["shot"] in SPEED:
        s0, s1 = SPEED[b["shot"]]
        if s0 <= lt <= s1:
            speed_lines(d, min(1, (lt - s0) / .12, (s1 - lt) / .12), int(t * 24))
    if b["shot"] == "filming": phone_ui(d, lt)
    if b["shot"] == "news": news_ui(d, lt)
    if b["shot"] == "call": call_ui(d, lt)
    if b["shot"] == "sats": nav_ui(d, lt)
    if b["shot"] == "epilogue":
        a = ease(lt / .3) * (1 - ease((lt - 1.7) / .3))
        tw = d.textlength("4 days later...", font=F["title"])
        d.text(((W - tw) / 2, 300), "4 days later...", font=F["title"], fill=(255, 255, 255, int(255 * a)))
        if lt < 2.95:
            for k, (dx, dy, sz) in enumerate([(0, 0, 1), (40, -50, 1), (80, -100, 1)]):
                ph = (lt * 1.2 + k * .33) % 1
                d.text((300 + dx + 30 * ph, 1040 + dy - 60 * ph), "z", font=F["zz"], fill=(255, 255, 255, int(220 * (1 - ph))))
        if lt > 4.3:
            ea = ease((lt - 4.3) / .3)
            st = "JUMP #33 ON MY PAGE"
            pw = d.textlength(st, font=F["endsm"]) + 44
            d.rounded_rectangle([(W - pw) / 2, 250, (W + pw) / 2, 316], 14, fill=YELLOW + (int(255 * ea),))
            d.text(((W - pw) / 2 + 22, 263), st, font=F["endsm"], fill=(20, 20, 20, int(255 * ea)))
    elif b["n"] is None:
        a = ease(lt / .35)
        y = 250 + int(30 * (1 - a))
        for ln in wrap(d, "What if every jump was twice as high?", F["hook"], 900):
            tw = d.textlength(ln, font=F["hook"])
            d.text(((W - tw) / 2, y), ln, font=F["hook"], fill=(255, 255, 255, int(255 * a)))
            y += 100
    else:
        x0, y = 60, 130
        a = ease(lt / .18)
        spaced(d, (x0, y), f"JUMP #{b['n']}", F["label"], (255, 255, 255, 220), 4)
        y += 44
        d.text((x0, y + int(18 * (1 - a))), b["big"], font=F["big"], fill=(255, 255, 255, int(255 * a)))
        y += 150
        d.text((x0, y), b["cmp"].upper(), font=F["cmp"], fill=(255, 255, 255, 240))
        y += 44
        d.text((x0, y), b["sub"], font=F["sub"], fill=(255, 255, 255, 200))
        y += 48
        pill = "2× HIGHER EVERY JUMP"
        pw = d.textlength(pill, font=F["pill"]) + 34
        d.rounded_rectangle([x0, y, x0 + pw, y + 44], 10, fill=YELLOW + (255,))
        d.text((x0 + 17, y + 8), pill, font=F["pill"], fill=(20, 20, 20, 255))
        if b["cap"] and lt > .3:
            ca = ease((lt - .3) / .25)
            yy = 680
            for ln in wrap(d, b["cap"], F["cap"], 860):
                d.text((x0, yy), ln, font=F["cap"], fill=(255, 255, 255, int(255 * ca)))
                yy += 70
        if b["shot"] == "moon_throw" and lt > 3.9:
            ea = ease((lt - 3.9) / .5)
            for k, ln in enumerate(["He never", "came down."]):
                tw = d.textlength(ln, font=F["end"])
                d.text(((W - tw) / 2, 840 + k * 96), ln, font=F["end"], fill=(255, 255, 255, int(255 * ea)))
    # dialogue subtitles
    for L in lines:
        if L["start"] - .05 <= t <= L["end"] + .15:
            yy = 1380
            for ln in wrap(d, L["text"].upper(), F["subt"], 920):
                tw = d.textlength(ln, font=F["subt"])
                d.text(((W - tw) / 2, yy), ln, font=F["subt"], fill=(255, 255, 255, 255),
                       stroke_width=7, stroke_fill=(0, 0, 0, 255))
                yy += 74
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(txt.getchannel("A").point(lambda v: int(v * .55)).filter(ImageFilter.GaussianBlur(6)))
    img = Image.alpha_composite(img, shadow)
    img = Image.alpha_composite(img, txt)
    if b["shot"] == "selfie" and 1.1 <= lt < 1.45:
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (1 - (lt - 1.1) / .35) * .85)
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames"); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--only", default=None); ap.add_argument("--png", default=None)
    a = ap.parse_args()
    lines = json.load(open(os.path.join(a.audio, "lines.json")))
    nfr = sum(round(b["dur"] * FPS) for b in BEATS)
    if a.only:
        os.makedirs(a.png, exist_ok=True)
        for i in map(int, a.only.split(",")):
            fr = Image.open(os.path.join(a.frames, f"{i:05d}.png")).resize((W, H), Image.LANCZOS)
            overlay(fr, i / FPS, lines).save(os.path.join(a.png, f"o{i:05d}.jpg"), quality=88)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", os.path.join(a.audio, "mix.wav"),
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out],
                         stdin=subprocess.PIPE)
    last = None
    for i in range(nfr):
        f = os.path.join(a.frames, f"{i:05d}.png")
        if os.path.exists(f):
            last = Image.open(f).resize((W, H), Image.LANCZOS)
        p.stdin.write(overlay(last, i / FPS, lines).tobytes())
    p.stdin.close(); p.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
