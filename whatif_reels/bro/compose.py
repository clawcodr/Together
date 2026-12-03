"""Upscales the bro frames to 1080x1920, draws the counter/captions/UI, muxes audio.

python3 compose.py <frames_dir> <audio_dir> <out.mp4> [--only i,j --png outdir]
"""
import argparse, importlib.util, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from beats import BEATS, FPS, NFRAMES, count_at

spec = importlib.util.spec_from_file_location("jcompose", os.path.join(HERE, "..", "jump", "compose.py"))
JC = importlib.util.module_from_spec(spec); spec.loader.exec_module(JC)
W, H, F, YELLOW, RED = JC.W, JC.H, JC.F, JC.YELLOW, JC.RED
wrap, spaced, ease, grade, top_gradient, inter, lora = JC.wrap, JC.spaced, JC.ease, JC.grade, JC.top_gradient, JC.inter, JC.lora
STARTS = []
g = 0
for b in BEATS:
    STARTS.append(g); g += round(b["dur"] * FPS)
BIG = {}
SAFE_CX = 540   # subtitles stay centred; the narrow wrap width keeps them clear of the Shorts button column


def big_font(size):
    if size not in BIG: BIG[size] = lora(size)
    return BIG[size]


def beat_at(i):
    bi = max(k for k, s in enumerate(STARTS) if s <= i)
    return bi, BEATS[bi], (i - STARTS[bi]) / FPS


def counter(d, b, t, lt):
    c, since = count_at(t)
    if b["shot"] == "intro" and lt < 2.6:
        return
    x0, y = 60, 190   # below the Shorts top bar
    a = ease(lt / .18) if b["shot"] == "intro" else 1
    spaced(d, (x0, y), "BRO COUNT", F["label"], (255, 255, 255, 220), 4)
    y += 44
    txt = f"{c:,}"
    size = 124
    while d.textlength(txt, font=big_font(size)) > 960 and size > 40: size -= 4
    bump = 1 + .25 * math.exp(-since * 9) if since < 1 else 1
    f = big_font(int(size * bump))
    col = tuple(int(255 + (YELLOW[k] - 255) * math.exp(-since * 4)) for k in range(3)) if since < 1.5 else (255, 255, 255)
    d.text((x0, y + int(18 * (1 - a)) - int((bump - 1) * 60)), txt, font=f, fill=col + (int(255 * a),))
    y += max(int(size * 1.2), 110) + 10
    if b.get("cmp"):
        d.text((x0, y), b["cmp"].upper(), font=F["cmp"], fill=(255, 255, 255, 240))
        y += 48
    pill = "×2 EVERY TIME THEY SAY “BRO”"
    pw = d.textlength(pill, font=F["pill"]) + 34
    d.rounded_rectangle([x0, y, x0 + pw, y + 44], 10, fill=YELLOW + (255,))
    d.text((x0 + 17, y + 8), pill, font=F["pill"], fill=(20, 20, 20, 255))


def news_ui(d, lt):
    a = ease(lt / .3)
    x0 = int(-W * (1 - a))
    d.rectangle([x0 + 40, 1060, x0 + 300, 1112], fill=RED + (255,))
    d.text((x0 + 58, 1068), "BREAKING NEWS", font=F["newss"], fill=(255, 255, 255, 255))
    d.rectangle([x0 + 40, 1112, x0 + 910, 1222], fill=(250, 250, 250, 245))
    head = "BRO OUTBREAK SPREADS" if lt < 3.2 else "ANCHOR SAYS IT ON AIR"
    d.text((x0 + 62, 1132), head, font=F["news"], fill=(15, 23, 42, 255))
    d.rectangle([0, 1232, W, 1282], fill=(15, 23, 42, 235))
    tick = ("GYMS AT 4000% CAPACITY  •  PROTEIN POWDER SOLD OUT WORLDWIDE  •  EXPERTS: \"JUST SAY DUDE\"  •  "
            "TRAFFIC: BROS  •  WEATHER: 72°, BRO-CLOUDY  •  ")
    off = int(lt * 220) % int(d.textlength(tick, font=F["uis"]))
    d.text((20 - off, 1243), tick * 3, font=F["uis"], fill=(255, 255, 255, 255))
    d.rectangle([0, 1232, 150, 1282], fill=RED + (255,))
    d.text((22, 1242), "LIVE", font=F["newss"], fill=(255, 255, 255, 255))


def call_ui(d, lt):
    if lt > 2.0: return
    a = ease(lt / .2) * (1 - ease((lt - 1.8) / .2))
    A = int(255 * a)
    y0 = 560
    d.rounded_rectangle([140, y0, W - 140, y0 + 120], 60, fill=(28, 28, 30, int(230 * a)))
    d.ellipse([165, y0 + 20, 245, y0 + 100], fill=(240, 160, 170, A))
    d.text((190, y0 + 32), "M", font=F["uib"], fill=(255, 255, 255, A))
    d.text((270, y0 + 18), "Mom ❤", font=F["uib"], fill=(255, 255, 255, A))
    d.text((272, y0 + 66), f"0:0{int(lt) + 4}", font=F["uis"], fill=(52, 199, 89, A))
    d.ellipse([W - 250, y0 + 22, W - 174, y0 + 98], fill=(235, 64, 52, A))


