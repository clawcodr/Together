"""Reads a reel's lines with Chatterbox (Resemble AI, MIT licence) in its own built-in voice: nobody real is copied.

    uv venv --python 3.11 v && uv pip install --python v/bin/python --index-strategy unsafe-best-match \\
        --extra-index-url https://download.pytorch.org/whl/cpu torch==2.6.0+cpu torchaudio==2.6.0+cpu chatterbox-tts "setuptools<81"
    v/bin/python chatterbox_voice.py comments <takes dir> [seeds]

Writes every take of every line, <dir>/<line>_<seed>.wav; pick the best ones and join them (see comments.py).
"""
import os
import sys
import time

import torch

LINES = {
    'comments': [
        # (text, exaggeration, cfg weight: lower is slower and more deadpan)
        ('Adding weird things to our game, based on your comments!', .7, .4),
        ("Except... we don't have any comments yet.", .5, .4),
        ('So we just made one up.', .5, .4),
        ('We are adding, realistic guns!', .8, .4),
        ("Which sounds stupid, because in this game, you're a stick figure, on notebook paper.", .55, .45),
        ('You draw a wall to hide behind, and everybody else has an eraser.', .55, .45),
        ('I mean... it kind of fits.', .5, .35),
        ('And yeah, every part actually moves.', .55, .4),
        ('Drop your weirdest ideas below, because we are running out.', .65, .4),
    ],
}

if __name__ == '__main__':
    name, out = sys.argv[1:3]
    seeds = [int(s) for s in (sys.argv[3] if len(sys.argv) > 3 else '1,2').split(',')]
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(int(os.environ.get('THREADS', 2)))
    load = torch.load
    torch.load = lambda *a, **k: load(*a, **{**k, 'map_location': 'cpu'})
    import torchaudio
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained('cpu')
    for i, (text, exaggeration, cfg) in enumerate(LINES[name]):
        for s in seeds:
            f = f'{out}/{i}_{s}.wav'
            if os.path.exists(f):
                continue
            t = time.time()
            torch.manual_seed(s * 100 + i)
            wav = m.generate(text, exaggeration=exaggeration, cfg_weight=cfg, temperature=.75)
            torchaudio.save(f, wav, m.sr)
            print(f, round(wav.shape[1] / m.sr, 2), 's, took', round(time.time() - t), flush=True)
