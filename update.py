#!/usr/bin/env python3
"""Build 32 Shadowrocket DOMAIN-SET chunks from MetaCubeX cn (daily) + blackmatrix7 ChinaMax (frozen)."""
import urllib.request, pathlib, datetime

def fetch(url):
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sr-rules-updater"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8").splitlines()
        except Exception:
            pass
    import subprocess
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", url], timeout=120).decode("utf-8").splitlines()

meta = fetch("https://fastly.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@meta/geo/geosite/cn.list")
china = fetch("https://fastly.jsdelivr.net/gh/blackmatrix7/ios_rule_script@master/rule/Shadowrocket/ChinaMaxNoIP/ChinaMaxNoIP_Domain.list")

domains = set()
for l in meta:
    l = l.strip()
    if not l or l.startswith("#"):
        continue
    domains.add("." + l[2:] if l.startswith("+.") else l)
for l in china:
    l = l.strip()
    if l and not l.startswith("#"):
        domains.add(l)

data = sorted(domains)
assert len(data) > 100000, len(data)
n = 32
per = (len(data) + n - 1) // n
today = datetime.date.today().isoformat()
root = pathlib.Path(__file__).parent
for i in range(n):
    chunk = data[i * per:(i + 1) * per]
    text = (f"# CN domain split {i+1}/{n} updated {today}\n"
            "# Sources: MetaCubeX/meta-rules-dat geosite cn (daily) + blackmatrix7 ChinaMaxNoIP (2026-10-28)\n"
            + "\n".join(chunk) + "\n")
    (root / f"chinamax-{i+1:02d}.list").write_text(text, encoding="utf-8")
print(f"total={len(data)} chunks={n} per~{per}")
