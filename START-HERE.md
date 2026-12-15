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

**LifeOS** is the shared dashboard. The Windows app above shows PC history locally. To see all devices together, you need one running LifeAPI server and dashboard. The downloads do not set up that server. If nobody has set it up yet, use the [hosting instructions](README.md#run-the-optional-lifeos-dashboard) or ask someone you trust to help. Keep the server private.

Have the dashboard link, the owner's password and the server addresses ready. Use your own account on your own devices. All devices must connect to the same server.

### 1. Connect Windows first

Open the Windows app and start monitoring. Click **Connect to LifeOS**. Enter the server address, usually `http://127.0.0.1:8000/api/v1` when hosted on this PC. Enter the owner password and click **Pair and sync**. This sends completed history, including earlier unsent sessions.

Keep the connection window open for automatic uploads. To reconnect later, enter the exact same address and choose **Sync saved PC**. If this PC was already registered but lost its key, use **Replace key** with the owner password. This invalidates the old key. Closing the connection window stops new uploads, and you can keep collecting offline.

### 2. Connect Android

While tracking is enabled, enter the private **HTTPS** address ending in `/api/v1` that the phone can reach, then the owner password. Tap **Pair phone**, then **Sync now**. The phone must trust the server's certificate. The address `127.0.0.1` on the phone points to the phone itself.

### 3. Add website details in Windows Firefox

The Windows collector already shows total Firefox time. To see time by website, use this optional **temporary** extension on the Windows PC hosting the server.

1. [Download the Firefox extension](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.1/LifeAPI-Firefox.xpi) using **Save Link As**. In Firefox 140 or later, type `about:debugging` in the address bar. Choose **This Firefox** and **Load Temporary Add-on**, then select the saved file.
2. Enter the local server address using `http://127.0.0.1` with the correct port and `/api/v1`. Enter the owner password and choose **Pair Firefox**. Select the matching PC if prompted.
3. Add any domains you want to exclude. Enable **Track focused domains**, click **Apply settings**, then **Sync now**. Repeat temporary installation after restarting Firefox. Permanent signing is pending.

The extension records focused domains, excluding private browsing. It does not store page titles or full URLs. On Android, the app shows total Firefox usage only. Site details on Android and Linux are not available.

### 4. See everything together

Open [LifeOS on the server PC](http://127.0.0.1:3000/) or use your private dashboard link. Sign in and choose **Overview → All devices**.

- **Time by device** shows each device's total. Click one to see its apps. Choose **All devices** to return.
- **Firefox websites** breaks down time already counted under Windows Firefox. A 20-minute visit adds no extra time to a 20-minute Firefox session.
- **Timeline** shows which apps you used and when. If you used a PC and phone at the same time, both contribute to tracked device time.

If the page is empty, switch apps to finish a session, check the date, then check **Devices** for the last sync. Website details appear only when both the PC session and the matching Firefox interval have arrived.
