#!/usr/bin/env python3
# @author Cursor
import json
import mimetypes
import random
import socket
import sys
import threading
import tkinter as tk
from tkinter import messagebox
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import urlencode, urlparse


HOST = "0.0.0.0"
PORT = 8000
mimetypes.add_type("application/manifest+json", ".webmanifest")


def get_static_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(str(sys._MEIPASS))  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent


def get_local_ip() -> str:
    # Determine the primary local network IP without sending traffic.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return str(sock.getsockname()[0])
    except OSError:
        return "127.0.0.1"


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str, **kwargs) -> None:
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route in ("/server-info", "/server-info/"):
            payload = {
                "local_ip": self.server.local_ip,  # type: ignore[attr-defined]
                "port": PORT,
                "host_pin": self.server.host_pin,  # type: ignore[attr-defined]
            }
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        super().do_GET()


class LocalPushServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], handler_class, host_pin: str, local_ip: str) -> None:
        super().__init__(server_address, handler_class)
        self.host_pin = host_pin
        self.local_ip = local_ip


class DesktopHostApp:
    def __init__(self) -> None:
        self.host_pin = f"{random.randint(1000, 9999)}"
        self.local_ip = get_local_ip()
        self.static_root = get_static_root()
        self._server: Optional[LocalPushServer] = None
        self._server_thread: Optional[threading.Thread] = None

        self.root = tk.Tk()
        self.root.title("LocalPush Desktop Controller")
        self.root.geometry("500x220")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.status_var = tk.StringVar(value="状態: サーバーを起動中...")
        self.pin_var = tk.StringVar(value=self.host_pin)
        self.local_url_var = tk.StringVar(value=f"http://localhost:{PORT}")
        self.lan_url_var = tk.StringVar(value=f"http://{self.local_ip}:{PORT}")

        self._build_ui()
        started = self._start_server()
        if started:
            self.root.after(500, self.open_host_browser)

    def _build_ui(self) -> None:
        frame = tk.Frame(self.root, padx=16, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text="LocalPush Desktop Controller", font=("Helvetica", 16, "bold")).pack(anchor="w")
        tk.Label(
            frame,
            text="ホストUIは index.html をそのままブラウザ表示します（機能も同一）。",
            fg="#444",
        ).pack(anchor="w", pady=(4, 10))
        tk.Label(frame, text=f"ホストPIN: {self.pin_var.get()}", font=("Helvetica", 22, "bold")).pack(anchor="w")
        tk.Label(frame, text=f"ローカルURL: {self.local_url_var.get()}").pack(anchor="w", pady=(10, 2))
        tk.Label(frame, text=f"LAN URL: {self.lan_url_var.get()}").pack(anchor="w", pady=(0, 8))

        tk.Label(frame, textvariable=self.status_var, fg="#1d6f42").pack(anchor="w", pady=(4, 12))

        buttons = tk.Frame(frame)
        buttons.pack(anchor="w")

        tk.Button(buttons, text="ホストUI(index.html)を開く", command=self.open_host_browser).pack(side=tk.LEFT)
        tk.Button(buttons, text="URLをコピー", command=self.copy_lan_url).pack(side=tk.LEFT, padx=(8, 0))

    def _start_server(self) -> bool:
        handler = partial(AppHandler, directory=str(self.static_root))
        try:
            self._server = LocalPushServer((HOST, PORT), handler, self.host_pin, self.local_ip)
        except OSError as error:
            self.status_var.set(f"状態: サーバー起動失敗 (port {PORT} 使用中の可能性)")
            messagebox.showerror(
                "サーバー起動失敗",
                f"ポート {PORT} が使用中のため起動できません。\n"
                "他のプロセスを停止して再実行してください。",
            )
            print(f"Failed to start server on port {PORT}: {error}")
            return False

        self._server_thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._server_thread.start()
        self.status_var.set("状態: サーバー起動中")

        print(f"Serving index.html at http://localhost:{PORT}")
        print(f"Local network address: http://{self.local_ip}:{PORT}")
        print(f"Host PIN: {self.host_pin}")
        return True

    def copy_lan_url(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.lan_url_var.get())
        self.status_var.set("状態: LAN URLをクリップボードにコピーしました")

    def open_host_browser(self) -> None:
        params = urlencode({"hostMode": "1", "hostPin": self.host_pin})
        host_url = f"http://127.0.0.1:{PORT}/?{params}"
        webbrowser.open(host_url)
        self.status_var.set("状態: ホスト画面をブラウザで開きました")

    def _on_close(self) -> None:
        self.status_var.set("状態: サーバー停止中...")
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    app = DesktopHostApp()
    app.run()
