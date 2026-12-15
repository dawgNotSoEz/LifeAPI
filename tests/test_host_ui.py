"""Windows host controls with no real server, clipboard writes or browser launch."""

import sys
import threading
import time
from collections.abc import Iterator
from secrets import token_urlsafe
from unittest.mock import Mock

import pytest

if sys.platform != "win32":
    pytest.skip("Windows host UI", allow_module_level=True)

import tkinter as tk

from apps.host.ui import HostError, Window, phone_api


@pytest.fixture(scope="module")
def application() -> Iterator[tk.Tk]:
    root = tk.Tk()
    root.withdraw()
    try:
        yield root
    finally:
        root.destroy()


@pytest.fixture
def panel(application: tk.Tk) -> Iterator[Window]:
    root = tk.Toplevel(application)
    root.withdraw()
    host = Mock(
        initialized=False, running=False, api_url="http://127.0.0.1:8100/api/v1"
    )

    def start(password: str, port: int) -> str:
        assert threading.current_thread() is not threading.main_thread()
        host.initialized = host.running = True
        return f"http://127.0.0.1:{port or 3000}"

    def stop() -> None:
        assert threading.current_thread() is not threading.main_thread()
        host.running = False

    host.start.side_effect = start
    host.stop.side_effect = stop
    try:
        yield Window(root, host)
    finally:
        for timer in application.tk.call("after", "info"):
            application.tk.call("after", "cancel", timer)
        if root.winfo_exists():
            root.destroy()


def wait(panel: Window) -> None:
    deadline = time.monotonic() + 4
    while panel.busy and time.monotonic() < deadline:
        panel.root.update()
        time.sleep(0.01)
    assert not panel.busy


def test_reject_invalid_input(panel: Window) -> None:
    for port in ("1023", "65536", "-1", "1e4"):
        panel.port.set(port)
        panel.start.invoke()
        assert "1024" in panel.notice.cget("text")
    panel.port.set("Auto")
    panel.start.invoke()
    assert "password" in panel.notice.cget("text")
    panel.password.insert(0, token_urlsafe())
    panel.start.invoke()
    assert "differ" in panel.notice.cget("text")
    panel.host.start.assert_not_called()


@pytest.mark.parametrize(
    ("choice", "port"), [("Auto", 0), ("0", 0), ("1024", 1024), ("65535", 65535)]
)
def test_start_stop_and_links(panel: Window, choice: str, port: int) -> None:
    secret = token_urlsafe()
    panel.password.insert(0, secret)
    panel.confirm.insert(0, secret)
    panel.port.set(choice)
    panel.start.invoke()
    wait(panel)
    panel.host.start.assert_called_once_with(secret, port)
    assert not panel.password.get() and not panel.confirm.get()
    assert panel.links[0].get() == f"http://127.0.0.1:{port or 3000}/"
    assert panel.links[1].get() == panel.host.api_url
    panel.stop.invoke()
    wait(panel)
    assert not panel.host.running
    assert not any(field.get() for field in panel.links[:2])
    assert panel.start.instate(["!disabled"])


def test_close_during_startup(panel: Window) -> None:
    panel.host.initialized = True
    panel.start.invoke()
    panel.close()
    wait(panel)
    panel.host.start.assert_called_once_with("", 0)
    panel.host.stop.assert_called_once()
    assert not panel.host.running


def test_start_failure_allows_retry(panel: Window) -> None:
    panel.host.initialized = True
    panel.host.start.side_effect = HostError("Choose a free port")
    panel.start.invoke()
    wait(panel)
    assert panel.start.instate(["!disabled"])
    assert "free port" in panel.notice.cget("text")


def test_phone_link() -> None:
    for origin in (
        "https://pc.example.ts.net",
        "https://100.80.10.45:443",
        "https://[fd00::1]",
    ):
        assert phone_api(origin + "/") == origin + "/api/v1"
    for bad in (
        "http://pc.test",
        "https://127.0.0.1",
        "https://[::1]",
        "https://pc.test/api",
        "https://user@pc.test",
        "https://pc.test?x=1",
    ):
        with pytest.raises(ValueError):
            phone_api(bad)
