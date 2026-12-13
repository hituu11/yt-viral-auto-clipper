#!/bin/bash
set -e
mkdir -p ~/yt_clipper/memes ~/yt_clipper/bg_music
cp cut3.py download_memes.py build_app.applescript progress_ui.py ~/yt_clipper/
cd ~/yt_clipper
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r "$OLDPWD/requirements.txt"
./venv/bin/python download_memes.py
osacompile -o ~/Desktop/"YT Clipper.app" ~/yt_clipper/build_app.applescript
echo "Installed! Double-click 'YT Clipper.app' on your Desktop."
