# YT Viral Auto-Clipper

Create vertical 9:16 clips for YouTube Shorts, TikTok, and Reels from YouTube videos, live streams, or local files using local processing and zero paid API keys.

## Key Features
- **3 Input Modes:** YouTube VOD links, live stream DVR capture, or local MP4/MOV files.
- **Cold-Open Hook:** Stitches a 2.5s climax preview at the start to boost viewer retention.
- **Dynamic Captions:** Pulls YouTube subtitles or transcribes offline via OpenAI Whisper with two-tone active word highlights.
- **Smart Framing:** Wide group-safe crop over a blurred background with subtle micro-zooms and a progress bar.
- **Reaction SFX:** Matches meme sound effects from your memes folder to peak moments.
- **One-Click Mac App:** Builds YT Clipper.app on your Desktop with dropdown menus for clip count and duration (30s, 60s, 90s, 120s, or custom).

## Requirements
- Python 3.10+
- FFmpeg installed and available in PATH
- macOS (for YT Clipper.app) or Windows/Linux (CLI mode)

## Quick Start
1. Clone this repository:
   git clone https://github.com
   cd yt-viral-auto-clipper
2. Run the Mac installer (builds Desktop app and downloads meme sounds):
   ./install_mac_app.sh
3. Or run manually on Mac, Windows, or Linux:
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python download_memes.py
   python cut3.py "YOUTUBE_URL" 3 60
