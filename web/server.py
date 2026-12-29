#!/usr/bin/env python3
"""The site.

    ./server.py          http://localhost:8766

/              type a username
/CostaFot      their report. The first visit asks GitHub and saves the facts
/CostaFot.png  their share image, drawn once with headless Chromium

Facts and images are saved in data/, or in the bucket called BUCKET if that's set. There is
no refresh yet: delete costafot.json there to ask GitHub again. The jokes are picked from
the saved facts on every visit, so an edit to lines.md shows up on reload.

Only this computer can open it unless HOST says otherwise. GitHub is asked as whoever
GH_TOKEN belongs to, or as whoever is logged in to gh.
"""
import html, json, os, re, subprocess, sys, tempfile, threading, time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).resolve().parent
DRAFT, DATA = WEB.parent / "draft", WEB / "data"
sys.path.insert(0, str(DRAFT))
import jokes

HERE = "127.0.0.1"
HOST, PORT = os.environ.get("HOST", HERE), int(os.environ.get("PORT", 8766))
CHROMIUM = ["chromium", *os.environ.get("CHROMIUM_FLAGS", "").split()]
# GitHub's own rule for a username. It has no dots or underscores, so page.html, x.png and
# /_api/ can never be somebody.
NAME = r"[A-Za-z0-9](?:-?[A-Za-z0-9]){0,38}"
FILES = {"/style.css": "text/css", "/app.js": "text/javascript", "/scenes.js": "text/javascript"}
DRAWN_FROM = [DRAFT / "lines.md", DRAFT / "jokes.py", *(WEB / f for f in ("page.html", "style.css", "app.js", "scenes.js"))]
locks, asking, drawing = defaultdict(threading.Lock), threading.Semaphore(2), threading.Semaphore(1)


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


class Folder:
    def read(self, name):
        """(content, when it was saved), or None."""
        path = DATA / name
        return (path.read_bytes(), path.stat().st_mtime) if path.exists() else None

    def write(self, name, content):
        """Written next to it and moved, so nobody is served half a file."""
        DATA.mkdir(exist_ok=True)
        part = DATA / (name + ".part")
        part.write_bytes(content)
        part.replace(DATA / name)


class Bucket:
    def __init__(self, name):
        import boto3  # only needed here, so running it at home needs nothing installed
        self.name, self.s3 = name, boto3.client("s3")

    def read(self, name):
        try:
            found = self.s3.get_object(Bucket=self.name, Key=name)
        except self.s3.exceptions.NoSuchKey:
            return None
        return found["Body"].read(), found["LastModified"].timestamp()

    def write(self, name, content):
        self.s3.put_object(Bucket=self.name, Key=name, Body=content)


store = Bucket(os.environ["BUCKET"]) if os.environ.get("BUCKET") else Folder()


def facts(name):
    """(the facts, when GitHub was asked)"""
    key = f"{name.lower()}.json"
    with locks[key]:
        saved = store.read(key)
        if not saved:
            saved = ask_github(name).encode(), time.time()
            store.write(key, saved[0])
    return json.loads(saved[0]), saved[1]


def image(name):
    _, asked = facts(name)
    key = f"{name.lower()}.png"
    with locks[key]:
        saved = store.read(key)
        if saved and saved[1] >= max(int(asked), *(f.stat().st_mtime for f in DRAWN_FROM)):
            return saved[0]
        with drawing, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            shot = Path(tmp) / "shot.png"
            subprocess.run([*CHROMIUM, "--headless=new", f"--user-data-dir={tmp}/profile", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=1200,675",
                            "--virtual-time-budget=6000", f"--screenshot={shot}", f"http://{HERE}:{PORT}/_card/{name}"], capture_output=True, timeout=60)
            if not shot.exists():
                raise Sorry(500, "image")
            content = shot.read_bytes()
        store.write(key, content)
        return content


class Site(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/_health":
            return self.reply(200, "text/plain", b"ok")
        try:
            if path in FILES:
                self.reply(200, FILES[path], (WEB / path[1:]).read_bytes())
            elif path == "/" or re.fullmatch(rf"/_card/{NAME}", path):
                self.reply(200, "text/html", (WEB / "page.html").read_bytes())
            elif m := re.fullmatch(rf"/({NAME})", path):
                self.reply(200, "text/html", self.page(m[1]).encode())
            elif m := re.fullmatch(rf"/_api/({NAME})", path):
                D, _ = facts(m[1])
                self.reply(200, "application/json", json.dumps({"user": D["user"], "jokes": jokes.report(D)}).encode())
            elif m := re.fullmatch(rf"/({NAME})\.png", path):
                self.reply(200, "image/png", image(m[1]))
            else:
                raise Sorry(404, "nobody")
        except BrokenPipeError:
            pass  # they left while it was being made; it's saved for next time
        except Sorry as e:
            self.reply(e.args[0], "application/json", json.dumps({"sorry": e.args[1]}).encode())

    def page(self, name):
        """page.html with this person's title and share image, which is what a chat shows when
        the link is pasted. The address of the image has to be a whole one."""
        site = html.escape(f"{self.headers.get('X-Forwarded-Proto', 'http')}://{self.headers.get('Host', '')}")
        title = f"{name}’s stupid GitHub wrapped, 2026"  # the same as in app.js
        return (WEB / "page.html").read_text().replace("<title>stupid GitHub wrapped</title>", f"""<title>{title}</title>
<meta property="og:title" content="{title}">
<meta property="og:type" content="website">
<meta property="og:url" content="{site}/{name}">
<meta property="og:image" content="{site}/{name}.png">
<meta property="og:image:width" content="2400">
<meta property="og:image:height" content="1350">
<meta name="twitter:card" content="summary_large_image">""")

    def reply(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind + ("" if kind == "image/png" else "; charset=utf-8"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Robots-Tag", "noindex")  # it swears at people by name, so keep it out of search
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"http://{'localhost' if HOST == HERE else HOST}:{PORT}", file=sys.stderr)
    ThreadingHTTPServer((HOST, PORT), Site).serve_forever()
