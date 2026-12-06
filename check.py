#!/usr/bin/env python3
"""Smoke-test the network-layer stand: python3 check.py --stand stand

Checks run inside the containers (docker compose exec) and change nothing on pc,
so the student's own routes and addresses are not touched. Each line must start with OK.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stand", default="stand")
    args = ap.parse_args()
    stand = Path(args.stand)
    s = json.loads((stand / "student.json").read_text())
    compose = ["docker", "compose", "-f", str(stand / "compose.yaml")]

    def sh(service: str, cmd: str) -> str:
        p = subprocess.run(compose + ["exec", "-T", service, "bash", "-c", cmd], capture_output=True, text=True)
        return p.stdout + p.stderr

    t = {x["kind"]: x["addr"] for x in s["targets"]}
    checks = [
        ("pc: адреса", s["pc"] in sh("pc", "ip -br -4 addr show eth0")),
        ("pc -> home", " 0% packet loss" in sh("pc", f"ping -c1 -W2 {s['home_lan']}")),
        ("pc -> vpn", " 0% packet loss" in sh("pc", f"ping -c1 -W2 {s['vpn_lan']}")),
        ("pc -> srv", f"srv {s['srv']}" in sh("pc", f"curl -s -m5 http://{s['srv']}/")),
        ("looking glass home", "default via" in sh("pc", f"curl -s -m5 http://{s['home_lan']}:8000/route")),
        ("looking glass isp", f"cust0    mtu {s['wan_mtu']}" in sh("pc", f"curl -s -m5 http://{s['isp_wan']}:8000/link")),
        ("looking glass vpn", f"corp0    mtu {s['corp_mtu']}" in sh("pc", f"curl -s -m5 http://{s['vpn_lan']}:8000/link")),
        ("vpn -> intra", f"intra {s['intra']}" in sh("vpn", f"curl -s -m5 http://{s['intra']}/")),
        ("srv: адреси завдання 5", all(t[k] in sh("srv", "ip -br -4 addr") for k in ("ok", "noicmp", "drop", "filtered"))),
    ]
    bad = False
    for name, ok in checks:
        bad |= not ok
        print(f"{'OK  ' if ok else 'FAIL'} {name}")
    if bad:
        print("Стенд працює неповністю. Перезапустіть ./up.sh; якщо не допомогло, зверніться до викладача.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
