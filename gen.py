#!/usr/bin/env python3
"""Generate the network-layer lab stand.

Usage:
    python3 gen.py --student <id>                       # student mode (Codespaces): stand in ./stand
    python3 gen.py --student <id> --salt opism-2026
    python3 gen.py --answers students.csv               # instructor: variants of a group, no stand

Unlike the DNS, TLS and transport stands there is no group mode: every student has an isolated
topology of six containers and four networks, and the address plans of different students overlap,
which Docker does not allow on one host. Each student runs the stand in their own codespace.

CSV columns for --answers: id[,name]. Student zone and work/ are never overwritten.
"""
import argparse
import csv
import ipaddress as ip
import json
import random
import re
import secrets
import string
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

HERE = Path(__file__).resolve().parent
LAN_PREFIXES = [24, 25, 26, 27]
WAN_MTUS = [1400, 1420, 1440, 1452, 1460, 1480, 1492]
CORP_MTUS = [1280, 1300, 1320, 1340, 1360, 1380]
TARGETS = ["ok", "noicmp", "nohost", "drop", "filtered", "loop"]


def _subnet(r: random.Random, parent: str, prefix: int) -> ip.IPv4Network:
    parent = ip.ip_network(parent)
    k = r.randrange(2 ** (prefix - parent.prefixlen))
    return ip.ip_network((int(parent.network_address) + k * 2 ** (32 - prefix), prefix))


def variant(sid: str, salt: str) -> dict:
    """Deterministic per-student parameters: same id + salt -> same variant."""
    r = random.Random(f"{salt}:ip:{sid}")

    lan = _subnet(r, f"192.168.{r.randint(1, 254)}.0/24", r.choice(LAN_PREFIXES))
    lh = list(lan.hosts())
    pc, vpn_lan = r.sample(lh[1:-1], 2)

    wan = _subnet(r, "100.64.0.0/10", 29)
    wh = list(wan.hosts())

    dc = ip.ip_network(r.choice(["198.51.100.0/24", "203.0.113.0/24"]))
    dh = list(dc.hosts())
    srv, a_ok, a_noicmp, a_drop, a_filtered, a_nohost = r.sample(dh[1:-1], 6)

    loop_net = ip.ip_network("192.0.2.0/24")
    a_loop = r.choice(list(loop_net.hosts()))

    corp = ip.ip_network(f"172.{r.randint(20, 30)}.0.0/16")
    link = _subnet(r, str(corp), 24)
    ch = list(link.hosts())
    intra = r.choice(ch[1:-1])

    kinds = TARGETS[:]
    r.shuffle(kinds)
    addr = {"ok": a_ok, "noicmp": a_noicmp, "nohost": a_nohost, "drop": a_drop,
            "filtered": a_filtered, "loop": a_loop}
    return {
        "lan": str(lan), "lan_gw_docker": str(lh[-1]), "home_lan": str(lh[0]), "pc": str(pc),
        "vpn_lan": str(vpn_lan),
        "wan": str(wan), "isp_wan": str(wh[0]), "home_wan": str(wh[1]), "wan_gw_docker": str(wh[-1]),
        "dc": str(dc), "isp_dc": str(dh[0]), "dc_gw_docker": str(dh[-1]), "srv": str(srv),
        "corp": str(corp), "corp_link": str(link), "vpn_corp": str(ch[0]), "intra": str(intra),
        "corp_gw_docker": str(ch[-1]),
        "loop_net": str(loop_net),
        "targets": [{"label": f"T{i}", "kind": k, "addr": str(addr[k])} for i, k in enumerate(kinds, 1)],
        "wan_mtu": r.choice(WAN_MTUS),
        "corp_mtu": r.choice(CORP_MTUS),
        "fwd_port": r.randint(2000, 9999),
        "token": f"{r.getrandbits(32):08x}",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--student", help="build a one-student stand for this id")
    ap.add_argument("--answers", help="instructor: roster CSV -> instructor/answers.csv, no stand")
    ap.add_argument("--out", default="stand")
    ap.add_argument("--salt", default="opism-2026", help="change it per group/semester to get new variants")
    ap.add_argument("--bind-addr", default="0.0.0.0", help="host address for the ttyd port")
    args = ap.parse_args()
    if bool(args.student) == bool(args.answers):
        sys.exit("give either --student <id> or --answers <roster.csv>")

    out = Path(args.out)
    if args.answers:
        with open(args.answers, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        (out / "instructor").mkdir(parents=True, exist_ok=True)
        with open(out / "instructor/answers.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "name", "lan", "pc", "home_lan", "vpn_lan", "wan", "isp_wan", "home_wan",
                        "srv", "intra", "corp", "wan_mtu", "corp_mtu", "fwd_port", "token",
                        "T1", "T2", "T3", "T4", "T5", "T6"])
            for row in rows:
                sid = row["id"].strip()
                v = variant(sid, args.salt)
                w.writerow([sid, (row.get("name") or "").strip(), v["lan"], v["pc"], v["home_lan"],
                            v["vpn_lan"], v["wan"], v["isp_wan"], v["home_wan"], v["srv"], v["intra"],
                            v["corp"], v["wan_mtu"], v["corp_mtu"], v["fwd_port"], v["token"],
                            *[f"{t['addr']} {t['kind']}" for t in v["targets"]]])
        print(f"{len(rows)} variants in {out}/instructor/answers.csv")
        return

    sid = args.student.strip()
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,15}", sid):
        sys.exit(f"bad id {sid!r} (lowercase, starts with a letter, max 16 chars)")
    s = {"id": sid, "port": 7001, "salt": args.salt,
         "password": "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))}
    s.update(variant(sid, args.salt))
    s["lan_prefix"] = ip.ip_network(s["lan"]).prefixlen
    s["dc_prefix"] = ip.ip_network(s["dc"]).prefixlen
    s["srv_aliases"] = " ".join(t["addr"] for t in s["targets"] if t["kind"] in ("ok", "noicmp", "drop", "filtered"))
    s["t"] = {t["kind"]: t["addr"] for t in s["targets"]}

    env = Environment(loader=FileSystemLoader(HERE / "templates"), undefined=StrictUndefined,
                      keep_trailing_newline=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "compose.yaml").write_text(env.get_template("compose.yaml.j2").render(s=s, bind_addr=args.bind_addr),
                                      encoding="utf-8")
    (out / "cards").mkdir(exist_ok=True)
    (out / "cards" / f"{sid}.md").write_text(env.get_template("card.md.j2").render(s=s), encoding="utf-8")
    work = out / "students" / sid / "work"
    work.mkdir(parents=True, exist_ok=True)
    work.chmod(0o777)
    (out / "student.json").write_text(json.dumps(s, indent=1))
    print(f"student stand for {sid} in {out}/; card: {out}/cards/{sid}.md")


if __name__ == "__main__":
    main()
