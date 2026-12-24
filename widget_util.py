"""All that the widgets have in common lives here."""
import sys
import tkinter as tk

# colours
KEY = "#010203"      # Windows makes this exact shade invisible
PANEL = "#161b26"
TRACK = "#2b3342"
TEXT = "#f1f5f9"
MUTED = "#8b96a8"
BLUE = "#38bdf8"
PURPLE = "#a78bfa"
PINK = "#fb7185"


class Widget:
    def __init__(self, title, height, top):
        # stops the text looking blurry on scaled screens
        # (has to happen before the window is created)
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)

        self.root = tk.Tk()
        self.root.title(title)
        self.scale = self.root.winfo_fpixels("1i") / 96
        self.width = 240
        self.pinned = False  # starts unpinned, click the pin to keep it on top

        # park it in the top right corner
        w, h = self.s(self.width), self.s(height)
        x = self.root.winfo_screenwidth() - w - self.s(24)
        self.root.geometry(f"{w}x{h}+{x}+{self.s(top)}")

        # no title bar, a bit see-through
        self.root.overrideredirect(True)
        self.root.attributes("-alpha", 0.88)

        self.canvas = tk.Canvas(self.root, width=w, height=h, bg=KEY,
                                highlightthickness=0)
        self.canvas.pack()
        try:
            self.root.attributes("-transparentcolor", KEY)
        except tk.TclError:  # not on Windows, so just skip the rounded look
            self.canvas.config(bg=PANEL)

        self._draw_background(height)
        self._draw_buttons()
        self._bind_events()

    def s(self, value):
        """Scale a size to match the screen."""
        return int(value * self.scale)

    # drawing helpers. they take normal sizes and do the scaling for you
    def text(self, x, y, value, colour=TEXT, size=9, anchor="center", tags="live"):
        self.canvas.create_text(self.s(x), self.s(y), text=value, fill=colour,
                                font=("Segoe UI", size), anchor=anchor, tags=tags)

    def box(self, x1, y1, x2, y2, colour, tags="live"):
        self.canvas.create_rectangle(self.s(x1), self.s(y1), self.s(x2), self.s(y2),
                                     fill=colour, outline="", tags=tags)

    def circle(self, x, y, radius, colour, tags="live"):
        self.canvas.create_oval(self.s(x - radius), self.s(y - radius),
                                self.s(x + radius), self.s(y + radius),
                                fill=colour, outline="", tags=tags)

    def _draw_background(self, height):
        # tkinter has no rounded rectangle, so fake it: 4 circles + 2 boxes
        r, w = 18, self.width
        for x, y in ((r, r), (w - r, r), (r, height - r), (w - r, height - r)):
            self.circle(x, y, r, PANEL, tags="bg")
        self.box(r, 0, w - r, height, PANEL, tags="bg")
        self.box(0, r, w, height - r, PANEL, tags="bg")

    def _draw_buttons(self):
        self.text(18, 20, "📌", MUTED, anchor="w", tags="pin")
        self.text(198, 20, "—", MUTED, anchor="e", tags="min")
        self.text(222, 20, "✕", MUTED, anchor="e", tags="close")

    def _bind_events(self):
        self.canvas.bind("<Button-1>", self._start_drag)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.tag_bind("pin", "<Button-1>", self._toggle_pin)
        self.canvas.tag_bind("min", "<Button-1>", self._minimize)
        self.canvas.tag_bind("close", "<Button-1>", self._close)
        self.root.bind("<Escape>", self._close)
        self.root.bind("<Map>", self._restore)

    # no title bar means we handle dragging ourselves
    def _start_drag(self, event):
        self.offset = (event.x, event.y)
        self.root.focus_force()

    def _drag(self, event):
        x = event.x_root - self.offset[0]
        y = event.y_root - self.offset[1]
        self.root.geometry(f"+{x}+{y}")

    def _toggle_pin(self, event):
        self.pinned = not self.pinned
        self.root.attributes("-topmost", self.pinned)
        self.canvas.itemconfig("pin", fill=BLUE if self.pinned else MUTED)

    def _minimize(self, event):
        # Windows won't minimize a borderless window,
        # so put the title bar back for a moment
        self.root.overrideredirect(False)
        self.root.iconify()

    def _restore(self, event):
        # ...and take it off again when the window comes back
        if event.widget is self.root and self.root.state() == "normal":
            self.root.overrideredirect(True)
            self.root.attributes("-topmost", self.pinned)

    def _close(self, event):
        self.root.destroy()

    def run(self):
        self.root.mainloop()