"""Question reels ready for a real song: same picture, the game's own music removed, effects turned down so the song leads.
   The song itself is added inside TikTok or Instagram (see POSTING_KIT.md). GAME=<repo> python3 song_ready.py [ids]"""
import subprocess, sys, tempfile
from pathlib import Path
import soundfile
from compose import HERE, SR, mix
from questions import QUESTIONS
for rid in sys.argv[1:] or [r for r in QUESTIONS if not QUESTIONS[r].get('voice')]:
    reel = {**QUESTIONS[rid], 'music': []}
    total = round(sum(c[2] for c in reel['cuts']), 3)
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / 'fx.wav'; soundfile.write(wav, mix(reel, total), SR)
        out = HERE / 'for_trending_audio' / f'{rid}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / f'{rid}.mp4'), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-af', 'loudnorm=I=-20:TP=-3:LRA=11,alimiter=limit=0.6:level=0,aresample=48000', '-t', str(total), '-movflags', '+faststart', str(out)], check=True)
    print(out.name, total)
