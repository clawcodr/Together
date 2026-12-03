# "What if every jump was twice as high?" (3D episode)

An 88-second, 1080×1920 low-poly 3D reel rendered in Blender (Cycles, with motion blur) entirely from code.
Jump *n* reaches 0.5 m × 2^(n-1). The physics are real (inverse-square gravity, no air drag), so every
hang time and takeoff speed on screen is computed, not made up. Jump 31 (536,871 km) goes past the Moon
(384,400 km), so he lands on it.

## Why this episode (study of @polystoriesdaily)
Their 10 videos so far: shouting louder, farts, poop, punches, piss PSI, weight doubling, iced-tea orders,
running speed (Octane crossover), cigarettes, and water-jet PSI. Nobody has done **jumping**, and it gives the
cleanest "zoom out" escalation you can get: street → skyline → clouds → airliners → space → Moon.

Format elements copied from what works for them:
- Hook question on screen at 0s, then a stat block (label, big number, comparison, rule pill).
- Comparison lines that make the numbers make sense ("Landing = falling 5 floors").
- Deadpan italic captions plus voiced cameo lines from side characters (neighbor, pilot, astronaut).
- A setup/payoff ("Bet you can't touch the rim" → "Tell him I touched the rim.") and an open-loop ending.

## Direction (v2)
Every beat has its own camera move and a visual gag, not just a bigger number:

| Jump | Shot | Gag |
|---|---|---|
| intro | friend close-up → low-angle hero close-up | "Bet you can't touch the rim." / "Watch this." |
| 3 | slow-motion past the rim → friend reaction close-up | he ends up hanging off the rim |
| 4 | over-the-shoulder into a lit apartment window | neighbor mid-sip: "Excuse me?!" |
| 5 | rooftop, profile of a pigeon | he and the pigeon stare at each other; the pigeon turns to camera |
| 6 | ground-level wide, impact shake | knees wobble: "I'm good. I'm good." |
| 7, 12, 19 | **face close-up → huge pull-out reveal** | shows how high he is (street, city, Earth's curve) |
| 8 | the friend's phone POV, crash zoom | REC overlay; he waves at the phone |
| 9 | top-down spinning drone shot | friend tiny below: "Bro! Come down!" |
| 10 | side-by-side tracking | a bird flies next to him, then gives up and drops |
| 11 | worm's-eye, streak, crater | thumbs-up from the crater, car alarm |
| 13 / 14 | paraglider / skydivers | the paraglider pilot does a double take; skydivers fall past him while he goes up |
| 15 | street-level launch | sonic boom blows the friend over |
| 16 | pilot close-up through cockpit window → pull back | he's waving outside the window |
| 17 / 18 | weather balloon / shoes | he pokes the balloon and it pops / shoes on fire |
| 21 | astronaut outside the ISS | astronaut drops his wrench |
| 22–27 | snack, bored, **news cutaway**, selfie, **Mom calls**, satellites | chips crunching in space, ticking clock, "LOCAL MAN STILL GOING UP", call declined, "Recalculating…" |
| 28 | night, friend alone on the curb with a pizza | "Bro's been gone all day." |
| 31–32 | Moon landing by the flag; throws the ball at Earth and jumps away | "Tell him I touched the rim." → "He never came down." |
| epilogue | "4 days later…" dawn, friend asleep under the hoop | the ball falls from space, swishes through the net. "...Show-off." |

## Files
- `beats.py`: the beat sheet + physics (edit jokes and timing here)
- `scene.py`: shot direction: per-beat camera paths, animation, gags; renders with motion blur
- `sets.py`: world builders (street day/night/dawn, city, sky, airliner with cockpit, ISS, Moon, news studio)
- `chars.py`: blocky characters with eyes/brows/mouth expressions, pigeon, paraglider, balloon, basketball
- `lib.py`: Blender helpers (materials, meshes, lights, camera, easing)
- `audio.py`: Kokoro TTS voices (pilot/astronaut get a radio filter) + synthesized SFX, with ducking
- `compose.py`: upscales frames, draws text overlays, muxes the audio
- `render_all.sh`: renders all beats (resumable)

## Rebuild
```
pip install bpy kokoro-onnx soundfile          # Blender 5.x as a Python module
./render_all.sh frames 540 8                    # ~7 s/frame on 4 CPU cores (resumable)
python3 audio.py <kokoro_model_dir> audio
python3 compose.py frames audio jump_whatif.mp4
```

## Posting
- Add a trending sound **in the app** at about 15–25% volume, under the voices. Keep the original audio at 100%.
  Good fits: a slow-building cinematic/epic sound, or a "rising" meme sound whose drop lands at jump #15
  (the sonic boom, about 0:38) or the Moon landing (about 1:15).
- Caption: `What if every jump was twice as high? 🚀 #whatif #3danimation #physics #hypothetical #fyp`
- Pinned comment idea: "Jump #33 lands on Mars. Should I make it?"
