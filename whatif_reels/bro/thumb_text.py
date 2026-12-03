"""Grade the raw thumbnail render and add the title text.  python3 thumb_text.py RAW.png OUT.jpg"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jump"))
import compose
from compose import inter, grade, top_gradient, W, H

img = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
img = Image.alpha_composite(grade(img).convert("RGBA"), top_gradient())
d = ImageDraw.Draw(img)

def center(y, text, font, fill, stroke=8):
    tw = d.textlength(text, font=font)
    d.text(((W - tw) / 2, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))

center(150, "WHAT IF EVERY TIME", inter(78, "Black"), (255, 255, 255))
center(245, "YOU SAID “BRO”...", inter(78, "Black"), (255, 255, 255))
center(370, "A NEW BRO", inter(132, "Black"), compose.YELLOW, 10)
center(510, "APPEARED", inter(132, "Black"), compose.YELLOW, 10)
# counter pill
f = inter(46, "ExtraBold")
txt = sys.argv[3] if len(sys.argv) > 3 else "BROS: 1,048,576"
tw = d.textlength(txt, font=f)
x0, y0 = (W - tw) / 2 - 34, 1290 if len(sys.argv) > 4 else 1330
d.rounded_rectangle((x0, y0, x0 + tw + 68, y0 + 84), 42, fill=(225, 29, 72))
d.text((x0 + 34, y0 + 14), txt, font=f, fill=(255, 255, 255))
if len(sys.argv) > 4:
    center(y0 + 100, sys.argv[4], inter(34, "Bold"), (255, 255, 255), 5)
img.convert("RGB").save(sys.argv[2], quality=93)
