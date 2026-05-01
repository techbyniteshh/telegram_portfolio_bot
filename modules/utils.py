"""
utils.py
========
Shared utilities:
  - Logger setup
  - Log file writing (logs.txt)
  - System usage background logger
  - Miscellaneous helpers
"""

import logging
import time
import threading
import os
from datetime import datetime


# ─── Logging Setup ────────────────────────────────────────────────────────────

LOG_FILE = "logs.txt"

def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """
    Configures root logging to both stdout and logs.txt.
    Returns the root logger.
    """
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"

    handlers: list[logging.Handler] = [
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ]

    logging.basicConfig(level=level, format=fmt, datefmt=datefmt, handlers=handlers)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    return logging.getLogger()


def append_log(message: str):
    """Appends a timestamped line to logs.txt."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")


# ─── Background System-Usage Logger ──────────────────────────────────────────

class UsageLogger:
    """
    Periodically logs CPU, RAM, and disk usage to logs.txt.
    Runs in a daemon thread so it exits when the main process exits.
    """

    def __init__(self, interval_minutes: int = 5):
        self.interval = interval_minutes * 60  # convert to seconds
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self):
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run, daemon=True, name="UsageLogger"
        )
        self._thread.start()

    def stop(self):
        self._stop_event.set()

    def _run(self):
        import psutil
        logger = logging.getLogger("UsageLogger")
        while not self._stop_event.is_set():
            try:
                cpu  = psutil.cpu_percent(interval=1)
                mem  = psutil.virtual_memory()
                disk = psutil.disk_usage("/" if os.name != "nt" else "C:\\")
                msg  = (
                    f"USAGE | CPU={cpu:.1f}% | "
                    f"RAM={mem.percent:.1f}% ({mem.used//(1024**2)}MB used) | "
                    f"Disk={disk.percent:.1f}%"
                )
                logger.info(msg)
                append_log(msg)
            except Exception as e:
                logger.error("UsageLogger error: %s", e)
            self._stop_event.wait(self.interval)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def load_env_file(path: str = ".env") -> None:
    """
    Loads simple KEY=VALUE pairs from a .env file into os.environ.
    Existing environment variables are left unchanged.
    """
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

def human_bytes(n: int) -> str:
    """Convert bytes to a human-readable string (KB / MB / GB)."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def timestamp() -> str:
    """Returns the current datetime as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def env_required(name: str) -> str:
    """
    Reads an environment variable. Raises RuntimeError if not set.
    Use this for critical config (token, admin ID).
    """
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Required environment variable '{name}' is not set. "
            f"Please export it before running the bot."
        )
    return value
