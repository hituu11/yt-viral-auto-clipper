import os, sys, subprocess

subprocess.Popen(["osascript", "-e", "tell application \"YT Clipper\" to quit"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
os.chdir(os.path.expanduser("~/yt_clipper"))
with open("progress.txt", "w") as f:
    f.write("5|Starting clipper...")

cmd = ["./venv/bin/python", "cut3.py"] + sys.argv[1:]
log_f = open("run.log", "w")
proc = subprocess.Popen(cmd, stdout=log_f, stderr=subprocess.STDOUT)

try:
    import tkinter as tk
    from tkinter import ttk
    root = tk.Tk()
    root.title("YT Clipper")
    root.geometry("420x135")
    root.resizable(False, False)
    root.attributes("-topmost", True)
    root.eval('tk::PlaceWindow . center')

    tk.Label(root, text="Processing Your Clips...", font=("Helvetica", 14, "bold")).pack(pady=(14, 6))
    bar = ttk.Progressbar(root, orient="horizontal", length=360, mode="determinate", maximum=100)
    bar.pack(pady=4)
    lbl_status = tk.Label(root, text="Starting... (5%)", font=("Helvetica", 11))
    lbl_status.pack(pady=(4, 10))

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
            bar["value"] = 100
            lbl_status.config(text="Done! (100%)")
            root.after(400, root.destroy)
            return
        root.after(400, poll)

    root.after(200, poll)
    root.mainloop()
except Exception:
    proc.wait()

log_f.close()
sys.exit(proc.returncode or 0)
