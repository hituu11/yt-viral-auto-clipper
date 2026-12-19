import platform
IS_MAC = (platform.system() == "Darwin")
import os, re, sys, json, time, random, hashlib, subprocess, urllib.request
from PIL import Image, ImageDraw, ImageFont

source_arg = sys.argv[1].strip() if len(sys.argv) > 1 else input("Paste YouTube link or local video path: ").strip()
CLIP_COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 3
TARGET_DUR = next((int(x) for x in sys.argv[3:] if x.isdigit()), 45)
IS_LIVE = any(x.startswith("live") for x in sys.argv[1:])
HI_START = any(x.startswith("hi_start") for x in sys.argv[1:])
BG_VOL = next((max(0.0, min(1.0, float(x.split(":", 1)[1]) / 100.0)) for x in sys.argv[1:] if x.startswith("bg_vol:")), 0.06)
HI_END = any(x.startswith("hi_end") for x in sys.argv[1:])
NO_MEME = ("no_meme" in sys.argv[1:])
NO_TRANS = ("no_trans" in sys.argv[1:])
TWEET_CARD = False
GEN_CAPTIONS = ("gen_captions" in sys.argv[1:])
CAP_MODE = next((x.split(":", 1)[1] for x in sys.argv[1:] if x.startswith("cap_mode:")), "video")
CUSTOM_CAP = next((x.split(":", 1)[1] for x in sys.argv[1:] if x.startswith("custom_cap:")), "")
PLATFORM_PRESET = next((x.split(":", 1)[1] for x in sys.argv[1:] if x.startswith("platform:")), "universal")
RANGE_ARG = next((x.split(":", 1)[1] for x in sys.argv[1:] if x.startswith("range:")), "")
def parse_ts(val):
    val = (val or "").strip()
    if not val:
        return None
    parts = [float(x) for x in val.split(":") if x.strip()]
    if len(parts) == 3:
        return int(parts[0] * 3600 + parts[1] * 60 + parts[2])
    if len(parts) == 2:
        return int(parts[0] * 60 + parts[1])
    return int(parts[0])
START_FX_SEC = next((float(x.split(":")[1]) for x in sys.argv[1:] if x.startswith("hi_start:")), 5.0)
END_FX_SEC = next((float(x.split(":")[1]) for x in sys.argv[1:] if x.startswith("hi_end:")), 5.0)
TARGET_DUR = next((int(x) for x in sys.argv[3:] if x.isdigit()), 45)

os.chdir(os.path.expanduser("~/yt_clipper"))
def purge_broken_sources():
    for fname in os.listdir("."):
        if fname.startswith("source_") and (fname.endswith(".mp4") or ".part" in fname):
            chk = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", fname],
                capture_output=True, text=True
            )
            if chk.returncode != 0 or not chk.stdout.strip() or ".part" in fname:
                os.remove(fname)
purge_broken_sources()

def set_progress(pct, msg):
    try:
        with open("progress.txt", "w") as pf:
            pf.write(f"{pct}|{msg}")
    except Exception:
        pass
set_progress(5, "Starting clipper...")
YTDLP_NET_ARGS = ["--socket-timeout", "15", "--retries", "5", "--fragment-retries", "5", "--retry-sleep", "2"]
is_local = os.path.exists(os.path.expanduser(source_arg))



def build_social_comment_card(out_path="tmp_png/reply_card.png"):
    import random, textwrap
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    users = ["rohan.clips", "mira_scrolls", "devon.wav", "samir.edits", "tessa_irl", "kiran.plays"]
    lines = [
        "bro really said that with a straight face",
        "wait am i the only one who caught that",
        "no way this actually worked lol",
        "nah he had a point tho ngl",
        "why did nobody stop him",
        "rewound that part like 3 times",
    ]
    user = random.choice(users)
    body_lines = textwrap.wrap(random.choice(lines), width=27)[:2]

    def load_font(size, bold=False):
        paths = (
            [
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                "/System/Library/Fonts/HelveticaNeue.ttc",
                "/System/Library/Fonts/Supplemental/Arial.ttf",
            ]
            if bold
            else [
                "/System/Library/Fonts/Supplemental/Arial.ttf",
                "/System/Library/Fonts/HelveticaNeue.ttc",
                "/System/Library/Fonts/Helvetica.ttc",
            ]
        )
        for fp in paths:
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    pad = 24
    bw, bh = 520, 150 + (len(body_lines) - 1) * 34
    tail_h = 22
    canvas = Image.new("RGBA", (bw + pad * 2, bh + tail_h + pad * 2), (0, 0, 0, 0))

    # Soft drop shadow matching TikTok's pinned reply sticker
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    x0, y0, x1, y1 = pad, pad, pad + bw, pad + bh
    sd.rounded_rectangle((x0, y0 + 5, x1, y1 + 5), radius=24, fill=(0, 0, 0, 88))
    sd.polygon([(x0 + 34, y1 + 3), (x0 + 68, y1 + 3), (x0 + 30, y1 + tail_h + 4)], fill=(0, 0, 0, 88))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(9)))

    # Pure white bubble + bottom-left speech tail
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x0, y0, x1, y1), radius=24, fill=(255, 255, 255, 255))
    d.polygon([(x0 + 34, y1 - 2), (x0 + 68, y1 - 2), (x0 + 30, y1 + tail_h)], fill=(255, 255, 255, 255))

    # Circular avatar on left
    ax, ay, ar = x0 + 24, y0 + 38, 30
    av_color = random.choice([(22, 24, 35, 255), (85, 85, 85, 255), (254, 44, 85, 255), (55, 55, 55, 255)])
    d.ellipse((ax, ay, ax + ar * 2, ay + ar * 2), fill=av_color)
    d.text((ax + 19, ay + 14), user[0].upper(), font=load_font(28, bold=True), fill=(255, 255, 255, 255))

    # Muted header + bold dark TikTok comment text
    tx = ax + ar * 2 + 20
    d.text((tx, y0 + 24), f"Reply to {user}'s comment", font=load_font(20, bold=False), fill=(115, 117, 128, 255))
    ty = y0 + 58
    for ln in body_lines:
        d.text((tx, ty), ln, font=load_font(28, bold=True), fill=(255, 255, 255, 255))
        ty += 34

    # Mix of slight tilt, semi-tilt, and half-tilt angles
    angle = random.choice([-18, -11, -5, 5, 11, 18])
    tilted = canvas.rotate(angle, resample=Image.BICUBIC, expand=True)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    tilted.save(out_path)

    # Random band across top, middle, and bottom on a 1080x1920 vertical frame
    band = random.choice(["top", "middle", "bottom"])
    y_ranges = {
        "top": (190, 390),
        "middle": (760, 1040),
        "bottom": (1280, 1510),
    }
    x = random.randint(36, 440)
    y = random.randint(*y_ranges[band])
    return out_path, x, y

