#!/usr/bin/env python3
"""HTTP server of srv and intra (port 80).

    /            which server and address answered
    /whoami      the client address and port as this server sees them
    /connect?port=N   (srv only) open a TCP connection back to the client address, port N
    /big.bin     4 MB of zeros
    POST /       count the bytes of the request body
"""
import os
import socket
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROLE = sys.argv[1] if len(sys.argv) > 1 else "srv"
TOKEN = os.environ.get("TOKEN", "")
BIG = 4 * 1024 * 1024


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = ROLE

    def reply(self, text, ctype="text/plain; charset=utf-8"):
        data = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        cip, cport = self.client_address[:2]
        sip, sport = self.connection.getsockname()[:2]
        if u.path == "/":
            self.reply(f"{ROLE} {sip}\n")
        elif u.path == "/whoami":
            self.reply(f"client {cip}:{cport}\nserver {sip}:{sport}\n")
        elif u.path == "/big.bin":
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(BIG))
            self.end_headers()
            chunk = b"\0" * 65536
            for _ in range(BIG // len(chunk)):
                self.wfile.write(chunk)
        elif u.path == "/connect" and ROLE == "srv":
            try:
                port = int(parse_qs(u.query).get("port", [""])[0])
                assert 1024 <= port <= 65535
            except (ValueError, AssertionError):
                self.reply("port: 1024-65535\n")
                return
            s = socket.socket()
            s.settimeout(3)
            try:
                s.connect((cip, port))
                s.sendall(f"srv {TOKEN}\n".encode())
                res = "connected"
            except ConnectionRefusedError:
                res = "refused"
            except socket.timeout:
                res = "timeout"
            except OSError as e:
                res = f"error: {e.strerror}"
            finally:
                s.close()
            self.reply(f"connect {cip}:{port}: {res}\n")
        else:
            self.send_error(404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        got = 0
        while got < n:
            chunk = self.rfile.read(min(65536, n - got))
            if not chunk:
                break
            got += len(chunk)
        self.reply(f"{ROLE}: received {got} bytes\n")

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("0.0.0.0", 80), H).serve_forever()
