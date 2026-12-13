# 🎬 YT Viral Auto-Clipper (Zero API Keys, 100% Local on Mac)

Turn YouTube videos, YouTube Live Streams, or local video files into high-retention `9:16` vertical clips for YouTube Shorts, TikTok, and Instagram Reels—with **zero paid API keys** and hardware-accelerated Apple Silicon rendering (`h264_videotoolbox`).

## ✨ Features
- **3 Input Modes:** Paste a YouTube VOD link, capture the latest 3 minutes of a YouTube Live Stream, or pick a local video from Downloads.
- **2.5s Cold-Open Teaser Hook:** Automatically grabs the climax moment from later in the clip and stitches it onto the opening `2.5s` to boost retention.
- **Unique Top Hook Banners & Two-Tone Captions:** Automatically pulls YouTube captions (or transcribes local files offline via `openai-whisper`) and styles each clip with distinct typography, color themes, and active-word highlights.
- **Group-Safe Wide Framing:** Keeps multiple speakers in frame over a blurred background with subtle micro-zooms and an animated progress bar.
- **Reaction-Matched Meme SFX:** Syncs meme sound effects from your `memes/` folder to the exact punchline or reaction moment.
- **One-Click macOS Desktop App:** Includes an installer that builds `YT Clipper.app` right on your Desktop.

## 🚀 Quick Setup (macOS)

1. **Install Prerequisites (Homebrew):**
   ```bash
   brew install ffmpeg python
   ```
2. **Clone & Run the 1-Click Installer:**
   ```bash
   git clone https://github.com/hituu11/yt-viral-auto-clipper.git
   cd yt-viral-auto-clipper
   ./install_mac_app.sh
   ```
3. **Add Your Meme Sounds:**
   Drop any `.mp3` or `.wav` sound effects (e.g., `vine_boom.mp3`, `bruh.mp3`, `laugh.mp3`) into `~/yt_clipper/memes/` (and optional background tracks into `~/yt_clipper/bg_music/`).
4. **Start Clipping:**
   Double-click **`YT Clipper.app`** on your Desktop!
