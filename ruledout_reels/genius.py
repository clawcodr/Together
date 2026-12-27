"""Dumb, or genius? One ability of the game per reel, about ten seconds each. Same voice and look as fan_made.py.
   python3 genius.py <ability> [clean]"""
import json, sys
import compose
from pathlib import Path
from fan_made import SVG

HERE = Path(__file__).parent
L = .25
# Words on the picture: [how many spoken words, text]. The spoken words are counted here, not by the listener program.
TEXT = {
    'nuke': [['you drop a giant', '*moldy cheese*', 'on people'], ['and everybody', 'has to *leave*']],
    'skeletons': [['you call', 'ten *tiny skeletons*'], ['and they all brought', '*butter knives*']],
    'freeze': [['you drink', 'a *slushie*'], ['and everybody else', 'gets the *brain freeze*']],
    'drums': [['you start', 'a *drum solo*'], ["and it's *so bad*", 'it *hurts people*']],
    'suitcase': [['you drop your', '*suitcase*', 'in the middle', 'of a *fight*'], ['and it spits *slime*', 'at everybody']],
    'saucer': [['you point', 'at *somebody*'], ['and a *flying saucer*', 'comes to *get them*']],
    'erasedraw': [['you *erase*', 'yourself'], ['and then you', '*draw yourself*', 'somewhere else']],
    'clones': [['you draw *five more*', 'of yourself'], ["and they're all", '*worse than you*']],
    'messy': [['you run *so fast*', 'you leave', 'a *rainbow*'], ['and the rainbow', 'is *on fire*']],
    'thunderstep': [['you turn into', '*lightning*', 'and *zap*', 'five people'], ["and then you're", 'right back', '*where you started*']],
    'shockwave': [['you jump up', 'in the *air*'], ['and when you *land*', 'everybody', 'goes *flying*']],
    'starfall': [['you *throw a rock*', 'at somebody'], ['but the rock', 'is from *space*']],
    'eventeye': [['you open', 'a *giant eye*', 'in the sky'], ['and everybody', 'it *looks at*', 'starts *floating*']],
    'stillworld': [['you put everybody', 'in *slow motion*'], ['except *you*', "you're *fine*"]],
}
FILE = {'nuke': 'P1_cheese', 'skeletons': 'P2_skeletons', 'freeze': 'P3_slushie', 'drums': 'P4_drum_solo', 'suitcase': 'P5_suitcase', 'saucer': 'P6_saucer', 'erasedraw': 'P7_erase_yourself', 'clones': 'P8_worse_copies',
        'messy': 'P9_rainbow_fire', 'thunderstep': 'P10_lightning', 'shockwave': 'P11_big_jump',
        'starfall': 'P12_space_rock', 'eventeye': 'P13_eye_in_the_sky', 'stillworld': 'P14_slow_motion'}
