"""C1 again in the pen on paper look, and without the reload shots: the see-through machine gun at work instead.   python3 comments_paper.py [clean]"""
import sys
import compose
from pathlib import Path
from comments import REEL, CUTS, CAPS, A, MOVES
from fan_made import SVG

HERE = Path(__file__).parent
cuts = [c for c in CUTS if c[0] not in ('n_f_rel_ak47', 'n_f_rel_mg')]
i = next(k for k, c in enumerate(cuts) if c[0] == 'n_c_end')
cuts.insert(i, ('glass', 12.9, A(8) - A(7)))
LOW = ('under',)
# We do have comments now: the second line is a new one (voice/comments_2.wav).
CAPS = [c for c in CAPS if not A(1) - .1 < c[1] < A(2) - .05] + [('except', 2.9, 3.3, 'say under'), ('*nobody*', 3.3, 3.5, 'say under'), ('asked for', 3.5, 4.1, 'say under'), ('this one', 4.1, A(2), 'say under')]
CAPS.sort(key=lambda c: c[1])
caps = []
for n, (text, a, b, where) in enumerate(CAPS):
    text = text.replace('_', '*')
    caps.append((text if text != 'weird' else '*weird*', a, b, ('low' if 'under' in where else 'big' if 'huge' in where else '') + (' alt' if n % 2 else '')))
reel = {**REEL, 'cuts': cuts, 'captions': caps, 'cta': 'end', 'flash': None, 'voice': ('comments_2', 0)}
reel.pop('flash')
reel['sfx'] = [x for x in REEL['sfx'] if not (x[0] in ('gun.cock', 'gun.bolt') and A(7) - .1 < x[2] < A(8)) and x[0] in compose.GROUP]
reel['bursts'] = REEL['bursts'] + [('gun.lmg', A(7) + .05, A(8) - .1, .1, .25)]
if __name__ == '__main__':
    clean = 'clean' in sys.argv
    compose.CSS = (HERE / 'paper.css').read_text() + '.cap.big{top:800px;font-size:300px}.cap.big span{padding:20px 80px 50px}' + SVG
    if clean: compose.overlays = lambda r, t, tmp: []
    compose.build('C1_paper' + ('_clean' if clean else ''), reel)
