"""
system_info.py
==============
Handles all system-level data: CPU, RAM, Disk, Uptime.
Uses psutil for cross-platform compatibility.
"""

import psutil
import platform
import datetime
import subprocess
import sys


def get_cpu_usage() -> float:
    """Returns current CPU usage as a percentage."""
    return psutil.cpu_percent(interval=1)


def get_ram_usage() -> dict:
    """Returns RAM stats: total, used, free, percent."""
    mem = psutil.virtual_memory()
    return {
        "total_gb": round(mem.total / (1024 ** 3), 2),
        "used_gb":  round(mem.used  / (1024 ** 3), 2),
        "free_gb":  round(mem.available / (1024 ** 3), 2),
        "percent":  mem.percent,
    }


def get_disk_usage(path: str = "/") -> dict:
    """Returns disk stats for the given path."""
    # On Windows, default to C:\
    if platform.system() == "Windows":
        path = "C:\\"
    disk = psutil.disk_usage(path)
    return {
        "total_gb": round(disk.total / (1024 ** 3), 2),
        "used_gb":  round(disk.used  / (1024 ** 3), 2),
        "free_gb":  round(disk.free  / (1024 ** 3), 2),
        "percent":  disk.percent,
    }


def get_uptime() -> str:
    """Returns system uptime as a human-readable string."""
    boot_time = psutil.boot_time()
    now = datetime.datetime.now().timestamp()
    delta = int(now - boot_time)

    days    = delta // 86400
    hours   = (delta % 86400) // 3600
    minutes = (delta % 3600)  // 60
    seconds = delta % 60

    parts = []
    if days:    parts.append(f"{days}d")
    if hours:   parts.append(f"{hours}h")
    if minutes: parts.append(f"{minutes}m")
    parts.append(f"{seconds}s")

    return " ".join(parts)


def get_platform_info() -> dict:
    """Returns OS name, version, and architecture."""
    return {
        "os":      platform.system(),
        "version": platform.version(),
        "arch":    platform.machine(),
        "node":    platform.node(),
    }


def format_status_message() -> str:
    """
    Builds a full formatted status string for Telegram.
    Combines CPU, RAM, Disk, Uptime, and OS info.
    """
    cpu   = get_cpu_usage()
    ram   = get_ram_usage()
    disk  = get_disk_usage()
    up    = get_uptime()
    plat  = get_platform_info()

    # Simple ASCII bar (10 blocks)
    def bar(pct: float) -> str:
        filled = int(pct / 10)
        return "█" * filled + "░" * (10 - filled)

    lines = [
        "🖥️ *System Status*",
        "",
        f"🔧 *OS:* `{plat['os']} {plat['arch']}` — `{plat['node']}`",
        f"⏱️ *Uptime:* `{up}`",
        "",
        f"⚙️ *CPU Usage:*  `{cpu:.1f}%`  {bar(cpu)}",
        "",
        f"💾 *RAM:*",
        f"  Used:  `{ram['used_gb']} GB / {ram['total_gb']} GB` ({ram['percent']}%)",
        f"  {bar(ram['percent'])}",
        "",
        f"💿 *Disk:*",
        f"  Used:  `{disk['used_gb']} GB / {disk['total_gb']} GB` ({disk['percent']}%)",
        f"  {bar(disk['percent'])}",
    ]
    return "\n".join(lines)


def take_screenshot() -> str | None:
    """
    Captures the current screen and saves it to /tmp/screenshot.png.
    Returns the file path, or None on failure.
    """
    try:
        import pyautogui
        path = "/tmp/screenshot.png"
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        return path
    except Exception as e:
        return None


def capture_webcam() -> str | None:
    """
    Captures a single frame from the default webcam.
    Returns the file path, or None on failure.
    """
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return None
        path = "/tmp/webcam.jpg"
        cv2.imwrite(path, frame)
        return path
    except Exception:
        return None


def lock_system() -> tuple[bool, str]:
    """
    Locks the workstation. Supports Windows, macOS, and Linux.
    Returns (success: bool, message: str).
    """
    os_name = platform.system()
    try:
        if os_name == "Windows":
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            return True, "🔒 System locked (Windows)."
        elif os_name == "Darwin":  # macOS
            subprocess.run(
                ["osascript", "-e",
                 'tell application "System Events" to keystroke "q" using {command down, control down}'],
                check=True
            )
            return True, "🔒 System locked (macOS)."
        elif os_name == "Linux":
            # Try common screen lockers
            for cmd in [["gnome-screensaver-command", "--lock"],
                        ["xdg-screensaver", "lock"],
                        ["loginctl", "lock-session"]]:
                try:
                    subprocess.run(cmd, check=True)
                    return True, "🔒 System locked (Linux)."
                except FileNotFoundError:
                    continue
            return False, "❌ No supported screen locker found on Linux."
        else:
            return False, f"❌ Lock not supported on {os_name}."
    except Exception as e:
        return False, f"❌ Lock failed: {e}"


def shutdown_system() -> tuple[bool, str]:
    """
    Initiates an OS shutdown.
    Returns (success: bool, message: str).
    """
    os_name = platform.system()
    try:
        if os_name == "Windows":
            subprocess.run(["shutdown", "/s", "/t", "5"], check=True)
            return True, "⚠️ Shutdown in 5 seconds…"
        elif os_name in ("Darwin", "Linux"):
            subprocess.run(["shutdown", "-h", "now"], check=True)
            return True, "⚠️ Shutting down now…"
        else:
            return False, f"❌ Shutdown not supported on {os_name}."
    except Exception as e:
        return False, f"❌ Shutdown failed: {e}"
