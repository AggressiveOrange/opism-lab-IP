# Network layer lab stand (ОПІСМ, Topic 7)

Same workflow as the DNS, TLS and transport stands: one Docker image, one generated compose file,
the student works in a ttyd terminal on port 7001.

Student mode (Codespaces, repository root):

    python3 gen.py --student <id> --salt opism-2026
    ./up.sh

Instructor: `python3 gen.py --answers students.csv` writes the variants of a group to
`stand/instructor/answers.csv` (no stand). A single variant: `python3 -c "import gen; print(gen.variant('s07', 'opism-2026'))"`.

There is no group mode. Each student has an isolated topology (six containers, four networks), and the
address plans of different students overlap, which Docker does not allow on one host.

Files:
- image/        Dockerfile, entrypoint (roles pc, home, isp, vpn, srv, intra), lgd.py (looking glass), srvd.py, shell helpers
- templates/    compose file and the variant card
- gen.py        variant(id, salt) -> stand/ (compose.yaml, cards/, student.json)
- check.py      smoke test, changes nothing on pc
- up.sh         start + Codespaces bridge-filtering fix + smoke test
- лб4-мережа-методичка.md, лб4-мережа-бланк.md   for students

Topology (addresses depend on the variant):

    pc --- lan --- home ==NAT== wan /29 --- isp --- dc /24 --- srv (+4 extra addresses)
             \--- vpn --- corp link /24 (MTU of vpn's side is narrower) --- intra

- lan: 192.168.X.Y/24../27; home is the first host, Docker's own bridge address the last one.
- home: MASQUERADE to wan, DNAT of one TCP port of the variant to pc; MTU of wan0 from the variant.
- isp: routes 192.0.2.0/24 to srv (srv forwards, its default is isp -> routing loop), DROP and
  REJECT (admin-prohibited) for two addresses; MTU of cust0 = wan MTU; no default route.
- srv: HTTP /, /whoami, /connect?port=N (connects back to the client address), /big.bin, POST;
  ICMP echo dropped for one address; one address of the dc net is unused (host unreachable).
- vpn: corp0 MTU of the variant, and it drops its own ICMP fragmentation-needed: PMTU black hole.
- Routers: ip_forward, no redirects, no ICMP rate limit (compose sysctls).
- Looking glass: `lg <home|isp|vpn> <addr|link|route|nat|conntrack|filter>` from pc; isp shows no filter rules.

Never edit files in stand/ by hand; regenerate instead. stand/students/<id>/work survives regeneration.
