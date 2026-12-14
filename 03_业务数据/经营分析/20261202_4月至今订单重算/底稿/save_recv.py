# -*- coding: utf-8 -*-
# 临时本地接收服务：浏览器 fetch POST /save 落盘订单 JSON，用完即停
import json, os, sys, io
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200); self._cors()
            self.end_headers(); self.wfile.write(b"ok")
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        if self.path != "/save":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n)
        payload = json.loads(body.decode("utf-8"))
        source = payload.get("source", "x")
        rows = payload.get("rows", [])
        out = os.path.join(BASE, f"{source}_raw.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False)
        self.send_response(200); self._cors()
        self.end_headers()
        self.wfile.write(json.dumps({"saved": source, "n": len(rows)}).encode("utf-8"))
        print(f"saved {source}: {len(rows)} rows -> {out}", flush=True)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8911), H).serve_forever()
