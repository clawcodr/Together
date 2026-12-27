"""The "adding things to our game based on your comments" reel, part two: four real comments, the rat in a top hat first.
   Voice: Qwen3-TTS "Aiden", raised 6 semitones (voice/fan_made.wav, word times in voice/fan_made.json).
   python3 fan_made.py [clean] [upto=<line>]     (clean: no words on the picture; upto: a draft that stops after that line)"""
import json, sys
import compose
from pathlib import Path

HERE = Path(__file__).parent
LEAD = .4  # the kid is already falling when the voice starts
S = json.loads((HERE / 'voice/fan_made.json').read_text())
T0 = [x['t0'] + LEAD for x in S]; T1 = [x['t1'] + LEAD for x in S]
f = lambda t: round(t * 30) / 30
W = lambda i, k: S[i]['words'][k][1] + LEAD
# Line by line: the first spoken word of each strip, its words (*red*) and where it goes.
WORDS = [
    [(0, 'adding things'), (2, 'to our game'), (5, 'based on your'), (8, '*comments*')],
    [(0, 'and some of you'), (4, 'need *help*')],
    [(0, 'but this'), (2, 'was the *best one*')],
    [(0, 'a *rat*'), (2, 'in a *top hat*'), (6, 'that gives you'), (9, '*dumb wisdom*')],
    [(0, 'which sounds'), (2, '*useless*')],
    [(0, 'but in this game'), (4, 'whatever you *draw*'), (7, 'comes to *life*'), (10, 'and you *fight* with it')],
    [(0, "so now he's"), (3, 'in the *game*')],
    [(0, 'and yeah'), (2, "he's *useless*")],
    [(0, 'we also added'), (3, '*bouncy cheeks*')],
    [(0, 'a *bass guitar* sword')],
    [(0, 'and a *spaghetti whip*')],
    [(0, "they're all in the store"), (5, 'under *Fan Made*')],
    [(0, 'comment the *next one*'), (4, '*worst idea* wins')],
]
WHERE = {2: 'low', 3: 'low'}  # (clear of the card)
CAPS = []
for i, spec in enumerate(WORDS):
    at = [max(T0[i], W(i, k) - .03) for k, _ in spec] + [T1[i] + .12]
    CAPS += [(w, at[n], at[n + 1], f"{WHERE.get(i, '')} {'alt' if n % 2 else ''}") for n, (_, w) in enumerate(spec)]
A = [0] + [f(t - .15) for t in T0[1:]]
RUB = 4.2  # (in the card's clip: the pen comes off the rat)
CUTS = {
    0: [('c_drop', 0, A[1])],
    1: [('c_burst', .65, A[2] - A[1])],
    2: [('c_best', 0, A[3] - A[2], {'speed': RUB / (A[3] - A[2])})],
    3: [('c_best', RUB, A[4] - A[3])],
    4: [('c_useless', 0, A[5] - A[4])],
    5: [('c_wall', .55, A[6] - A[5], {'speed': 5.35 / (A[6] - A[5])})],
}
SFX = [('meadow.day', 0, 0, .16, 40), ('whoosh', 0, 0, .35), ('imp.splat', 0, .5, .4), ('whoosh', 1, A[1], .3), ('paper.rustle', 0, A[1] + .45, .7), ('paper.rustle', 1, A[1] + .85, .7), ('paper.rustle', 0, A[1] + 1.4, .5),
       ('whoosh', 2, A[2], .4), ('paper.rustle', 1, A[2] + .15, .6), ('eraser.rub', 0, A[3] + .02, .8, .8), ('imp.bonk', 0, W(4, 2), .3), ('pencil.write', 0, A[5] + .25, .7, .7), ('eraser.rub', 1, A[5] + 1.4, .7, 1.6)]

if __name__ == '__main__':
    clean = 'clean' in sys.argv
    last = max([int(a[5:]) for a in sys.argv if a.startswith('upto=')] or [12])
    cuts = [c for i in range(last + 1) for c in CUTS[i]]
    end = sum(c[2] for c in cuts)
    svg = ('</style><svg width="0" height="0" style="position:absolute"><filter id="torn" color-interpolation-filters="sRGB" x="-5%" y="-10%" width="110%" height="120%"><feTurbulence type="fractalNoise" '
           'baseFrequency=".035 .05" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="17" xChannelSelector="R" yChannelSelector="G"/></filter></svg><style>')
    compose.CSS = (HERE / 'paper.css').read_text() + svg
    if clean: compose.overlays = lambda reel, total, tmp: []
    reel = {'cuts': cuts, 'voice': ('fan_made', LEAD), 'cta_at': T1[12] + .1 if last == 12 else end + 9, 'bright': True, 'captions': [c for c in CAPS if c[1] < end], 'sfx': [x for x in SFX if x[2] < end]}
    if len(cuts) and last < 12:  # (a draft stops the voice too)
        import soundfile
        v, sr = soundfile.read(HERE / 'voice/fan_made.wav'); v = v[:int((end - LEAD) * sr)]
        compose._pcm[HERE / 'voice/fan_made.wav'] = __import__('numpy').repeat(v.astype('float32')[:, None], 2, 1)
    compose.build('fan_made' + ('_clean' if clean else '') + (f'_draft' if last < 12 else ''), reel)
