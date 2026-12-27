#!/usr/bin/env python3
"""基本電學大師通 — Python 原始碼（標準函式庫，免安裝套件）。

用途：Codex / 任何人 clone 本倉庫後，不需 Android SDK 即可還原與預覽
與 APK 完全相同的介面：本程式以本機 HTTP server 供應 assets/，
assets/index.html 即 APK WebView 載入的同一份 UI 原始碼。

用法：
    python3 app.py              # http://127.0.0.1:8773/
    python3 app.py --port 9000
    PORT=9000 python3 app.py

Android 版還原編譯見 build.py 與 架構說明.md。
"""
import argparse, http.server, os, pathlib, socketserver, sys

ROOT = pathlib.Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
APP_NAME = "基本電學大師通"
VERSION = "1.5"
PACKAGE = "com.huang.electronics"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ASSETS), **kw)
    def do_GET(self):
        if self.path in ("/", ""):
            self.path = "/index.html"
        return super().do_GET()
    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (APP_NAME, fmt % args))

def main():
    ap = argparse.ArgumentParser(description=APP_NAME + " 本機預覽 server")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8773")))
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()
    if not (ASSETS / "index.html").exists():
        sys.exit("找不到 assets/index.html，請在倉庫根目錄執行")
    with socketserver.ThreadingTCPServer((args.host, args.port), Handler) as httpd:
        print(f"{APP_NAME} v{VERSION} ({PACKAGE}) http://{args.host}:{args.port}/  Ctrl+C 結束")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
