"""Standalone viewer and explicit Windows tray entry point."""

import sys
from importlib import import_module

from apps.desktop import view


def main() -> None:
    if sys.argv[1:2] == ["--monitor"]:
        del sys.argv[1]
        import_module("apps.windows-agent.agent").main()
    elif sys.argv[1:] == ["--self-check"]:
        try:
            view.main(self_check=True)
        except Exception as error:
            raise SystemExit(1) from error
    elif sys.argv[1:] in ([], ["--viewer"]):
        view.main()
    else:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
