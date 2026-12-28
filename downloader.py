"""Akış için tek işlik yerel indirme yöneticisi."""

import os
import shutil
import subprocess
import threading
from pathlib import Path
from urllib.parse import urlsplit

SITES = {
    "YouTube": ("youtube.com", "youtu.be"),
    "Instagram": ("instagram.com",),
    "TikTok": ("tiktok.com",),
    "Vimeo": ("vimeo.com",),
    "Dailymotion": ("dailymotion.com", "dai.ly"),
}
LEVELS = (2160, 1440, 1080, 720, 480)


def platform(url):
    if not isinstance(url, str) or len(url) > 4096 or any(c.isspace() for c in url):
        raise ValueError("Tek bir video bağlantısı gir.")
    parts = urlsplit(url)
    if (
        parts.scheme == "https"
        and parts.username is None
        and parts.port in (443, None)
        and parts.hostname
        and parts.path.strip("/")
    ):
        for site, domains in SITES.items():
            if any(
                parts.hostname == d or parts.hostname.endswith("." + d) for d in domains
            ):
                return site
    raise ValueError("Desteklenen bir HTTPS video bağlantısı gir.")


def downloads():
    android = Path.home() / "storage/downloads"
    if android.is_dir():
        return android / "Akis"
    if os.name == "nt":
        import winreg

        key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
                path = winreg.QueryValueEx(
                    handle, "{374DE290-123F-4565-9164-39C4925E467B}"
                )[0]
                return Path(os.path.expandvars(path)) / "Akis"
        except OSError:
            pass
    elif shutil.which("xdg-user-dir"):
        try:
            path = subprocess.check_output(
                ["xdg-user-dir", "DOWNLOAD"], text=True, timeout=2
            ).strip()
            if Path(path).is_absolute():
                return Path(path) / "Akis"
        except (OSError, subprocess.SubprocessError):
            pass
    return Path.home() / "Downloads/Akis"


def options(folder, level, hook):
    # Tek seçicide hem yatay hem dikey sınırı uygula.
    def select(ctx):
        formats = [
            f
            for f in ctx["formats"]
            if f.get("height")
            and f.get("width")
            and f.get("vcodec") != "none"
            and min(f["height"], f["width"]) <= level
            and max(f["height"], f["width"]) <= (level * 16 + 8) // 9
        ]
        if not formats:
            return
        video = formats[-1]
        audio = next(
            (
                f
                for f in reversed(ctx["formats"])
                if f.get("vcodec") == "none" and f.get("acodec") != "none"
            ),
            None,
        )
        if video.get("acodec") != "none" or not audio:
            yield video
        else:
            yield {
                "format_id": video["format_id"] + "+" + audio["format_id"],
                "ext": "mkv",
                "requested_formats": [video, audio],
                "protocol": video["protocol"] + "+" + audio["protocol"],
            }

    return {
        "format": select,
        "noplaylist": True,
        "playlistend": 1,
        "noprogress": True,
        "match_filter": lambda info, *, incomplete=False: (
            "Canlı yayın" if info.get("is_live") else None
        ),
        "paths": {"home": str(folder)},
        "windowsfilenames": True,
        "outtmpl": "%(title).90B [%(id).40B] %(resolution)s.%(ext)s",
        "overwrites": False,
        "concurrent_fragment_downloads": 4,
        "socket_timeout": 20,
        "retries": 3,
        "fragment_retries": 3,
        "skip_unavailable_fragments": False,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [hook],
        "js_runtimes": {"deno": {}, "node": {}},
    }


class Manager:
    def __init__(self, folder=None):
        self.folder = folder or downloads()
        self.lock = threading.Lock()
        self.state = {"phase": "idle"}

    def snapshot(self):
        with self.lock:
            return dict(self.state, folder=str(self.folder), sites=SITES)

    def update(self, **fields):
        with self.lock:
            self.state.update(fields)

    def start(self, url, level):
        site = platform(url)
        if level not in LEVELS:
            raise ValueError("Geçersiz çözünürlük.")
        with self.lock:
            if self.state["phase"] == "busy":
                raise ValueError("Önce mevcut indirmenin bitmesini bekle.")
            self.state = dict(
                phase="busy", site=site, message="Video bilgileri alınıyor…"
            )
        threading.Thread(target=self.run, args=(url, level), daemon=True).start()

    def progress(self, info):
        size = info.get("total_bytes") or info.get("total_bytes_estimate")
        done = info.get("downloaded_bytes", 0)
        self.update(
            message="İşleniyor…" if info["status"] == "finished" else "İndiriliyor…",
            title=info.get("info_dict", {}).get("title"),
            percent=min(100, round(100 * done / size)) if size else None,
            speed=round((info.get("speed") or 0) / 1048576, 1),
        )

    def run(self, url, level):
        try:
            from yt_dlp import YoutubeDL

            if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
                self.update(
                    phase="error", message="FFmpeg ve ffprobe kurulumu gerekiyor."
                )
                return
            self.folder.mkdir(parents=True, exist_ok=True)
            with YoutubeDL(options(self.folder, level, self.progress)) as ydl:
                info = ydl.extract_info(url, download=True)
                if info and "entries" in info:
                    info = next(iter(info["entries"]), None)
                if not info or not info.get("requested_downloads"):
                    raise ValueError()
                path = Path(info["requested_downloads"][0]["filepath"])
                if not path.is_file():
                    raise ValueError()
                self.update(
                    phase="done", title=path.name, message="Klasöre kaydedildi."
                )
        except ImportError:
            self.update(phase="error", message="yt-dlp kurulumu gerekiyor.")
        except OSError:
            self.update(
                phase="error", message="Klasör iznini ve disk alanını kontrol et."
            )
        except Exception:
            self.update(
                phase="error",
                message="Video alınamadı. Erişim kısıtlı olabilir veya uygun çözünürlük bilgisi bulunamadı.",
            )