def parse_srt(path):
    if not path or not os.path.exists(path): return []
    entries = []
    for b in re.split(r"\n\s*\n", open(path, encoding="utf-8", errors="ignore").read().strip()):
        lines = b.splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            t1, t2 = lines[1].split("-->")
            to_sec = lambda ts: int(ts.split(":")[0])*3600 + int(ts.split(":")[1])*60 + float(ts.split(":")[2].replace(",", "."))
            txt = re.sub(r"<[^>]+>", "", " ".join(lines[2:])).strip()
            if txt: entries.append((to_sec(t1), to_sec(t2), txt))
    return entries

def transcribe_local(video_path):
    set_progress(35, "Transcribing voice with Whisper...")
    clean_wav = "tmp_png/clean_whisper.wav"
    os.makedirs("tmp_png", exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-err_detect", "ignore_err", "-max_error_rate", "1.0",
         "-i", video_path, "-vn", "-ac", "1", "-ar", "16000", clean_wav],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    if os.path.exists(clean_wav) and os.path.getsize(clean_wav) > 1024:
        video_path = clean_wav
    print("Transcribing voice with Whisper (tiny)...")
    import whisper
    model = whisper.load_model("tiny")
    res = model.transcribe(video_path, fp16=False)
    return [(seg["start"], seg["end"], seg["text"].strip()) for seg in res.get("segments", []) if seg["text"].strip()]

all_subs, heatmap = [], []

if is_local:
    src = os.path.expanduser(source_arg)
    vid_id = "local_" + hashlib.md5(os.path.basename(src).encode()).hexdigest()[:8]
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", src], text=True).strip())
    duration = int(dur)
    all_subs = transcribe_local(src)
