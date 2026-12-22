import subprocess
import sys
from pathlib import Path

folder = Path(__file__).parent

# Each widget runs as its own process, so closing one leaves the other open
for script in ("monitor_widget.py", "clock_calendar_widget.py"):
    subprocess.Popen([sys.executable, str(folder / script)])