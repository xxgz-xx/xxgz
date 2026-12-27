#!/usr/bin/env python3
"""Build Shadowrocket DOMAIN-SET files from MetaCubeX geosite lists (daily)."""
import urllib.request, pathlib, datetime, subprocess

BASE = "https://fastly.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@meta/geo/geosite/{}.list"
ROOT = pathlib.Path(__file__).parent
TODAY = datetime.date.today().isoformat()

def fetch(name):
    url = BASE.format(name)
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sr-rules-updater"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8").splitlines()
        except Exception:
            pass
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", url], timeout=120).decode("utf-8").splitlines()

def convert(name):
    domains = set()
    for l in fetch(name):
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        domains.add("." + l[2:] if l.startswith("+.") else l)
    return sorted(domains)

def write(fname, data, label):
    text = (f"# {label} updated {TODAY}\n"
            "# Source: MetaCubeX/meta-rules-dat geosite (daily)\n"
            + "\n".join(data) + "\n")
    (ROOT / fname).write_text(text, encoding="utf-8")
    print(fname, len(data))

# CN: split into 32 chunks (single 1.5MB table fails Shadowrocket update)
cn = convert("cn")
assert len(cn) > 100000, len(cn)
per = (len(cn) + 31) // 32
for i in range(32):
    write(f"chinamax-{i+1:02d}.list", cn[i*per:(i+1)*per], f"CN domain split {i+1}/32")

for name in ["apple", "gfw", "private", "category-ads-all", "google-cn"]:
    data = convert(name)
    assert len(data) > 50, (name, len(data))
    write({"category-ads-all":"ads.list"}.get(name, f"{name}.list"), data, f"{name} domains")

# Mirror ACL4SSR ad lists (upstream fetched daily, served from this repo)
for src, dst in [("BanAD", "banad.list"), ("BanProgramAD", "banprogramad.list")]:
    url = f"https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@master/Clash/{src}.list"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "sr-rules-updater"})
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    except Exception:
        text = subprocess.check_output(["curl", "-fsSL", "--retry", "3", url], timeout=120).decode("utf-8")
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]
    assert len(lines) > 500, (src, len(lines))
    (ROOT / dst).write_text(f"# {src} mirror updated {TODAY}\n# Source: ACL4SSR/ACL4SSR (daily mirror)\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(dst, len(lines))
