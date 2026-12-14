"""Temporary Firefox profile with a disposable owner and real loopback navigation."""

import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile


def package(path: Path) -> None:
    folder = Path("apps/browser-extension")
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        for name in (
            "manifest.json",
            "background.js",
            "core.js",
            "panel.html",
            "panel.css",
            "panel.js",
            "vault.js",
        ):
            archive.write(folder / name, name)


def browser(path: Path, url: str) -> None:
    from selenium.webdriver import Firefox
    from selenium.webdriver.firefox.options import Options
    from selenium.webdriver.firefox.service import Service
    from selenium.webdriver.support.ui import WebDriverWait

    options = Options()
    options.enable_bidi = True
    options.add_argument("-headless")
    options.set_preference("browser.shell.checkDefaultBrowser", False)
    options.set_preference("datareporting.healthreport.uploadEnabled", False)
    options.set_preference("app.update.auto", False)
    driver = next(Path(".tools/selenium/geckodriver").glob("win64/*/geckodriver.exe"))
    os.environ["SE_AVOID_STATS"] = "true"
    with Firefox(
        options=options, service=Service(executable_path=str(driver.resolve()))
    ) as page:
        page.install_web_extension(str(path.resolve()), permanent=False)
        wait = WebDriverWait(page, 15)

        def options_opened(driver: Firefox) -> bool:
            for handle in driver.window_handles:
                driver.switch_to.window(handle)
                if driver.current_url.startswith(
                    "moz-extension://"
                ) and driver.current_url.endswith("/panel.html"):
                    return True
            return False

        wait.until(options_opened)

        def el(key: str):
            return page.find_element("id", key)

        wait.until(lambda _: "Not paired" in el("status").text)
        el("url").send_keys(url)
        el("password").send_keys(sys.stdin.readline().strip())
        page.find_element("css selector", "#pair button").click()
        wait.until(lambda _: el("controls").is_displayed())
        el("enabled").click()
        el("save").click()
        wait.until(
            lambda _: page.execute_async_script(
                "const done=arguments[0];browser.storage.local.get('enabled').then(x=>done(x.enabled===true))"
            )
        )
        current = page.current_window_handle
        page.switch_to.new_window("tab")
        page.get(url + "/local-page?private=never-store")
        time.sleep(2)
        page.close()
        page.switch_to.window(current)
        page.refresh()
        wait.until(lambda _: "1 pending" in el("status").text)
        el("sync").click()
        wait.until(
            lambda _: "Synced" in el("status").text and "0 pending" in el("status").text
        )
        print("Firefox pairing, navigation and durable queue verified.")


def verify(folder: Path) -> None:
    import httpx
    import uvicorn
    from sqlalchemy import create_engine

    from backend.api.main import create_app
    from backend.authentication.owner import bootstrap
    from backend.database.connect import migrate

    engine = create_engine("sqlite:///" + (folder / "api.db").as_posix())
    migrate(engine)
    password = token_urlsafe()
    bootstrap(engine, password)
    server = uvicorn.Server(
        uvicorn.Config(create_app(engine), access_log=False, log_level="warning")
    )
    artifact = folder / "firefox.xpi"
    package(artifact)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}/api/v1"
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock.dup()]}, daemon=True
        )
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            with httpx.Client(base_url=url + "/", trust_env=False) as client:
                login = (
                    client.post("auth/login", json={"password": password})
                    .raise_for_status()
                    .json()
                )
                headers = {"Authorization": "Bearer " + login["token"]}
                client.post(
                    "devices/pair",
                    headers=headers,
                    json={
                        "device_id": str(uuid4()),
                        "name": "Desktop",
                        "platform": "windows",
                    },
                ).raise_for_status()
                subprocess.run(
                    [
                        str(Path(".tools/firefox-tests/Scripts/python.exe")),
                        __file__,
                        str(artifact),
                        url,
                    ],
                    input=password + "\n",
                    check=True,
                    text=True,
                    timeout=90,
                )
                data = client.get("events", headers=headers).raise_for_status().json()
                if (
                    len(data) != 1
                    or json.loads(data[0]["body"])["metadata"]["domain"] != "127.0.0.1"
                    or "never-store" in str(data)
                ):
                    raise RuntimeError("Browser event privacy or replay check failed")
                print("Server verified one domain-only record.")
        finally:
            server.should_exit = True
            thread.join(5)
            engine.dispose()


if __name__ == "__main__":
    if len(sys.argv) == 3:
        browser(Path(sys.argv[1]), sys.argv[2])
    else:
        with TemporaryDirectory() as directory:
            verify(Path(directory))
