#!/usr/bin/env python3
"""SolOS Shield - builds the system-wide phishing / wallet-drainer DNS blocklist.

Downloads public crypto-scam domain lists, removes allow-listed domains and
writes a hosts file that the local DNS resolver (NetworkManager's dnsmasq)
answers with 0.0.0.0, so scam sites can't open in ANY app or browser.
"""
import argparse
import configparser
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

ETC = "/etc/solos"
VAR = "/var/lib/solos-shield"
UA = "SolOS-Shield/0.1 (+https://github.com/)"
DOMAIN_RE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{1,59})$")


def log(*a):
    print("[shield]", *a, flush=True)


def normalize(d):
    d = d.strip().lower()
    if "://" in d:
        d = d.split("://", 1)[1]
    d = d.split("/", 1)[0].split(":", 1)[0].rstrip(".")
    if d.startswith("*."):
        d = d[2:]
    return d


def read_list(path):
    out = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#", 1)[0].strip()
                if line:
                    out.add(normalize(line))
    except FileNotFoundError:
        pass
    return out


def fetch(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def parse(fmt, text):
    """Returns (block, allow) iterables."""
    if fmt == "json-list":
        return [x for x in json.loads(text) if isinstance(x, str)], []
    if fmt == "metamask":
        data = json.loads(text)
        return data.get("blacklist", []), data.get("whitelist", [])
    if fmt == "hosts":
        out = []
        for line in text.splitlines():
            p = line.split("#", 1)[0].split()
            if len(p) >= 2 and p[0] in ("0.0.0.0", "127.0.0.1"):
                out.extend(p[1:])
        return out, []
    if fmt == "plain":
        return [l.split("#", 1)[0] for l in text.splitlines()], []
    raise ValueError("unknown format: " + fmt)


def is_allowed(d, allow):
    if d in allow:
        return True
    parts = d.split(".")
    return any(".".join(parts[i:]) in allow for i in range(1, len(parts) - 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--etc", default=ETC)
    ap.add_argument("--var", default=VAR)
    ap.add_argument("--offline", action="store_true", help="rebuild from cache, no downloads")
    ap.add_argument("--no-reload", action="store_true", help="don't reload the DNS resolver")
    args = ap.parse_args()

    cfg = configparser.ConfigParser()
    cfg.read(os.path.join(args.etc, "shield.conf"))
    cache_dir = os.path.join(args.var, "cache")
    os.makedirs(cache_dir, exist_ok=True)

    block, allow, stats = set(), set(), {}
    for name, spec in (cfg["sources"].items() if cfg.has_section("sources") else []):
        fmt, url = spec.split(None, 1)
        cache = os.path.join(cache_dir, name + ".json")
        src_block, src_allow, state = None, [], "cache"
        if not args.offline:
            try:
                src_block, src_allow = parse(fmt, fetch(url.strip()))
                src_block = sorted({normalize(x) for x in src_block if isinstance(x, str)})
                src_allow = sorted({normalize(x) for x in src_allow if isinstance(x, str)})
                with open(cache, "w") as f:
                    json.dump({"block": src_block, "allow": src_allow, "time": time.time()}, f)
                state = "downloaded"
            except Exception as e:  # keep the old copy if the download fails
                log(f"{name}: download failed ({e}), using cache")
                src_block = None
        if src_block is None:
            try:
                with open(cache) as f:
                    c = json.load(f)
                src_block, src_allow = c["block"], c.get("allow", [])
            except Exception:
                log(f"{name}: no cache available, skipped")
                stats[name] = {"state": "missing", "domains": 0}
                continue
        block.update(src_block)
        allow.update(src_allow)
        stats[name] = {"state": state, "domains": len(src_block)}
        log(f"{name}: {len(src_block)} domains ({state})")

    allow |= read_list(os.path.join(args.etc, "shield-allow.list"))
    block |= read_list(os.path.join(args.etc, "shield-block.list"))

    final = sorted(d for d in block if DOMAIN_RE.match(d) and not is_allowed(d, allow))
    if not final:
        log("blocklist would be empty - keeping the existing one")
        return 1

    out = os.path.join(args.var, "blocklist.hosts")
    fd, tmp = tempfile.mkstemp(dir=args.var)
    with os.fdopen(fd, "w") as f:
        f.write("# SolOS Shield blocklist - generated %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        for d in final:
            f.write("0.0.0.0 " + d + "\n")
    os.chmod(tmp, 0o644)
    os.replace(tmp, out)
    with open(os.path.join(args.var, "meta.json"), "w") as f:
        json.dump({"updated": time.time(), "domains": len(final), "sources": stats}, f, indent=2)
    log(f"blocklist written: {len(final)} domains -> {out}")

    if not args.no_reload:
        subprocess.run(["nmcli", "general", "reload", "dns-full"], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
