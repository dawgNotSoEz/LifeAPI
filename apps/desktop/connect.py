"""Interactive Windows pairing and sync without a terminal."""

import os
import sqlite3
import threading
from contextlib import closing
from importlib import import_module
from pathlib import Path
from queue import Empty, Queue
from tkinter import StringVar, Tk, Toplevel, ttk

import httpx

sync = import_module("apps.windows-agent.sync")


def transfer(root: Path, address: str, password: str, rotate: bool) -> int:
    import win32crypt

    path = root / "device.dpapi"
    db_url = (root / "activity.sqlite3").resolve().as_uri() + "?mode=rw"
    with (
        closing(sqlite3.connect(db_url, uri=True)) as db,
        httpx.Client(
            base_url=sync.endpoint(address) + "/", timeout=15, trust_env=False
        ) as client,
    ):
        if password:
            sync.pair(db, client, path, rotate, password=password)
        _, data = win32crypt.CryptUnprotectData(
            path.read_bytes(), str(client.base_url).encode(), None, None, 1
        )
        return sync.upload(db, client, sync.Credential.model_validate_json(data))


def open_sync(window: Tk) -> None:
    import pywintypes

    root = Path(os.environ["LOCALAPPDATA"]) / "LifeAPI"
    dialog = Toplevel(window)
    dialog.title("Connect to LifeOS")
    dialog.configure(background="#101923")
    dialog.transient(window)
    dialog.grab_set()
    form = ttk.Frame(dialog, padding=20)
    form.pack(fill="both", expand=True)
    ttk.Label(form, text="Your LifeAPI server address · ends in /api/v1").pack(
        anchor="w"
    )
    address = ttk.Entry(form, width=54)
    address.pack(fill="x", pady=(4, 12))
    ttk.Label(form, text="Owner password · only for pairing or replacing a key").pack(
        anchor="w"
    )
    password = ttk.Entry(form, show="*")
    password.pack(fill="x", pady=(4, 12))
    message = StringVar(
        value="Sync sends saved, completed app sessions to your server. Keep this window open for automatic updates. Closing it stops new uploads."
    )
    ttk.Label(form, textvariable=message, wraplength=360).pack(anchor="w", pady=8)
    results: Queue[str | int] = Queue()

    def worker(url: str, secret: str, rotate: bool) -> None:
        try:
            results.put(transfer(root, url, secret, rotate))
        except httpx.HTTPStatusError as exc:
            results.put(
                {
                    401: "Sign-in failed. Check the password or replace your saved device key.",
                    409: "PC already paired. Use Replace key with your owner password.",
                }.get(
                    exc.response.status_code,
                    "Server rejected sync. Check device access.",
                )
            )
        except (OSError, sqlite3.Error, pywintypes.error, ValueError, httpx.HTTPError):
            results.put(
                "Sync stopped. Check the server address, connection and saved key. Your local history is retained."
            )

    def start(mode: str) -> None:
        url = address.get().strip()
        secret = password.get() if mode != "sync" else ""
        if not (root / "activity.sqlite3").exists():
            message.set("Start monitoring first, then reopen this window.")
            return
        if not url or (mode != "sync" and not secret):
            message.set("Enter your API address and the owner password for pairing.")
            return
        if mode == "sync" and not (root / "device.dpapi").exists():
            message.set("Pair this PC first.")
            return
        password.delete(0, "end")
        for widget in controls:
            widget.configure(state="disabled")
        message.set("Connecting…")
        threading.Thread(
            target=worker, args=(url, secret, mode == "rotate"), daemon=True
        ).start()
        dialog.after(150, poll)

    def poll() -> None:
        try:
            result = results.get_nowait()
        except Empty:
            dialog.after(150, poll)
            return
        if isinstance(result, str):
            message.set(result)
            for widget in controls:
                widget.configure(state="normal")
            return
        message.set(
            f"Connected · {result} sessions sent this round. Leave this window open to keep syncing."
        )
        dialog.after(1000 if result == 100 else 45000, lambda: start("sync"))

    buttons = ttk.Frame(form)
    buttons.pack(fill="x", pady=8)
    controls: list[ttk.Widget] = [address, password]
    for name, action in (
        ("Pair and sync", "pair"),
        ("Sync saved PC", "sync"),
        ("Replace key", "rotate"),
    ):
        button = ttk.Button(
            buttons, text=name, command=lambda action=action: start(action)
        )
        button.pack(side="left", padx=3)
        controls.append(button)
    ttk.Button(form, text="Close", command=dialog.destroy).pack(anchor="e")
