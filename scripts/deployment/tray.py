"""Frozen Windows entry point."""

from importlib import import_module

if __name__ == "__main__":
    import_module("apps.windows-agent.agent").main()
