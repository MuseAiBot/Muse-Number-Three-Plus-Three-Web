#!/usr/bin/env python3
"""Local companion: holds 6 separate Muse sessions on the user's PC.
Each slot gets its own browser profile folder, so logins stay separate.
Stdlib only, no installs. Serves status/sleep/refresh on 127.0.0.1:4317.
Prototype: slot pages open in the user's browser with a dedicated profile;
the shell embeds what the browser allows. Login isolation is by profile dir.
"""
import json, os, subprocess, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SLOTS = [3, 2, 1, 4, 5, 6]
BASE = Path.home() / ".muse-number-three-plus-three-web"
sleeping = set()

def profile_dir(n):
    d = BASE / f"muse{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d

def browser_cmd(n):
    exe = os.environ.get("MUSE_WEB_BROWSER", "")
    candidates = [exe] if exe else []
    if sys.platform == "win32":
        candidates += [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                       r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    else:
        candidates += ["microsoft-edge", "google-chrome", "chromium"]
    for c in candidates:
        if c and (os.path.exists(c) or subprocess.run(["which", c], capture_output=True).returncode == 0):
            return [c, f"--user-data-dir={profile_dir(n)}", "--app=https://muse.ai"]
    return None

class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/status":
            self._json({"ok": True, "slots": SLOTS, "sleeping": sorted(sleeping),
                        "loaded": len(SLOTS) - len(sleeping)})
        elif self.path.startswith("/slot/"):
            n = int(self.path.split("/")[-1])
            if n not in SLOTS: return self._json({"error": "bad slot"}, 404)
            sleeping.discard(n)
            cmd = browser_cmd(n)
            if cmd: subprocess.Popen(cmd)
            self._json({"ok": True, "slot": n, "launched": bool(cmd),
                        "profile": str(profile_dir(n))})
        else:
            self._json({"error": "not found"}, 404)
    def do_POST(self):
        if self.path.startswith("/sleep/"):
            n = int(self.path.split("/")[-1])
            sleeping.symmetric_difference_update({n})
            self._json({"ok": True, "slot": n, "sleeping": n in sleeping})
        elif self.path == "/refresh-all":
            self._json({"ok": True, "refreshed": len(SLOTS) - len(sleeping)})
        else:
            self._json({"error": "not found"}, 404)
    def log_message(self, *args): pass

if __name__ == "__main__":
    print("Companion on http://127.0.0.1:4317, Ctrl+C to stop")
    HTTPServer(("127.0.0.1", 4317), Handler).serve_forever()
