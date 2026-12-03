# "What If" Reels: Format Notes + Script Pack

## The format (from studying @polystoriesdaily)
Their hit: *"What happens if you say bomboclat twice as loud every time?"* (~1.2M likes, 7K comments).

1. **Hook question on screen in the first second.** Start with "What happens if…" and a silly, specific action. Use a meme word if possible.
2. **A doubling ladder.** "Twice as ___ every time" gives each beat a clear next step, and viewers stay to see where it ends.
3. **A hard number on each step** (dB, magnitude, km/h). Fake-scientific numbers make it funnier and get people correcting them in the comments.
4. **The effect grows with each step:** room → street → city → planet → space.
5. **One dry, deadpan line per step** ("The cat has left the chat.").
6. **Open-loop ending** ("#11…", "Follow before it happens") to bring people back for the next one.
7. Captions: `#whatif #physics #3danimation #fyp` plus the meme word as a hashtag.

## Audio: how to use real trending sounds
Add the trending sound **inside Instagram/TikTok** when you post. Don't bake it into the file:
- In-app sounds are licensed. A song baked into the file can get the video muted or blocked.
- Posting with the sound gets you onto that sound's page, which brings in reach. A baked-in copy doesn't.
- The rendered MP4 has only sneeze sound effects. In the editor, add the trending sound and set the original audio to about 30–50% so the "ACHOO" booms still come through.

**Picking the sound (check the app on the day you post, since trends change weekly):**
- Instagram: Reels → tap the audio name on any viral reel → look for the ↗ "Trending" arrow. The Professional Dashboard also has a "Trending audio" list.
- TikTok: Creative Center → Trends → Songs.
- For this format, look for: a build-up/drop track (the drop should land on the step-#5 or #8 impact), a dramatic orchestral "epic" sound, or a meme sound/voice clip that matches the joke.
- Seasonal (December): festive/holiday original sounds are getting a lot of use right now. "Last Christmas" (instrumental) is reportedly licensed for creator accounts, which is a funny contrast with planet-scale destruction.

## Script pack (doubling ladder, 10 steps + open-loop ending)

### 1. Sneeze twice as hard every time ✅ (rendered: `sneeze_whatif.mp4`)

### 2. Clap twice as loud every time
1 polite clap → 2 Siri says "I didn't catch that" → 4 dog barks back → 8 lights turn on (clapper lights) → 16 every clapper light in the state turns on → 32 airport delays "sonic boom" → 64 pigeons sign a petition → 128 waves crash *away* from shore → 256 Moon clap-backs (echo) → 512 Earth applauds itself. Ending: "Encore?"

### 3. Say "bruh" twice as long every time
0.5s → 1s: friend leaves → 4s: mom asks if you're okay → 16s: becomes a ringtone → 1 min: Guinness calls → 1 hr: podcast now → 1 day: a religion forms → 1 year: archaeologists find "bruh" carved in stone → 100 years: "bruh" is the official language → Ending: the universe's last word is "bruh."

### 4. Your rizz doubles every day
Day 1: cashier smiles → Day 2: cashier gives a discount → 4: pigeons follow you → 8: traffic lights turn green as you walk → 16: your ex texts "hey" → 32: celebrities DM you → 64: the Moon moves closer (tides +2m) → 128: the Sun blushes (+3°C) → 256: black hole asks for your number → Ending: "Day 512: the universe has a crush."

### 5. Your phone battery doubles every charge
100% → 200%: phone warm → 400%: hand warmer → 800%: cooks eggs → 1600%: powers your house → 3200%: powers your block (electric company sues) → 6400%: phone visible from space → 12800%: Earth's second sun → Ending: "Still at 1% when you need it."

### 6. Your cat gets twice as big every time it ignores you
House cat → knocks over the TV → doesn't fit through the door → sits on the car → blocks the highway → knocks down a skyscraper → sleeps on a mountain range → curls around Earth → bats the Moon off the table → Ending: "It still won't come when called."

### 7. Your burp is twice as loud every time
(Same ladder as the sneeze, with dB numbers: 60 → 70 → 80 → 90 dB "lawnmower" → 100 → 110 dB "rock concert" → 140 dB "jet engine" → 194 dB "max sound in air" → beyond: shockwave.) Ending: "the Big Burp theory."

### 8. You get 2x faster every lap of the track
Jog → bike speed → car speed → Usain Bolt quits → highway speed ticket → plane speed → sound barrier (windows explode) → orbital velocity → you lap the planet → Ending: "Coach: 'okay, one more lap.'"

## Production
- `sneeze.py` renders a 1080×1920 30fps MP4 (about 15s render time). To make a new episode, copy it and edit the `TIERS` list, the hook text in `frame()`, and the scene art in `scene()`.
- Post timing: keep each step 2–2.5s and the total under 30s so viewers rewatch.
