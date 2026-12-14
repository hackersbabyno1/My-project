import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = 18888
HOME_DIR = os.environ.get("HOME", "/data/data/com.termux/files/home")

class ReuseServer(ThreadingHTTPServer):
    allow_reuse_address = True

def list_dir(path):
    target = path or HOME_DIR
    if not os.path.exists(target):
        return {"ok": False, "error": "Path does not exist", "path": target, "items": []}
    items = []
    for name in sorted(os.listdir(target)):
        full = os.path.join(target, name)
        try:
            st = os.stat(full)
            items.append({
                "name": name,
                "is_dir": os.path.isdir(full),
                "size": str(st.st_size),
                "mtime": str(int(st.st_mtime)),
            })
        except OSError:
            continue
    return {"ok": True, "path": target, "items": items}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        p = qs.get("path", [HOME_DIR])[0]
        self._send(200, {"data": list_dir(p)})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length).decode("utf-8", errors="replace") if length > 0 else "{}"
        try:
            data = json.loads(raw)
        except Exception:
            data = {}
        p = data.get("path", HOME_DIR)
        self._send(200, {"data": list_dir(p)})

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    ReuseServer(("127.0.0.1", PORT), Handler).serve_forever()
