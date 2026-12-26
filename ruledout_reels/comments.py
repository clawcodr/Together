"""The "adding weird things to our game based on your comments" reel, read by Qwen3-TTS's own "Aiden" voice
   (voice/comments.wav, word times in voice/comments.json; chatterbox_voice.py is the first voice, not used any more).      python3 comments.py"""
import json
import compose
from pathlib import Path

# Captions, line by line: how many spoken words each one covers, and the words. *red*, _blue_. Times come from voice/comments.json.
LINES = [
    [(1, 'adding'), (1, 'WEIRD'), (1, 'things'), (3, 'to our game'), (2, 'based on'), (2, 'your *comments*')],
    [(1, 'except'), (2, "we don't"), (2, 'have any'), (2, '*comments* yet')],
    [(1, 'so'), (2, 'we just'), (1, 'made'), (2, 'one up')],
    [(2, "we're adding"), (1, '*realistic*'), (1, '*guns*')],
    [(2, 'which sounds'), (1, '*stupid*'), (1, 'because'), (3, 'in this game'), (2, "you're a"), (2, '_stick figure_'), (3, 'on _notebook paper_')],
    [(3, 'you draw a'), (1, '_wall_'), (2, 'to hide'), (1, 'behind'), (2, 'and everybody'), (3, 'else has an'), (1, '*eraser*')],
    [(2, 'i mean...'), (3, 'it kind of'), (1, '*fits*')],
    [(2, 'and yeah'), (2, 'every part'), (1, 'actually'), (1, '*moves*')],
    [(2, 'drop your'), (1, '_weirdest_'), (2, 'ideas below'), (1, 'because'), (2, "we're running"), (1, '*out*')],
]
SPOKEN = json.loads((Path(__file__).parent / 'voice/comments.json').read_text())
CAPS, AT = [], {}
for spec, line in zip(LINES, SPOKEN):
    k, starts = 0, []
    for n, text in spec:
        starts.append((max(line['t0'], line['words'][k][1] - .03), text)); k += n
    assert k == len(line['words']), (text, k, line['words'])
    for i, (t, text) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else line['t1']
        AT[(line['line'], text.strip('*_').lower())] = t
        where = 'huge' if text == 'WEIRD' else 'under' if line['line'] in (1, 2, 8) else ''  # (under the word on the crate, under the card)
        CAPS.append((text.lower(), t, end, f'say {where}'))
END = SPOKEN[-1]['t1']
A = lambda i: round((SPOKEN[i]['t0'] - .03) * 30) / 30 if i else 0  # (cuts land on whole frames)
f = lambda t: round(t * 30) / 30
W0, STICK, ERASE, MOVES = AT[(0, 'weird')], f(AT[(4, 'in this game')]), f(AT[(5, 'and everybody')]), f(AT[(7, 'every part')])
REVEAL = A(3) + (f(AT[(3, 'guns')]) - A(3))
SP = .85 / (REVEAL - A(3))  # (the finished gun appears 1.25 s into its clip; it starts at .4)
CUTS = [('n_c_kid', 0, A(1)), ('n_c_crate', 0, A(2) - A(1)), ('n_c_card', 0, A(3) - A(2)), ('n_model', .4, A(4) - A(3), {'speed': SP}), ('n_c_face', 0, STICK - A(4)), ('n_c_wide', 0, A(5) - STICK, {'speed': .85}),
        ('w_wall', 0, ERASE - A(5)), ('w_wall', 1.95, A(6) - ERASE), ('n_f_fire_m4', 1.0, A(7) - A(6)), ('n_f_rel_ak47', .1, MOVES - A(7), {'speed': 1.5}), ('n_f_rel_mg', .1, A(8) - MOVES, {'speed': 1.15}), ('n_c_end', 0, f(END + 1.7) - A(8), {'speed': .84})]
REEL = {
    'cuts': CUTS, 'voice': ('comments', 0), 'cta': 'end', 'cta_at': END, 'bright': True, 'flash': (W0, AT[(0, 'things')] - .05), 'captions': CAPS,
    'sfx': [('meadow.day', 0, 0, .18, 24), ('imp.splat', 0, W0, .5), ('whoosh', 0, A(1), .5), ('paper.rustle', 0, A(1) + .25, .6), ('paper.rustle', 1, A(2), .7), ('whoosh', 1, A(3), .5), ('whoosh', 2, REVEAL - .08, .5), ('gun.cock', 0, REVEAL, .8),
            ('imp.bonk', 0, AT[(4, 'stupid')], .35), ('whoosh', 3, STICK, .35), ('pencil.write', 0, A(5) + .3, .8, 1.0), ('eraser.rub', 0, ERASE, .8, .8), ('eraser.rub', 1, ERASE + .8, .8, .65),
            ('gun.cock', 1, A(7) + .1, .7), ('gun.cock', 2, MOVES - .15, .7), ('gun.bolt', 0, MOVES + .2, .7), ('gun.cock', 0, A(8) - .25, .6), ('pencil.write', 1, END, .5, .5)],
    'bursts': [('gun.m4', A(6) + .05, A(7) - .1, .09, .3)],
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
