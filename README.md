# YT Viral Auto-Clipper (Mac, Windows & Linux — Zero API Keys)

Turn YouTube links, live streams, or local videos into vertical `9:16` Shorts, Reels, and TikToks using local processing and zero paid API keys.

## Setup on Any Computer (Mac, Windows, or Linux)

1. Install **FFmpeg** and **Python 3.10+**, then clone this repository:
   ```bash
   git clone https://github.com
   cd yt-viral-auto-clipper
   ```
2. Install the Python dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Auto-download 15 viral meme sound effects** (or drop your own `.mp3`/`.wav` files into `memes/` and optional background tracks into `bg_music/`):
   ```bash
   python download_memes.py
   ```
4. Run the clipper on any computer:
   ```bash
   python cut3.py "https://youtu.be" 3
   ```

## Bonus: One-Click Desktop App (macOS Users)

Mac users can also run `./install_mac_app.sh` to build **`YT Clipper.app`** on their Desktop (and run `cd ~/yt_clipper && ./venv/bin/python download_memes.py` to populate its `memes/` folder).
