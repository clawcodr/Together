"""The five edits. cuts: (clip, in, length on screen, options) · captions: (text, from, to, class) · *word* = yellow.
sfx: (group, take, at, gain[, cut to length]) · bursts: (gun group, from, to, every, gain) · music: (track, at, offset, length, gain)."""

REELS = {
    # Hook: "They just won't stop coming..." (60M views)
    '1_wont_stop_coming': {
        'cuts': [('f_swarm', 3.7, 2.8), ('f_piles', 1.0, 3.0, {'speed': 1.27, 'zoom': (1.0, 1.12), 'cy': .2}), ('f_piles', 4.8, 2.4), ('f_giants', 3.6, 2.6, {'zoom': (1.5, 2.1), 'cy': .52}), ('f_taken', 2.6, 3.0, {'shake': 14})],
        'captions': [("They just won't\nstop coming...", 0, 2.8, 'box'), ('wait. they can *CLIMB*?', 2.9, 5.8), ('WHO LET THEM CLIMB', 5.9, 8.2), ('ok we can handle a big one', 8.3, 10.8), ('NOT THAT BIG 💀', 10.9, 12.0, 'big')],
        'music': [('faceless_tide', 0, 20, 13.8, .55)],
        'bursts': [('gun.lmg', 0, 2.8, .055, .5), ('gun.lmg', 5.8, 10.6, .055, .45)],
        'sfx': [('rotor', 0, 0, .22, 10.8), ('zombie', 2, .5, .4), ('riser', 1, 2.8, .5), ('exp.boom', 1, 5.8, .9), ('zombie', 5, 3.2, .5), ('gun.launcher', 0, 6.4, .5), ('exp.grenade', 1, 7.0, .7), ('imp.stomp', 0, 8.4, .9), ('imp.stomp', 2, 9.4, .9), ('imp.quake', 0, 10.8, .9), ('roar.big', 0, 10.9, 1.1), ('gong', 0, 12.0, .3)],
    },
    # Hook: "This Isn't Real, It's Unreal Engine 5" (5M views), turned round
    '2_browser_tab': {
        'cuts': [('s_ground', 0.2, 2.0), ('b_ram', 6.2, 1.5), ('k_merge', 2.2, 1.5), ('s_ground', 2.7, 1.6, {'shake': 12}), ('t_charge', 7.3, 1.5), ('h_giant', 1.0, 1.5), ('k_titan', 2.1, 1.4), ('s_ride', 2.6, 2.8)],
        'captions': [("This isn't Unreal Engine 5,\nit's a browser tab 💀", 0, 3.5, 'box'), ('no download', 5.0, 6.6), ('no install', 6.6, 8.1), ('just a *link*', 8.1, 9.6), ('and you can RIDE THE DRAGON', 11.0, 12.0)],
        'music': [('faceless_siege', 0, 24, 13.8, .7)],
        'sfx': [('roar.dragon', 0, .3, .9), ('whoosh', 0, 1.9, .5), ('thunder.crack', 0, 2.0, .8), ('water.splash', 2, 2.7, .5), ('flyby.jet', 0, 3.3, .8), ('fire.whoosh', 0, 5.0, 1.0), ('warcry', 0, 6.5, .8), ('clash.swords', 0, 7.2, .7), ('roar.big', 1, 8.1, .9), ('imp.stomp', 1, 8.6, .8), ('exp.boom', 2, 9.6, .5), ('flyby.jet', 1, 9.4, .5), ('roar.dragon', 1, 11.0, .9), ('fire.whoosh', 2, 11.9, .7)],
    },
    # Hook, word for word: "No one's gonna believe you" 😂 (15M views)
    '3_no_ones_gonna_believe_you': {
        'cuts': [('f_run', 1.6, 2.6, {'shake': 10}), ('f_taken', 1.3, 3.0), ('f_stand', 2.7, 2.4, {'shake': 8}), ('f_run', 4.0, 1.8), ('f_tank', 1.2, 3.9)],
        'captions': [('“No one’s gonna\nbelieve you” 😂', 0, 2.6, 'box'), ('ok so there was a doodle', 2.7, 4.1), ('wearing *glasses*', 4.1, 5.5), ('he was NOT friendly', 5.7, 7.9), ('he chased my *whole army*', 8.0, 9.7), ('so I shot him with\na giant *eraser*', 9.8, 11.8)],
        'music': [('faceless_titan', 0, 18, 13.7, .75)],
        'bursts': [('gun.m4', 5.7, 7.9, .095, .4)],
        'sfx': [('roar.big', 2, 0, 1.0), ('imp.quake', 1, .3, .8), ('warcry', 3, .8, .5), ('riser', 1, 2.5, .5), ('imp.quake', 2, 2.7, .6), ('imp.bonk', 0, 4.1, .8), ('roar.big', 0, 4.5, .9), ('exp.boom', 3, 6.2, .8), ('exp.boom', 5, 7.3, .9), ('imp.quake', 3, 8.0, .8), ('warcry', 2, 8.1, .6), ('heartbeat', 0, 9.8, .8), ('gun.tank', 0, 10.7, 1.1), ('exp.shock', 0, 10.9, .9), ('eraser.rub', 0, 11.3, .9, 1.6), ('harp.gliss', 0, 11.9, .4)],
    },
    # Hook: "First, we added speech." (832K views; number lists travel furthest of all hook types)
    '4_first_we_added': {
        'cuts': [('p_idle', 0.6, 1.7), ('t_charge', 7.2, 1.7), ('f_open', 0.2, 1.7), ('k_merge', 2.1, 1.7), ('s_ground', 1.6, 1.7), ('s_ride', 1.0, 1.9), ('f_piles', 1.8, 1.9, {'speed': 1.3}), ('f_taken', 2.4, 3.0, {'shake': 14})],
        'captions': [('First, we added\nstickmen.', 0, 1.7, 'box'), ('Then an army.', 1.7, 3.4, 'box'), ('Then tanks.', 3.4, 5.1, 'box'), ('Then fighter jets.', 5.1, 6.8, 'box'), ('Then a dragon.', 6.8, 8.5, 'box'), ('Then we let you\nride the dragon.', 8.5, 10.4, 'box'), ('Then the enemies\nlearned to climb.', 10.4, 12.3, 'box'), ('We went too far.', 12.3, 13.5, 'box')],
        'music': [('faceless_siege', 0, 0, 15.3, .6)],
        'sfx': [('pencil.write', 0, 0, .8, 1.5), ('warcry', 1, 1.7, .8), ('tracks', 0, 3.4, .5, 1.7), ('gun.tank', 1, 3.9, .6), ('flyby.jet', 2, 5.0, .9), ('roar.dragon', 2, 6.8, 1.0), ('fire.whoosh', 1, 8.6, .7), ('cloth.flap', 0, 8.9, .8), ('zombie', 4, 10.4, .7), ('riser', 2, 10.4, .5), ('exp.boom', 0, 11.9, .6), ('imp.quake', 0, 12.3, .9), ('roar.big', 0, 12.4, 1.1)],
    },
    # Hook: "He saw a stick..." (31M views): one word changed
    '5_he_saw_a_pencil': {
        'cuts': [('p_idle', 0.2, 2.0, {'zoom': (1.0, 1.08)}), ('p_dragon', 0.4, 2.6), ('p_starfall', 1.6, 2.3, {'shake': 12}), ('p_eclipse', 0.7, 3.4), ('p_nuke', 0.9, 3.6)],
        'captions': [('He saw a pencil...', 0, 2.0, 'box'), ('so he drew a *dragon*', 2.0, 4.6), ('then a *meteor*', 4.6, 6.9), ('then he turned off\n*the sun*', 6.9, 10.3), ('then... *cheese*??', 10.3, 12.1)],
        'music': [('faceless_fall', 0, 30, 13.9, .55)],
        # (The cheese lands 1.5 s into its cut.)
        'sfx': [('crowd.roar', 0, 0, .25, 2.0), ('slidewhistle', 1, .5, .5), ('pencil.write', 0, .9, 1.0, 1.0), ('spell.cast', 0, 2.0, .7), ('roar.dragon', 0, 2.3, 1.0), ('exp.boom', 1, 3.6, .7), ('exp.whistle', 0, 4.6, .6), ('exp.boom', 3, 5.9, 1.1), ('exp.debris', 0, 6.2, .7), ('drone', 0, 6.9, .9), ('riser', 0, 7.1, .6), ('imp.quake', 1, 9.9, .7), ('slidewhistle', 0, 10.4, .8), ('exp.nuke', 1, 11.75, 1.1), ('imp.splat', 1, 11.95, .9)],
    },
}
