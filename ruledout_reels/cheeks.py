"""The "bouncy cheeks" comment, made and shown in 14 seconds. Same voice and look as fan_made.py.
   python3 cheeks.py [clean]"""
import json, sys
import compose
from pathlib import Path
from fan_made import OUT, SVG

HERE = Path(__file__).parent
L = .2
S = json.loads((HERE / 'voice/cheeks.json').read_text())
W = lambda i, k: S[i]['words'][k][1] + L
E = lambda i: S[i]['t1'] + L
CUTS = [('c_face1', 1.3, 1.85), ('c_card_u', .3, 3.1), ('c_stupid', 0, 1.9, {'speed': .88}), ('c_hop3', .35, 1.5), ('c_face2', .9, 2.0), ('c_end', .3, 4.9, {'speed': .985})]
AT = [sum(c[2] for c in CUTS[:i]) for i in range(len(CUTS) + 1)]
CAPS = [('the *top comment*', W(0, 0), W(0, 4), ''), ('on our video', W(0, 4), W(0, 7) - .05, 'alt'), ('*bouncy cheeks*', W(0, 7) - .05, W(0, 9), 'low'), ('for *extra jump*', W(0, 9), E(0) + .15, 'low alt'),
        ('so we *added it*', W(1, 0), E(1) + .15, ''), ('you jump *way higher*', W(2, 0), W(2, 4), 'alt'), ('and you land', W(2, 4), W(2, 7), ''), ('on your *face*', W(2, 7), E(2) + .15, 'alt'),
        ('what should we', W(3, 0), W(3, 3), ''), ('add *next*?', W(3, 3), E(3) + .15, 'alt')]
CAPS += [('idea by *@9_11_khadus*', AT[2] + .1, AT[4] - .04, 'tag')]
SFX = [('imp.splat', 0, .45, .4), ('imp.bonk', 0, .47, .25), ('whoosh', 0, AT[1], .3), ('paper.rustle', 0, AT[1] + .05, .6), ('imp.splat', 0, AT[2] + .5, .3), ('imp.splat', 0, AT[2] + 1.1, .3), ('whoosh', 1, AT[3], .3),
       ('imp.splat', 0, AT[4] + .85, .45), ('imp.bonk', 0, AT[4] + .87, .3), ('imp.splat', 0, AT[5] + .1, .4), ('meadow.day', 0, AT[5], .16, 5)]

if __name__ == '__main__':
    clean = 'clean' in sys.argv
    compose.CSS = (HERE / 'paper.css').read_text() + SVG
    if clean: compose.overlays = lambda reel, total, tmp: []
    cta = E(3) + .2
    if not clean:
        (HERE / 'cheeks_timings.json').write_text(json.dumps({'length': round(AT[-1], 2), 'text': [{'text': w.replace('*', ''), 'from': round(a, 2), 'to': round(b, 2)} for w, a, b, _ in CAPS] + [{'text': 'search up ruledout.online', 'from': round(cta, 2), 'to': round(AT[-1], 2)}], 'cuts': [round(x, 2) for x in AT[:-1]]}, indent=1))
    compose.build('cheeks' + ('_clean' if clean else ''), {**OUT, 'cuts': CUTS, 'voice': ('cheeks', L), 'cta_at': cta, 'bright': True, 'captions': CAPS, 'sfx': SFX})
