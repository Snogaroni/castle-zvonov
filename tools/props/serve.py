"""The castle's signs, painted by a web page on this PC.

  py tools/props/serve.py      then open http://127.0.0.1:8796 and press the button

Nothing to install. It uses the digital clay from tools/statue.
  letters.js  paints every sign: brush letters on worn boards, sheets, parchment, and brass. The words come from the map itself
  brush.js    paints the altar's three panels, its red cloth, the long rug, the ivy, the washing, and the stains on the floors and walls
  props.js    the shapes of the practice dummies, Matous, bells, pies, awnings, shields, and the rest of the sculpted props
It writes signs.json here and the pictures in tools/pictures. tools/art.py and tools/greybox.py put them in the game, and
tools/scene.py in the browser castle. Do this again whenever a sign's words, size, or board change: the map stops with a message
if a sign hasn't been painted.
"""
import base64
import json
import re
import sys
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path(__file__).parent
TOOLS = HOME.parent
LOOKS = Path(tempfile.gettempdir()) / "zvonov-props"
OURS = ("signs", "props", "altar", "stains", "hall-rug", "gallery-rugs", "ivy", "washing")


def signs():
    sys.path.insert(0, str(TOOLS))
    import layout  # noqa: F401  (loads the whole castle)
    import village
    found = {village.sign_key(s): s for s in village.SIGNS}
    return [{"key": k, "size": s["size"], "back": s["back"], "lines": s["lines"]} for k, s in found.items()]


class Page(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        folder, _, name = path.split("?")[0].strip("/").rpartition("/")
        name = re.sub(r"[^a-z0-9.-]", "", name) or "index.html"
        return str({"statue": TOOLS / "statue", "pictures": TOOLS / "pictures", "out": LOOKS}.get(folder, HOME) / name)

    def do_GET(self):
        if self.path.startswith("/signs-to-paint"):
            data = json.dumps(SIGNS).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        else:
            super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        name = re.sub(r"[^a-z0-9.-]", "", self.path)
        folder = LOOKS if not name.startswith(OURS) else HOME if name.endswith(".json") else TOOLS / "pictures"
        folder.mkdir(exist_ok=True)
        data = self.rfile.read(int(self.headers["Content-Length"])).decode()
        (folder / name).write_bytes(base64.b64decode(data.split(",", 1)[1]))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    SIGNS = signs()
    print(f"{len(SIGNS)} signs. Open http://127.0.0.1:8796")
    ThreadingHTTPServer(("127.0.0.1", 8796), Page).serve_forever()
