#!/bin/bash
set -e
mkdir -p ~/yt_clipper/memes ~/yt_clipper/bg_music
cp cut3.py download_memes.py ~/yt_clipper/
cd ~/yt_clipper
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r "$OLDPWD/requirements.txt"
./venv/bin/python download_memes.py

osacompile -o ~/Desktop/"YT Clipper.app" -e '
set modeChoice to choose from list {"1. YouTube Video Link", "2. YouTube Live Stream", "3. Local Video File (Downloads)"} with title "YT Clip Auto Maker" with prompt "Choose your video source:" default items {"1. YouTube Video Link"}
if modeChoice is not false then
    set chosenMode to item 1 of modeChoice
    set liveFlag to "vod"
    if chosenMode starts with "3." then
        set pickedFile to choose file with prompt "Select a video from your Downloads or Mac:" default location (path to downloads folder)
        set videoInput to POSIX path of pickedFile
    else
        set videoInput to text returned of (display dialog "Paste your YouTube link:" default answer "" with title "YT Clip Auto Maker" buttons {"Cancel", "Next"} default button "Next")
        if chosenMode starts with "2." then set liveFlag to "live"
    end if
    if videoInput is not "" then
        set clipChoice to choose from list {"1 Clip", "3 Clips", "5 Clips"} with title "YT Clip Auto Maker" with prompt "How many unique clips do you want?" default items {"3 Clips"}
        if clipChoice is not false then
            set numClips to word 1 of (item 1 of clipChoice)
            display notification "Generating " & numClips & " unique clip(s)... Please wait." with title "YT Clipper Started"
            set pyOut to do shell script "export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH; cd ~/yt_clipper && ./venv/bin/python cut3.py " & quoted form of videoInput & " " & numClips & " " & liveFlag
            set summaryLine to do shell script "echo " & quoted form of pyOut & " | grep \"Done!\" | tail -n 1"
            set latestFiles to do shell script "cd ~/yt_clipper && ls -t clip_*.mp4 | head -n " & numClips
            display notification summaryLine with title "YT Clipper Batch Complete" sound name "Glass"
            display dialog summaryLine & return & return & "New Clips Created:" & return & latestFiles with title "YT Clipper Finished" buttons {"Open Folder"} default button "Open Folder"
            do shell script "cd ~/yt_clipper && open -R \"$(ls -t clip_*.mp4 | head -n 1)\""
        end if
    end if
end if
'
echo "✅ Installed! Double-click 'YT Clipper.app' on your Desktop."
