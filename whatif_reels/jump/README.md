# "What if every jump was twice as high?" (3D episode)

A 73-second, 1080×1920 low-poly 3D reel rendered in Blender (Cycles) entirely from code.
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

## Files
- `beats.py`: the beat sheet + physics (edit jokes and timing here)
- `scene.py`: Blender scene builder (blocky characters, city, sky, Earth, ISS, Moon) + per-frame animation
- `audio.py`: Kokoro TTS voices (pilot/astronaut get a radio filter) + synthesized SFX, with ducking
- `compose.py`: upscales frames, draws text overlays, muxes the audio
- `render_all.sh`: renders all beats (resumable)

## Rebuild
```
pip install bpy kokoro-onnx soundfile          # Blender 5.x as a Python module
./render_all.sh frames 540 8                    # ~3 s/frame on 4 CPU cores (~80 min)
python3 audio.py <kokoro_model_dir> audio
python3 compose.py frames audio jump_whatif.mp4
```

## Posting
- Add a trending sound **in the app** at about 15–25% volume, under the voices. Keep the original audio at 100%.
  Good fits: a slow-building cinematic/epic sound, or a "rising" meme sound whose drop lands at jump #15
  (the sonic boom, about 0:33) or the Moon landing (about 1:02).
- Caption: `What if every jump was twice as high? 🚀 #whatif #3danimation #physics #hypothetical #fyp`
- Pinned comment idea: "Jump #33 lands on Mars. Should I make it?"
