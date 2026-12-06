# Shell helpers for the network-layer lab (students' ttyd sessions).
if [ -n "$STUDENT_ID" ]; then
  export SRV="$SRV_IP" VPN="$VPN_LAN" INTRA="$INTRA_IP"
  i=1; for a in $TARGETS; do export "T$i=$a"; i=$((i + 1)); done; unset i a
  # lg <home|isp|vpn> [view]   read-only looking glass of a router; without view: list of views
  lg() {
    local a
    case "$1" in
      home) a="$HOME_LAN" ;;
      isp)  a="$ISP_WAN" ;;
      vpn)  a="$VPN_LAN" ;;
      *) echo "використання: lg <home|isp|vpn> [addr|link|route|nat|conntrack|filter]"; return 1 ;;
    esac
    curl -s --max-time 5 "http://$a:8000/$2" || echo "маршрутизатор $1 ($a) не відповідає"
  }
  [[ $- == *i* ]] && cat <<EOF2

  Стенд «Мережевий рівень». Ідентифікатор: $STUDENT_ID
  \$SRV = $SRV_IP    \$VPN = $VPN_LAN    \$INTRA = $INTRA_IP
  \$T1 … \$T6 = $TARGETS

  lg <home|isp|vpn> [вид]    таблиці маршрутизатора лише для читання, наприклад: lg home route
  Робочий каталог (зберігається між перезапусками): /lab/work

EOF2
fi
