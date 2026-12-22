import calendar
import sys
import tkinter as tk
from datetime import datetime

KEY = "#010203"
PANEL = "#161b26"
TEXT = "#f1f5f9"
MUTED = "#8b96a8"
ACCENT = "#38bdf8"


def create_widget():
    if sys.platform == "win32":  
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)

    root = tk.Tk()
    root.title("Clock & Calendar")
    scale = root.winfo_fpixels("1i") / 96

    def s(value):
        return int(value * scale)

    w, h = s(240), s(290)
    x = root.winfo_screenwidth() - w - s(24)
    root.geometry(f"{w}x{h}+{x}+{s(156)}")
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.88)
    root.configure(bg=KEY)
    try:
        root.attributes("-transparentcolor", KEY)
    except tk.TclError:
        root.configure(bg=PANEL)

    canvas = tk.Canvas(root, width=w, height=h, bg=root["bg"], highlightthickness=0)
    canvas.pack()

    def text(x, y, value, colour=TEXT, size=9, **options):
        canvas.create_text(x, y, text=value, fill=colour,
                           font=("Segoe UI", size), **options)

    # Rounded background
    r, d = s(18), s(36)
    for cx, cy in ((0, 0), (w - d, 0), (0, h - d), (w - d, h - d)):
        canvas.create_oval(cx, cy, cx + d, cy + d, fill=PANEL, outline="")
    canvas.create_rectangle(r, 0, w - r, h, fill=PANEL, outline="")
    canvas.create_rectangle(0, r, w, h - r, fill=PANEL, outline="")

    text(w - s(42), s(20), "—", MUTED, anchor="e", tags="min")
    text(w - s(18), s(20), "✕", MUTED, anchor="e", tags="close")

    def update():
        canvas.delete("live")
        now = datetime.now()
        text(w / 2, s(50), now.strftime("%H:%M:%S"), size=26, tags="live")
        text(w / 2, s(84), now.strftime("%A, %d %B"), MUTED, 10, tags="live")
        text(w / 2, s(115), now.strftime("%B %Y"), ACCENT, 10, tags="live")

        column = (w - s(24)) / 7
        for i, day in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
            text(s(12) + column * (i + 0.5), s(139), day, MUTED, tags="live")

        for row, week in enumerate(calendar.monthcalendar(now.year, now.month)):
            for i, number in enumerate(week):
                if number == 0:  # blank cell outside this month
                    continue
                cx, cy = s(12) + column * (i + 0.5), s(163) + row * s(22)
                today = number == now.day
                if today:
                    canvas.create_oval(cx - s(11), cy - s(11), cx + s(11), cy + s(11),
                                       fill=ACCENT, outline="", tags="live")
                text(cx, cy, number, PANEL if today else TEXT, tags="live")

        root.after(1000 - now.microsecond // 1000, update)  # tick on the second

    offset = {"x": 0, "y": 0}

    def start_drag(event):
        offset["x"], offset["y"] = event.x, event.y
        root.focus_force()

    def drag(event):
        root.geometry(f"+{event.x_root - offset['x']}+{event.y_root - offset['y']}")

    def minimize(event):
        root.overrideredirect(False)  # Windows can't minimize a borderless window
        root.iconify()

    def restore(event):
        if event.widget is root and root.state() == "normal":
            root.overrideredirect(True)

    canvas.bind("<Button-1>", start_drag)
    canvas.bind("<B1-Motion>", drag)
    canvas.tag_bind("min", "<Button-1>", minimize)
    canvas.tag_bind("close", "<Button-1>", lambda e: root.destroy())
    root.bind("<Map>", restore)
    root.bind("<Escape>", lambda e: root.destroy())

    update()
    root.mainloop()


if __name__ == "__main__":
    create_widget()