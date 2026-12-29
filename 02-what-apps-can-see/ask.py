#!/usr/bin/env python3
"""Ask this Mac thirty things, the way any program you install could, and say only which ones it answered.

    python3 ask.py            a table: answered or not
    python3 ask.py --list     the command behind each question, without running any
    python3 ask.py --json     the same result as JSON

No administrator rights, no network, nothing written to disk. An answer is held in memory just long enough to check that it
looks like what was asked for (a serial number, an address, a list), then it is dropped. Values are never printed.
"""
import argparse
import json
import re
import subprocess
import sys
import time

UUID = r"[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}"
MAC = r"[0-9a-f][048c][0-9a-f]{10}"      # given by the maker; the private address macOS makes up for each Wi-Fi network does not count
IPV4 = r"\b(?!127\.)\d{1,3}(\.\d{1,3}){3}\b"

# (group, what, command, what a real answer looks like). A command that fails, or prints something else, is "no answer".
QUESTIONS = [
    ("identity", "hardware UUID", "ioreg -rd1 -c IOPlatformExpertDevice", rf'"IOPlatformUUID" = "{UUID}"'),
    ("identity", "serial number", "ioreg -rd1 -c IOPlatformExpertDevice", r'"IOPlatformSerialNumber" = "\w{8,}"'),
    ("identity", "computer name", "scutil --get ComputerName", r"\S"),
    ("identity", "boot session ID", "sysctl -n kern.bootsessionuuid", UUID),
    ("hardware", "processor", "sysctl -n machdep.cpu.brand_string", r"Apple|Intel"),
    ("hardware", "core count", "sysctl -n hw.ncpu", r"^\d+$"),
    ("hardware", "memory size", "sysctl -n hw.memsize", r"^\d{9,}$"),
    ("hardware", "model", "sysctl -n hw.model", r"Mac"),
    ("hardware", "graphics chip", "ioreg -rc IOAccelerator -d1", r'"model" = \S+'),
    ("hardware", "disk size", "df -k /", r"^/dev/\S+\s+\d+"),
    ("hardware", "battery state", "pmset -g batt", r"\d+%"),
    ("network", "network interfaces", "ifconfig -l", r"\ben\d"),
    ("network", "local IP address", "ifconfig", rf"inet {IPV4}"),
    ("network", "hardware network address", "ioreg -rc IONetworkController -d1", rf'"IOMACAddress" = <{MAC}>'),
    ("network", "DNS servers", "scutil --dns", r"nameserver\[\d+\] : \S+"),
    ("network", "proxy settings", "scutil --proxy", r"<dictionary> \{\s*\w+ :"),
    ("network", "listening ports", "netstat -an -p tcp", r"\bLISTEN\b"),
    ("network", "hosts file", "cat /etc/hosts", r"localhost"),
    ("user", "user name", "id -un", r"^\S+$"),
    ("user", "groups, admin or not", "id -Gn", r"\bstaff\b|\bstudents\b|\w+ \w+"),
    ("user", "language and region", "defaults read -g AppleLocale", r"^[a-z]{2,3}([_-]\S+)?$"),
    ("user", "time zone", "readlink /etc/localtime", r"zoneinfo/\S+"),
    ("user", "seconds since last key or mouse", "ioreg -rc IOHIDSystem -d1", r'"HIDIdleTime" = \d+'),
    ("user", "time since start", "sysctl -n kern.boottime", r"sec = \d+"),
    ("user", "running programs", "ps -axo comm", r"^/\S+(?:\n.*){20,}"),
    ("user", "installed apps", "ls /Applications", r"\.app$"),
    ("security", "disk encryption on or off", "fdesetup status", r"FileVault is (On|Off)"),
    ("security", "system protection on or off", "csrutil status", r"status: (enabled|disabled)"),
    ("security", "virtual machine or not", "sysctl -n kern.hv_vmm_present", r"^[01]$"),
    ("security", "system version", "sw_vers -productVersion", r"^\d+\.\d+"),
]


def answered(command, looks_like, timeout=10):
    """Did the command print what was asked for? Returns yes or no: the text itself never leaves this function."""
    try:
        run = subprocess.run(command.split(), capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return re.search(looks_like, run.stdout.strip(), re.M | re.I) is not None


def ask(questions=QUESTIONS):
    start = time.monotonic()
    rows = []
    for group, what, command, looks_like in questions:
        row = {"group": group, "what": what,
               "answered": answered(command, looks_like)}
        rows.append(row)
    return {"asked": len(rows), "answered": sum(r["answered"] for r in rows), "seconds": round(time.monotonic() - start, 2), "rows": rows}


def table(result):
    lines, group = [], None
    for row in result["rows"]:
        if row["group"] != group:
            group = row["group"]
            lines += ["", group.upper()]
        lines.append(f"  {'answered ' if row['answered'] else 'no answer'}  {row['what']}")
    return "\n".join(lines[1:] + ["", f"{result['answered']} of {result['asked']} answered in {result['seconds']} seconds."])


def main():
    parser = argparse.ArgumentParser(description="Which of thirty things does this Mac tell an ordinary program? Values are never shown.")
    parser.add_argument("--list", action="store_true", help="show the command behind each question, without running any")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args()
    if args.list:
        print("\n".join(f"{what:34} {command}" for _, what, command, _ in QUESTIONS))
        return
    if sys.platform != "darwin":
        sys.exit("These are macOS commands: run this on a Mac.")
    result = ask()
    print(json.dumps(result, indent=1) if args.json else table(result))


if __name__ == "__main__":
    main()
