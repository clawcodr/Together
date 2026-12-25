"""The blue guy's lines (Kokoro, an open Apache-2.0 voice model). Writes voice/<name>.wav: 24 kHz mono.
   python3 voice.py   needs: pip install kokoro-onnx soundfile, KOKORO=<dir with kokoro-v1.0.onnx and voices-v1.0.bin>"""
import os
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
}
for name, lines in LINES.items():
    out, t = [], 0
    for text, gap in lines:
        a, sr = k.create(text, voice='am_michael', speed=1.08, lang='en-us')
        on = np.where(np.abs(a) > .012)[0]; a = a[max(0, on[0] - 400):on[-1] + 1200]
        print(name, round(t, 2), round(t + len(a) / sr, 2), text)
        out += [a, np.zeros(int(gap * sr), np.float32)]; t += len(a) / sr + gap
    sf.write(f'voice/{name}.wav', np.concatenate(out), sr)
