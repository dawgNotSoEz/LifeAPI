# Start here

## I want to see my PC activity

**[Download LifeAPI for Windows 11 x64](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.2/LifeAPI-Desktop.exe)**

1. Save **LifeAPI-Desktop.exe** somewhere you can find it again. Double-click it. This preview is unsigned, so Windows may show a publisher warning. Use the [project release](https://github.com/dawgNotSoEz/LifeAPI/releases/tag/v0.1.0-preview.2) as your download source.
2. Click **Start monitoring**. Use a few apps and switch between them. The window updates every second. **Previous** shows earlier days.
3. Left-click the pulse icon near the Windows clock to reopen the window. Right-click for **Open LifeAPI**, **Pause**, **Private mode** and **Exit**. Check the hidden icons arrow if needed.

**Updating an older download?** Right-click the old tray icon and choose **Exit** before launching the new file. Your existing history stays on this PC.

### Reading the two columns

**Focused** measures the app in front. **Alongside** estimates which other apps were running during that time. For example, ten minutes of gaming with Discord and ChatGPT open can show ten minutes in each row. The focused total remains ten minutes.

The Windows app includes visible main windows for Valorant, Discord and ChatGPT by default. Other apps need recent focus or CPU activity. Hidden services and utilities such as MSI Center, Tailscale and Razer Chroma are filtered. An open window does not prove you were actively using it. Alongside estimates stay on this PC and begin with this update.

That's enough for PC history. You don't need an account, Python, Docker or a terminal. Closing the history window leaves the tray monitor running. After a reboot, reopen the file and start monitoring again. If you see **Open paused tray**, choose **Resume tracking** from the tray menu.

The app stores names of active programs and timing on your PC. It does not record keystrokes or screenshots. The monitor and the history window share saved records, so reopening the app does not erase them.

## I want to see my phone activity

On an Android 10 or newer ARM64 phone, [download the Android app](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.1/LifeAPI-Android.apk) and open it. Android may require you to allow installation from the app you used to open the download. You can turn that permission back off after installation.

Tap **Open Usage Access settings**, allow LifeAPI, return and tap **Start tracking**. Switch between apps and use **Refresh summary**. Leave Accessibility off unless you want optional scroll counts. The phone saves history locally until you pair it. This preview still needs testing on a physical Galaxy A36.

## I want one view of all my devices

**LifeOS** is the shared dashboard. Keep Desktop for monitoring and run **LifeAPI Host** on the same Windows PC to serve the dashboard and API.

### Start the host

1. [Download LifeAPI-Host.exe](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.4/LifeAPI-Host.exe) and double-click it. On first use, create and confirm an owner password of at least 14 characters. Save it for signing in and pairing devices.
2. Leave **Local port** on **Auto** to reuse the previous port when available or find a free one. For a stable address, especially when configuring a phone, enter a free, browser-compatible port from 1024 through 65535.
3. Click **Start host**. When **Running** appears, choose **Open** beside **LifeOS dashboard** and sign in. Keep this window open while you use LifeOS or sync devices.

Use the addresses shown in Host. Both use the same port. For example, if the port is 3210, open `http://127.0.0.1:3210/` in your browser and copy `http://127.0.0.1:3210/api/v1` for Windows and Firefox.

Host creates its own database under `%LOCALAPPDATA%\LifeAPI\host`. It runs independently of Docker and starts with a new account and empty history. It does not import earlier Docker records. If you already use the [development stack](README.md#run-the-optional-lifeos-dashboard), you can keep using that server and its existing addresses instead.

### Explore your dashboard

To upgrade, close the old Host window before opening the new EXE under the same Windows account. Leave the port on Auto to reuse the previous address when available. Sign in with your existing password.

- **Overview** shows your top app, busiest hour and average session. Choose Last 7 days for a weekly view. Select a bar for the total in that hour across the selected days. Overlapping devices count separately here. See Time without overlaps for elapsed activity.
- **Timeline** lets you search by application. Selecting an app on Overview opens its sessions. Export saves every matching session as JSON, including matches beyond the first screen. Show all apps clears the app filter and search.
- **Goals** supports scheduled goals, focus sessions and intentional rest. Score weights must total 100.
- **Reports** uses its own calendar period across all devices. Results are available without a local AI model.
- **Devices** shows the last contact from each collector. Revoke stops further uploads from that credential.

### 1. Connect Windows first

Open LifeAPI Desktop and start monitoring. Click **Connect to LifeOS**. In Host, click **Copy** beside **Windows and Firefox · direct API** and paste that address into Desktop. Enter the owner password and click **Pair and sync**. This sends completed history, including earlier unsent sessions.

Keep the connection window open for automatic uploads. To reconnect later, enter the exact same address and choose **Sync saved PC**. If this PC was already registered but lost its key, use **Replace key** with the owner password. This invalidates the old key. Closing the connection window stops new uploads, and you can keep collecting offline.

### 2. Connect Android

Phone sync requires an existing private HTTPS proxy on the host PC and a certificate the phone trusts. Without one, you can keep using the local phone summary. The phone's `127.0.0.1` points to the phone itself.

1. Choose a fixed host port. Configure your private proxy to forward **only** `/api/v1/*` to the host, keeping the full request path. For port 3210 the upstream is `http://127.0.0.1:3210` and the upstream HTTP header must be `Host: 127.0.0.1:3210`. Keep the dashboard and database private.
2. In Host, enter the private HTTPS origin in **Phone API**, for example `https://pc.example.ts.net`. Use your own hostname without a path. **Copy phone link** adds `/api/v1`. This button formats the address only. It does not create the proxy or certificate.
3. Transfer that link to the phone. While tracking is enabled, enter the link and the owner password in LifeAPI. Tap **Pair phone**, then **Sync now**.

### 3. Add website details in Windows Firefox

The Windows collector already shows total Firefox time. To see time by website, use this optional **temporary** extension on the Windows PC hosting the server.

1. [Download the Firefox extension](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.1/LifeAPI-Firefox.xpi) using **Save Link As**. In Firefox 140 or later, type `about:debugging` in the address bar. Choose **This Firefox** and **Load Temporary Add-on**, then select the saved file.
2. Enter the local server address using `http://127.0.0.1` with the correct port and `/api/v1`. Enter the owner password and choose **Pair Firefox**. Select the matching PC if prompted.
3. Add any domains you want to exclude. Enable **Track focused domains**, click **Apply settings**, then **Sync now**. Repeat temporary installation after restarting Firefox. Permanent signing is pending.

The extension records focused domains, excluding private browsing. It does not store page titles or full URLs. On Android, the app shows total Firefox usage only. Site details on Android and Linux are not available.

### 4. See everything together

In Host, click **Open** beside **LifeOS dashboard**. Sign in and choose **Overview → All devices**.

- **Time by device** shows each device's total. Click one to see its apps. Choose **All devices** to return.
- **Firefox websites** breaks down time already counted under Windows Firefox. A 20-minute visit adds no extra time to a 20-minute Firefox session.
- **Timeline** shows which apps you used and when. If you used a PC and phone at the same time, both contribute to tracked device time.

If the page is empty, switch apps to finish a session, check the date, then check **Devices** for the last sync. Website details appear only when both the PC session and the matching Firefox interval have arrived.

### Stop and restart

Click **Stop host** or close the Host window to stop the server and dashboard. Saved history stays on the PC. The tray monitor can continue recording offline. Reopen Host and click **Start host** to resume. If Auto chose a different port, use the updated links. To reuse saved Windows credentials, return to the original port once it is free.
