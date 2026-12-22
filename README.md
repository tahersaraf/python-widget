# Desktop Widgets

Two small floating widgets for Windows, built with Python and Tkinter.

![The two widgets](screenshot.png)

- **System monitor:** live CPU and RAM usage. A bar turns pink at 85% or above.
- **Clock and calendar:** the time, date and current month, with today highlighted.

Both are borderless, translucent and always on top. Drag them anywhere, minimize with —, and close with ✕ or Esc.

## Setup

Needs Windows and Python 3.

```bash
pip install -r requirements.txt
```

## Run

Double-click `start_widgets.pyw`, or run:

```bash
pythonw start_widgets.pyw
```

To start them at login, press Win+R, type `shell:startup`, and put a shortcut to `start_widgets.pyw` there.

## License

MIT