def end_card(img, lt):
    """White flash at the final pop, then the end card."""
    if lt < 3.05: return img
    if lt < 3.35:
        v = (lt - 3.05) / .3
        return Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .95 * (1 - v) + .05)
    card = Image.new("RGBA", (W, H), (8, 8, 10, 255))
    d = ImageDraw.Draw(card)
    a = ease((lt - 3.35) / .3)
    f = big_font(250)
    tw = d.textlength("∞", font=f)
    d.text(((W - tw) / 2, 640), "∞", font=f, fill=YELLOW + (int(255 * a),))
    spaced(d, ((W - 330) / 2, 600), "BRO COUNT", F["label"], (255, 255, 255, int(220 * a)), 6)
    tw = d.textlength("He said it.", font=F["end"])
    d.text(((W - tw) / 2, 1000), "He said it.", font=F["end"], fill=(255, 255, 255, int(255 * a)))
    if lt > 3.9:
        ea = ease((lt - 3.9) / .3)
        st = "PART 2 IF THIS HITS 1M BROS"
        pw = d.textlength(st, font=F["endsm"]) + 44
        d.rounded_rectangle([(W - pw) / 2, 1160, (W + pw) / 2, 1226], 14, fill=YELLOW + (int(255 * ea),))
        d.text(((W - pw) / 2 + 22, 1173), st, font=F["endsm"], fill=(20, 20, 20, int(255 * ea)))
    return card


def overlay(img, i, lines):
    t = i / FPS
    bi, b, lt = beat_at(i)
    img = Image.alpha_composite(grade(img.convert("RGB")).convert("RGBA"), top_gradient())
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    if b["shot"] == "news": news_ui(d, lt)
    if b["shot"] == "call": call_ui(d, lt)
    if b["shot"] == "intro" and lt < 2.6:
        a = ease(lt / .35) * (1 - ease((lt - 2.35) / .25))
        y = 250 + int(30 * (1 - ease(lt / .35)))
        for ln in wrap(d, "What if every time you said “bro”, a new bro appeared?", F["hook"], 920):
            tw = d.textlength(ln, font=F["hook"])
            d.text(((W - tw) / 2, y), ln, font=F["hook"], fill=(255, 255, 255, int(255 * a)))
            y += 100
    elif b["shot"] != "ending" or lt < 3.05:
        counter(d, b, t, lt)
        if b.get("cap") and lt > .3:
            ca = ease((lt - .3) / .25)
            yy = 720
            for ln in wrap(d, b["cap"], F["cap"], 860):
                d.text((60, yy), ln, font=F["cap"], fill=(255, 255, 255, int(255 * ca)))
                yy += 70
    for L in lines:
        if L["start"] - .05 <= t <= L["end"] + .1 and not (b["shot"] == "ending" and lt > 3.05):
            text = L["text"].upper()
            if L["who"] == "chorus":
                text = "EVERYONE: " + text
            yy = 1310 if b["shot"] == "news" else 1190   # above the Shorts title/channel area, left of the like/comment column
            for ln in wrap(d, text, F["subt"], 740):
                tw = d.textlength(ln, font=F["subt"])
                d.text((SAFE_CX - tw / 2, yy), ln, font=F["subt"], fill=(255, 255, 255, 255) if L["who"] != "chorus" else YELLOW + (255,),
                       stroke_width=7, stroke_fill=(0, 0, 0, 255))
                yy += 74
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(txt.getchannel("A").point(lambda v: int(v * .55)).filter(ImageFilter.GaussianBlur(6)))
    img = Image.alpha_composite(img, shadow)
    img = Image.alpha_composite(img, txt)
    if b["shot"] == "ending":
        img = end_card(img, lt)
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames"); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--only", default=None); ap.add_argument("--png", default=None)
    a = ap.parse_args()
    lines = json.load(open(os.path.join(a.audio, "lines.json")))
    if a.only:
        os.makedirs(a.png, exist_ok=True)
        for i in map(int, a.only.split(",")):
            f = os.path.join(a.frames, f"{i:05d}.png")
            fr = Image.open(f).resize((W, H), Image.LANCZOS) if os.path.exists(f) else Image.new("RGB", (W, H), (90, 110, 140))
            overlay(fr, i, lines).save(os.path.join(a.png, f"o{i:05d}.jpg"), quality=88)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", os.path.join(a.audio, "mix.wav"),
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out],
                         stdin=subprocess.PIPE)
    last = None
    for i in range(NFRAMES):
        f = os.path.join(a.frames, f"{i:05d}.png")
        if os.path.exists(f):
            last = Image.open(f).resize((W, H), Image.LANCZOS)
        p.stdin.write(overlay(last, i, lines).tobytes())
    p.stdin.close(); p.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