elif IS_LIVE:
    live_mins = next((int(x.split(":")[1]) for x in sys.argv[3:] if x.startswith("live:")), 90)
    hh, mm = divmod(live_mins, 60)
    span = f"*-{hh:02d}:{mm:02d}:00-inf"
    print(f"Capturing latest {live_mins} mins ({span}) from YouTube Live Stream...")
    vid_id = "live_" + str(int(time.time()))[-6:]
    src = f"source_{vid_id}.mp4"
    subprocess.run(["yt-dlp", *YTDLP_NET_ARGS, "--download-sections", span, "-f", "best[height<=720][ext=mp4]/best", "-o", src, source_arg], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", src], text=True).strip())
    duration = int(dur)
    all_subs = transcribe_local(src)
else:
    set_progress(15, "Fetching video info & captions...")
    print("1. Fetching YouTube video info & English captions...")
    try:
        info = json.loads(subprocess.check_output(["yt-dlp", *YTDLP_NET_ARGS, "-J", "--no-playlist", source_arg], text=True))
    except Exception:
        vid_id = source_arg.split("v=")[-1].split("&")[0].split("/")[-1].split("?")[0]
        cand = "source.mp4" if os.path.exists("source.mp4") else f"source_{vid_id}.mp4"
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", cand], text=True).strip())
        info = {"id": vid_id, "duration": int(dur), "heatmap": []}

    vid_id, duration, heatmap = info.get("id", "unknown"), info.get("duration", 300), info.get("heatmap") or []
    subprocess.run(["yt-dlp", *YTDLP_NET_ARGS, "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*", "--convert-subs", "srt", "--force-overwrites", "-o", "subs", source_arg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    srt_file = next((f for f in os.listdir(".") if f.startswith("subs") and f.endswith(".srt")), None)
    all_subs = parse_srt(srt_file)

    dl_offset = 0
    sec_args = []
    if "-" in RANGE_ARG:
        rs_dl, re_dl = RANGE_ARG.split("-", 1)
        ps_dl, pe_dl = parse_ts(rs_dl), parse_ts(re_dl)
        if ps_dl is not None or pe_dl is not None:
            s_sec = max(0, ps_dl or 0)
            e_sec = min(duration, pe_dl) if (pe_dl is not None and pe_dl > s_sec + 10) else duration
            dl_offset = s_sec
            sec_args = ["--download-sections", f"*{s_sec}-{e_sec}", "--no-force-keyframes-at-cuts", "--socket-timeout", "15", "--retries", "3"]
            vid_id = f"{vid_id}_{s_sec}_{e_sec}"
            duration = max(10, e_sec - s_sec)
            if all_subs:
                all_subs = [(max(0.0, t1 - dl_offset), max(0.0, t2 - dl_offset), txt) for t1, t2, txt in all_subs if t2 > s_sec and t1 < e_sec]
            if heatmap:
                heatmap = [{"start_time": max(0, h["start_time"] - dl_offset), "end_time": max(0, h["end_time"] - dl_offset), "value": h.get("value", 0)} for h in heatmap if h["end_time"] > s_sec and h["start_time"] < e_sec]
            RANGE_ARG = f"0-{duration}"

    src = f"source_{vid_id}.mp4"
    if os.path.exists("source.mp4") and not os.path.exists(src): os.rename("source.mp4", src)
    if not os.path.exists(src):
        set_progress(30, "Downloading video section..." if sec_args else "Downloading source video...")
        print("2. Downloading video section..." if sec_args else "2. Downloading source video...")
        subprocess.run(["yt-dlp", *YTDLP_NET_ARGS, *sec_args, "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]", "-o", src, source_arg], check=True)
    if not all_subs:
        all_subs = transcribe_local(src)

HISTORY_FILE = "used_timestamps.json"
history = json.load(open(HISTORY_FILE)) if os.path.exists(HISTORY_FILE) else {}
past_ranges = history.get(vid_id, [])

def overlaps_past(start, end, buf=20):
    return any(not (end + buf < ps or start - buf > pe) for ps, pe in past_ranges)

win_start, win_end = 0, duration
if "-" in RANGE_ARG:
    rs, re_str = RANGE_ARG.split("-", 1)
    ps, pe = parse_ts(rs), parse_ts(re_str)
    if ps is not None:
        win_start = max(0, min(duration - 10, ps))
    if pe is not None and pe > win_start + 10:
        win_end = min(duration, pe)
win_span = max(10, win_end - win_start)

clips = []
if RANGE_ARG and CLIP_COUNT == 1 and win_span <= max(TARGET_DUR + 15, 25):
    clips.append({"start": win_start, "end": win_end})
else:
    if heatmap:
        for p in sorted(heatmap, key=lambda x: x.get("value", 0) * random.uniform(0.85, 1.15), reverse=True):
            mid = int((p["start_time"] + p["end_time"]) / 2)
            if mid < win_start or mid > win_end:
                continue
            clen = min(win_span, random.randint(max(10, TARGET_DUR - 3), TARGET_DUR + 3))
            s = max(win_start, mid - clen // 2); e = min(win_end, s + clen)
            if e - s >= 10 and not overlaps_past(s, e):
                clips.append({"start": s, "end": e}); past_ranges.append([s, e])
                if len(clips) == CLIP_COUNT: break

    for _ in range(250):
        if len(clips) == CLIP_COUNT: break
        clen = min(win_span, random.randint(max(10, TARGET_DUR - 3), TARGET_DUR + 3))
        s = random.randint(win_start, max(win_start, win_end - clen)); e = min(win_end, s + clen)
        if e - s >= 10 and not overlaps_past(s, e):
            clips.append({"start": s, "end": e}); past_ranges.append([s, e])

    if len(clips) < CLIP_COUNT:
        clips, past_ranges = [], []
        for _ in range(CLIP_COUNT):
            clen = min(win_span, random.randint(max(10, TARGET_DUR - 3), TARGET_DUR + 3))
            st = random.randint(win_start, max(win_start, win_end - clen))
            clips.append({"start": st, "end": min(win_end, st + clen)})
            past_ranges.append([st, min(win_end, st + clen)])

history[vid_id] = past_ranges
json.dump(history, open(HISTORY_FILE, "w"), indent=2)

THEMES = [
    {"name": "Cyber_Yellow", "font": "/System/Library/Fonts/Supplemental/Impact.ttf",            "cap_fg": "#FFFFFF", "cap_hi": "#FFE600", "hook_fg": "#000000", "hook_bg": (255, 230, 0, 245)},
    {"name": "Neon_Green",   "font": "/System/Library/Fonts/Supplemental/Arial Black.ttf",       "cap_fg": "#FFFFFF", "cap_hi": "#39FF14", "hook_fg": "#FFFFFF", "hook_bg": (220, 20, 60, 245)},
    {"name": "Hot_Pink",     "font": "/System/Library/Fonts/Supplemental/Futura.ttc",            "cap_fg": "#FFFFFF", "cap_hi": "#FF66EB", "hook_fg": "#000000", "hook_bg": (255, 255, 255, 245)},
    {"name": "Electric_Cyan","font": "/System/Library/Fonts/HelveticaNeue.ttc",                 "cap_fg": "#FFFFFF", "cap_hi": "#00F0FF", "hook_fg": "#FFE600", "hook_bg": (0, 0, 0, 245)},
    {"name": "Blaze_Orange", "font": "/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf", "cap_fg": "#FFFFFF", "cap_hi": "#FF9500", "hook_fg": "#FFFFFF", "hook_bg": (255, 94, 0, 245)},
]
HOOK_HISTORY_FILE = "used_hooks.json"
global_used_hooks = set(json.load(open(HOOK_HISTORY_FILE))) if os.path.exists(HOOK_HISTORY_FILE) else set()

FALLBACK_PREFIXES = ["HOW DID HE", "WAIT UNTIL HE SAYS", "THE MOMENT THEY", "WHY NOBODY EXPECTED", "HE REALLY SAID", "WATCH WHAT HAPPENS WHEN", "NO WAY THEY JUST", "THIS CHANGED EVERYTHING:"]
random.shuffle(THEMES)

def get_font(size, font_path=None):
    if font_path and os.path.exists(font_path): return ImageFont.truetype(font_path, size)
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\impact.ttf",
        "C:\\Windows\\Fonts\\ariblk.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def get_ollama_model():
    try:
        req = urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2)
        models = [m["name"] for m in json.loads(req.read().decode()).get("models", [])]
        for pref in ("qwen2.5:3b", "llama3.2:3b", "llama3.2:1b", "llama3.1:8b", "mistral", "gemma2:2b"):
            for m in models:
                if pref in m: return m
        if models: return models[0]
    except Exception: pass
    return None

OLLAMA_MODEL = get_ollama_model()

def ollama_chat(prompt, timeout=14):
    if not OLLAMA_MODEL: return ""
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False, "options": {"temperature": 0.95, "top_p": 0.92, "repeat_penalty": 1.35, "seed": random.randint(1, 999999)}}
    req = urllib.request.Request("http://localhost:11434/api/generate", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())["response"].strip()

def make_hook(txt, idx, used):
    all_forbidden = list(global_used_hooks.union(set(used)))[-30:]
    angles = ["Sharp Question", "Contrarian Take", "Shocked Disbelief", "Curiosity Cliffhanger", "Bold Claim", "Direct Takeaway", "Funny Roast", "Story Turning Point"]
    angle = angles[(idx + random.randint(0, len(angles) - 1)) % len(angles)]
    ans = ""
    try:
        prompt = f"Write ONE unique, punchy viral Shorts top headline (4 to 6 words, ALL CAPS, NO emojis, NO quotes, NO hashtags). Style: {angle}. BANNED: WAIT UNTIL, YOU WONT BELIEVE, NOBODY TALKS ABOUT, HERE IS WHY, SECRET TO. FORBIDDEN PAST HEADLINES: {all_forbidden}. Transcript: {txt[:700]}"
        for line in ollama_chat(prompt, timeout=12).splitlines():
            clean = re.sub(r"[^A-Za-z0-9 ?!.-]", "", line).strip().upper()
            if 5 <= len(clean) <= 44 and clean not in global_used_hooks and clean not in used:
                ans = clean; break
    except Exception: pass
    if not ans:
        stop_w = {"THE","AND","THAT","THIS","WITH","FROM","HAVE","THEY","WHAT","WHEN","YOUR","JUST","LIKE","ABOUT","WOULD","THERE","THEIR","BEEN","WERE","INTO","SOME","THAN","THEM","ONLY","COME","OVER","ALSO","BACK","AFTER","EVEN","BECAUSE","THESE","MOST","VERY","MUCH","REALLY","GOING","KNOW","THINK","YEAH","RIGHT"}
        kw = list(dict.fromkeys([w.upper() for w in re.findall(r"[A-Za-z0-9']+", txt) if len(w) > 3 and w.upper() not in stop_w]))
        tpls = [lambda k: f"THE TRUTH ABOUT {k[0]} {k[1]}", lambda k: f"WHY {k[0]} CHANGES {k[1]}", lambda k: f"WHEN {k[0]} MEETS {k[1]}", lambda k: f"HOW {k[0]} ACTUALLY WORKS", lambda k: f"{k[0]} VS {k[1]} EXPLAINED", lambda k: f"STOP IGNORING {k[0]} {k[1]}"]
        random.shuffle(tpls)
        if len(kw) >= 2:
            for t in tpls:
                cand = t(kw)[:42]
                if cand not in global_used_hooks and cand not in used: ans = cand; break
        if not ans: ans = f"{random.choice(FALLBACK_PREFIXES)} #{random.randint(10, 99)}"
    global_used_hooks.add(ans)
    try: json.dump(list(global_used_hooks), open(HOOK_HISTORY_FILE, "w"))
    except Exception: pass
    return ans

def match_reaction_sfx(subs, start, end, meme_files):
    names = [os.path.basename(f) for f in meme_files]
    timed = [f"[{round(max(2.0, min(float(end - start - 2.0), t1 - start)), 1)}s] {txt}" for t1, t2, txt in subs if t2 >= start and t1 <= end]
    if timed:
        prompt = f"Given these lines and sound effects {names}, pick the SINGLE funniest/most shocking reaction moment and best matching sound file. Reply ONLY: SECONDS|FILENAME. Lines:\n" + "\n".join(timed[:25])
        try:
            req = urllib.request.Request("http://localhost:11434/api/generate", data=json.dumps({"model": "qwen2.5:3b", "prompt": prompt, "stream": False}).encode(), headers={"Content-Type": "application/json"})
            ans = json.loads(urllib.request.urlopen(req, timeout=8).read().decode())["response"].strip().splitlines()[0]
            if "|" in ans:
                sec_str, fname = [x.strip() for x in ans.split("|", 1)]
                sec = max(2.0, min(float(end - start - 2.0), float(re.sub(r"[^0-9.]", "", sec_str))))
                matched = next((f for f in meme_files if os.path.basename(f).lower() in fname.lower() or fname.lower() in os.path.basename(f).lower()), None)
                if matched: return matched, sec
        except Exception: pass
    cues = [
        ("boom", ["what", "no way", "crazy", "insane", "never", "unbelievable"]),
        ("nani", ["impossible", "how", "wait what", "excuse me"]),
        ("damage", ["hurt", "roast", "burn", "destroyed", "ouch"]),
        ("wasted", ["died", "dead", "ruined", "over", "done for"]),
        ("bruh", ["bruh", "seriously", "really", "why", "dumb"]),
        ("error", ["mistake", "wrong", "glitch", "broken", "fail"]),
        ("sus", ["weird", "secret", "lying", "hiding", "sus", "suspicious"]),
        ("rizz", ["smooth", "handsome", "pretty", "date", "love", "charm"]),
        ("cash", ["money", "dollar", "rich", "million", "expensive", "buy", "pay"]),
        ("violin", ["sad", "lost", "rip", "sorry", "cry"]),
        ("wow", ["amazing", "incredible", "best", "genius", "wow"]),
        ("laugh", ["haha", "funny", "lol", "joke", "kidding"]),
        ("ba_dum", ["pun", "dad joke", "comedian"]),
        ("ding", ["idea", "smart", "figured", "answer", "brain"]),
        ("victory", ["won", "winner", "champion", "finally", "success"]),
    ]
    for t1, t2, txt in subs:
        if t2 >= start and t1 <= end:
            low = txt.lower()
            for key, words in cues:
                if any(w in low for w in words):
                    mfile = next((f for f in meme_files if key in os.path.basename(f).lower()), None)
                    if mfile:
                        return mfile, round(max(2.0, min(float(end - start - 2.0), t1 - start)), 1)
    return None, None

def render_badge(text, fg, bg, font_size, max_w, out_png, font_path=None, boxed=True, hi_fg=None):
    font = get_font(font_size, font_path)
    words, lines, cur = text.split(), [], ""
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w in words:
        test = (cur + " " + w).strip()
        if dummy.textbbox((0, 0), test, font=font)[2] <= max_w - 60: cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    line_h = font_size + 14
    w_box = max([dummy.textbbox((0, 0), l, font=font)[2] for l in lines], default=200) + 64
    h_box = len(lines) * line_h + 36
    img = Image.new("RGBA", (w_box, h_box), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if boxed: draw.rounded_rectangle([0, 0, w_box - 1, h_box - 1], radius=24, fill=bg)
    for idx, l in enumerate(lines):
        lw = draw.textbbox((0, 0), l, font=font)[2]
        x, y = (w_box - lw) // 2, 16 + idx * line_h
        if not boxed:
            parts = l.rsplit(" ", 1)
            if hi_fg and len(parts) == 2:
                w1, w2 = parts[0] + " ", parts[1]
                w1_w = draw.textbbox((0, 0), w1, font=font)[2]
                draw.text((x + 4, y + 5), l, font=font, fill=(0, 0, 0, 215))
                draw.text((x, y), w1, font=font, fill=fg, stroke_width=5, stroke_fill=(0, 0, 0, 255))
                draw.text((x + w1_w, y), w2, font=font, fill=hi_fg, stroke_width=5, stroke_fill=(0, 0, 0, 255))
            else:
                draw.text((x + 4, y + 5), l, font=font, fill=(0, 0, 0, 215))
                draw.text((x, y), l, font=font, fill=hi_fg or fg, stroke_width=5, stroke_fill=(0, 0, 0, 255))
        else:
            draw.text((x, y), l, font=font, fill=fg)
    img.save(out_png)

os.makedirs("memes", exist_ok=True); os.makedirs("bg_music", exist_ok=True)
memes = [os.path.join("memes", f) for f in os.listdir("memes") if f.lower().endswith((".mp3", ".wav", ".m4a"))]
if not memes: raise SystemExit("Put at least one .mp3/.wav file in ~/yt_clipper/memes/ first!")
bg_tracks = [os.path.join("bg_music", f) for f in os.listdir("bg_music") if f.lower().endswith((".mp3", ".wav", ".m4a"))]

batch_id, used_hooks, used_sfx = int(time.time()) % 10000, [], []
os.makedirs("tmp_png", exist_ok=True)
CAP_HISTORY_FILE = "used_captions.json"
global_used_caps = set(json.load(open(CAP_HISTORY_FILE))) if os.path.exists(CAP_HISTORY_FILE) else set()

def build_social_caption(clip_txt, hook_title):
    clean = " ".join(clip_txt.split())[:350]
    styles = ["Ask a debate question", "Bold one-line takeaway", "Relatable reaction", "Tease the punchline", "Key lesson in punchy words", "Witty commentary"]
    if clean:
        try:
            prompt = f"Write ONE fresh TikTok/Reels/Shorts caption (max 14 words, 1 emoji) + 4 niche hashtags on same line (NO #fyp #viral #trending). Angle: {random.choice(styles)}. Avoid past captions: {list(global_used_caps)[-15:]}. Transcript: {clean}"
            lines = [l.strip().strip(chr(34)) for l in ollama_chat(prompt, timeout=14).splitlines() if l.strip()]
            if lines and lines[-1][:190] not in global_used_caps:
                cand = lines[-1][:190]
                global_used_caps.add(cand)
                try: json.dump(list(global_used_caps), open(CAP_HISTORY_FILE, "w"))
                except Exception: pass
                return cand
        except Exception: pass
    low = clean.lower()
    tags = "#food #cooking #foodie #shorts" if any(w in low for w in ("cook","food","pizza","steak","eat","kitchen")) else "#money #business #entrepreneur #shorts" if any(w in low for w in ("money","business","rich","dollar","million")) else "#gaming #streamer #highlights #shorts" if any(w in low for w in ("game","stream","win","clutch","play")) else "#shorts #reels #mindset #clips"
    openers = [f"{hook_title.title()} — thoughts? 🤔", f"This perspective on {hook_title.lower()} hits hard 🎯", "Would you agree with this take? 👇", f"The real takeaway: {hook_title.lower()} 💡", "Could not have said it better 🔥"]
    cand = f"{random.choice(openers)} {tags}"
    global_used_caps.add(cand)
    try: json.dump(list(global_used_caps), open(CAP_HISTORY_FILE, "w"))
    except Exception: pass
    return cand
social_caps = []
def detect_face_crop_x(video_path, start_sec, end_sec):
    try:
        import cv2
        cap = cv2.VideoCapture(video_path)
        w = cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920.0
        h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080.0
        crop_w = h * 0.78
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        centers = []
        step = max(1.0, (end_sec - start_sec) / 6.0)
        t = start_sec + 0.5
        while t < end_sec:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
            ok, frame = cap.read()
            if ok:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = cascade.detectMultiScale(gray, 1.15, 5, minSize=(45, 45))
                if len(faces) > 0:
                    fx, fy, fw, fh = max(faces, key=lambda r: r[2] * r[3])
                    centers.append(fx + fw / 2.0)
            t += step
        cap.release()
        if centers:
            avg_x = sum(centers) / len(centers)
            x_off = int(max(0, min(w - crop_w, avg_x - crop_w / 2.0)))
            return f"crop=ih*0.78:ih:{x_off}:0"
    except Exception:
        pass
    return "crop=ih*0.78:ih"

def make_comment_bait(txt):
    low = txt.lower()
    if any(w in low for w in ("money", "dollar", "million", "expensive", "pay", "rich")):
        return "💬 Viewer Take: Would you actually pay that much for this? 👇"
    if any(w in low for w in ("cook", "food", "pizza", "steak", "eat", "kitchen", "flame")):
        return "💬 Viewer Take: Rate this dish 1-10 — would you try a bite? 🔥👇"
    if any(w in low for w in ("crazy", "insane", "never", "secret", "shock")):
        return "💬 Viewer Take: Wait till the end... did you see that coming?! 👀"
    return "💬 Viewer Take: Do you agree with this or is this wild? Comment below 👇"

def render_tweet_card(question_text, out_png):
    font_hdr = get_font(22, "/System/Library/Fonts/HelveticaNeue.ttc")
    font_body = get_font(26, "/System/Library/Fonts/HelveticaNeue.ttc")
    words = question_text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) <= 44:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    font_hdr = get_font(18, "/System/Library/Fonts/HelveticaNeue.ttc")
    font_body = get_font(20, "/System/Library/Fonts/HelveticaNeue.ttc")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) <= 34:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    build_social_comment_card(out_png)

for i, c in enumerate(clips, 1):
    th = THEMES[(i - 1) % len(THEMES)]
    avail_memes = [m for m in memes if m not in used_sfx] or memes
    sfx, pop_sec = match_reaction_sfx(all_subs, c["start"], c["end"], avail_memes)
    used_sfx.append(sfx)
    clip_txt = " ".join(t for t1, t2, t in all_subs if t2 >= c["start"] and t1 <= c["end"])
    hook = make_hook(clip_txt, i - 1, used_hooks); used_hooks.append(hook)

    TEASER_LEN = START_FX_SEC if HI_START else 2.5
    teaser_start = max(float(c["start"]) + 4.0, min(float(c["end"]) - TEASER_LEN - 0.5, float(c["start"]) + (pop_sec or 0.0) - 0.5))
    total_dur = round((c["end"] - c["start"]) + TEASER_LEN, 2)

    hook_png = f"tmp_png/hook_{i}.png"
    render_badge(hook, th["hook_fg"], th["hook_bg"], 50, 960, hook_png, th.get("font"), boxed=True)

    cap_items = []
    if CAP_MODE == "off":
        cap_items = []
    elif CAP_MODE == "custom" and CUSTOM_CAP.strip():
        words = CUSTOM_CAP.strip().upper().split()
        chunks = [" ".join(words[j:j+3]) for j in range(0, len(words), 3)]
        span = max(1.0, total_dur - TEASER_LEN - 0.5)
        step = span / max(1, len(chunks))
        for k, ch in enumerate(chunks):
            cap_items.append((round(TEASER_LEN + k*step, 2), round(TEASER_LEN + (k+1)*step, 2), ch))
    else:
        for t1, t2, txt in all_subs:
            if t2 < c["start"] or t1 > c["end"]: continue
            s1 = max(TEASER_LEN, (t1 - c["start"]) + TEASER_LEN)
            s2 = min(total_dur, (t2 - c["start"]) + TEASER_LEN)
            if s2 - s1 < 0.25: continue
            words = txt.upper().split()
            chunks = [" ".join(words[j:j+3]) for j in range(0, len(words), 3)]
            step = (s2 - s1) / max(1, len(chunks))
            for k, ch in enumerate(chunks): cap_items.append((round(s1 + k*step, 2), round(s1 + (k+1)*step, 2), ch))
        cap_items = cap_items[:220]

    open_candidates = [f for f in memes if any(k in os.path.basename(f).lower() for k in ("boom", "nani", "damage", "bruh", "airhorn", "metal_pipe", "thunder"))] or memes
    open_sfx = random.choice(open_candidates)
    if sfx is None and HI_END:
        end_pool = [f for f in memes if any(k in os.path.basename(f).lower() for k in ("boom", "dun", "victory", "tada", "nani"))] or memes
        sfx = random.choice(end_pool)
        pop_sec = max(2.0, round((c["end"] - c["start"]) - END_FX_SEC, 1))

    inputs = [
        "-ss", str(round(teaser_start, 2)), "-t", str(TEASER_LEN), "-i", src,
        "-ss", str(c["start"]), "-to", str(c["end"]), "-i", src,
        "-i", sfx if sfx else open_sfx,
        "-i", open_sfx,
        "-i", hook_png
    ]
    next_inp = 5
    bg_inp = None
    if bg_tracks:
        bg_inp = next_inp
        inputs += ["-stream_loop", "-1", "-i", random.choice(bg_tracks)]
        next_inp += 1

    t_zoom = "1.15" if HI_START else "1.06"
    t_fade = f",fade=t=out:st={max(0.5, round(TEASER_LEN - 0.16, 2))}:d=0.16:color=white" if HI_START else ""
    m_in = ",fade=t=in:st=0:d=0.18:color=white" if HI_START else ""
    end_start = max(TEASER_LEN + 1.0, round(total_dur - END_FX_SEC, 2))
    zoom_expr = f"if(between(time,0,{TEASER_LEN}),{t_zoom},if(between(time,{end_start},{total_dur}),1.15,if(between(time,{TEASER_LEN},{round(TEASER_LEN + 2.0, 2)})+between(time,16,18.5),1.05,1.0)))" if HI_END else f"if(between(time,0,{TEASER_LEN}),{t_zoom},if(between(time,{TEASER_LEN},{round(TEASER_LEN + 2.0, 2)})+between(time,16,18.5),1.05,1.0))"
    end_fx = f",fade=t=out:st={max(1.0, round(total_dur - 0.25, 2))}:d=0.25:color=black" if HI_END else ""
    start_fx = ",fade=t=in:st=0:d=0.18:color=white" if HI_START else ""

    crop_expr = detect_face_crop_x(src, c["start"], c["end"])
    fc = (
        f"[0:v]scale=trunc(1920*{t_zoom}/2)*2:trunc(1080*{t_zoom}/2)*2:flags=lanczos,crop=1920:1080,fps=60{t_fade}[tv];"
        f"[1:v]scale=1920:1080:flags=lanczos,fps=60{m_in}[mv];"
        "[tv]setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1[tv_n];[0:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a0_n];[mv]setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1[mv_n];[1:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a1_n];[tv_n][a0_n][mv_n][a1_n]concat=n=2:v=1:a=1[stitched_v][raw_a];[raw_a]highpass=f=85,dynaudnorm=f=150:g=15[stitched_a];"
        "[stitched_v]split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,gblur=sigma=24,eq=brightness=-0.12[bg_blur];"
        f"[fg]{crop_expr},scale=1080:1384:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1384,unsharp=5:5:0.65:5:5:0.0,fps=60,setpts=PTS-STARTPTS[fg_wide];"
        f"[bg_blur][fg_wide]overlay=(W-w)/2:(H-h)/2,eq=contrast=1.14:saturation=1.26:brightness=0.01,vignette=PI/5{start_fx}{end_fx}[v_base];"
        f"color=c={th['cap_hi']}:s=1080x14[bar];"
        f"[v_base][bar]overlay=x='-W+(W*t/{total_dur})':y=H-14:shortest=1[v0];"
        "[v0][4:v]overlay=(W-w)/2:220[v1]"
    )
    last_v = "v1"
    if TWEET_CARD:
        tw_png = f"tmp_png/tweet_{i}.png"
        render_tweet_card(make_comment_bait(clip_txt), tw_png)
        inputs += ["-i", tw_png]
        fc += f";[{last_v}][{next_inp}:v]overlay=28:36[v_tw]"
        last_v = "v_tw"
        next_inp += 1
    for idx_c, (cs, ce, ctxt) in enumerate(cap_items, 1):
        cpng = f"tmp_png/cap_{i}_{idx_c}.png"
        render_badge(ctxt, th["cap_fg"], (0,0,0,0), 62, 960, cpng, th.get("font"), boxed=False, hi_fg=th["cap_hi"])
        inputs += ["-i", cpng]
        nxt_v = f"v{idx_c + 1}"
        fc += f";[{last_v}][{next_inp}:v]overlay=(W-w)/2:1510:enable='between(t,{cs},{ce})'[{nxt_v}]"
        last_v = nxt_v
        next_inp += 1

    shifted_pop_ms = int(((pop_sec or 0) + TEASER_LEN) * 1000)
    use_meme = (sfx is not None) and (not NO_MEME)
    use_trans = not NO_TRANS
    a_pins = ["[stitched_a]"]
    a_filters = []
    if use_trans:
        a_filters.append("[3:a]atrim=0:1.2,asetpts=PTS-STARTPTS,highpass=f=110,acompressor=threshold=-16dB:ratio=6:makeup=4,adelay=80|80,volume=1.15[osfx]")
        a_pins.append("[osfx]")
    if use_meme:
        a_filters.append(f"[2:a]adelay={shifted_pop_ms}|{shifted_pop_ms},volume=1.20[sfx]")
        a_pins.append("[sfx]")
    if bg_inp is not None:
        a_filters.append(f"[{bg_inp}:a]volume={BG_VOL:.3f}[bgm]")
        a_pins.append("[bgm]")
    if len(a_pins) > 1:
        prefix = ";" + ";".join(a_filters) + ";"
        fc += f"{prefix}{''.join(a_pins)}amix=inputs={len(a_pins)}:duration=first:normalize=0[a]"
    else:
        fc += ";[stitched_a]anull[a]"

    os.makedirs(os.path.expanduser("~/Desktop/Viral_Clips"), exist_ok=True)
    out = os.path.expanduser(f"~/Desktop/Viral_Clips/clip_{batch_id}_{i}_{th['name']}.mp4")
    set_progress(40 + int((i - 1) * (50 / max(1, len(clips)))), f"Rendering Clip {i}/{len(clips)} ({int(40 + (i - 1) * (50 / max(1, len(clips))))}%)...")
    if GEN_CAPTIONS:
        sc = build_social_caption(clip_txt, hook)
        social_caps.append(f"Clip {i}: {sc}")
    print(f"3. Rendering Clip {i}/{len(clips)} [{th['name']}] | Cold-Open + Hook: '{hook}'...")
    ff_base = ["ffmpeg", "-y", "-err_detect", "ignore_err", "-max_error_rate", "1.0", *inputs, "-filter_complex", fc, "-map", f"[{last_v}]", "-map", "[a]"]
    if PLATFORM_PRESET == "ig_fb":
        v_br, v_max, v_buf, x_crf = "10M", "11M", "20M", "19"
    elif PLATFORM_PRESET == "yt_shorts":
        v_br, v_max, v_buf, x_crf = "18M", "20M", "36M", "17"
    else:
        v_br, v_max, v_buf, x_crf = "14M", "15M", "28M", "18"
    color_gop = ["-g", "120", "-keyint_min", "120", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    try:
        subprocess.run(ff_base + ["-c:v", "h264_videotoolbox" if IS_MAC else "libx264", "-b:v", v_br, "-maxrate", v_max, "-bufsize", v_buf, "-profile:v", "high", "-level:v", "4.2", *color_gop, "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", out], check=True)
    except subprocess.CalledProcessError:
        subprocess.run(ff_base + ["-c:v", "libx264", "-preset", "medium", "-crf", x_crf, "-maxrate", v_max, "-bufsize", v_buf, "-profile:v", "high", "-level:v", "4.2", "-sc_threshold", "0", *color_gop, "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", out], check=True)

import shutil
for f in os.listdir("."):
    if f.startswith("source_") and f.endswith(".mp4"):
        os.remove(f)
        print(f"Cleaned up downloaded source file: {f}")
    elif f.startswith("subs") and f.endswith(".srt"):
        os.remove(f)
if os.path.exists("tmp_png"):
    shutil.rmtree("tmp_png", ignore_errors=True)
if GEN_CAPTIONS and social_caps:
    with open("captions.txt", "w") as cf:
        cf.write("\n\n".join(social_caps))
elif os.path.exists("captions.txt"):
    os.remove("captions.txt")
set_progress(100, "All clips finished!")
print(f"Done! {len(clips)} high-retention clips saved in ~/yt_clipper/ (Batch #{batch_id})")
