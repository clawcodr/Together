"""The blue guy's lines (Kokoro, an open Apache-2.0 voice model). Writes voice/<name>.wav: 24 kHz mono.
   python3 voice.py   needs: pip install kokoro-onnx soundfile, KOKORO=<dir with kokoro-v1.0.onnx and voices-v1.0.bin>"""
import os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.environ['KOKORO']
k = Kokoro(f'{D}/kokoro-v1.0.onnx', f'{D}/voices-v1.0.bin')
# (line, pause after it)
LINES = {
    'dragon': [("Would it be okay if you tried this game?", .3), ("It's just a website, so you wouldn't have to download anything.", .3), ("You can ride a dragon.", .45),
               ("I don't want to be pushy. I just think you'd be really good at the dragon.", .35), ("You search up, ruled out dot online.", .0)],
    'climb': [("Sorry to interrupt.", .25), ("I think they learned how to climb.", .5), ("That was our helicopter.", .5), ("I'm sure it was an accident.", .4),
              ("Would it be okay if you helped us? You just search up, ruled out dot online.", .0)],
    # Over the wall and eraser clip (W1): each line is timed to what's on screen.
    'wall': [("", .85), ("Oh. He drew a wall.", .25), ("That's okay. I have an eraser.", .4), ("Hello.", .5), ("Sorry.", .72), ("You search up, ruled out dot online.", .0)],
    # A street interview: (line, pause, voice, speed)
    'interview': [("Excuse me sir! Sir!", .15, 'am_puck', 1.15), ("How did you get a dragon?", .5, 'am_puck', 1.15), ("What?", .3, 'bm_george', 1.0), ("How did you get, the dragon?", .55, 'am_puck', 1.1),
                  ("Everybody asks me that.", .45, 'bm_george', .95), ("So how'd you do it?", .5, 'am_puck', 1.15), ("I searched up, ruled out dot online.", .35, 'bm_george', .95), ("That's it?", .3, 'am_puck', 1.1), ("That's it.", .0, 'bm_george', .9)],
}
for name, lines in LINES.items():
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    out, t = [], 0
    for text, gap, *who in lines:
        if not text: out.append(np.zeros(int(gap * 24000), np.float32)); t += gap; continue
        v, sp = who or ('am_michael', 1.08)
        a, sr = k.create(text, voice=v, speed=sp, lang='en-gb' if v[0] == 'b' else 'en-us')
        on = np.where(np.abs(a) > .012)[0]; a = a[max(0, on[0] - 400):on[-1] + 1200]
        print(name, round(t, 2), round(t + len(a) / sr, 2), text)
        out += [a, np.zeros(int(gap * sr), np.float32)]; t += len(a) / sr + gap
    sf.write(f'voice/{name}.wav', np.concatenate(out), sr)
