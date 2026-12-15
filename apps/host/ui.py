"""LifeAPI Host control window. All runtime transitions happen off the Tk thread."""

import threading
import tkinter as tk
import webbrowser
from ipaddress import ip_address, ip_network
from queue import Empty, Queue
from tkinter import ttk
from urllib.parse import urlsplit

from apps.host.runtime import Host, HostError


def phone_api(value: str) -> str:
    raw = value.strip()
    parts = urlsplit(raw)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username is not None
        or parts.path not in ("", "/")
        or parts.query
        or parts.fragment
        or parts.port == 0
        or any(c.isspace() or c in "\\?#" for c in raw)
    ):
        raise ValueError("Expected a private HTTPS origin")
    hostname = parts.hostname.rstrip(".")
    try:
        address = ip_address(hostname)
    except ValueError:
        if "." not in hostname or hostname.endswith(".localhost"):
            raise ValueError("Expected a network hostname") from None
    else:
        if (
            address.is_loopback
            or address.is_unspecified
            or not (address.is_private or address in ip_network("100.64.0.0/10"))
        ):
            raise ValueError("Expected a private network address")
    return f"https://{parts.netloc}/api/v1"


class Window:
    def __init__(self, root: tk.Tk | tk.Toplevel, host: Host) -> None:
        self.root = root
        self.host = host
        self.busy = False
        self.closing = False
        self.origin = ""
        self.result: Queue[tuple[str, str]] = Queue()
        root.title("LifeAPI Host")
        root.configure(bg="#10111b")
        root.resizable(True, False)
        root.protocol("WM_DELETE_WINDOW", self.close)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(
            ".", background="#10111b", foreground="#ecf4fa", font=("Segoe UI", 10)
        )
        style.configure("TButton", background="#292c43", padding=(12, 8), borderwidth=0)
        style.map(
            "TButton",
            background=[("active", "#393d59")],
            foreground=[("disabled", "#9296aa")],
        )
        style.configure("Accent.TButton", background="#6452c6", foreground="white")
        style.map(
            "Accent.TButton",
            background=[("disabled", "#2d2b4b"), ("active", "#7866dd")],
        )
        style.configure(
            "TEntry",
            fieldbackground="#1b1e30",
            padding=7,
            insertcolor="#ecf4fa",
            bordercolor="#353952",
        )
        style.map(
            "TEntry", fieldbackground=[("readonly", "#1b1e30"), ("disabled", "#171927")]
        )
        style.configure("Note.TLabel", foreground="#adb4ce")
        style.configure(
            "Section.TLabel", foreground="#b9a7ff", font=("Segoe UI", 10, "bold")
        )
        box = ttk.Frame(root, padding=(24, 18))
        box.pack(fill="both", expand=True)
        box.columnconfigure(0, weight=1)
        title = ttk.Frame(box)
        title.grid(row=0, column=0, sticky="ew")
        ttk.Label(title, text="LifeAPI Host", font=("Segoe UI", 20, "bold")).pack(
            side="left"
        )
        self.state = ttk.Label(title, font=("Segoe UI", 11, "bold"))
        self.state.pack(side="right")
        ttk.Label(
            box,
            text="Keep this window open to serve LifeOS. Closing it stops the host.",
            style="Note.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 14))
        self.setup = ttk.Frame(box)
        self.setup.grid(row=2, column=0, sticky="ew")
        self.password, self.confirm = (
            ttk.Entry(self.setup, show="•"),
            ttk.Entry(self.setup, show="•"),
        )
        for index, (caption, entry) in enumerate(
            (
                ("Create owner password · 14+ characters", self.password),
                ("Confirm password", self.confirm),
            )
        ):
            self.setup.columnconfigure(index, weight=1, uniform="password")
            ttk.Label(self.setup, text=caption).grid(row=0, column=index, sticky="w")
            entry.grid(
                row=1,
                column=index,
                sticky="ew",
                pady=(4, 12),
                padx=(0, 8 if not index else 0),
            )
        controls = ttk.Frame(box)
        controls.grid(row=3, column=0, sticky="ew")
        ttk.Label(controls, text="Local port").pack(side="left")
        self.port = ttk.Combobox(controls, width=9, values=("Auto",))
        self.port.set("Auto")
        self.port.pack(side="left", padx=10)
        self.stop = ttk.Button(
            controls, text="Stop host", command=lambda: self.transition(False)
        )
        self.stop.pack(side="right")
        self.start = ttk.Button(
            controls,
            text="Start host",
            style="Accent.TButton",
            command=lambda: self.transition(True),
        )
        self.start.pack(side="right", padx=8)
        self.notice = ttk.Label(
            box, style="Note.TLabel", wraplength=620, justify="left"
        )
        self.notice.grid(row=4, column=0, sticky="w", pady=(10, 12))
        self.links = []
        self.actions = []
        for idx, caption in enumerate(
            (
                "LifeOS dashboard",
                "Windows and Firefox · direct API",
                "Phone API · optional private HTTPS origin",
            )
        ):
            row = 5 + idx * 2
            ttk.Label(box, text=caption, style="Section.TLabel").grid(
                row=row, column=0, sticky="w"
            )
            line = ttk.Frame(box)
            line.grid(row=row + 1, column=0, sticky="ew", pady=(4, 12))
            field = tk.StringVar(root)
            self.links.append(field)
            entry = ttk.Entry(
                line,
                textvariable=field,
                width=44,
                state="normal" if idx == 2 else "readonly",
            )
            entry.pack(side="left", expand=True, fill="x")
            button = ttk.Button(
                line,
                text="Copy phone link" if idx == 2 else "Copy",
                command=lambda n=idx: self.send(n),
            )
            button.pack(side="left", padx=(6, 0))
            self.actions.append(button)
            if idx < 2:
                launch = ttk.Button(
                    line, text="Open", command=lambda n=idx: self.send(n, True)
                )
                launch.pack(side="left", padx=(6, 0))
                self.actions.append(launch)
        ttk.Label(
            box,
            text="Example   https://pc.example.ts.net\nUse an existing trusted HTTPS proxy pointing to this host. Choose a fixed local port for a stable proxy target. Entering an address here only builds the phone link.",
            style="Note.TLabel",
            wraplength=620,
        ).grid(row=11, column=0, sticky="w")
        self.show(
            "Auto tries the last port first, then another available port. Manual range 1024–65535."
        )
        self.render()
        root.update_idletasks()
        root.minsize(root.winfo_reqwidth(), root.winfo_reqheight())
        root.after(200, self.watch)

    def show(self, text: str, error: bool = False) -> None:
        self.notice.configure(text=text, foreground="#ffb4ad" if error else "#adb4ce")

    def render(self) -> None:
        active = bool(self.origin)
        if self.host.initialized:
            self.setup.grid_remove()
        else:
            self.setup.grid()
        for widget in (self.start, self.password, self.confirm, self.port):
            widget.configure(state="disabled" if active or self.busy else "normal")
        for widget in [self.stop, *self.actions]:
            widget.configure(state="normal" if active and not self.busy else "disabled")
        self.state.configure(
            text="●  "
            + ("Working…" if self.busy else "Running" if active else "Stopped"),
            foreground="#73e1bf" if active else "#b9a7ff",
        )
        self.links[0].set(self.origin + "/" if active else "")
        self.links[1].set(self.host.api_url if active else "")

    def send(self, index: int, launch: bool = False) -> None:
        try:
            value = self.links[index].get()
            if index == 2:
                value = phone_api(value)
            if launch:
                if not webbrowser.open(value):
                    self.show(
                        "Could not open the browser. Copy the address instead.", True
                    )
                return
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.show("Copied " + value)
        except ValueError:
            self.show(
                "Enter a private HTTPS origin without a path, such as https://pc.example.ts.net",
                True,
            )
        except (OSError, tk.TclError, webbrowser.Error):
            self.show(
                "Could not open or copy this address. Select the address manually.",
                True,
            )

    def transition(self, starting: bool) -> None:
        if self.busy:
            return
        password = ""
        port = 0
        if starting:
            raw = self.port.get().strip().lower()
            if raw not in ("", "auto", "0"):
                if (
                    not raw.isascii()
                    or not raw.isdecimal()
                    or len(raw) > 5
                    or not 1024 <= int(raw) <= 65535
                ):
                    self.show("Use Auto or a port from 1024 to 65535.", True)
                    return
                port = int(raw)
            if not self.host.initialized:
                password = self.password.get()
                if not 14 <= len(password) <= 512:
                    self.show("Choose a password between 14 and 512 characters.", True)
                    return
                if password != self.confirm.get():
                    self.show(
                        "Passwords differ. Enter the same password in both fields.",
                        True,
                    )
                    return
        self.password.delete(0, "end")
        self.confirm.delete(0, "end")
        self.busy = True
        self.show(
            "Starting local services…" if starting else "Stopping local services…"
        )
        self.render()

        def worker() -> None:
            result = (
                self.origin,
                "Check the host files, folder permissions and port, then retry.",
            )
            try:
                if starting:
                    address = self.host.start(password, port).rstrip("/")
                else:
                    self.host.stop()
                    address = ""
                result = (address, "")
            except HostError as exc:
                result = (self.origin, str(exc))
            finally:
                self.result.put(result)

        threading.Thread(target=worker, name="LifeAPI host control").start()
        self.root.after(80, self.finish)

    def finish(self) -> None:
        try:
            self.origin, error = self.result.get_nowait()
        except Empty:
            self.root.after(80, self.finish)
            return
        self.busy = False
        if self.closing and not self.host.running:
            self.root.destroy()
            return
        if self.closing and not error and self.origin:
            self.transition(False)
            return
        self.closing = False
        self.render()
        self.show(
            error
            or (
                "Open LifeOS or copy the API address to your desktop monitor."
                if self.origin
                else "Host stopped. Saved history stays on this PC."
            ),
            bool(error),
        )

    def watch(self) -> None:
        if self.origin and not self.busy and not self.host.running:
            self.origin = ""
            self.render()
            self.show(
                "The host stopped unexpectedly. Check the port and restart.", True
            )
        self.root.after(1000, self.watch)

    def close(self) -> None:
        self.closing = True
        if self.busy:
            self.show("Waiting for the current operation before closing…")
        elif self.host.running or self.origin:
            self.transition(False)
        else:
            self.root.destroy()


def main(self_check: bool = False) -> None:
    root = tk.Tk()
    root.withdraw()
    try:
        window = Window(root, Host())
        if self_check:
            if not window.start.winfo_exists() or len(window.links) != 3:
                raise RuntimeError("Host controls unavailable")
            root.destroy()
            return
        root.deiconify()
        root.mainloop()
    except HostError as error:
        if self_check:
            raise
        from tkinter.messagebox import showerror

        showerror("LifeAPI Host", str(error), parent=root)
        root.destroy()
