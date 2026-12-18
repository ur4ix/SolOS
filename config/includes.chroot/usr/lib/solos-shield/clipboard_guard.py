#!/usr/bin/env python3
"""SolOS Shield - Clipboard Guard.

Protects against two of the most common ways traders lose funds:

1. Clipper malware: you copy a Solana address and malware instantly swaps it
   for the attacker's address. Guard detects the swap, puts YOUR address back
   and shows an alert.
2. Address poisoning: scammers send dust from an address that starts/ends with
   the same characters as one you use, hoping you copy it from history. Guard
   warns when a copied address only *looks like* one you copied recently.

Every copied address is also shown as a short "ABCD…WXYZ" notification so you
can compare it with what you paste.
"""
import collections
import configparser
import os
import subprocess
import sys
import time

APP = "SolOS Shield"
ICON = "/usr/share/solos/icons/shield.svg"
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_IDX = {c: i for i, c in enumerate(B58)}


# ---------- address helpers ----------
def b58_len(s):
    n = 0
    for c in s:
        i = B58_IDX.get(c)
        if i is None:
            return -1
        n = n * 58 + i
    return (len(s) - len(s.lstrip("1"))) + (n.bit_length() + 7) // 8


def is_sol_address(s):
    s = s.strip()
    return 32 <= len(s) <= 44 and b58_len(s) == 32


def short(a):
    return f"{a[:4]}…{a[-4:]}"


def lookalike(a, b):
    return a != b and (a[:4] == b[:4] or a[-4:] == b[-4:])


# ---------- settings ----------
def load_settings():
    cfg = configparser.ConfigParser()
    cfg.read(["/etc/solos/shield.conf", os.path.expanduser("~/.config/solos/shield.conf")])
    c = cfg["clipboard"] if cfg.has_section("clipboard") else {}
    g = lambda k, d: c.get(k, d) if hasattr(c, "get") else d
    return {
        "notify_on_copy": str(g("notify_on_copy", "true")).lower() == "true",
        "restore_on_swap": str(g("restore_on_swap", "true")).lower() == "true",
        "swap_window": float(g("swap_window_seconds", "1.0")),
        "poison_lookback": float(g("poison_lookback_minutes", "30")) * 60,
    }


# ---------- UI ----------
def notify(title, body, urgency="normal", timeout_ms=None):
    cmd = ["notify-send", "-a", APP, "-u", urgency, "-i", ICON]
    if timeout_ms:
        cmd += ["-t", str(timeout_ms)]
    try:
        subprocess.Popen(cmd + [title, body])
    except FileNotFoundError:
        print(f"[{urgency}] {title}: {body}", file=sys.stderr)


def popup(text):
    try:
        subprocess.Popen(["kdialog", "--title", APP, "--error", text])
    except FileNotFoundError:
        pass


# ---------- clipboard backend (KDE Klipper over D-Bus) ----------
class Klipper:
    def __init__(self):
        import dbus
        self.dbus = dbus
        self.iface = None

    def _connect(self):
        bus = self.dbus.SessionBus()
        obj = bus.get_object("org.kde.klipper", "/klipper")
        self.iface = self.dbus.Interface(obj, "org.kde.klipper.klipper")

    def _call(self, name, *a):
        for _ in range(2):
            try:
                if self.iface is None:
                    self._connect()
                return getattr(self.iface, name)(*a)
            except Exception:
                self.iface = None
        raise RuntimeError("klipper unavailable")

    def get(self):
        return str(self._call("getClipboardContents"))

    def set(self, text):
        self._call("setClipboardContents", text)

    def history(self, n=3):
        try:
            return [str(x) for x in self._call("getClipboardHistoryMenu")][:n]
        except Exception:
            return []


# ---------- detection core ----------
class Guard:
    def __init__(self, clip, settings, clock=time.monotonic):
        self.clip, self.s, self.clock = clip, settings, clock
        self.prev = clip.get()
        self.prev_t = clock()
        self.recent = collections.deque(maxlen=50)   # (address, time)
        self.swaps = collections.deque(maxlen=10)    # times of detected swaps
        self.hijack_mode = False

    def step(self):
        cur = self.clip.get()
        if cur == self.prev:
            return None
        now = self.clock()
        c, p = cur.strip(), self.prev.strip()
        event = None

        if is_sol_address(c):
            orig = None
            hist = self.clip.history(3)
            # Two changes inside one poll interval: an intermediate value we never saw
            if len(hist) > 1 and hist[0].strip() == c:
                inter = hist[1].strip()
                if inter != p and inter != c and is_sol_address(inter):
                    orig = inter
            # Address replaced by another address almost instantly
            if orig is None and is_sol_address(p) and p != c and now - self.prev_t < self.s["swap_window"]:
                orig = p

            if orig:
                event = self.on_swap(orig, c, now)
                if event == "swap-restored":
                    cur = orig
            else:
                since = now - self.s["poison_lookback"]
                twin = next((a for a, t in reversed(self.recent) if t >= since and lookalike(a, c)), None)
                if twin:
                    event = "poison"
                    notify("⚠ Look-alike address!",
                           f"You copied {short(c)}\nbut recently used {short(twin)}.\n"
                           "Possible address poisoning - check EVERY character before sending.",
                           "critical")
                else:
                    event = "copy"
                    if self.s["notify_on_copy"]:
                        notify("Address copied", f"{short(c)}  — verify it after pasting", "low", 2500)
                self.recent.append((c, now))

        self.prev, self.prev_t = cur, now
        return event

    def on_swap(self, orig, new, now):
        self.swaps.append(now)
        recent_swaps = [t for t in self.swaps if now - t < 15]
        if len(recent_swaps) >= 3:
            self.hijack_mode = True
        if self.hijack_mode:
            msg = ("CLIPBOARD HIJACKER ACTIVE!\n\nSomething on this computer keeps replacing "
                   "copied wallet addresses.\nDo NOT send any funds from this machine.\n"
                   "Disconnect from the internet and move funds from a clean device.")
            notify("🚨 Clipboard hijacker detected", msg, "critical")
            popup(msg)
            return "hijack"
        msg = (f"The address you copied was replaced!\n\nYou copied:   {orig}\n"
               f"Replaced with: {new}\n\n")
        if self.s["restore_on_swap"]:
            self.clip.set(orig)
            msg += "Your original address was restored. This usually means clipper malware - run a check."
        else:
            msg += "Do NOT paste it. This usually means clipper malware."
        notify("🚨 Address swap blocked", msg, "critical")
        popup(msg)
        return "swap-restored" if self.s["restore_on_swap"] else "swap"


def main():
    settings = load_settings()
    clip = Klipper()
    while True:  # wait for the desktop clipboard service
        try:
            clip.get()
            break
        except Exception:
            time.sleep(3)
    guard = Guard(clip, settings)
    notify("Shield active", "Clipboard Guard and phishing protection are on.", "low", 4000)
    while True:
        try:
            guard.step()
        except Exception:
            time.sleep(2)
        time.sleep(0.25)


if __name__ == "__main__":
    main()