SFX = {
    'nuke': [('whoosh', 0, .5, .4), ('exp.whistle', 0, .7, .3), ('exp.nuke', 0, 2.1, .8), ('exp.rumble', 0, 2.6, .3)],
    'skeletons': [('whoosh', 0, .4, .4), ('imp.stone', 0, .6, .4)] + [('imp.stab', i, 1.9 + .42 * i, .3) for i in range(8)],
    'freeze': [('whoosh', 0, .4, .3), ('ice.crack', 0, 1.5, .7), ('exp.shock', 0, 1.5, .4), ('ice.crack', 1, 3.2, .6)],
    'drums': [('drum.roll', 0, .6, .6, 1.0)] + [('drum.war' if i % 2 else 'drum.snare', 0, .9 + .38 * i, .5) for i in range(8)],
    'suitcase': [('imp.wood', 0, .55, .6)] + [('imp.splat', 0, 1.6 + .55 * i, .3) for i in range(9)],
    'saucer': [('whoosh', 0, .5, .4), ('riser', 4, .7, .2)] + [('exp.shock', 0, 2.1 + .5 * i, .3) for i in range(4)],
    'erasedraw': [('eraser.rub', 0, .3, .8, .6), ('whoosh', 1, .85, .4), ('pencil.write', 0, 1.1, .8, .8)],
    'clones': [('pencil.write', 0, .4, .8, 1.0), ('pop', 0, 1.2, .4), ('pop', 0, 1.4, .4), ('pop', 0, 1.6, .4)],
    'messy': [('whoosh', 0, .5, .5), ('exp.shock', 0, .5, .3)] + [('whoosh', i % 3, 1.5 + 1.1 * i, .25) for i in range(4)],
    'thunderstep': [('riser', 4, 1.6, .3)] + [('exp.shock', 0, 2.3 + .24 * i, .4) for i in range(5)] + [('exp.nuke', 0, 3.55, .5)],
    'shockwave': [('whoosh', 0, .5, .5), ('riser', 4, .9, .25), ('exp.nuke', 0, 2.77, .8), ('exp.shock', 0, 2.77, .5), ('exp.rumble', 0, 3.0, .35), ('slidewhistle', 0, 2.95, .25)],
    'starfall': [('fire.whoosh', 0, .8, .5), ('riser', 4, 1.2, .3), ('exp.whistle', 0, 2.2, .35), ('exp.nuke', 0, 3.55, .9), ('imp.stone_crash', 0, 3.6, .5), ('exp.rumble', 0, 3.9, .4)],
    'eventeye': [('whoosh', 0, .8, .4), ('riser', 4, 1.0, .35), ('exp.shock', 0, 1.8, .5), ('exp.rumble', 0, 2.1, .45), ('spell.sparkle', 0, 2.8, .3), ('exp.shock', 0, 4.55, .5)],
    'stillworld': [('whoosh', 0, .9, .4), ('exp.shock', 0, 1.7, .4), ('tick.clock', 0, 1.8, .6, 2.4), ('exp.shock', 0, 4.2, .5)],
}

if __name__ == '__main__':
    k, clean = sys.argv[1], 'clean' in sys.argv
    S = json.loads((HERE / f'voice/genius_{k}.json').read_text())
    caps = []
    for strips, line in zip(TEXT[k] + [['*dumb*', 'or *genius*?']], S):
        w, n = line['words'], [len(x.split()) for x in strips]
        assert sum(n) == len(w), (k, strips, w)
        at = [max(line['t0'], w[sum(n[:i])][1] - .03) + L for i in range(len(n))] + [line['t1'] + .15 + L]
        caps += [(x, at[i], at[i + 1], 'alt' if i % 2 else '') for i, x in enumerate(strips)]
    turn, cta = S[2]['t0'] + L - .05, S[2]['t1'] + L + .25
    total = round((S[2]['t1'] + .25 + 2.1) * 30) / 30
    sfx = [x for x in SFX[k] if x[0] in compose.GROUP] + [('whoosh', 2, turn, .3), ('imp.bonk', 0, turn + .55, .2)]
    lost = {x[0] for x in SFX[k]} - set(compose.GROUP)
    if lost: print('no such sound:', lost)
    compose.CSS = (HERE / 'paper.css').read_text() + SVG
    if clean: compose.overlays = lambda reel, t, tmp: []
    name = FILE[k]
    if not clean:
        (HERE / 'timings').mkdir(exist_ok=True)
        (HERE / f'timings/{name}.json').write_text(json.dumps({'length': round(total, 2), 'text': [{'text': x.replace('*', ''), 'from': round(a, 2), 'to': round(b, 2)} for x, a, b, _ in caps] + [{'text': 'search up ruledout.online', 'from': round(cta, 2), 'to': round(total, 2)}]}, indent=1))
    compose.build(name + ('_clean' if clean else ''), {'cuts': [(f'c_p_{k}', 0, total)], 'voice': (f'genius_{k}', L), 'cta_at': cta, 'bright': True, 'captions': caps, 'sfx': sfx})
