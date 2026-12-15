# YT Viral Auto-Clipper (Zero API Keys, 100% Local)

Turn YouTube videos, YouTube Live Streams, or local video files into high-retention 9:16 vertical clips for YouTube Shorts, Instagram Reels, and TikTok—with zero paid API keys and Apple Silicon hardware acceleration.

## Key Features
- **3 Input Modes:** Paste a YouTube VOD link, capture the latest 30m / 1h / 2h from a YouTube Live Stream DVR buffer, or browse a local video file.
- **Customizable Hook & Punch Edits:** Toggle **Start Hook** (3s, 5s, 10s, or 15s cold-open teaser + white flash transition + zoom) and **End Punch** (3s, 5s, 10s, or 15s climax zoom + beat drop) independently.
- **Independent Audio Controls:** Toggle **Meme SFX** (35 reaction sound effects matched to punchlines) and **Transition SFX** (subtle opening whoosh) separately for comedy or educational videos.
- **Two-Tone Captions & Unique Topic Banners:** Extracts YouTube captions or transcribes offline via OpenAI Whisper with active-word color highlights and non-repeating top headlines.
- **Native Desktop GUI App (`YT Clipper.app`):** Includes a visual setup window with one-click Clipboard Paste, duration selectors (30s, 60s, 90s, 120s, or custom), and a live percentage progress bar.

## System Requirements
- Python 3.10+ (with `python-tk` for the Desktop GUI)
- FFmpeg installed and available in PATH
- macOS (for `YT Clipper.app` GUI) or Windows / Linux (CLI mode)

## Quick Start (macOS)
1. Install FFmpeg and Python via Homebrew:
   brew install ffmpeg python python-tk@3.15
2. Clone this repository and run the 1-click installer:
   git clone https://github.com/hituu11/yt-viral-auto-clipper.git
   cd yt-viral-auto-clipper
   ./install_mac_app.sh
3. Double-click **YT Clipper.app** on your Desktop (finished clips save automatically to `Desktop/Viral_Clips`).

## CLI Usage (Mac, Windows & Linux)
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python download_memes.py
   python cut3.py "YOUTUBE_URL" 3 60 vod hi_start:5 hi_end:5

## How to Uninstall / Remove Completely
If you ever want to remove the app and its local files from your Mac:
1. Remove the Desktop app, engine folder, and cloned repo (keeps your exported clips in `Desktop/Viral_Clips` safe):
   rm -rf ~/Desktop/"YT Clipper.app" ~/yt_clipper ~/yt-viral-clipper-repo
2. *(Optional)* To also delete your exported clips folder:
   rm -rf ~/Desktop/Viral_Clips
