"""Clock with a small month calendar."""
import calendar
from datetime import datetime

from widget_util import BLUE, MUTED, PANEL, TEXT, Widget

DAYS = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")
COLUMN = 216 / 7  # width of one day in the calendar


def draw_clock(widget, now):
    widget.text(120, 50, now.strftime("%H:%M:%S"), size=26)
    widget.text(120, 84, now.strftime("%A, %d %B"), MUTED, 10)


def draw_calendar(widget, now):
    widget.text(120, 115, now.strftime("%B %Y"), BLUE, 10)

    for i, day in enumerate(DAYS):
        widget.text(12 + COLUMN * (i + 0.5), 139, day, MUTED)

    for row, week in enumerate(calendar.monthcalendar(now.year, now.month)):
        for i, number in enumerate(week):
            if number == 0:  # belongs to another month, leave it blank
                continue

            x, y = 12 + COLUMN * (i + 0.5), 163 + row * 22
            colour = TEXT
            if number == now.day:  # highlight today
                widget.circle(x, y, 11, BLUE)
                colour = PANEL
            widget.text(x, y, number, colour)


def main():
    widget = Widget("Clock & Calendar", height=290, top=156)

    def update():
        widget.canvas.delete("live")
        now = datetime.now()
        draw_clock(widget, now)
        draw_calendar(widget, now)
        # wait until the next full second so the clock doesn't drift
        widget.root.after(1000 - now.microsecond // 1000, update)

    update()
    widget.run()


if __name__ == "__main__":
    main()