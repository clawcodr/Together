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
         hook=lora(82, False, "Bold"), end=lora(76, True, "SemiBold"), endsm=inter(34, "Bold"))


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
    if b["n"] is None:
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
        if b["shot"] == "moon_jump" and lt > 3.3:
            ea = ease((lt - 3.3) / .5)
            for k, ln in enumerate(["He never", "came down."]):
                tw = d.textlength(ln, font=F["end"])
                d.text(((W - tw) / 2, 840 + k * 96), ln, font=F["end"], fill=(255, 255, 255, int(255 * ea)))
            if lt > 4.1:
                s = "JUMP #33 ON MY PAGE"
                pw = d.textlength(s, font=F["endsm"]) + 44
                d.rounded_rectangle([(W - pw) / 2, 1080, (W + pw) / 2, 1146], 14, fill=YELLOW + (255,))
                d.text(((W - pw) / 2 + 22, 1093), s, font=F["endsm"], fill=(20, 20, 20, 255))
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
