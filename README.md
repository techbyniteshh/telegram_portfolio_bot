# 🛡️ Guardian Bot — Personal System Monitor for Telegram

A fully-featured, **personal-use-only** Telegram bot that lets you monitor
and control your own machine remotely — from any device with Telegram.

> ⚠️ **FOR PERSONAL USE ONLY.** This bot is designed to monitor your own
> devices. Do not use it to spy on, track, or access any system without
> explicit permission. Unauthorized use is illegal.

---

## 📁 Project Structure

```
telegram_guardian_bot/
│
├── main.py                   ← Bot entry point, all command handlers
│
├── modules/
│   ├── __init__.py
│   ├── system_info.py        ← CPU, RAM, Disk, Screenshot, Webcam, Lock/Shutdown
│   ├── network.py            ← Public IP, Local IP, ARP LAN scan
│   ├── security.py           ← Admin guard, rate limiter, IP change monitor
│   └── utils.py              ← Logger, log file writer, background usage logger
│
├── requirements.txt          ← Python dependencies
├── .env.example              ← Template for your secrets
├── .gitignore
├── run.sh                    ← Linux/macOS launcher
└── run.bat                   ← Windows launcher
```

---

## 🤖 Available Commands

| Command        | Description                                      |
|----------------|--------------------------------------------------|
| `/start`       | Welcome message + full command list              |
| `/status`      | CPU, RAM, Disk, Uptime in one view               |
| `/ip`          | Public IP + Local IP                             |
| `/network`     | LAN devices from ARP cache                      |
| `/uptime`      | How long the system has been running             |
| `/screenshot`  | Captures screen and sends as photo               |
| `/camera`      | Webcam snapshot (needs opencv-python)            |
| `/lock`        | Locks the workstation                            |
| `/shutdown`    | Shuts down system (requires confirmation)        |
| `/alert_test`  | Sends a test notification                        |
| `/panic`       | Screenshot + IP + Lock (emergency mode)          |

---

## 🚀 Step-by-Step Setup Guide

### Step 1 — Get Your Telegram Bot Token

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Choose a name (e.g. `My Guardian Bot`)
4. Choose a username (must end in `bot`, e.g. `myguardian_bot`)
5. BotFather will reply with your **bot token** — it looks like:
   ```
   123456789:AABBCCDDEEFFaabbccddeeff_example
   ```
6. Keep this token private. Never share it.

---

### Step 2 — Get Your Telegram User ID

1. Search for **@userinfobot** on Telegram
2. Send `/start`
3. It will reply with your numeric user ID (e.g. `987654321`)
4. This is your `ADMIN_ID` — only this ID can use the bot

---

### Step 3 — Install Python 3.10+

Check your version:
```bash
python --version   # or: python3 --version
```

Download Python 3.10+ from https://python.org if needed.

---

### Step 4 — Clone / Download the Project

```bash
# If using git:
git clone https://github.com/yourname/guardian-bot.git
cd guardian-bot

# Or just unzip the downloaded folder and cd into it
```

---

### Step 5 — Create a Virtual Environment (Recommended)

```bash
# Create
python -m venv venv

# Activate — Linux/macOS:
source venv/bin/activate

# Activate — Windows:
venv\Scripts\activate
```

---

### Step 6 — Install Dependencies

```bash
pip install -r requirements.txt
```

**Linux extra (for pyautogui):**
```bash
sudo apt install scrot python3-tk python3-dev
```

**macOS extra:** Grant your terminal **Screen Recording** permission in
`System Preferences → Privacy & Security → Screen Recording`.

**For webcam (/camera command):**
```bash
pip install opencv-python
```
Then uncomment the `opencv-python` line in `requirements.txt`.

---

### Step 7 — Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit it with your values
nano .env   # or use any text editor
```

Your `.env` should look like:
```env
BOT_TOKEN=123456789:AABBCCDDEEFFaabbccddeeff_example
ADMIN_ID=987654321
LOG_INTERVAL_MINUTES=5
IP_CHECK_INTERVAL_SECONDS=300
```

**On Windows**, set environment variables via PowerShell instead:
```powershell
$env:BOT_TOKEN = "your_token_here"
$env:ADMIN_ID  = "your_id_here"
```

Or add them permanently via `System Properties → Environment Variables`.

---

### Step 8 — Run the Bot

**Linux / macOS:**
```bash
bash run.sh
# or directly:
python main.py
```

**Windows:**
```batch
run.bat
# or:
python main.py
```

You should see:
```
2024-01-01 12:00:00 [INFO] root: Starting Guardian Bot (admin_id=987654321)…
2024-01-01 12:00:00 [INFO] root: Bot is polling. Press Ctrl+C to stop.
```

Now open Telegram, find your bot, and send `/start`. 🎉

---

## 🔒 Security Notes

- **Only your ADMIN_ID can use the bot.** All other users get a rejection message.
- **Rate limiting** prevents spam: max 8 commands per 30 seconds.
- **Shutdown requires confirmation** via inline button — no accidental shutdowns.
- **Never commit `.env` to git** — your `.gitignore` already excludes it.
- Keep your bot token private. If leaked, regenerate it via @BotFather.

---

## 📋 Background Services (Auto-started)

| Service           | What it does                                               |
|-------------------|------------------------------------------------------------|
| **UsageLogger**   | Logs CPU/RAM/Disk to `logs.txt` every N minutes            |
| **IPChangeMonitor** | Checks public IP every N seconds, alerts you if it changes |

Both run as daemon threads in the background automatically.

---

## 🐧 Running as a Service (Linux — keep alive after logout)

Create `/etc/systemd/system/guardian-bot.service`:
```ini
[Unit]
Description=Guardian Telegram Bot
After=network.target

[Service]
User=youruser
WorkingDirectory=/path/to/telegram_guardian_bot
Environment=BOT_TOKEN=your_token
Environment=ADMIN_ID=your_id
ExecStart=/path/to/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable guardian-bot
sudo systemctl start guardian-bot
sudo systemctl status guardian-bot
```

---

## 🪟 Running on Startup (Windows)

1. Press `Win + R`, type `shell:startup`, press Enter
2. Create a shortcut to `run.bat` in the folder that opens
3. The bot will start automatically when Windows boots

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| `BOT_TOKEN not set` | Make sure you exported the env var or `.env` is loaded |
| Screenshot fails | Install pyautogui + scrot (Linux); grant screen permission (macOS) |
| Camera fails | `pip install opencv-python`; check camera isn't in use |
| Lock fails on Linux | Install `gnome-screensaver` or `xdg-screensaver` |
| `Unauthorized` in bot | Check your ADMIN_ID is set to the correct numeric ID |
| Bot not responding | Check internet, token is valid, no other bot instance running |

---

## 📜 Legal & Ethical Use

This bot is built **exclusively for monitoring your own hardware**.

✅ Allowed: Your own PC, laptop, home server, VM  
❌ Never use to monitor others without consent — this is illegal in most jurisdictions

---

*Built with ❤️ using python-telegram-bot, psutil, and pyautogui*
