"""The King's statue, sculpted and painted by a web page on this PC.

  py tools/statue/serve.py      then open http://127.0.0.1:8795 and press the button

The Mod Tools have no statue of Snogomir, so this is a small sculptor of our own. Nothing to install:
  clay.js     digital clay: shapes that melt into each other, and the skin over them
  head.js     his head, measured from his portrait (docs/images/mad-king.jpg, laid out in inches by ref.js)
  king.js     the rest of him, from his full-body portrait (docs/images/mad-king-full.jpg)
  bake.js     two hundred winters of rain, moss, and faded paint, and the picture of his finer shape
  show.js     makes the light version the game can draw, and looks at it from every side
It writes king-statue.json here and king-statue*.png and .jpg in tools/pictures. tools/art.py turns those into the game's model,
and tools/scene.py puts them in the browser castle. Pictures to look at go in this PC's temporary folder.
"""
import base64
import re
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path(__file__).parent
ROOT = HOME.parent.parent
LOOKS = Path(tempfile.gettempdir()) / "zvonov-statue"


class Page(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        folder, _, name = path.split("?")[0].strip("/").rpartition("/")
        name = re.sub(r"[^a-z0-9.-]", "", name) or "index.html"
        return str({"pics": ROOT / "docs" / "images", "out": LOOKS}.get(folder, HOME) / name)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        name = re.sub(r"[^a-z0-9.-]", "", self.path)
        folder = LOOKS if not name.startswith("king-statue") else HOME if name.endswith(".json") else ROOT / "tools" / "pictures"
        folder.mkdir(exist_ok=True)
        data = self.rfile.read(int(self.headers["Content-Length"])).decode()
        (folder / name).write_bytes(base64.b64decode(data.split(",", 1)[1]))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("Open http://127.0.0.1:8795")
    ThreadingHTTPServer(("127.0.0.1", 8795), Page).serve_forever()
