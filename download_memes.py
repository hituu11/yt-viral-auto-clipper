import os, subprocess

os.makedirs("memes", exist_ok=True)

SOUNDS = {
    "vine_boom_shock.mp3":     "ytsearch1:vine boom sound effect original short",
    "bruh_fail.mp3":           "ytsearch1:bruh sound effect #2 short",
    "emotional_damage.mp3":    "ytsearch1:emotional damage meme sound effect short",
    "what_the_hell_gasp.mp3":  "ytsearch1:what the hell meme sound effect short",
    "anime_wow_amazed.mp3":    "ytsearch1:anime wow sound effect short",
    "sad_violin_fail.mp3":     "ytsearch1:sad violin meme sound effect short",
    "crickets_awkward.mp3":    "ytsearch1:cricket sound effect awkward silence short",
    "dun_dun_dun_drama.mp3":   "ytsearch1:dun dun dun dramatic sound effect short",
    "airhorn_hype.mp3":        "ytsearch1:mlg airhorn sound effect short",
    "cartoon_slip_funny.mp3":  "ytsearch1:cartoon slip banana peel sound effect short",
    "record_scratch_stop.mp3": "ytsearch1:record scratch freeze frame sound effect short",
    "whoosh_transition.mp3":   "ytsearch1:fast whoosh transition sound effect short",
    "audience_laugh.mp3":      "ytsearch1:sitcom audience laugh track short",
    "tada_success.mp3":        "ytsearch1:tada fanfare sound effect short",
    "metal_pipe_chaos.mp3":    "ytsearch1:metal pipe falling sound effect short",
}

print("Downloading 15 reaction meme sound effects into memes/...")
for fname, query in SOUNDS.items():
    out = os.path.join("memes", fname)
    if os.path.exists(out):
        continue
    print(f" -> {fname}")
    subprocess.run([
        "yt-dlp", "-x", "--audio-format", "mp3",
        "--max-filesize", "2M", "--match-filter", "duration < 10",
        "-o", out, query
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("Done! All meme sound effects are ready in memes/")
