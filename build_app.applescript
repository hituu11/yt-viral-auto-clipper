set modeChoice to choose from list {"1. YouTube Video Link", "2. YouTube Live Stream", "3. Local Video File (Downloads)"} with title "YT Clip Auto Maker" with prompt "Choose your video source:" default items {"1. YouTube Video Link"}
if modeChoice is not false then
    set chosenMode to item 1 of modeChoice
    set liveFlag to "vod"
    if chosenMode starts with "3." then
        set pickedFile to choose file with prompt "Select a video from your Downloads or Mac:" default location (path to downloads folder)
        set videoInput to POSIX path of pickedFile
    else
        set videoInput to text returned of (display dialog "Paste your YouTube link:" default answer "" with title "YT Clip Auto Maker" buttons {"Cancel", "Next"} default button "Next")
        if chosenMode starts with "2." then
            set liveWin to choose from list {"30 Mins (Recent)", "60 Mins (1 Hour)", "120 Mins (2 Hours)"} with title "Live Stream History" with prompt "How far back from live should it scan?" default items {"60 Mins (1 Hour)"}
            if liveWin is false then return
            set liveMins to word 1 of (item 1 of liveWin)
            set liveFlag to "live:" & liveMins
        end if
    end if
    if videoInput is not "" then
        set clipChoice to choose from list {"1 Clip", "3 Clips", "5 Clips"} with title "YT Clip Auto Maker" with prompt "How many unique clips do you want?" default items {"3 Clips"}
        if clipChoice is not false then
            set numClips to word 1 of (item 1 of clipChoice)
            set durChoice to choose from list {"30 Seconds", "60 Seconds (1 Min)", "90 Seconds (1.5 Min)", "120 Seconds (2 Min)", "Custom Seconds..."} with title "YT Clip Auto Maker" with prompt "Choose clip length:" default items {"60 Seconds (1 Min)"}
            if durChoice is not false then
                set pickedDur to item 1 of durChoice
                if pickedDur starts with "Custom" then
                    set targetSec to text returned of (display dialog "Enter exact clip length in seconds (e.g., 45, 75, 120):" default answer "60" with title "Custom Duration" buttons {"Cancel", "Start"} default button "Start")
                else
                    set targetSec to word 1 of pickedDur
                end if

                set progress total steps to 100
                set progress completed steps to 5
                set progress description to "YT Clipper Processing (" & numClips & " clips)"
                set progress additional description to "Starting... 5%"

                set pyPID to do shell script "export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH; cd ~/yt_clipper && echo '5|Starting...' > progress.txt && ./venv/bin/python cut3.py " & quoted form of videoInput & " " & numClips & " " & targetSec & " " & liveFlag & " > run.log 2>&1 & echo $!"

                set pct to 5
                repeat
                    delay 1
                    try
                        set statusRaw to do shell script "cat ~/yt_clipper/progress.txt"
                        set AppleScript's text item delimiters to "|"
                        set pct to (text item 1 of statusRaw) as integer
                        set stepMsg to text item 2 of statusRaw
                        set AppleScript's text item delimiters to ""
                        set progress completed steps to pct
                        set progress additional description to stepMsg & " (" & pct & "%)"
                    end try
                    set alive to do shell script "kill -0 " & pyPID & " 2>/dev/null && echo yes || echo no"
                    if alive is "no" then exit repeat
                end repeat

                if pct < 100 then
                    set errLog to do shell script "tail -n 8 ~/yt_clipper/run.log"
                    display dialog "Clipper stopped early at " & pct & "%:" & return & return & errLog with title "YT Clipper Log" buttons {"Close"} default button "Close"
                else
                    set progress completed steps to 100
                    set progress additional description to "Complete! (100%)"
                    delay 0.4
                    set summaryLine to do shell script "grep 'Done!' ~/yt_clipper/run.log | tail -n 1"
                    set latestFiles to do shell script "cd ~/Desktop/Viral_Clips && ls -t clip_*.mp4 | head -n " & numClips
                    display notification summaryLine with title "YT Clipper Batch Complete" sound name "Glass"
                    set btnChoice to button returned of (display dialog summaryLine & return & return & "New Clips Saved in Desktop/Viral_Clips:" & return & latestFiles with title "YT Clipper Finished (100%)" buttons {"Close", "Open Folder"} default button "Open Folder")
                    if btnChoice is "Open Folder" then
                        do shell script "cd ~/Desktop/Viral_Clips && open -R \"$(ls -t clip_*.mp4 | head -n 1)\""
                    end if
                end if
            end if
        end if
    end if
end if
