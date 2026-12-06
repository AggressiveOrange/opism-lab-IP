#!/bin/bash
# Usage: lab-entry <pc|home|isp|vpn|srv|intra>
# Addresses come from the environment (see templates/compose.yaml.j2). Docker names interfaces in
# attach order, so every interface is found by its address and renamed to a stable name.
set -e
role="$1"

# rename <address> <new name> [mtu]: find the interface that holds <address>, rename it, set MTU.
rename() {
  local dev
  dev=$(ip -o -4 addr show | awk -v a="$1" '{split($4, p, "/"); if (p[1] == a) print $2}')
  [ -n "$dev" ] || { echo "no interface with $1" >&2; exit 1; }
  if [ "$dev" != "$2" ]; then
    ip link set dev "$dev" down
    ip link set dev "$dev" name "$2"
    ip link set dev "$2" up
  fi
  [ -z "$3" ] || ip link set dev "$2" mtu "$3"
}

# Routers: ip_forward and send_redirects are set by compose (sysctls), /proc/sys is read-only here.
router() {
  LG_VIEWS="$1" python3 /usr/local/bin/lgd &
}

ip route del default 2>/dev/null || true

case "$role" in
  pc)
    rename "$PC_IP" eth0
    ip route replace default via "$HOME_LAN" dev eth0
    cd /lab/work
    exec ttyd -W -p 7681 -c "$TTYD_CRED" -t titleFixed="$STUDENT_ID" bash -l
    ;;
  home)
    rename "$HOME_LAN" lan0
    rename "$HOME_WAN" wan0 "$WAN_MTU"
    ip route replace default via "$ISP_WAN" dev wan0
    iptables -t nat -A POSTROUTING -o wan0 -j MASQUERADE
    iptables -t nat -A PREROUTING -i wan0 -p tcp --dport "$FWD_PORT" -j DNAT --to-destination "$PC_IP:$FWD_PORT"
    router addr,link,route,nat,conntrack
    exec sleep infinity
    ;;
  isp)
    rename "$ISP_WAN" cust0 "$WAN_MTU"
    rename "$ISP_DC" dc0
    # Routing loop for the variant's prefix: isp sends it to srv, srv's default route is isp.
    ip route replace "$LOOP_NET" via "$SRV_IP" dev dc0
    iptables -A FORWARD -d "$T_DROP" -j DROP
    iptables -A FORWARD -d "$T_FILTERED" -j REJECT --reject-with icmp-admin-prohibited
    router addr,link,route
    exec sleep infinity
    ;;
  vpn)
    rename "$VPN_LAN" lan0
    rename "$VPN_CORP" corp0 "$CORP_MTU"
    # PMTU black hole: the tunnel link is narrower, and vpn never reports it.
    iptables -A OUTPUT -p icmp --icmp-type fragmentation-needed -j DROP
    router addr,link,route,filter
    exec sleep infinity
    ;;
  srv)
    rename "$SRV_IP" eth0
    for a in $SRV_ALIASES; do ip addr add "$a/$DC_PREFIX" dev eth0; done
    ip route replace default via "$ISP_DC" dev eth0
    iptables -A INPUT -d "$T_NOICMP" -p icmp --icmp-type echo-request -j DROP
    exec python3 /usr/local/bin/srvd srv
    ;;
  intra)
    rename "$INTRA_IP" eth0
    ip route replace default via "$VPN_CORP" dev eth0
    exec python3 /usr/local/bin/srvd intra
    ;;
  *)
    echo "unknown role: $role" >&2; exit 1
    ;;
esac
