"""Tek bilgisayarda çalışan video yükleme sunucusu."""

import downloader

import json
import re
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
MAX_SIZE = 500 * 1024 * 1024
ASSETS = {
    "/logo.webp": ("logo.webp", "image/webp"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


def valid_name(name):
    # Hem Windows hem Linux için tek bir dosya adı kabul et.
    return (
        0 < len(name.encode()) <= 200
        and name == name.strip()
        and not name.startswith(".")
        and not re.search(r'[<>:"/\\|?*\x00-\x1f\x7f]', name)
        and not re.match(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])\s*\.", name, re.I)
        and Path(name).suffix.lower() in {".mp4", ".mov", ".webm"}
    )


def matches_header(suffix, data):
    """Hızlı kapsayıcı kontrolü. Video akışını çözümlemez."""
    if suffix == ".webm":
        return data.startswith(b"\x1aE\xdf\xa3") and b"webm" in data
    if suffix == ".mov" and data[4:8] in (b"moov", b"mdat", b"wide"):
        return True
    return len(data) >= 12 and data[4:8] == b"ftyp"


def save_video(folder, name, first, stream, remaining):
    folder.mkdir(exist_ok=True)
    path = folder / name
    # "xb" aynı anda başlayan yüklemelerde de mevcut dosyayı korur.
    file = path.open("xb")
    try:
        with file:
            file.write(first)
            while remaining:
                chunk = stream.read(min(1024 * 1024, remaining))
                if not chunk:
                    raise EOFError
                file.write(chunk)
                remaining -= len(chunk)
    except (OSError, EOFError):
        path.unlink(missing_ok=True)
        raise


class Handler(BaseHTTPRequestHandler):
    timeout = 60

    def respond(self, code, body, mime):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'"
        )
        self.end_headers()
        self.wfile.write(body)

    def message(self, code, message):
        body = json.dumps({"message": message}, ensure_ascii=False).encode()
        self.respond(code, body, "application/json; charset=utf-8")

    def do_GET(self):
        if self.path not in ASSETS:
            return self.message(404, "Sayfa bulunamadı.")
        name, mime = ASSETS[self.path]
        self.respond(200, (ROOT / "static" / name).read_bytes(), mime)

    def do_POST(self):
        if self.path not in ("/upload", "/download", "/status"):
            return self.message(404, "Sayfa bulunamadı.")
        host = f"127.0.0.1:{self.server.server_port}"
        if (
            self.headers.get("Host") != host
            or self.headers.get("Origin") != "http://" + host
        ):
            return self.message(403, "Uygulamayı yerel adresinden aç.")
        lengths = self.headers.get_all("Content-Length", [])
        if (
            len(lengths) != 1
            or not re.fullmatch("[0-9]{1,16}", lengths[0])
            or "Transfer-Encoding" in self.headers
        ):
            return self.message(400, "Dosya boyutu okunamadı.")
        size = int(lengths[0])
        if self.path == "/status" and size == 0:
            return self.respond(
                200,
                json.dumps(self.server.manager.snapshot()).encode(),
                "application/json",
            )
        if self.path == "/download" and 0 < size <= 8192:
            try:
                data = json.loads(self.rfile.read(size))
                self.server.manager.start(data["url"], data["level"])
            except (ValueError, TypeError, KeyError):
                return self.message(
                    400, "Bağlantıyı, çözünürlüğü veya devam eden indirmeyi kontrol et."
                )
            return self.message(202, "İndirme başlatıldı.")
        if self.path != "/upload":
            return self.message(400, "Geçersiz istek.")
        if not size:
            return self.message(400, "Dosya boş.")
        if size > self.server.max_size:
            return self.message(413, "Dosya boyut sınırını aşıyor.")
        name = unquote(self.headers.get("X-Filename", ""))
        if not valid_name(name):
            return self.message(400, "Geçerli bir MP4, MOV veya WebM dosyası seç.")
        try:
            first = self.rfile.read(min(size, 4096))
            if not matches_header(Path(name).suffix.lower(), first):
                return self.message(
                    415, "Dosya başlığı desteklenen biçimlerle uyuşmuyor."
                )
            folder = self.server.folder
            if shutil.disk_usage(folder.parent).free < size:
                return self.message(507, "Diskte yeterli boş alan yok.")
            save_video(folder, name, first, self.rfile, size - len(first))
        except FileExistsError:
            return self.message(
                409, "Bu isimde bir dosya var. Adını değiştirip tekrar dene."
            )
        except (EOFError, TimeoutError):
            return self.message(400, "Yükleme yarıda kaldı.")
        except OSError:
            return self.message(
                500, "Dosya kaydedilemedi. Klasör izinlerini kontrol et."
            )
        self.message(201, f"Kaydedildi · uploads/{name}")


def make_server(port=8000, folder=ROOT / "uploads", max_size=MAX_SIZE):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.folder = folder
    server.manager = downloader.Manager()
    server.max_size = max_size
    return server


if __name__ == "__main__":
    with make_server() as server:
        print(
            f"Video Yükleyici · http://127.0.0.1:{server.server_port} · Çıkış için Ctrl+C"
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
