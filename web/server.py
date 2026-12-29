#!/usr/bin/env python3
"""The site, on this computer only.

    ./server.py          http://localhost:8766

/              type a username
/CostaFot      their report. The first visit asks GitHub and saves the facts in data/
/CostaFot.png  their share image, drawn once with headless Chromium

There is no refresh yet: delete data/costafot.json to ask GitHub again. The jokes are
picked from the saved facts on every visit, so an edit to lines.md shows up on reload.
"""
import json, os, re, subprocess, sys, tempfile, threading
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).resolve().parent
DRAFT, DATA = WEB.parent / "draft", WEB / "data"
sys.path.insert(0, str(DRAFT))
import jokes

PORT = int(os.environ.get("PORT", 8766))
# GitHub's own rule for a username. It has no dots or underscores, so page.html, x.png and
# /_api/ can never be somebody.
NAME = r"[A-Za-z0-9](?:-?[A-Za-z0-9]){0,38}"
FILES = {"/style.css": "text/css", "/app.js": "text/javascript", "/scenes.js": "text/javascript"}
locks, asking = defaultdict(threading.Lock), threading.Semaphore(2)


class Sorry(Exception):
    """Something to tell the visitor: (http status, which message app.js shows)."""


def ask_github(name):
    for extra, patience in (([], 90), (["--light"], 30)):
        try:
            with asking:
                r = subprocess.run([sys.executable, DRAFT / "stats.py", name, *extra], capture_output=True, text=True, timeout=patience)
        except subprocess.TimeoutExpired:
            continue
        if r.returncode == 0:
            print(f"{name}: {r.stderr.strip()}", file=sys.stderr)
            return r.stdout
        if "Could not resolve to a User" in r.stderr:
            raise Sorry(404, "nobody")
        print(f"{name}: {r.stderr.strip()}", file=sys.stderr)
        break
    raise Sorry(503, "github")


def save(path, content):
    """Written next to it and moved, so nobody is served half a file."""
    DATA.mkdir(exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(content)
    part.replace(path)


def facts(name):
    path = DATA / f"{name.lower()}.json"
    with locks[path.name]:
        if not path.exists():
            save(path, ask_github(name).encode())
        return json.loads(path.read_text())


def image(name):
    facts(name)
    path = DATA / f"{name.lower()}.png"
    made_from = [path.with_suffix(".json"), DRAFT / "lines.md", DRAFT / "jokes.py", *(WEB / f for f in ("page.html", "style.css", "app.js", "scenes.js"))]
    with locks[path.name]:
        if not path.exists() or path.stat().st_mtime < max(f.stat().st_mtime for f in made_from):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                shot = Path(tmp) / "shot.png"
                subprocess.run(["chromium", "--headless=new", f"--user-data-dir={tmp}/profile", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=1200,675",
                                "--virtual-time-budget=6000", f"--screenshot={shot}", f"http://127.0.0.1:{PORT}/_card/{name}"], capture_output=True, timeout=60)
                if not shot.exists():
                    raise Sorry(500, "image")
                save(path, shot.read_bytes())
        return path.read_bytes()


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        try:
            if path in FILES:
                self.reply(200, FILES[path], (WEB / path[1:]).read_bytes())
            elif path == "/" or re.fullmatch(rf"/(_card/)?{NAME}", path):
                self.reply(200, "text/html", (WEB / "page.html").read_bytes())
            elif m := re.fullmatch(rf"/_api/({NAME})", path):
                D = facts(m[1])
                self.reply(200, "application/json", json.dumps({"user": D["user"], "jokes": jokes.report(D)}).encode())
            elif m := re.fullmatch(rf"/({NAME})\.png", path):
                self.reply(200, "image/png", image(m[1]))
            else:
                raise Sorry(404, "nobody")
        except BrokenPipeError:
            pass  # they left while it was being made; it's saved for next time
        except Sorry as e:
            self.reply(e.args[0], "application/json", json.dumps({"sorry": e.args[1]}).encode())

    def reply(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind + ("" if kind == "image/png" else "; charset=utf-8"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"http://localhost:{PORT}", file=sys.stderr)
    ThreadingHTTPServer(("127.0.0.1", PORT), Site).serve_forever()
