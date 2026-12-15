"""Frozen Windows entry point."""

import sys
from importlib import import_module

if __name__ == "__main__":
    if sys.argv[1:] == ["--viewer"]:
        from apps.desktop import view

        view.main()
    else:
        if sys.argv[1:2] == ["--monitor"]:
            del sys.argv[1]
        import_module("apps.windows-agent.agent").main()
