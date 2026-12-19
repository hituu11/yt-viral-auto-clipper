import glob, os, signal, subprocess, sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

os.chdir(os.path.expanduser("~/yt_clipper"))

root = tk.Tk()
root.title("YT Clip Auto Maker")
root.geometry("540x635")
root.resizable(False, False)
root.attributes("-topmost", True)
root.eval("tk::PlaceWindow . center")

frame_setup = tk.Frame(root, padx=24, pady=18)
frame_setup.pack(fill="both", expand=True)

tk.Label(
    frame_setup, text="YT Viral Auto-Clipper", font=("Helvetica", 16, "bold")
).pack(pady=(0, 12))

row1 = tk.Frame(frame_setup)
row1.pack(fill="x", pady=5)
tk.Label(
    row1, text="Source Type:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
mode_var = tk.StringVar(value="YouTube Video Link")
mode_cb = ttk.Combobox(
    row1,
    textvariable=mode_var,
    values=["YouTube Video Link", "YouTube Live Stream", "Local Video File"],
    state="readonly",
    width=24,
)
mode_cb.pack(side="right")

row_url = tk.Frame(frame_setup, pady=4)
row_url.pack(fill="x", pady=6)
lbl_url = tk.Label(
    row_url,
    text="YouTube URL:",
    width=13,
    anchor="w",
    font=("Helvetica", 12, "bold"),
)
lbl_url.pack(side="left")
url_var = tk.StringVar()
entry_box = tk.Frame(row_url, bg="#3B82F6", padx=2, pady=2)
entry_box.pack(side="right", fill="x", expand=True)
entry_url = tk.Entry(
    entry_box,
    textvariable=url_var,
    font=("Helvetica", 12),
    bg="#1E293B",
    fg="#FFFFFF",
    insertbackground="#38BDF8",
    relief="flat",
    bd=5,
)
entry_url.pack(side="left", fill="x", expand=True)
entry_url.focus_set()


def paste_clip():
  try:
    url_var.set(root.clipboard_get().strip())
  except Exception:
    pass


btn_paste = tk.Button(
    entry_box, text="Paste", font=("Helvetica", 10, "bold"), command=paste_clip
)
btn_paste.pack(side="right", padx=(2, 2))


def browse_file():
  f = filedialog.askopenfilename(
      initialdir=os.path.expanduser("~/Downloads"),
      filetypes=[
          ("Video Files", "*.mp4 *.mov *.mkv *.webm"),
          ("All Files", "*.*"),
      ],
  )
  if f:
    url_var.set(f)


btn_browse = tk.Button(
    entry_box, text="Browse", font=("Helvetica", 10, "bold"), command=browse_file
)

row_live = tk.Frame(frame_setup)
tk.Label(
    row_live, text="Live History:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
live_var = tk.StringVar(value="60 Mins (1 Hour)")
ttk.Combobox(
    row_live,
    textvariable=live_var,
    values=["30 Mins (Recent)", "60 Mins (1 Hour)", "120 Mins (2 Hours)"],
    state="readonly",
    width=24,
).pack(side="right")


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
tk.Label(
    row_cnt, text="Number of Clips:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
cnt_var = tk.StringVar(value="3 Clips")
ttk.Combobox(
    row_cnt,
    textvariable=cnt_var,
    values=["1 Clip", "3 Clips", "5 Clips"],
    state="readonly",
    width=24,
).pack(side="right")

row_dur = tk.Frame(frame_setup)
row_dur.pack(fill="x", pady=5)
tk.Label(
    row_dur, text="Clip Length:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
dur_var = tk.StringVar(value="60 Seconds (1 Min)")
dur_cb = ttk.Combobox(
    row_dur,
    textvariable=dur_var,
    values=[
        "15 Seconds",
        "30 Seconds",
        "60 Seconds (1 Min)",
        "90 Seconds (1.5 Min)",
        "120 Seconds (2 Min)",
        "Custom Seconds...",
    ],
    state="readonly",
    width=24,
)
dur_cb.pack(side="right")

row_cust = tk.Frame(frame_setup)
tk.Label(
    row_cust, text="Custom Seconds:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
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
tk.Label(
    row_rng, text="Time Range:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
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
tk.Label(rng_box, text=" (opt)", font=("Helvetica", 10), fg="#64748B").pack(
    side="left"
)

row_hi = tk.Frame(frame_setup)
row_hi.pack(fill="x", pady=6)
tk.Label(
    row_hi, text="Highlight Edits:", width=12, anchor="w", font=("Helvetica", 12)
).pack(side="left")

hi_box = tk.Frame(row_hi)
hi_box.pack(side="left", fill="x", expand=True)

hi_start_var = tk.BooleanVar(value=True)
start_sec_var = tk.StringVar(value="5s")
tk.Checkbutton(
    hi_box, text="Start Hook", variable=hi_start_var, font=("Helvetica", 11)
).pack(side="left")
ttk.Combobox(
    hi_box,
    textvariable=start_sec_var,
    values=["3s", "5s", "10s", "15s"],
    state="readonly",
    width=4,
).pack(side="left", padx=(2, 12))

hi_end_var = tk.BooleanVar(value=True)
end_sec_var = tk.StringVar(value="5s")
tk.Checkbutton(
    hi_box, text="End Punch", variable=hi_end_var, font=("Helvetica", 11)
).pack(side="left")
ttk.Combobox(
    hi_box,
    textvariable=end_sec_var,
    values=["3s", "5s", "10s", "15s"],
    state="readonly",
    width=4,
).pack(side="left", padx=(2, 0))

row_sfx = tk.Frame(frame_setup)
row_sfx.pack(fill="x", pady=5)
tk.Label(
    row_sfx, text="Audio Effects:", width=12, anchor="w", font=("Helvetica", 12)
).pack(side="left")
sfx_box = tk.Frame(row_sfx)
sfx_box.pack(side="left", fill="x", expand=True)
meme_sfx_var = tk.BooleanVar(value=True)
trans_sfx_var = tk.BooleanVar(value=True)
tk.Checkbutton(
    sfx_box, text="Meme SFX", variable=meme_sfx_var, font=("Helvetica", 11)
).pack(side="left", padx=(0, 28))
tk.Checkbutton(
    sfx_box,
    text="Transition SFX",
    variable=trans_sfx_var,
    font=("Helvetica", 11),
).pack(side="left")

row_cap = tk.Frame(frame_setup)
row_cap.pack(fill="x", pady=5)
tk.Label(
    row_cap, text="Video Captions:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
cap_mode_var = tk.StringVar(value="According to Video")
cap_mode_cb = ttk.Combobox(
    row_cap,
    textvariable=cap_mode_var,
    values=["According to Video", "Custom Caption", "Off (No Captions)"],
    state="readonly",
    width=24,
)
cap_mode_cb.pack(side="right")

row_cust_cap = tk.Frame(frame_setup)
tk.Label(
    row_cust_cap,
    text="Custom Caption:",
    width=14,
    anchor="w",
    font=("Helvetica", 12),
).pack(side="left")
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
tk.Label(
    row_bg, text="BG Music Vol:", width=14, anchor="w", font=("Helvetica", 12)
).pack(side="left")
bg_vol_var = tk.StringVar(value="6% (Default)")
ttk.Combobox(
    row_bg,
    textvariable=bg_vol_var,
    values=["0% (Mute)", "4%", "6% (Default)", "10%", "15%"],
    state="readonly",
    width=24,
).pack(side="right")

row_plat = tk.Frame(frame_setup)
row_plat.pack(fill="x", pady=5)
tk.Label(
    row_plat,
    text="Export Quality:",
    width=14,
    anchor="w",
    font=("Helvetica", 12),
).pack(side="left")
plat_var = tk.StringVar(value="All Platforms (IG, YT, TikTok, FB)")
ttk.Combobox(
    row_plat,
    textvariable=plat_var,
    values=[
        "All Platforms (IG, YT, TikTok, FB)",
        "Instagram & FB Reels (10M)",
        "YouTube Shorts Max (18M)",
    ],
    state="readonly",
    width=24,
).pack(side="right")

row_pro = tk.Frame(frame_setup)
row_pro.pack(fill="x", pady=5)
tk.Label(
    row_pro, text="Pro Extras:", width=12, anchor="w", font=("Helvetica", 12)
).pack(side="left")
pro_box = tk.Frame(row_pro)
pro_box.pack(side="left", fill="x", expand=True)
cap_gen_var = tk.BooleanVar(value=True)
tk.Checkbutton(
    pro_box,
    text="Auto Caption & Hashtags",
    variable=cap_gen_var,
    font=("Helvetica", 11),
).pack(side="left")

active_proc = {"p": None, "cancelled": False}

frame_prog = tk.Frame(root, padx=24, pady=18)
tk.Label(
    frame_prog, text="Processing Your Clips...", font=("Helvetica", 14, "bold")
).pack(pady=(6, 8))
bar = ttk.Progressbar(
    frame_prog, orient="horizontal", length=360, mode="determinate", maximum=100
)
bar.pack(pady=4)
