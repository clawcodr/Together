"""Writes text.json: the words for each text-free reel, start and end in seconds. `accent` marks the words that stood out in the first cut."""
import json
from pathlib import Path
N = ['Recess AR', 'Report Card Magnum', 'Spelling Bee Marksman', 'Dust Devil', 'Hole Punch LMG']
S = [0, 2.6, 4.5, 7.0, 8.533, 11.2]
t = lambda text, a, b, accent='', note='': {k: v for k, v in dict(text=text, start=round(a, 3), end=round(b, 3), accent=accent, note=note).items() if v != ''}
END = lambda a, b: t('search up\nruledout.online', a, b, 'ruledout.online', 'ending; the address types itself out in the first 0.45 s')
G2 = [t('which reload\nis the cleanest?', 0, 2.6, 'cleanest?', 'hook, above the number')]
for i, n in enumerate(N):
    G2.append(t(str(i + 1), S[i], S[i + 1], str(i + 1), 'big number, upper left, pops on the cut'))
    if i == 1:
        G2 += [t(n, 2.6, 3.5, '', 'gun name under the number; hidden 3.5 to 4.2 while the hand passes'), t(n, 4.2, 4.5)]
    else: G2.append(t(n, S[i], S[i + 1], '', 'gun name under the number'))
G2 += [t(str(i + 1), 11.2 + i * .2667, 11.2 + (i + 1) * .2667, str(i + 1), 'recap: huge number, one per shot') for i in range(5)]
G2 += [t('comment\nthe number', 11.2, 12.533, 'number', 'lower middle'), END(12.533, 14.167)]
G3 = []
for a, f, b in [(0, 1.488, 3.238), (4.688, 5.488, 6.288), (7.788, 8.288, 8.888)]:
    G3 += [t('common:', a, f, '', 'hand-drawn look, top'), t('legendary:', f, b, 'legendary:', 'lands with the picture change and the hit; pops in over 2 frames')]
G3.append(END(10.35, 12.1))
G1 = [t('every single part\nof this gun was\nmodeled', 0, 2.35, 'every single part', 'hook, top'), t('and it actually loads', 5.6, 8.1, 'actually loads', 'top'),
      t('for a game about', 8.25, 8.95, '', 'top'), t('for a game about\nstick figures', 8.95, 10.6, 'stick figures', 'second line joins the first'), END(10.6, 12.2)]
out = {'G3_common_vs_legendary': {'length': 12.1, 'text': G3}, 'G1_every_part': {'length': 12.2, 'text': G1}, 'G2_rate_the_reloads': {'length': 14.167, 'text': G2},
       'notes': '1080x1920, 30 fps. Keep words inside: 220 px from the top, 420 px from the bottom, 120 px from the right.'}
(Path(__file__).parent / 'text.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
