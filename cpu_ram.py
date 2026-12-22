import sys
import tkinter as tk
import psutil

KEY = "#010203"      # this exact colour becomes fully see-through (Windows)
PANEL = "#161b26"
TRACK = "#2b3342"
TEXT = "#f1f5f9"
MUTED = "#8b96a8"
CPU = "#38bdf8"
RAM = "#a78bfa"
HOT = "#fb7185"      # bar colour at 85% or above


def create_monitor():
    if sys.platform == "win32":  # keeps text sharp on scaled displays
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)

    root = tk.Tk()
    scale = root.winfo_fpixels("1i") / 96

    def s(value):
        return int(value * scale)

    w, h = s(240), s(116)
    x = root.winfo_screenwidth() - w - s(24)
    root.geometry(f"{w}x{h}+{x}+{s(24)}")   # start at the top right
    root.overrideredirect(True)             # no title bar
    root.attributes("-topmost", True)       # always on top
    root.attributes("-alpha", 0.88)         # translucency
    root.configure(bg=KEY)
    try:
        root.attributes("-transparentcolor", KEY)  # clear corners
    except tk.TclError:
        root.configure(bg=PANEL)

    canvas = tk.Canvas(root, width=w, height=h, bg=root["bg"], highlightthickness=0)
    canvas.pack()

    def pill(x1, y1, x2, y2, r, colour):
        """Draw a rounded rectangle from circles and two rectangles."""
        d = 2 * r
        for cx, cy in ((x1, y1), (x2 - d, y1), (x1, y2 - d), (x2 - d, y2 - d)):
            canvas.create_oval(cx, cy, cx + d, cy + d, fill=colour, outline="")
        canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=colour, outline="")
        canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=colour, outline="")

    pill(0, 0, w, h, s(18), PANEL)
    canvas.create_text(s(18), s(20), text="System", anchor="w",
                       fill=MUTED, font=("Segoe UI", 9))
    canvas.create_text(w - s(18), s(20), text="✕", anchor="e",
                       fill=MUTED, font=("Segoe UI", 9), tags="close")

    canvas.create_text(w - s(42), s(20), text="—", anchor="e",
                       fill=MUTED, font=("Segoe UI", 9), tags="min")

    def minimize(event):
        root.overrideredirect(False)  # Windows can't minimize a borderless window
        root.iconify()

    def restore(event):
        if event.widget is root and root.state() == "normal":
            root.overrideredirect(True)

    def draw_metric(name, percent, y, colour):
        left, right = s(18), w - s(18)
        colour = HOT if percent >= 85 else colour
        canvas.create_text(left, y, text=name, anchor="w", fill=TEXT,
                           font=("Segoe UI", 10), tags="live")
        canvas.create_text(right, y, text=f"{percent:.0f}%", anchor="e", fill=TEXT,
                           font=("Segoe UI Semibold", 11), tags="live")
        top, bottom = y + s(12), y + s(18)
        canvas.create_rectangle(left, top, right, bottom, fill=TRACK,
                                outline="", tags="live")
        canvas.create_rectangle(left, top, left + (right - left) * percent / 100,
                                bottom, fill=colour, outline="", tags="live")

    def update_metrics():
        canvas.delete("live")  # redraw only the changing parts
        draw_metric("CPU", psutil.cpu_percent(), s(46), CPU)
        draw_metric("RAM", psutil.virtual_memory().percent, s(82), RAM)
        root.after(1000, update_metrics)

    # Without a title bar, we handle dragging and closing ourselves
    offset = {"x": 0, "y": 0}

    def start_drag(event):
        offset["x"], offset["y"] = event.x, event.y
        root.focus_force()

    def drag(event):
        root.geometry(f"+{event.x_root - offset['x']}+{event.y_root - offset['y']}")

    canvas.bind("<Button-1>", start_drag)
    canvas.bind("<B1-Motion>", drag)
    canvas.tag_bind("close", "<Button-1>", lambda e: root.destroy())
    canvas.tag_bind("min", "<Button-1>", minimize)
    root.bind("<Map>", restore)
    root.bind("<Escape>", lambda e: root.destroy())

    psutil.cpu_percent()  # first reading is always 0, so discard it
    root.after(200, update_metrics)
    root.mainloop()


if __name__ == "__main__":
    create_monitor()