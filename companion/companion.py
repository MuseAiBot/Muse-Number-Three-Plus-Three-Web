#!/usr/bin/env python3
"""Local companion: launcher/control panel backend. Holds 6 separate Muse
sessions as separate browser profile folders on the user's PC. Stdlib only.
Serves the shell at http://127.0.0.1:4317/ so UI and API are same-origin.
"""
import json, os, shutil, subprocess, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SLOTS = [3, 2, 1, 4, 5, 6]
BASE = Path.home() / ".muse-number-three-plus-three-web"
ROOT = Path(__file__).resolve().parent.parent
procs = {}

def profile_dir(n):
    d = BASE / f"muse{n}"; d.mkdir(parents=True, exist_ok=True); return d

def browser_cmd(n):
    cands = [os.environ.get("MUSE_WEB_BROWSER", "")]
    if sys.platform == "win32":
        la = os.environ.get("LOCALAPPDATA", "")
        cands += [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                  os.path.join(la, r"Google\Chrome\Application\chrome.exe") if la else ""]
    else:
        cands += ["microsoft-edge", "google-chrome", "chromium", "chromium-browser"]
    for c in cands:
        if c and (os.path.exists(c) or shutil.which(c)):
            return [c, f"--user-data-dir={profile_dir(n)}", "--app=https://muse.ai"]
    return None

def alive(n):
    p = procs.get(n); return bool(p and p.poll() is None)

class Handler(BaseHTTPRequestHandler):
    def _send(self, body, code=200, ctype="application/json"):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(body)))
        origin = self.headers.get("Origin", "")
        if origin in ("http://127.0.0.1:4317", "https://museaibot.github.io"):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if origin in ("http://127.0.0.1:4317", "https://museaibot.github.io"):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()
    def _slot(self, path, prefix):
        try: n = int(path[len(prefix):])
        except ValueError: return None
        return n if n in SLOTS else None
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            f = ROOT / "docs" / "index.html"
            return self._send(f.read_bytes(), ctype="text/html") if f.exists() else self._send({"error": "shell missing"}, 404)
        if path == "/status":
            return self._send({"ok": True, "slots": SLOTS,
                               "loaded": sum(1 for n in SLOTS if alive(n)),
                               "running": [n for n in SLOTS if alive(n)]})
        return self._send({"error": "not found"}, 404)
    def do_POST(self):
        origin = self.headers.get("Origin", "")
        if origin and origin not in ("http://127.0.0.1:4317", "http://localhost:4317", "https://museaibot.github.io"):
            return self._send({"error": "origin not allowed"}, 403)
        path = urlsplit(self.path).path
        if path.startswith("/launch/"):
            n = self._slot(path, "/launch/")
            if n is None: return self._send({"error": "bad slot"}, 400)
            if alive(n): return self._send({"ok": True, "slot": n, "already": True})
            cmd = browser_cmd(n)
            if not cmd: return self._send({"error": "no Edge or Chrome found"}, 500)
            try: procs[n] = subprocess.Popen(cmd)
            except OSError as e: return self._send({"error": str(e)}, 500)
            return self._send({"ok": True, "slot": n, "launched": True})
        if path.startswith("/sleep/"):
            n = self._slot(path, "/sleep/")
            if n is None: return self._send({"error": "bad slot"}, 400)
            if alive(n): procs[n].terminate()
            procs.pop(n, None)
            return self._send({"ok": True, "slot": n, "sleeping": True})
        if path == "/refresh-all":
            count = 0
            errors = []
            for n in SLOTS:
                if alive(n):
                    procs[n].terminate()
                    try: procs[n].wait(timeout=5)
                    except Exception: pass
                    procs.pop(n, None)
                    cmd = browser_cmd(n)
                    if not cmd: errors.append(n); continue
                    try: procs[n] = subprocess.Popen(cmd); count += 1
                    except OSError: errors.append(n)
            return self._send({"ok": not errors, "refreshed": count, "errors": errors})
        return self._send({"error": "not found"}, 404)
    def log_message(self, *args): pass

if __name__ == "__main__":
    print("Open http://127.0.0.1:4317/  Ctrl+C to stop")
    HTTPServer(("127.0.0.1", 4317), Handler).serve_forever()
