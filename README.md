# Desktop Widgets

Small floating widgets for Windows, built with Python and Tkinter.

![alt text](assets/image.png)

- **System monitor:** live CPU and RAM usage. A bar turns pink at 85% or above.
- **Clock and calendar:** the time, date and current month, with today highlighted.
- **Weather:** current temperature, condition, feels like and humidity for Nagpur, refreshed every 10 minutes. Data by [Open-Meteo](https://open-meteo.com/).

## Setup

Needs Windows and Python3

```bash
pip install -r requirements.txt
```

## Run

Double-click `start_widgets.pyw`, or run:

```bash
pythonw start_widgets.pyw
```

To start them at login, press Win+R, type `shell:startup`, and put a shortcut to `start_widgets.pyw` there.
