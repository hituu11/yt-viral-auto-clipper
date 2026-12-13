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
3. Add your `.mp3` or `.wav` meme sound effects inside the `memes/` folder.
4. Run the clipper on any computer:
   ```bash
   python cut3.py "https://youtu.be" 3
   ```

## Bonus: One-Click Desktop App (macOS Users)

Mac users can also run `./install_mac_app.sh` to create **`YT Clipper.app`** on their Desktop for point-and-click clipping without opening Terminal.
