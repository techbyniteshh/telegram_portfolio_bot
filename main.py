"""
main.py
=======
Guardian Bot — Personal System Monitor & Automation Bot
========================================================
Entry point. Loads config, registers handlers, starts polling.

Environment variables required:
  BOT_TOKEN   — Your Telegram bot token (from @BotFather)
  ADMIN_ID    — Your Telegram numeric user ID (from @userinfobot)

Optional:
  LOG_INTERVAL_MINUTES — How often to log system usage (default: 5)
  IP_CHECK_INTERVAL_SECONDS — How often to check public IP (default: 300)
"""

import asyncio
import logging
import os
import sys

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# ── Local modules ────────────────────────────────────────────────────────────
from modules.utils    import setup_logging, load_env_file, env_required, append_log, UsageLogger, timestamp
from modules.security import admin_only, RateLimiter, IPChangeMonitor
from modules import system_info as sysinfo
from modules import network     as net

# ─── Configuration ───────────────────────────────────────────────────────────

logger = setup_logging(logging.INFO)
load_env_file()

try:
    BOT_TOKEN = env_required("BOT_TOKEN")
    ADMIN_ID  = int(env_required("ADMIN_ID"))
except (RuntimeError, ValueError) as e:
    logger.critical("Config error: %s", e)
    sys.exit(1)

LOG_INTERVAL     = int(os.getenv("LOG_INTERVAL_MINUTES", "5"))
IP_CHECK_INTERVAL = int(os.getenv("IP_CHECK_INTERVAL_SECONDS", "300"))

# ─── Shared instances ─────────────────────────────────────────────────────────

rate_limiter = RateLimiter(max_calls=8, period=30.0)

# Stores shutdown confirmation state per user
shutdown_pending: dict[int, bool] = {}

# PTB 21.3 misses this private slot under Python 3.14.
class GuardianApplication(Application):
    __slots__ = ("_Application__stop_running_marker",)


telegram_loop: asyncio.AbstractEventLoop | None = None


async def remember_telegram_loop(app: Application) -> None:
    """Store PTB's running event loop for callbacks from background threads."""
    global telegram_loop
    telegram_loop = asyncio.get_running_loop()


# ─── Command Handlers ─────────────────────────────────────────────────────────

