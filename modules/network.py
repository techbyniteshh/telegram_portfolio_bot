"""
network.py
==========
Handles all network-related queries:
  - Public IP (via ipify API)
  - Local IP (via socket)
  - Connected LAN devices (ARP table parsing)
"""

import socket
import subprocess
import platform
import requests
import re


# ─── Public IP ───────────────────────────────────────────────────────────────

def get_public_ip() -> str:
    """
    Fetches the machine's public IP address via the ipify API.
    Returns the IP string, or an error message on failure.
    """
    try:
        resp = requests.get("https://api.ipify.org?format=json", timeout=5)
        resp.raise_for_status()
        return resp.json().get("ip", "Unknown")
    except requests.RequestException as e:
        return f"Error: {e}"


# ─── Local IP ────────────────────────────────────────────────────────────────

def get_local_ip() -> str:
    """
    Determines the local LAN IP of this machine.
    Uses a UDP trick (no data is actually sent).
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))       # Google DNS — no data sent
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "Unavailable"


# ─── ARP / LAN Device Discovery ──────────────────────────────────────────────

def get_arp_table() -> list[dict]:
    """
    Reads the OS ARP cache to find recently active LAN devices.
    Returns a list of dicts: [{ip, mac, type}, ...].
    Works on Windows, macOS, and Linux without requiring root.
    """
    devices = []
    os_name = platform.system()

    try:
        if os_name == "Windows":
            output = subprocess.check_output(["arp", "-a"],
                                             encoding="utf-8", errors="ignore")
            # Windows ARP line: "  192.168.1.1          aa-bb-cc-dd-ee-ff     dynamic"
            pattern = re.compile(
                r"(\d{1,3}(?:\.\d{1,3}){3})\s+([\w-]{17})\s+(\w+)"
            )
            for line in output.splitlines():
                m = pattern.search(line)
                if m:
                    ip, mac, dev_type = m.groups()
                    if not ip.endswith(".255"):          # skip broadcasts
                        devices.append({"ip": ip, "mac": mac, "type": dev_type})

        else:  # macOS / Linux
            output = subprocess.check_output(["arp", "-a"],
                                             encoding="utf-8", errors="ignore")
            # Linux/macOS ARP line: "hostname (192.168.1.1) at aa:bb:cc:dd:ee:ff [ether] ..."
            pattern = re.compile(
                r"\((\d{1,3}(?:\.\d{1,3}){3})\)\s+at\s+([\w:]+)"
            )
            for line in output.splitlines():
                m = pattern.search(line)
                if m:
                    ip, mac = m.groups()
                    if not ip.endswith(".255"):
                        devices.append({"ip": ip, "mac": mac, "type": "dynamic"})

    except Exception as e:
        devices.append({"ip": f"Error: {e}", "mac": "—", "type": "—"})

    return devices


def format_network_message() -> str:
    """
    Builds a formatted string showing public IP, local IP,
    and a table of discovered LAN devices.
    """
    public_ip = get_public_ip()
    local_ip  = get_local_ip()
    devices   = get_arp_table()

    lines = [
        "🌐 *Network Info*",
        "",
        f"🔓 *Public IP:*  `{public_ip}`",
        f"🏠 *Local IP:*   `{local_ip}`",
        "",
        "📡 *Devices in ARP Cache (recently active LAN):*",
    ]

    if not devices:
        lines.append("  _(No devices found — cache may be empty)_")
    else:
        for i, dev in enumerate(devices, start=1):
            lines.append(
                f"  {i}. `{dev['ip']}`  |  MAC: `{dev['mac']}`  |  {dev['type']}"
            )

    lines += [
        "",
        "ℹ️ _ARP cache shows devices your machine communicated with recently._",
    ]
    return "\n".join(lines)


def format_ip_message() -> str:
    """Shorter message: just public + local IP."""
    public_ip = get_public_ip()
    local_ip  = get_local_ip()
    return (
        "🌐 *IP Addresses*\n\n"
        f"🔓 *Public IP:*  `{public_ip}`\n"
        f"🏠 *Local IP:*   `{local_ip}`"
    )
