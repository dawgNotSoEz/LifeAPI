"""Start the local Windows tray monitor and viewer without network services."""

import argparse
import os
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path


def commands(root: Path, local: Path, paused: bool) -> tuple[list[str], list[str]]:
    python = Path(sys.executable).with_name("pythonw.exe")
    if not python.is_file() or find_spec("tkinter") is None:
        raise SystemExit("Install Python 3.12 with Tk and run Windows setup again.")
    installed = local / "Programs" / "LifeAPI" / "LifeAPI.exe"
    if installed.is_file():
        monitor = [str(installed)]
    else:
        if any(find_spec(name) is None for name in ("win32gui", "psutil", "tzlocal")):
            raise SystemExit("Install apps/windows-agent/requirements.txt first.")
        monitor = [str(python), "-m", "apps.windows-agent.agent"]
    if paused:
        monitor.append("--paused")
    if not (root / "apps/desktop/view.py").is_file():
        raise SystemExit("Missing activity viewer. Check the repository installation.")
    return monitor, [str(python), "-m", "apps.desktop.view"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="Check setup without launching"
    )
    parser.add_argument(
        "--paused", action="store_true", help="Start a new monitor paused"
    )
    args = parser.parse_args()
    if sys.platform != "win32":
        raise SystemExit("Use python -m apps.desktop.linux on X11.")
    root = Path(__file__).resolve().parents[2]
    monitor, viewer = commands(root, Path(os.environ["LOCALAPPDATA"]), args.paused)
    if args.check:
        print("Monitor and viewer prerequisites found.")
        return
    import ctypes

    if not ctypes.windll.user32.FindWindowW("LifeAPICollector", "LifeAPI"):
        subprocess.Popen(monitor, cwd=root)
    subprocess.Popen(viewer, cwd=root)


if __name__ == "__main__":
    main()
