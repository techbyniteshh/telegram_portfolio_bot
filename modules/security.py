"""
security.py
===========
Admin authorization, rate limiting, and IP-change monitoring.
All checks run before any command handler processes a request.
"""

import time
import logging
import threading
from collections import defaultdict
from typing import Callable

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


# ─── Admin Guard ─────────────────────────────────────────────────────────────

def is_authorized(user_id: int, admin_id: int) -> bool:
    """Returns True only if the requesting user is the configured admin."""
    return user_id == admin_id


def admin_only(admin_id: int):
    """
    Decorator factory for command handlers.
    Usage:
        @admin_only(ADMIN_ID)
        async def my_command(update, context): ...
    """
    def decorator(func: Callable):
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
            user = update.effective_user
            if user is None or user.id != admin_id:
                uid  = user.id   if user else "unknown"
                name = user.name if user else "unknown"
                logger.warning("Unauthorized access attempt by %s (id=%s)", name, uid)
                await update.message.reply_text(
                    "⛔ *Unauthorized.*\n"
                    "This bot is private and does not respond to strangers.",
                    parse_mode="Markdown",
                )
                return
            return await func(update, context)
        # Preserve the original function name so PTB can register it
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


# ─── Rate Limiter ─────────────────────────────────────────────────────────────

class RateLimiter:
    """
    Simple in-memory rate limiter.
    Allows at most `max_calls` command calls per `period` seconds per user.
    """

    def __init__(self, max_calls: int = 5, period: float = 30.0):
        self.max_calls = max_calls
        self.period    = period
        # user_id → list of timestamps of recent calls
        self._history: dict[int, list[float]] = defaultdict(list)
        self._lock = threading.Lock()

    def is_allowed(self, user_id: int) -> bool:
        """
        Returns True if the user has not exceeded the rate limit.
        Cleans up old timestamps on each check.
        """
        now = time.monotonic()
        with self._lock:
            timestamps = self._history[user_id]
            # Remove timestamps outside the rolling window
            self._history[user_id] = [t for t in timestamps if now - t < self.period]
            if len(self._history[user_id]) >= self.max_calls:
                return False
            self._history[user_id].append(now)
            return True

    def rate_limited(self):
        """
        Decorator that applies rate limiting to a command handler.
        Depends on admin_only already extracting the real user.
        """
        def decorator(func: Callable):
            async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
                user_id = update.effective_user.id
                if not self.is_allowed(user_id):
                    await update.message.reply_text(
                        "⏳ *Slow down!* You're sending commands too fast.\n"
                        f"Limit: {self.max_calls} commands per {int(self.period)}s.",
                        parse_mode="Markdown",
                    )
                    return
                return await func(update, context)
            wrapper.__name__ = func.__name__
            return wrapper
        return decorator


# ─── IP Change Monitor ────────────────────────────────────────────────────────

class IPChangeMonitor:
    """
    Background thread that checks the public IP every `interval` seconds.
    Fires `on_change_callback(old_ip, new_ip)` when a change is detected.
    """

    def __init__(self, interval: int = 300):
        self.interval           = interval
        self._current_ip: str | None = None
        self._thread: threading.Thread | None = None
        self._stop_event        = threading.Event()
        self._on_change: Callable | None = None

    def set_callback(self, callback: Callable):
        """Register the async callback to invoke on IP change."""
        self._on_change = callback

    def start(self):
        """Start the monitoring thread."""
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name="IPMonitor")
        self._thread.start()
        logger.info("IP change monitor started (interval=%ds).", self.interval)

    def stop(self):
        """Signal the monitoring thread to stop."""
        self._stop_event.set()
        logger.info("IP change monitor stopped.")

    def _run(self):
        """Internal loop: fetch IP, compare, notify."""
        import requests as req

        while not self._stop_event.is_set():
            try:
                resp = req.get("https://api.ipify.org?format=json", timeout=5)
                new_ip = resp.json().get("ip", "")
                if self._current_ip is None:
                    self._current_ip = new_ip
                    logger.info("IP monitor initialized: %s", new_ip)
                elif new_ip != self._current_ip:
                    old_ip = self._current_ip
                    self._current_ip = new_ip
                    logger.warning("Public IP changed: %s → %s", old_ip, new_ip)
                    if self._on_change:
                        # Schedule callback from the main event loop later
                        self._on_change(old_ip, new_ip)
            except Exception as e:
                logger.error("IP monitor fetch error: %s", e)

            self._stop_event.wait(self.interval)