@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /start — Welcome message listing all available commands.
    """
    name = update.effective_user.first_name or "Admin"
    text = (
        f"👋 Welcome back, *{name}*!\n\n"
        "🛡️ *Guardian Bot* — Your personal system sentinel.\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📊 *Monitoring*\n"
        "  /status — CPU, RAM, Disk, Uptime\n"
        "  /uptime — System uptime\n"
        "  /ip     — Public & local IP\n"
        "  /network — LAN devices (ARP)\n\n"
        "📸 *Capture*\n"
        "  /screenshot — Grab current screen\n"
        "  /camera     — Webcam snapshot\n\n"
        "⚙️ *Control*\n"
        "  /lock     — Lock the workstation\n"
        "  /shutdown — Shutdown system (2-step)\n\n"
        "🚨 *Alerts*\n"
        "  /alert\\_test — Send a test alert\n"
        "  /panic       — Screenshot + IP + Lock\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "✅ All commands are admin-only & rate-limited."
    )
    await update.message.reply_text(text, parse_mode="Markdown")
    append_log(f"Bot started / /start called by ADMIN ({ADMIN_ID})")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /status — Shows full system metrics.
    """
    await update.message.reply_text("⏳ Gathering system stats…")
    try:
        msg = sysinfo.format_status_message()
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_ip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /ip — Show public + local IP.
    """
    await update.message.reply_text("⏳ Fetching IPs…")
    try:
        msg = net.format_ip_message()
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_network(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /network — Show LAN devices from ARP cache.
    """
    await update.message.reply_text("⏳ Scanning ARP table…")
    try:
        msg = net.format_network_message()
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_uptime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /uptime — Show system uptime.
    """
    uptime = sysinfo.get_uptime()
    await update.message.reply_text(
        f"⏱️ *System Uptime:* `{uptime}`", parse_mode="Markdown"
    )


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /screenshot — Capture the screen and send as a photo.
    """
    await update.message.reply_text("📸 Capturing screen…")
    path = sysinfo.take_screenshot()
    if path:
        try:
            with open(path, "rb") as f:
                await update.message.reply_photo(
                    photo=f,
                    caption=f"🖥️ Screenshot — {timestamp()}"
                )
        except Exception as e:
            await update.message.reply_text(f"❌ Could not send image: {e}")
    else:
        await update.message.reply_text(
            "❌ Screenshot failed. Make sure `pyautogui` is installed "
            "and a display is available."
        )


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_camera(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /camera — Capture a frame from the default webcam.
    """
    await update.message.reply_text("📷 Accessing webcam…")
    path = sysinfo.capture_webcam()
    if path:
        try:
            with open(path, "rb") as f:
                await update.message.reply_photo(
                    photo=f,
                    caption=f"📷 Webcam — {timestamp()}"
                )
        except Exception as e:
            await update.message.reply_text(f"❌ Could not send image: {e}")
    else:
        await update.message.reply_text(
            "❌ Webcam capture failed. Make sure `opencv-python` is installed "
            "and a camera is connected."
        )


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_lock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /lock — Lock the workstation.
    """
    success, message = sysinfo.lock_system()
    await update.message.reply_text(message)
    append_log(f"Lock command executed. Success={success}")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /shutdown — First call asks for confirmation via inline buttons.
    """
    keyboard = [
        [
            InlineKeyboardButton("✅ Yes, shutdown", callback_data="shutdown_confirm"),
            InlineKeyboardButton("❌ Cancel",        callback_data="shutdown_cancel"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "⚠️ *Are you sure you want to shut down this machine?*\n\n"
        "This action cannot be undone remotely.",
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )


async def callback_shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles inline button press for /shutdown confirmation.
    """
    query = update.callback_query
    await query.answer()

    # Double-check admin
    if query.from_user.id != ADMIN_ID:
        await query.edit_message_text("⛔ Unauthorized.")
        return

    if query.data == "shutdown_confirm":
        await query.edit_message_text("⚙️ Initiating shutdown…")
        success, message = sysinfo.shutdown_system()
        await context.bot.send_message(chat_id=ADMIN_ID, text=message)
        append_log(f"Shutdown command executed. Success={success}")
    elif query.data == "shutdown_cancel":
        await query.edit_message_text("✅ Shutdown cancelled.")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_alert_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /alert_test — Sends a test alert to confirm notifications are working.
    """
    msg = (
        "🔔 *Test Alert*\n\n"
        f"✅ Alert system is working correctly.\n"
        f"🕐 Time: `{timestamp()}`\n"
        f"🌐 Public IP: `{net.get_public_ip()}`"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")
    append_log("Test alert sent.")


@admin_only(ADMIN_ID)
@rate_limiter.rate_limited()
async def cmd_panic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    /panic — Emergency response: screenshot + IP report + lock system.
    Executes all three steps in sequence.
    """
    await update.message.reply_text("🚨 *PANIC MODE ACTIVATED*", parse_mode="Markdown")
    append_log("PANIC command triggered.")

    # Step 1: Screenshot
    await update.message.reply_text("📸 Step 1/3: Taking screenshot…")
    path = sysinfo.take_screenshot()
    if path:
        try:
            with open(path, "rb") as f:
                await update.message.reply_photo(photo=f, caption="📸 Panic screenshot")
        except Exception as e:
            await update.message.reply_text(f"Screenshot error: {e}")
    else:
        await update.message.reply_text("⚠️ Screenshot unavailable.")

    # Step 2: IP info
    await update.message.reply_text("🌐 Step 2/3: Fetching IP…")
    ip_msg = net.format_ip_message()
    await update.message.reply_text(ip_msg, parse_mode="Markdown")

    # Step 3: Lock
    await update.message.reply_text("🔒 Step 3/3: Locking system…")
    success, lock_msg = sysinfo.lock_system()
    await update.message.reply_text(lock_msg)

    await update.message.reply_text(
        "✅ Panic sequence complete.\n"
        "Screenshot captured, IP logged, system locked."
    )


# ─── Background IP Monitor Callback ──────────────────────────────────────────

def build_ip_change_callback(app: Application):
    """
    Returns a function that, when called by IPChangeMonitor,
    schedules an async Telegram message via the app's event loop.
    """
    def on_ip_change(old_ip: str, new_ip: str):
        text = (
            "🚨 *PUBLIC IP CHANGED!*\n\n"
            f"🔴 Old IP: `{old_ip}`\n"
            f"🟢 New IP: `{new_ip}`\n"
            f"🕐 Time:   `{timestamp()}`"
        )
        append_log(f"IP change detected: {old_ip} → {new_ip}")
        if telegram_loop is None:
            logger.warning("IP changed before Telegram event loop was ready.")
            return

        # Thread-safe: schedule the coroutine on PTB's event loop.
        asyncio.run_coroutine_threadsafe(
            app.bot.send_message(
                chat_id=ADMIN_ID,
                text=text,
                parse_mode="Markdown"
            ),
            telegram_loop
        )
    return on_ip_change


# ─── Application Bootstrap ────────────────────────────────────────────────────

def main():
    """Build and run the Telegram bot application."""

    logger.info("Starting Guardian Bot (admin_id=%d)…", ADMIN_ID)

    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

    # ── Build the PTB Application ──────────────────────────────────────────
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .application_class(GuardianApplication)
        .post_init(remember_telegram_loop)
        .build()
    )

    # ── Register Command Handlers ──────────────────────────────────────────
    app.add_handler(CommandHandler("start",       cmd_start))
    app.add_handler(CommandHandler("status",      cmd_status))
    app.add_handler(CommandHandler("ip",          cmd_ip))
    app.add_handler(CommandHandler("network",     cmd_network))
    app.add_handler(CommandHandler("uptime",      cmd_uptime))
    app.add_handler(CommandHandler("screenshot",  cmd_screenshot))
    app.add_handler(CommandHandler("camera",      cmd_camera))
    app.add_handler(CommandHandler("lock",        cmd_lock))
    app.add_handler(CommandHandler("shutdown",    cmd_shutdown))
    app.add_handler(CommandHandler("alert_test",  cmd_alert_test))
    app.add_handler(CommandHandler("panic",       cmd_panic))

    # ── Register Callback Handler (inline buttons) ─────────────────────────
    app.add_handler(CallbackQueryHandler(callback_shutdown, pattern="^shutdown_"))

    # ── Start Background Services ──────────────────────────────────────────

    # 1. System usage logger (writes to logs.txt)
    usage_logger = UsageLogger(interval_minutes=LOG_INTERVAL)
    usage_logger.start()
    logger.info("UsageLogger started (every %d min).", LOG_INTERVAL)

    # 2. IP change monitor
    ip_monitor = IPChangeMonitor(interval=IP_CHECK_INTERVAL)
    ip_monitor.set_callback(build_ip_change_callback(app))
    ip_monitor.start()
    logger.info("IPChangeMonitor started (every %ds).", IP_CHECK_INTERVAL)

    # ── Run the bot (long polling) ─────────────────────────────────────────
    logger.info("Bot is polling. Press Ctrl+C to stop.")
    append_log("Guardian Bot started.")

    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,   # ignore messages sent while bot was offline
    )

    # ── Cleanup on exit ────────────────────────────────────────────────────
    usage_logger.stop()
    ip_monitor.stop()
    append_log("Guardian Bot stopped.")
    logger.info("Bot shut down cleanly.")


if __name__ == "__main__":
    main()
