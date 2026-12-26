# Nobody's home

An anime (cel-shaded) liminal-spaces exploration game that runs in the browser. Open `index.html`; there is no build step (three.js loads from jsDelivr).

Skate, ollie and glide with a red umbrella through nine enormous empty places. Find five paper cranes in each to open the red door to the next.

| Control | Keyboard and mouse | Phone |
| --- | --- | --- |
| Push / carve / brake | W / A D / S, hold Shift to push harder | Left thumb |
| Look | Mouse | Right thumb |
| Get on or off the board | E | Walk / Skate button |
| Ollie / glide | Space / hold Space in the air | Red button / hold |
| Menu | Esc | Menu |

- `world9.js` is the downhill ridge under the hanging city, and plays first
- `core.js`: renderer, toon materials, building blocks, sky and water
- `world1.js` to `world9.js`: one file per place
- `hero.js`: the character and her animation
- `sound.js`: generated music and effects
- `main.js`: post-processing (ink lines, bloom), physics, camera, interface, game rules
