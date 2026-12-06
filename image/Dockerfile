# One image for every role on the network-layer stand: pc (student), home, isp, vpn, srv, intra.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      iproute2 iputils-ping iputils-tracepath traceroute iptables conntrack \
      tcpdump curl netcat-openbsd python3 ttyd \
      nano vim-tiny less procps ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY entrypoint.sh /usr/local/bin/lab-entry
COPY lgd.py /usr/local/bin/lgd
COPY srvd.py /usr/local/bin/srvd
COPY lab-profile.sh /etc/profile.d/lab.sh
RUN chmod +x /usr/local/bin/lab-entry /usr/local/bin/lgd /usr/local/bin/srvd
ENTRYPOINT ["/usr/local/bin/lab-entry"]
