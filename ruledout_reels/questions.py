"""Ten reels built on "a great hook makes you ask a question": the question is on screen from the first frame, the answer only comes at the end.
   Damage totals, erased counts, the soldier count and the winner are read from the running game during the shot. These are staged tests, not matches:
   powers are cast without cooldowns, and the six fighters in Q01 start on 60 health and can't heal (a match gives 130 plus a shield). python3 questions.py [ids]"""
import sys
P = '👇'
QUESTIONS = {
    'Q01_only_one_survives': {
        # out at 7.9 (3), 14.7 (4), 15.67 (1), 16.1 (2), 20.93 (5): number 6 is left. Quiet stretches are cut out.
        'cuts': [('l_pick', 0.1, 2.1, {'speed': 1.2, 'zoom': (1.0, 1.0)}), ('l_pick', 5.2, 2.8, {'speed': 1.2, 'zoom': (1.0, 1.08)}), ('l_pick', 12.9, 3.0, {'speed': 1.1, 'zoom': (1.0, 1.08)}),
                 ('l_pick', 16.2, 2.5, {'speed': 1.5, 'zoom': (1.0, 1.08)}), ('l_pick', 20.0, 4.2, {'speed': .8, 'zoom': (1.0, 1.05)})], 'cta': 'end',
        'captions': [('Only *ONE* survives.\nPick a number 👇', 0, 7.8, 'q'), ('FINAL TWO 😳', 7.9, 11.5, 'q'), ('*6* WINS 👑', 11.6, 12.8, 'q')],
        'music': [('faceless_siege', 0, 24, 14.6, .4)],
        'bursts': [('gun.m4', .5, 11.4, .19, .22)], 'sfx': [('imp.bonk', 0, 4.35, .9), ('imp.bonk', 0, 6.54, .9), ('imp.bonk', 0, 7.42, .9), ('imp.bonk', 0, 7.81, .9), ('riser', 1, 9.7, .7), ('imp.bonk', 0, 11.56, 1.1), ('crowd.roar', 0, 11.6, .5, 2.4)]},
    'Q02_how_did_you_get_a_dragon': {
        'cuts': [('s_ground', 0.2, 2.75, {'speed': .8}), ('s_ride', 0.0, 11.4, {'speed': .95})], 'voice': ('interview', .1), 'cta': 'hi', 'cta_at': 8.9, 'bright': True,
        'captions': [('How did he get a *DRAGON*?', 0, 8.8, 'q'), ('Excuse me sir! Sir!', 0, 1.25, 'sub'), ('How did you get a dragon?', 1.25, 2.7, 'sub'), ('*What?*', 2.75, 3.6, 'sub'), ('How did you get the dragon?', 3.65, 5.2, 'sub'),
                     ('*Everybody asks me that.*', 5.4, 7.4, 'sub'), ("So how'd you do it?", 7.5, 8.7, 'sub'), ("That's it?", 11.9, 12.7, 'sub'), ("*That's it.*", 12.8, 14.2, 'sub')],
        'sfx': [('roar.dragon', 0, 2.8, .25), ('fire.whoosh', 0, 5.6, .35), ('fire.whoosh', 1, 6.4, .3), ('exp.boom', 3, 7.2, .25), ('fire.whoosh', 2, 11.0, .2)]},
    'Q03_whats_behind_him': {
        'cuts': [('l_behind', 0.0, 8.0), ('l_behind', 8.0, 1.3), ('l_behind', 9.3, 1.25, {'speed': 2.0}), ('l_behind', 11.8, 2.9, {'speed': .62, 'shake': 16})], 'cta': 'end',
        'captions': [('He has *NO IDEA*\nwhat’s behind him 😳', 0, 7.9, 'q'), ('he knew. 💀', 8.1, 10.5, 'q')],
        'music': [('faceless_fall', 0, 0, 8.0, .35)],
        'sfx': [('heartbeat', 0, 1.2, .5), ('imp.stomp', 0, 1.4, .3), ('imp.stomp', 0, 2.9, .4), ('imp.splat', 1, 4.7, .7), ('imp.stomp', 0, 4.4, .5), ('imp.stomp', 0, 5.9, .6), ('imp.stomp', 0, 7.2, .7), ('spell.cast', 0, 8.0, .9), ('drone', 0, 8.3, .8), ('riser', 1, 8.8, .6), ('exp.nuke', 1, 10.87, 1.1), ('exp.shock', 0, 10.9, .8)]},
    'Q04_how_many_soldiers': {
        'cuts': [('l_zoom', 2.5, 9.4, {'speed': 1.0}), ('l_zoom', 11.6, 1.8, {'speed': .15, 'zoom': (1.0, 1.05)})], 'cta': 'end',
        'captions': [('How many soldiers are\non this *battlefield*?', 0, 7.2, 'q'), ('*2,801*', 7.3, 9.3, 'a'), ('in a browser tab 💀', 7.3, 9.3, 'q')],
        'music': [('faceless_siege', 0, 24, 11.2, .7)],
        'sfx': [('riser', 0, 5.4, .7), ('imp.quake', 1, 7.3, 1.0), ('warcry', 0, 7.4, .9), ('warcry', 2, 1.0, .4)]},
    'Q05_eight_powers_at_once': {
        'cuts': [('l_every', 0.2, 7.7), ('l_every', 7.8, 1.6, {'speed': .1})], 'cta': 'end',
        'captions': [('What if he uses\n*8 POWERS* at once?', 0, 1.8, 'q')],
        'sfx': [('riser', 0, .3, .8), ('spell.cast', 0, 1.8, .9), ('spell.cast', 0, 2.1, .8), ('roar.dragon', 0, 2.5, .9), ('exp.whistle', 0, 2.4, .7), ('exp.boom', 1, 3.3, .9), ('exp.nuke', 1, 3.9, 1.1), ('exp.boom', 3, 4.5, .9), ('exp.shock', 0, 5.0, .9), ('exp.nuke', 0, 5.6, 1.0), ('exp.debris', 0, 6.2, .8), ('imp.splat', 1, 6.4, .7)]},
    'Q06_which_hits_hardest': {
        'cuts': [('l_r2', 0.4, 2.4, {'speed': 1.25}), ('l_r5', 0.5, 2.5, {'speed': 1.52}), ('l_r3', 1.2, 2.5, {'speed': 1.5}), ('l_r1', 0.5, 2.4, {'speed': 1.45}), ('l_r4', 0.2, 4.2)], 'cta': 'end',
        'captions': [('Which hits *HARDEST*?', 0, 11.3, 'q'), ('1. Dragon', 0, 2.4, 'sub'), ('2. Blades', 2.4, 4.9, 'sub'), ('3. Eclipse', 4.9, 7.4, 'sub'), ('4. Meteor', 7.4, 9.8, 'sub'), ('5. *Nuke* ☢️', 9.8, 12.2, 'sub')],
        'sfx': [('roar.dragon', 0, .3, .8), ('imp.quake', 1, 1.5, .8), ('spell.cast', 0, 2.5, .9), ('exp.shock', 0, 3.4, .8), ('drone', 0, 5.0, .8), ('exp.shock', 0, 6.9, .9), ('exp.whistle', 0, 7.5, .8), ('exp.boom', 3, 8.8, 1.0), ('riser', 0, 9.8, .7), ('exp.nuke', 1, 11.3, 1.1)]},
    'Q07_one_meteor': {
        'cuts': [('l_mets', 0.4, 4.1), ('l_mets', 4.5, 3.3, {'shake': 16}), ('l_mets', 7.8, 1.6, {'speed': .1})], 'cta': 'end', 'cta_at': 7.2,
        'captions': [('How many can *ONE*\nmeteor erase?', 0, 2.9, 'a'), ('*ZERO?!* 💀', 3.05, 4.3, 'a'), ('so he threw\n*another*', 4.3, 5.5, 'a'), ('only *17*?!\nbuilt different 😭', 5.75, 7.15, 'a')],
        'sfx': [('exp.whistle', 0, 1.3, .8), ('exp.boom', 3, 2.9, 1.0), ('slidewhistle', 1, 3.2, .5), ('exp.whistle', 0, 4.1, .9), ('exp.nuke', 1, 5.53, 1.1), ('exp.debris', 0, 6.0, .8)]},
    'Q08_how_big_can_he_blow_it': {
        'cuts': [('g_wish', 0.75, 3.9, {'speed': .72, 'zoom': (1.0, 1.0)}), ('g_wish', 3.56, 3.5, {'speed': .8})], 'cta': 'end',
        'captions': [('How *BIG*\ncan he blow it?', 0, 4.41, 'a'), ('*too big.*', 4.41, 5.6, 'a')],
        'sfx': [('riser', 1, 1.2, .5), ('riser', 0, 2.2, .6), ('slidewhistle', 1, 1.0, .5), ('imp.splat', 1, 4.41, 1.1), ('imp.bonk', 0, 4.43, .5)]},
    'Q09_one_shot': {
        'cuts': [('f_tank', 0.35, 4.6, {'speed': .39, 'zoom': (1.0, 1.18)}), ('f_tank', 2.15, 5.0, {'speed': .8, 'shake': 26})], 'cta': 'end',
        'captions': [('He gets *ONE* shot.\nDoes he hit?', 0, 4.6, 'q'), ('DIRECT HIT 🎯', 5.3, 7.7, 'q')],
        'music': [('faceless_fall', 0, 0, 4.5, .4), ('faceless_titan', 4.6, 18, 5.0, .7)],
        'sfx': [('heartbeat', 0, .2, 1.0), ('heartbeat', 0, 1.6, 1.0), ('heartbeat', 0, 3.0, 1.0), ('riser', 1, 3.0, .7), ('gun.tank', 0, 4.55, 1.2), ('exp.shock', 0, 4.8, 1.0), ('eraser.rub', 0, 5.3, .8, 1.8), ('harp.gliss', 0, 6.2, .5)]},
    'Q10_can_they_reach_it': {
        'cuts': [('f_piles', 1.13, 3.3, {'speed': .9}), ('f_piles', 4.1, 5.6, {'speed': .85, 'shake': 12})], 'cta': 'end',
        'captions': [('Can they reach\nthe *helicopter*?', 0, 3.3, 'q'), ('yes. yes they can. 💀', 3.5, 7.0, 'q')],
        'music': [('faceless_siege', 0, 24, 8.9, .65)],
        'sfx': [('warcry', 0, .3, .5), ('riser', 1, 1.5, .7), ('exp.boom', 2, 3.3, 1.0), ('exp.debris', 0, 3.8, .8), ('exp.boom', 5, 6.1, 1.0), ('exp.debris', 0, 6.5, .7)], 'bursts': [('gun.m4', .4, 3.2, .1, .2)]},
}
if __name__ == '__main__':
    import compose
    for r in sys.argv[1:] or QUESTIONS: compose.build(r, QUESTIONS[r])
