"""CPU and RAM monitor."""
import psutil

from widget_util import BLUE, MUTED, PINK, PURPLE, TRACK, Widget


def draw_bar(widget, name, percent, y, colour):
    if percent >= 85:  # turn pink when things get busy
        colour = PINK

    widget.text(18, y, name, size=10, anchor="w")
    widget.text(222, y, f"{percent:.0f}%", size=11, anchor="e")

    widget.box(18, y + 12, 222, y + 18, TRACK)  # empty bar
    widget.box(18, y + 12, 18 + 204 * percent / 100, y + 18, colour)  # filled part


def main():
    widget = Widget("System Monitor", height=116, top=24)
    widget.text(40, 20, "System", MUTED, anchor="w", tags="title")

    def update():
        widget.canvas.delete("live")  # wipe the old numbers
        draw_bar(widget, "CPU", psutil.cpu_percent(), 46, BLUE)
        draw_bar(widget, "RAM", psutil.virtual_memory().percent, 82, PURPLE)
        widget.root.after(1000, update)  # again in a second

    psutil.cpu_percent()  # the very first reading is always 0, so throw it away
    widget.root.after(200, update)
    widget.run()


if __name__ == "__main__":
    main()