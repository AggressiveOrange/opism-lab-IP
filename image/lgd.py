#!/usr/bin/env python3
"""Read-only looking glass of a router: GET /<view> returns the output of one command.

Views allowed on this router come from LG_VIEWS (comma-separated). Listens on TCP 8000.
"""
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

COMMANDS = {
    "addr": ["ip", "-br", "-4", "addr"],
    "link": ["ip", "-o", "link"],
    "route": ["ip", "route"],
    "nat": ["iptables", "-t", "nat", "-S"],
    "filter": ["iptables", "-S"],
    "conntrack": ["conntrack", "-L"],
}
VIEWS = [v for v in os.environ.get("LG_VIEWS", "").split(",") if v in COMMANDS]
NAME = os.environ.get("LG_NAME", "router")


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        view = self.path.strip("/").split("?")[0]
        if view == "":
            body = f"{NAME}: " + " ".join(VIEWS) + "\n"
        elif view in VIEWS:
            p = subprocess.run(COMMANDS[view], capture_output=True, text=True)
            out = p.stdout
            if view == "link":  # one line per interface: name, mtu, state
                rows = []
                for line in out.splitlines():
                    f = line.split()
                    name = f[1].rstrip(":").split("@")[0]
                    mtu = f[f.index("mtu") + 1] if "mtu" in f else "?"
                    state = f[f.index("state") + 1] if "state" in f else "?"
                    rows.append(f"{name:<8} mtu {mtu:<6} {state}")
                out = "\n".join(rows) + "\n"
            if view in ("nat", "filter"):  # hide the rules of Docker's embedded DNS
                out = "".join(l + "\n" for l in out.splitlines() if "DOCKER" not in l)
            if view == "conntrack":
                out += p.stderr
            body = out
        else:
            self.send_error(404, f"views: {' '.join(VIEWS)}")
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
