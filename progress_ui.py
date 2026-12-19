import os, sys, subprocess, signal, glob
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

os.chdir(os.path.expanduser("~/yt_clipper"))

root = tk.Tk()
root.title("YT Clip Auto Maker")
root.geometry("540x635")
root.resizable(False, False)
root.attributes("-topmost", True)
root.eval('tk::PlaceWindow . center')

frame_setup = tk.Frame(root, padx=24, pady=18)
frame_setup.pack(fill="both", expand=True)

tk.Label(frame_setup, text="YT Viral Auto-Clipper", font=("Helvetica", 16, "bold")).pack(pady=(0, 12))

row1 = tk.Frame(frame_setup)
row1.pack(fill="x", pady=5)
tk.Label(row1, text="Source Type:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
mode_var = tk.StringVar(value="YouTube Video Link")
mode_cb = ttk.Combobox(row1, textvariable=mode_var, values=["YouTube Video Link", "YouTube Live Stream", "Local Video File"], state="readonly", width=24)
mode_cb.pack(side="right")

row_url = tk.Frame(frame_setup, pady=4)
row_url.pack(fill="x", pady=6)
lbl_url = tk.Label(row_url, text="YouTube URL:", width=13, anchor="w", font=("Helvetica", 12, "bold"))
lbl_url.pack(side="left")
url_var = tk.StringVar()
entry_box = tk.Frame(row_url, bg="#3B82F6", padx=2, pady=2)
entry_box.pack(side="right", fill="x", expand=True)
entry_url = tk.Entry(entry_box, textvariable=url_var, font=("Helvetica", 12), bg="#1E293B", fg="#FFFFFF", insertbackground="#38BDF8", relief="flat", bd=5)
entry_url.pack(side="left", fill="x", expand=True)
entry_url.focus_set()

def paste_clip():
    try:
        url_var.set(root.clipboard_get().strip())
    except Exception:
        pass

btn_paste = tk.Button(entry_box, text="Paste", font=("Helvetica", 10, "bold"), command=paste_clip)
btn_paste.pack(side="right", padx=(2, 2))

def browse_file():
    f = filedialog.askopenfilename(initialdir=os.path.expanduser("~/Downloads"), filetypes=[("Video Files", "*.mp4 *.mov *.mkv *.webm"), ("All Files", "*.*")])
    if f:
        url_var.set(f)

btn_browse = tk.Button(entry_box, text="Browse", font=("Helvetica", 10, "bold"), command=browse_file)

row_live = tk.Frame(frame_setup)
tk.Label(row_live, text="Live History:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
live_var = tk.StringVar(value="60 Mins (1 Hour)")
ttk.Combobox(row_live, textvariable=live_var, values=["30 Mins (Recent)", "60 Mins (1 Hour)", "120 Mins (2 Hours)"], state="readonly", width=24).pack(side="right")

def on_mode_change(event=None):
    m = mode_var.get()
    row_live.pack_forget()
    btn_browse.pack_forget()
    btn_paste.pack_forget()
    if m == "Local Video File":
        lbl_url.config(text="Local Video:")
        btn_browse.pack(side="right", padx=(2, 2))
    elif m == "YouTube Live Stream":
        lbl_url.config(text="Stream URL:")
        btn_paste.pack(side="right", padx=(2, 2))
        row_live.pack(fill="x", pady=5, after=row_url)
    else:
        lbl_url.config(text="YouTube URL:")
        btn_paste.pack(side="right", padx=(2, 2))

mode_cb.bind("<<ComboboxSelected>>", on_mode_change)

row_cnt = tk.Frame(frame_setup)
row_cnt.pack(fill="x", pady=5)
tk.Label(row_cnt, text="Number of Clips:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
cnt_var = tk.StringVar(value="3 Clips")
ttk.Combobox(row_cnt, textvariable=cnt_var, values=["1 Clip", "3 Clips", "5 Clips"], state="readonly", width=24).pack(side="right")

row_dur = tk.Frame(frame_setup)
row_dur.pack(fill="x", pady=5)
tk.Label(row_dur, text="Clip Length:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
dur_var = tk.StringVar(value="60 Seconds (1 Min)")
dur_cb = ttk.Combobox(row_dur, textvariable=dur_var, values=["15 Seconds", "30 Seconds", "60 Seconds (1 Min)", "90 Seconds (1.5 Min)", "120 Seconds (2 Min)", "Custom Seconds..."], state="readonly", width=24)
dur_cb.pack(side="right")

row_cust = tk.Frame(frame_setup)
tk.Label(row_cust, text="Custom Seconds:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
cust_var = tk.StringVar(value="45")
tk.Entry(row_cust, textvariable=cust_var, width=26).pack(side="right")

def on_dur_change(event=None):
    if dur_var.get().startswith("Custom"):
        row_cust.pack(fill="x", pady=5, after=row_dur)
    else:
        row_cust.pack_forget()

dur_cb.bind("<<ComboboxSelected>>", on_dur_change)

row_rng = tk.Frame(frame_setup)
row_rng.pack(fill="x", pady=5)
tk.Label(row_rng, text="Time Range:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
rng_box = tk.Frame(row_rng)
rng_box.pack(side="right")
start_ts_var = tk.StringVar(value="")
end_ts_var = tk.StringVar(value="")
def bind_auto_colon(entry_w, var):
    def on_key(e):
        if e.keysym in ("BackSpace", "Delete", "Left", "Right", "Tab"):
            return
        digits = "".join(ch for ch in var.get() if ch.isdigit())[:6]
        if len(digits) <= 2:
            fmt = digits
        elif len(digits) <= 4:
            fmt = f"{digits[:-2]}:{digits[-2:]}"
        else:
            fmt = f"{digits[:-4]}:{digits[-4:-2]}:{digits[-2:]}"
        if var.get() != fmt:
            var.set(fmt)
            entry_w.icursor(tk.END)
    entry_w.bind("<KeyRelease>", on_key)

ent_st = tk.Entry(rng_box, textvariable=start_ts_var, width=9, justify="center")
ent_st.pack(side="left")
bind_auto_colon(ent_st, start_ts_var)
tk.Label(rng_box, text=" : ", font=("Helvetica", 11, "bold")).pack(side="left")
ent_en = tk.Entry(rng_box, textvariable=end_ts_var, width=9, justify="center")
ent_en.pack(side="left")
bind_auto_colon(ent_en, end_ts_var)
tk.Label(rng_box, text=" (opt)", font=("Helvetica", 10), fg="#64748B").pack(side="left")

row_hi = tk.Frame(frame_setup)
row_hi.pack(fill="x", pady=6)
tk.Label(row_hi, text="Highlight Edits:", width=12, anchor="w", font=("Helvetica", 12)).pack(side="left")

hi_box = tk.Frame(row_hi)
hi_box.pack(side="left", fill="x", expand=True)

hi_start_var = tk.BooleanVar(value=True)
start_sec_var = tk.StringVar(value="5s")
tk.Checkbutton(hi_box, text="Start Hook", variable=hi_start_var, font=("Helvetica", 11)).pack(side="left")
ttk.Combobox(hi_box, textvariable=start_sec_var, values=["3s", "5s", "10s", "15s"], state="readonly", width=4).pack(side="left", padx=(2, 12))

hi_end_var = tk.BooleanVar(value=True)
end_sec_var = tk.StringVar(value="5s")
tk.Checkbutton(hi_box, text="End Punch", variable=hi_end_var, font=("Helvetica", 11)).pack(side="left")
ttk.Combobox(hi_box, textvariable=end_sec_var, values=["3s", "5s", "10s", "15s"], state="readonly", width=4).pack(side="left", padx=(2, 0))

row_sfx = tk.Frame(frame_setup)
row_sfx.pack(fill="x", pady=5)
tk.Label(row_sfx, text="Audio Effects:", width=12, anchor="w", font=("Helvetica", 12)).pack(side="left")
sfx_box = tk.Frame(row_sfx)
sfx_box.pack(side="left", fill="x", expand=True)
meme_sfx_var = tk.BooleanVar(value=True)
trans_sfx_var = tk.BooleanVar(value=True)
tk.Checkbutton(sfx_box, text="Meme SFX", variable=meme_sfx_var, font=("Helvetica", 11)).pack(side="left", padx=(0, 28))
tk.Checkbutton(sfx_box, text="Transition SFX", variable=trans_sfx_var, font=("Helvetica", 11)).pack(side="left")

row_cap = tk.Frame(frame_setup)
row_cap.pack(fill="x", pady=5)
tk.Label(row_cap, text="Video Captions:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
cap_mode_var = tk.StringVar(value="According to Video")
cap_mode_cb = ttk.Combobox(row_cap, textvariable=cap_mode_var, values=["According to Video", "Custom Caption", "Off (No Captions)"], state="readonly", width=24)
cap_mode_cb.pack(side="right")

row_cust_cap = tk.Frame(frame_setup)
tk.Label(row_cust_cap, text="Custom Caption:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
cust_cap_var = tk.StringVar(value="")
tk.Entry(row_cust_cap, textvariable=cust_cap_var, width=26).pack(side="right")

def on_cap_mode_change(event=None):
    if cap_mode_var.get() == "Custom Caption":
        row_cust_cap.pack(fill="x", pady=5, after=row_cap)
    else:
        row_cust_cap.pack_forget()

cap_mode_cb.bind("<<ComboboxSelected>>", on_cap_mode_change)

row_bg = tk.Frame(frame_setup)
row_bg.pack(fill="x", pady=5)
tk.Label(row_bg, text="BG Music Vol:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
bg_vol_var = tk.StringVar(value="6% (Default)")
ttk.Combobox(row_bg, textvariable=bg_vol_var, values=["0% (Mute)", "4%", "6% (Default)", "10%", "15%"], state="readonly", width=24).pack(side="right")

row_plat = tk.Frame(frame_setup)
row_plat.pack(fill="x", pady=5)
tk.Label(row_plat, text="Export Quality:", width=14, anchor="w", font=("Helvetica", 12)).pack(side="left")
plat_var = tk.StringVar(value="All Platforms (IG, YT, TikTok, FB)")
ttk.Combobox(row_plat, textvariable=plat_var, values=["All Platforms (IG, YT, TikTok, FB)", "Instagram & FB Reels (10M)", "YouTube Shorts Max (18M)"], state="readonly", width=24).pack(side="right")

row_pro = tk.Frame(frame_setup)
row_pro.pack(fill="x", pady=5)
tk.Label(row_pro, text="Pro Extras:", width=12, anchor="w", font=("Helvetica", 12)).pack(side="left")
pro_box = tk.Frame(row_pro)
pro_box.pack(side="left", fill="x", expand=True)
cap_gen_var = tk.BooleanVar(value=True)
tk.Checkbutton(pro_box, text="Auto Caption & Hashtags", variable=cap_gen_var, font=("Helvetica", 11)).pack(side="left")

def start_clipping():
    src = url_var.get().strip()
    if not src:
        messagebox.showwarning("Missing Input", "Please paste a link or select a local video file first.")
        return
    num_clips = cnt_var.get().split()[0]
    if dur_var.get().startswith("Custom"):
        raw_c = cust_var.get().strip()
        target_sec = str(max(10, int(raw_c))) if raw_c.isdigit() else "45"
    else:
        target_sec = dur_var.get().split()[0]
    live_flag = f"live:{live_var.get().split()[0]}" if mode_var.get() == "YouTube Live Stream" else "vod"

    frame_setup.destroy()
    root.geometry("420x140")
    root.eval('tk::PlaceWindow . center')

    with open("progress.txt", "w") as f:
        f.write("5|Starting clipper...")

    tk.Label(root, text="Processing Your Clips...", font=("Helvetica", 14, "bold")).pack(pady=(16, 6))
    bar = ttk.Progressbar(root, orient="horizontal", length=360, mode="determinate", maximum=100)
    bar.pack(pady=4)
    lbl_status = tk.Label(root, text="Starting... (5%)", font=("Helvetica", 11))
    lbl_status.pack(pady=(4, 10))

    extra_flags = []
    st_t, en_t = start_ts_var.get().strip(), end_ts_var.get().strip()
    if st_t or en_t:
        extra_flags.append(f"range:{st_t}-{en_t}")
    if hi_start_var.get(): extra_flags.append(f"hi_start:{start_sec_var.get().replace('s', '')}")
    if hi_end_var.get(): extra_flags.append(f"hi_end:{end_sec_var.get().replace('s', '')}")
    if not meme_sfx_var.get(): extra_flags.append("no_meme")
    if not trans_sfx_var.get(): extra_flags.append("no_trans")
    if cap_gen_var.get(): extra_flags.append("gen_captions")
    cm = cap_mode_var.get()
    if cm == "Off (No Captions)":
        extra_flags.append("cap_mode:off")
    elif cm == "Custom Caption":
        extra_flags.append("cap_mode:custom")
        if cust_cap_var.get().strip():
            extra_flags.append("custom_cap:" + cust_cap_var.get().strip())
    else:
        extra_flags.append("cap_mode:video")
    bg_pct = bg_vol_var.get().split("%")[0].strip()
    if bg_pct.isdigit():
        extra_flags.append(f"bg_vol:{bg_pct}")
    pv = plat_var.get()
    if pv.startswith("Instagram"):
        extra_flags.append("platform:ig_fb")
    elif pv.startswith("YouTube"):
        extra_flags.append("platform:yt_shorts")
    else:
        extra_flags.append("platform:universal")
    cmd = ["./venv/bin/python", "cut3.py", src, num_clips, target_sec, live_flag] + extra_flags
    log_f = open("run.log", "w")
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    proc = subprocess.Popen(cmd, stdout=log_f, stderr=subprocess.STDOUT, **kw)
    active_proc["p"] = proc
    state = {"shown": 5}

    def poll():
        target_pct, msg = 5, "Working..."
        try:
            raw = open("progress.txt").read().strip()
            if "|" in raw:
                p_str, msg = raw.split("|", 1)
                target_pct = int(p_str)
        except Exception:
            pass
        if target_pct > state["shown"]:
            state["shown"] = target_pct
        elif state["shown"] >= 40 and state["shown"] < 98:
            state["shown"] += 1
        cur = state["shown"]
        clean_msg = msg.split("(")[0].strip()
        bar["value"] = cur
        lbl_status.config(text=f"{clean_msg}... ({cur}%)")

        if proc.poll() is not None:
            log_f.close()
            bar["value"] = 100
            lbl_status.config(text="Done! (100%)")
            root.update()
            root.destroy()
            if (proc.returncode or 0) == 0:
                done_line = ""
                try:
                    for ln in open("run.log"):
                        if "Done!" in ln:
                            done_line = ln.strip()
                except Exception:
                    pass
                msg_box = done_line.replace("~/yt_clipper/", "Desktop/Viral_Clips/") if done_line else f"Done! {num_clips} clip(s) saved in Desktop/Viral_Clips/"
                cap_text = ""
                if os.path.exists("captions.txt"):
                    cap_text = open("captions.txt").read().strip()

                subprocess.run(["osascript", "-e", f'display notification "{msg_box}" with title "YT Clipper Done" sound name "Glass"'])

                fin = tk.Tk()
                fin.title("YT Clipper Ready")
                fin.geometry("500x325" if cap_text else "460x155")
                fin.resizable(False, False)
                fin.attributes("-topmost", True)
                fin.eval('tk::PlaceWindow . center')

                tk.Label(fin, text=f"✅ {msg_box}", font=("Helvetica", 12, "bold"), wraplength=460, justify="left").pack(pady=(14, 8), padx=16, anchor="w")

                if cap_text:
                    tk.Label(fin, text="Matched Captions & Hashtags:", font=("Helvetica", 11, "bold"), fg="#38BDF8").pack(padx=16, anchor="w")
                    txt_box = tk.Text(fin, height=8, width=56, font=("Helvetica", 11), wrap="word", bg="#1E293B", fg="#F8FAFC", padx=8, pady=6)
                    txt_box.insert("1.0", cap_text)
                    txt_box.config(state="disabled")
                    txt_box.pack(pady=(4, 10), padx=16)

                f_btns = tk.Frame(fin)
                f_btns.pack(pady=(4, 12))
                if cap_text:
                    def copy_caps():
                        fin.clipboard_clear()
                        fin.clipboard_append(cap_text)
                        btn_cp.config(text="✓ Copied!")
                    btn_cp = tk.Button(f_btns, text="Copy Captions", width=14, command=copy_caps)
                    btn_cp.pack(side="left", padx=6)
                def open_dir():
                    subprocess.run(["bash", "-c", 'cd ~/Desktop/Viral_Clips && open -R "$(ls -t clip_*.mp4 | head -n 1)"'])
                tk.Button(f_btns, text="Open Folder", width=12, command=open_dir).pack(side="left", padx=6)
                tk.Button(f_btns, text="Close", width=10, command=fin.destroy).pack(side="left", padx=6)
                fin.mainloop()
            else:
                short_err = "Render failed. Check ~/yt_clipper/run.log for details."
                try:
                    skip = ("subprocess.CalledProcessError", "output=stdout", "raise CalledProcessError", "return run(")
                    lines = [ln.strip() for ln in open("run.log") if ln.strip() and not any(k in ln for k in skip)]
                    if lines:
                        short_err = lines[-1][:180].replace('"', "'")
                except Exception:
                    pass
                subprocess.run(["osascript", "-e", f'display dialog "Stopped: {short_err}" with title "YT Clipper" buttons {{"Close"}} default button "Close"'])
            return
        root.after(400, poll)

    root.after(200, poll)

active_proc = {"p": None}

def stop_and_reset():
    p = active_proc.get("p")
    if p and p.poll() is None:
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    if os.name == "nt":
        for exe in ("ffmpeg.exe", "yt-dlp.exe"):
            subprocess.run(["taskkill", "/F", "/IM", exe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.run(["pkill", "-9", "-f", "cut3.py|yt-dlp|ffmpeg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for pat in ("source_*", "*.part", "*.ytdl"):
        for f in glob.glob(pat):
            try:
                os.remove(f)
            except Exception:
                pass
    try:
        open("progress.txt", "w").write("0|Ready")
    except Exception:
        pass
    active_proc["p"] = None
    bar["value"] = 0
    lbl_status.config(text="Stopped & Reset (0%)")

btn_row = tk.Frame(frame_setup)
btn_row.pack(pady=(14, 0))
tk.Button(btn_row, text="Close", width=8, command=root.destroy).pack(side="left", padx=5)
tk.Button(btn_row, text="Stop / Reset", width=11, fg="#DC2626", command=stop_and_reset).pack(side="left", padx=5)
tk.Button(btn_row, text="Start Clipping", width=13, command=start_clipping).pack(side="right", padx=5)

tk.Label(frame_setup, text="by Hituu11", font=("Helvetica", 9, "italic"), fg="#FFE600").place(relx=1.0, rely=1.0, anchor="se")

root.mainloop()
