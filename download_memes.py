import os, subprocess

os.makedirs("memes", exist_ok=True)

SOUNDS = {
    "vine_boom_shock.mp3":        "ytsearch1:vine boom sound effect original short",
    "bruh_fail.mp3":              "ytsearch1:bruh sound effect #2 short",
    "emotional_damage.mp3":       "ytsearch1:emotional damage meme sound effect short",
    "what_the_hell_gasp.mp3":     "ytsearch1:what the hell meme sound effect short",
    "anime_wow_amazed.mp3":       "ytsearch1:anime wow sound effect short",
    "sad_violin_fail.mp3":        "ytsearch1:sad violin meme sound effect short",
    "crickets_awkward.mp3":       "ytsearch1:cricket sound effect awkward silence short",
    "dun_dun_dun_drama.mp3":      "ytsearch1:dun dun dun dramatic sound effect short",
    "airhorn_hype.mp3":           "ytsearch1:mlg airhorn sound effect short",
    "cartoon_slip_funny.mp3":     "ytsearch1:cartoon slip banana peel sound effect short",
    "record_scratch_stop.mp3":    "ytsearch1:record scratch freeze frame sound effect short",
    "whoosh_transition.mp3":      "ytsearch1:fast whoosh transition sound effect short",
    "audience_laugh.mp3":         "ytsearch1:sitcom audience laugh track short",
    "tada_success.mp3":           "ytsearch1:tada fanfare sound effect short",
    "metal_pipe_chaos.mp3":       "ytsearch1:metal pipe falling sound effect short",
    "rizz_soul_smooth.mp3":       "ytsearch1:lightskin stare rizz sound effect short",
    "sus_among_us_drama.mp3":     "ytsearch1:among us role reveal sound effect short",
    "gta_wasted_fail.mp3":        "ytsearch1:gta wasted sound effect short",
    "windows_error_glitch.mp3":   "ytsearch1:windows xp error sound effect short",
    "fbi_open_up_chaos.mp3":      "ytsearch1:fbi open up sound effect short",
    "nani_anime_shock.mp3":       "ytsearch1:nani meme sound effect short",
    "bonk_doge_funny.mp3":        "ytsearch1:bonk sound effect meme short",
    "yeet_throw_action.mp3":      "ytsearch1:yeet meme sound effect short",
    "oof_roblox_hurt.mp3":        "ytsearch1:roblox oof sound effect short",
    "cash_register_money.mp3":    "ytsearch1:cha ching cash register sound effect short",
    "drum_roll_suspense.mp3":     "ytsearch1:drum roll suspense sound effect short",
    "ba_dum_tss_joke.mp3":        "ytsearch1:ba dum tss rimshot sound effect short",
    "mario_jump_hype.mp3":        "ytsearch1:mario jump sound effect short",
    "heartbeat_tension.mp3":      "ytsearch1:fast heartbeat tension sound effect short",
    "rewind_tape_stop.mp3":       "ytsearch1:tape stop rewind sound effect short",
    "screaming_goat_funny.mp3":   "ytsearch1:screaming goat sound effect short",
    "victory_trumpet_win.mp3":    "ytsearch1:victory fanfare trumpet sound effect short",
    "pop_bubble_clean.mp3":       "ytsearch1:bubble pop sound effect short",
    "thunder_boom_intense.mp3":   "ytsearch1:loud thunder clap sound effect short",
    "bell_ding_idea.mp3":         "ytsearch1:ding idea bell sound effect short",
}

print("Downloading 35 reaction meme sound effects into memes/...")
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

print(f"Done! Total sound effects in memes/: {len(os.listdir('memes'))}")
