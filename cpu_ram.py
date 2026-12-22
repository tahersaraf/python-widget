import calendar
import sys
import tkinter as tk
from datetime import datetime

# Colours. KEY is a throwaway shade that Windows turns invisible,
# which is how we get the rounded corners
KEY = "#010203"
PANEL = "#161b26"
TEXT = "#f1f5f9"
MUTED = "#8b96a8"
ACCENT = "#38bdf8"


def create_widget():
    # Without this, text looks blurry on my scaled laptop screen
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)

    root = tk.Tk()
    root.title("Clock & Calendar")
    scale = root.winfo_fpixels("1i") / 96

    # Scale pixel sizes to match the display
    def s(value):
        return int(value * scale)

    # Top right corner, leaving room for the monitor widget above
    w, h = s(240), s(290)
    x = root.winfo_screenwidth() - w - s(24)
    root.geometry(f"{w}x{h}+{x}+{s(156)}")
    # Ditch the title bar, stay on top, slightly see-through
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

    # Shortcut so I don't repeat the font stuff everywhere
    def text(x, y, value, colour=TEXT, size=9, **options):
        canvas.create_text(x, y, text=value, fill=colour,
                           font=("Segoe UI", size), **options)

    # Tkinter has no rounded rectangle, so fake one with 4 circles + 2 boxes
    r, d = s(18), s(36)
    for cx, cy in ((0, 0), (w - d, 0), (0, h - d), (w - d, h - d)):
        canvas.create_oval(cx, cy, cx + d, cy + d, fill=PANEL, outline="")
    canvas.create_rectangle(r, 0, w - r, h, fill=PANEL, outline="")
    canvas.create_rectangle(0, r, w, h - r, fill=PANEL, outline="")

    # Our own minimize and close buttons
    text(w - s(42), s(20), "—", MUTED, anchor="e", tags="min")
    text(w - s(18), s(20), "✕", MUTED, anchor="e", tags="close")

    # Redraws the clock and calendar every second
    def update():
        canvas.delete("live")
        now = datetime.now()
        text(w / 2, s(50), now.strftime("%H:%M:%S"), size=26, tags="live")
        text(w / 2, s(84), now.strftime("%A, %d %B"), MUTED, 10, tags="live")
        text(w / 2, s(115), now.strftime("%B %Y"), ACCENT, 10, tags="live")

        # Weekday headers, Monday first
        column = (w - s(24)) / 7
        for i, day in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
            text(s(12) + column * (i + 0.5), s(139), day, MUTED, tags="live")

        # The days themselves (0 means the day belongs to another month)
        for row, week in enumerate(calendar.monthcalendar(now.year, now.month)):
            for i, number in enumerate(week):
                if number == 0:
                    continue
                cx, cy = s(12) + column * (i + 0.5), s(163) + row * s(22)
                today = number == now.day
                if today:
                    canvas.create_oval(cx - s(11), cy - s(11), cx + s(11), cy + s(11),
                                       fill=ACCENT, outline="", tags="live")
                text(cx, cy, number, PANEL if today else TEXT, tags="live")

        # Wait until the next full second so the clock doesn't drift
        root.after(1000 - now.microsecond // 1000, update)

    # No title bar means we have to handle dragging ourselves
    offset = {"x": 0, "y": 0}

    def start_drag(event):
        offset["x"], offset["y"] = event.x, event.y
        root.focus_force()

    def drag(event):
        root.geometry(f"+{event.x_root - offset['x']}+{event.y_root - offset['y']}")

    # A bit of a hack: borderless windows can't be minimized,
    # so put the title bar back for a moment
    def minimize(event):
        root.overrideredirect(False)
        root.iconify()

    # ...and remove it again when the window comes back
    def restore(event):
        if event.widget is root and root.state() == "normal":
            root.overrideredirect(True)

    # Hook up the mouse and keyboard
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