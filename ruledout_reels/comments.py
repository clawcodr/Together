"""The "adding weird things to our game based on your comments" reel, read by Chatterbox (chatterbox_voice.py writes the takes;
   voice/comments.wav is the picked ones joined).      python3 comments.py"""
import compose
from pathlib import Path

# One caption at a time on the word it is said: (words, start). *red*, _blue_; the last value is the end.
SAID = [
    ('adding', 0), ('', .15), ('things', .38), ('to our game', .66), ('based on', 1.18), ('your *comments*', 1.64), ('', 2.5),
    ('except', 2.58), ("we don't", 3.1), ('have any', 3.38), ('*comments* yet', 3.56), ('', 4.2),
    ('so', 4.33), ('we just', 4.78), ('made', 5.03), ('one up', 5.2), ('', 5.7),
    ("we're adding", 5.82), ('*realistic*', 6.28), ('*guns*', 6.82), ('', 7.7),
    ('which sounds', 7.86), ('*stupid*', 8.18), ('because', 8.58), ('in this game', 9.0), ("you're a", 9.86), ('_stick figure_', 10.1), ('on _notebook paper_', 10.6), ('', 11.6),
    ('you draw a', 11.72), ('_wall_', 12.18), ('to hide', 12.38), ('behind', 12.7), ('and everybody', 13.38), ('else has an', 13.84), ('*eraser*', 14.46), ('', 15.1),
    ('i mean...', 15.21), ('it kind of', 15.76), ('*fits*', 16.17), ('', 16.8),
    ('and yeah', 16.96), ('every part', 17.8), ('actually', 18.02), ('*moves*', 18.34), ('', 18.86),
    ('drop your', 19.0), ('_weirdest_', 19.32), ('ideas below', 19.62), ('because', 20.18), ("we're running", 20.5), ('*out*', 20.94), ('', 21.5),
]
ON_CRATE = lambda t: 2.5 < t < 4.3 or t > 18.9  # (under the word on the crate)
CAPS = [(w, t, SAID[i + 1][1], 'say under' if ON_CRATE(t) else 'say') for i, (w, t) in enumerate(SAID[:-1]) if w] + [('weird', .13, .42, 'say huge')]
LAST = 21.45
REEL = {
    'cuts': [('n_c_kid', 0, 2.54), ('n_c_crate', 0, 1.76), ('n_c_card', 0, 1.46), ('n_model', 0, 2.04, {'speed': 1.176}), ('n_c_face', 0, 1.2), ('n_c_wide', 0, 2.66),
             ('w_wall', 0, 1.7), ('w_wall', 1.95, 1.76), ('n_f_fire_m4', .43, 1.76), ('n_f_rel_ak47', .1, .92, {'speed': 1.35}), ('n_f_rel_mg', .1, 1.16, {'speed': 1.3}), ('n_c_end', 0, 4.3)],
    'voice': ('comments', 0), 'cta': 'end', 'cta_at': LAST, 'bright': True, 'flash': (.13, .34), 'captions': CAPS,
    'sfx': [('meadow.day', 0, 0, .18, 23), ('imp.splat', 0, .13, .5), ('whoosh', 0, 2.5, .5), ('paper.rustle', 0, 2.75, .6), ('paper.rustle', 1, 4.28, .7), ('whoosh', 1, 5.7, .5), ('whoosh', 2, 6.74, .5), ('gun.cock', 0, 6.82, .8),
            ('imp.bonk', 0, 8.18, .35), ('whoosh', 3, 8.96, .35), ('pencil.write', 0, 12.0, .8, 1.1), ('eraser.rub', 0, 13.45, .8, .85), ('eraser.rub', 1, 14.35, .8, .8),
            ('gun.cock', 1, 17.0, .7), ('gun.cock', 2, 17.55, .7), ('gun.bolt', 0, 18.0, .7), ('gun.cock', 0, 18.7, .6), ('pencil.write', 1, LAST, .5, .5)],
    'bursts': [('gun.m4', 15.2, 16.75, .09, .3)],
}
CSS = f"""@font-face{{font-family:Bangers;src:url({(Path(__file__).parent / 'fonts/bangers.woff2').resolve().as_uri()})}}
.cap.say{{top:1190px;font:italic 400 118px/1 Bangers;letter-spacing:1px;text-transform:uppercase}}
.cap.say span{{display:inline-block;-webkit-text-stroke:20px #000;transform:skewX(-5deg);text-shadow:0 9px 0 #000}}
.cap.say b{{font-weight:400;color:#ff4a2b}} .cap.say i{{color:#39a7ff}}
.cap.say.under{{top:1390px}}
.cap.huge{{top:850px;font-size:380px}} .cap.huge span{{color:#39a7ff;-webkit-text-stroke:52px #000;transform:rotate(-5deg) skewX(-6deg);text-shadow:0 22px 0 #000}}"""

if __name__ == '__main__':
    compose.CSS += CSS
    g = [x[0] for x in REEL['sfx'] if x[0] not in compose.GROUP]
    if g: print('no such sound:', g, [k for k in compose.GROUP if any(w in k for w in ('belt', 'gun.', 'mag', 'reload'))])
    REEL['sfx'] = [x for x in REEL['sfx'] if x[0] in compose.GROUP]
    compose.build('C1_based_on_your_comments', REEL)
