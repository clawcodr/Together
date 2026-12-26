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
}
if __name__ == '__main__':
    import compose
    for r in sys.argv[1:] or WALL: compose.build(r, WALL[r])
