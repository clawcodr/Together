"""The "adding things to our game based on your comments" reel, part two: four real comments, the rat in a top hat first.
   Voice: Qwen3-TTS "Aiden", raised 6 semitones (voice/fan_made.wav, word times in voice/fan_made.json).
   part1: the cut that needs nothing but what is in the game today (the rat is still being drawn, the cheeks are in).
   python3 fan_made.py [part1] [clean] [upto=<line>]     (clean: no words on the picture; upto: a draft that stops after that line)"""
import json, sys
import compose
from pathlib import Path

HERE = Path(__file__).parent
LEAD = .4  # the kid is already falling when the voice starts
PART1 = 'part1' in sys.argv
VOICE = 'fan_made_1' if PART1 else 'fan_made'
S = json.loads((HERE / f'voice/{VOICE}.json').read_text())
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
if PART1: WORDS = WORDS[:6] + [[(0, 'so the *rat*'), (3, 'is being made'), (5, '*right now*')], [(0, 'but *bouncy cheeks*'), (3, 'already in the *game*')], WORDS[12]]
WHERE = {2: 'low', 3: 'low', 6: 'low', **({} if PART1 else {7: 'floor', 11: 'low', 12: 'low'})}  # (clear of the card)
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
LAST = len(S) - 1
if not PART1:
    CUTS |= {6: [('c_r_rat', 0, A[7] - A[6])], 7: [('c_r_adv', .25, A[8] - A[7])], 8: [('c_hop3', .35, A[9] - A[8])], 9: [('c_r_bassfp', .72, A[10] - A[9])], 10: [('c_r_whipfp', .4, A[11] - A[10])],
             11: [('c_r_store', 0, A[12] - A[11])], 12: [('c_r_endrat', 0, 6.9, {'speed': .86})]}
if PART1:
    CUTS |= {6: [('c_wip', 0, A[7] - A[6])], 7: [('c_stupid', 0, 1.6), ('c_hop3', .35, A[8] - A[7] - 1.6)], 8: [('c_end', 0, 5.2)]}
SFX = [('meadow.day', 0, 0, .16, 40), ('whoosh', 0, 0, .35), ('imp.splat', 0, .5, .4), ('whoosh', 1, A[1], .3), ('paper.rustle', 0, A[1] + .45, .7), ('paper.rustle', 1, A[1] + .85, .7), ('paper.rustle', 0, A[1] + 1.4, .5),
       ('whoosh', 2, A[2], .4), ('paper.rustle', 1, A[2] + .15, .6), ('eraser.rub', 0, A[3] + .02, .8, .8), ('imp.bonk', 0, W(4, 2), .3), ('pencil.write', 0, A[5] + .25, .7, .7), ('eraser.rub', 1, A[5] + 1.4, .7, 1.6)]
if PART1:
    SFX += [('pencil.write', 0, A[6] + .1, .7, 1.7), ('imp.splat', 0, A[7] + .45, .3), ('imp.splat', 0, A[7] + 1.0, .3), ('meadow.day', 0, A[8], .16, 6), ('imp.splat', 0, A[8] + .4, .4), ('imp.bonk', 0, A[8] + .42, .25)]

else:
    SFX += [('pencil.write', 0, A[6], .6, .5), ('pop', 0, A[6] + .2, .4), ('whoosh', 0, A[6] + .9, .2), ('imp.splat', 0, A[7] + .45, .35), ('imp.splat', 1, A[7] + 1.2, .3), ('imp.splat', 0, A[7] + 1.9, .3), ('whoosh', 1, A[8], .3),
            ('whoosh', 0, A[9] + .1, .4), ('imp.wood', 0, A[9] + .35, .6), ('imp.wood', 1, A[9] + 1.1, .6), ('whoosh', 1, A[10] + .1, .4), ('imp.splat', 0, A[10] + .35, .4), ('imp.splat', 1, A[10] + 1.0, .4),
            ('click', 0, A[11], .5), ('meadow.day', 0, A[12], .16, 6), ('imp.splat', 0, A[12] + .35, .4), ('imp.bonk', 0, A[12] + .37, .25)]

# Whose idea it was: their name on Instagram, while the idea is on screen (the user's wish: credit everyone whose idea is in the game).
WHO = {3: ('@notapoptart_bleh', 'under'), 6: ('@notapoptart_bleh', 'under'), 8: ('@9_11_khadus', ''), 9: ('@bjorn_669', ''), 10: ('@bubbafloyd568', '')}
if not PART1: CAPS += [(f'idea by *{who}*', max(T0[i], A[i] + .1), A[i + 1] - .04, f'tag {at}') for i, (who, at) in WHO.items()]
OUT = {'cta_before': '<p class="was">already out. <b>no steam wishlist</b></p>', 'cta_after': '<p class="shop"><b>Fan Made</b> is in the store</p>'}

# (the torn paper edge, for paper.css)
SVG = ('</style><svg width="0" height="0" style="position:absolute"><filter id="torn" color-interpolation-filters="sRGB" x="-5%" y="-10%" width="110%" height="120%"><feTurbulence type="fractalNoise" '
       'baseFrequency=".035 .05" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="17" xChannelSelector="R" yChannelSelector="G"/></filter></svg><style>')

if __name__ == '__main__':
    clean = 'clean' in sys.argv
    last = max([int(a[5:]) for a in sys.argv if a.startswith('upto=')] or [LAST])
    cuts = [c for i in range(last + 1) for c in CUTS[i]]
    end = sum(c[2] for c in cuts)
    compose.CSS = (HERE / 'paper.css').read_text() + '.cap.floor{top:1385px}.cta.low{top:1010px}' + SVG
    if clean: compose.overlays = lambda reel, total, tmp: []
    reel = {**({} if PART1 else OUT), 'cta': '' if PART1 else 'low', 'cuts': cuts, 'voice': (VOICE, LEAD), 'cta_at': T1[LAST] + .1 if last == LAST else end + 9, 'bright': True, 'captions': [c for c in CAPS if c[1] < end], 'sfx': [x for x in SFX if x[2] < end]}
    if len(cuts) and last < LAST:  # (a draft stops the voice too)
        import soundfile
        v, sr = soundfile.read(HERE / 'voice/fan_made.wav'); v = v[:int((end - LEAD) * sr)]
        compose._pcm[HERE / 'voice/fan_made.wav'] = __import__('numpy').repeat(v.astype('float32')[:, None], 2, 1)
    if not clean and last == LAST:
        re_ = lambda w: w.replace('*', '')
        (HERE / f"fan_made{'_part1' if PART1 else ''}_timings.json").write_text(json.dumps({'length': round(end, 2), 'text': [{'text': re_(w), 'from': round(a, 2), 'to': round(b, 2)} for w, a, b, _ in CAPS] + [{'text': 'search up ruledout.online', 'from': round(reel['cta_at'], 2), 'to': round(end, 2)}], 'cuts': [round(sum(c[2] for c in cuts[:i]), 2) for i in range(len(cuts))]}, indent=1))
    compose.build('fan_made' + ('_part1' if PART1 else '') + ('_clean' if clean else '') + (f'_draft' if last < LAST else ''), reel)
