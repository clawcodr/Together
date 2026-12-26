"""One real, uncut take of drawing and erasing: he draws a wall, you rub a window in it and shoot through.
   python3 wall.py [ids]      (filmed with the game's own controls, eraser and sniper; nothing added on top)"""
import sys
SFX = [('gun.sniper', 0, .5, .7), ('pencil.write', 0, .8, 1.0, .6), ('cloth.move', 0, 1.5, .5), ('eraser.rub', 0, 1.95, 1.1, 1.0), ('eraser.rub', 1, 2.95, 1.1, .95),
       ('gun.cock', 0, 4.05, .6), ('gun.sniper', 2, 5.2, 1.0), ('imp.bonk', 0, 5.25, .5), ('pencil.write', 1, 5.3, .8, .6)]
LINE = 'he drew a wall.\ni have an eraser.'
WALL = {
    'W1_he_drew_a_wall': {'cuts': [('w_wall', 0, 7.4)], 'cta': 'end', 'cta_at': 6.1, 'bright': True, 'captions': [(LINE, 0, 8, 'pov')], 'sfx': SFX},
    'W2_blue_guy_wall': {'cuts': [('w_wall_left', 0, 9.2)], 'voice': ('wall', 0), 'blue': .78, 'cta': 'hi', 'cta_at': 7.0, 'captions': [('POV: he drew a wall and\nyou have an eraser', 0, 10, 'pov')],
        'sfx': [(*s[:3], s[3] * .5, *s[4:]) for s in SFX]},
    # A real fight, all first person: the enemies are the game's own bots with mythics, making their own choices. (Your health was topped up while filming.)
    'W3_you_draw_they_draw': {'cuts': [('w_match2', .95, 6.5), ('w_match2', 8.6, 2.6), ('w_match2', 12.5, 6.5), ('w_match2', 19.0, 1.55, {'speed': .6})], 'cta': 'end', 'cta_at': 15.35, 'bright': True,
        'captions': [('in my game you fight by drawing.\nso do they.', 0, 18, 'pov')],
        'sfx': [('meadow.day', 0, 0, .25, 17.1), ('pencil.write', 0, .7, 1.0, 1.2), ('whoosh', 0, 1.95, .7), ('paper.rustle', 1, 2.0, .8), ('eraser.rub', 0, 2.7, 1.1, .9), ('eraser.rub', 1, 3.6, 1.1, .85),
                ('gun.cock', 0, 4.45, .6), ('imp.stomp', 0, 4.75, .6), ('gun.sniper', 0, 5.02, 1.0), ('gun.bolt', 0, 5.5, .6), ('gun.sniper', 2, 6.27, 1.0), ('pencil.write', 1, 6.6, 1.0, 1.25),
                ('roar.big', 0, 7.4, .7), ('imp.stomp', 1, 7.95, .8), ('rotor', 0, 8.2, .22, 7.3), ('gun.revolver', 0, 8.65, .8), ('gun.revolver', 1, 9.1, .8),
                ('gun.cock', 1, 9.15, .7), ('fire.whoosh', 0, 10.1, .8), ('exp.boom', 1, 11., 1.0), ('exp.debris', 0, 11.3, .6), ('gun.revolver', 0, 12.35, 1.0), ('imp.bonk', 0, 12.4, .6), ('exp.boom', 3, 12.85, .8),
                ('gun.cock', 2, 13.5, .6), ('whoosh', 3, 14.2, .8), ('gun.revolver', 2, 15.12, 1.0), ('imp.bonk', 1, 15.17, .6)]},
}
if __name__ == '__main__':
    import compose
    for r in sys.argv[1:] or WALL: compose.build(r, WALL[r])
