#!/bin/bash
# Start the stand and check it. Run from the repository root after every codespace (re)start.
set -e
cd "$(dirname "$0")"
[ -f stand/compose.yaml ] || { echo "Спочатку згенеруйте стенд: python3 gen.py --student <ідентифікатор>"; exit 1; }
docker image inspect iplab:latest >/dev/null 2>&1 || docker build -t iplab:latest image/
docker compose -f stand/compose.yaml up -d
# Docker in Codespaces filters traffic inside bridges (br_netfilter): a FORWARD DROP policy and
# raw-table rules that drop packets to container addresses arriving from another network.
# Packets routed by the stand's own routers look exactly like that, so allow everything that
# stays inside the stand's bridges.
for N in lan wan dc corp; do
  BR=br-$(docker network inspect "iplab_$N" -f '{{.Id}}' | cut -c1-12)
  for IPT in iptables iptables-legacy; do
    command -v "$IPT" >/dev/null || continue
    sudo "$IPT" -C FORWARD -i "$BR" -o "$BR" -j ACCEPT 2>/dev/null \
      || sudo "$IPT" -I FORWARD 1 -i "$BR" -o "$BR" -j ACCEPT 2>/dev/null || true
    sudo "$IPT" -t raw -C PREROUTING -i "$BR" -j ACCEPT 2>/dev/null \
      || sudo "$IPT" -t raw -I PREROUTING 1 -i "$BR" -j ACCEPT 2>/dev/null || true
  done
done
sleep 2
python3 check.py --stand stand
