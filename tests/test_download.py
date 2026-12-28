import unittest
from pathlib import Path
from downloader import Manager, options, platform


class DownloadTests(unittest.TestCase):
    def test_platforms(self):
        for domain, name in [
            ("youtu.be", "YouTube"),
            ("www.instagram.com", "Instagram"),
            ("vm.tiktok.com", "TikTok"),
            ("vimeo.com", "Vimeo"),
            ("dai.ly", "Dailymotion"),
        ]:
            self.assertEqual(platform("https://" + domain + "/test"), name)

    def test_invalid(self):
        for url in [
            "https://youtube.com.evil.example/x",
            "https://youtube.com@localhost/x",
            "http://127.0.0.1/x",
            "file:///tmp/example",
            "https://youtu.be/",
        ]:
            with self.assertRaises(ValueError):
                platform(url)

    def test_busy_and_invalid_quality(self):
        mgr = Manager(Path("."))
        with self.assertRaises(ValueError):
            mgr.start("https://youtu.be/test", 4320)
        mgr.update(phase="busy")
        with self.assertRaises(ValueError):
            mgr.start("https://youtu.be/test", 720)

    def select(self, level, formats):
        selector = options(Path("."), level, None)["format"]
        return list(selector({"formats": formats}))

    def test_resolution(self):
        for w, h in [(3840, 2160), (2160, 3840), (854, 480)]:
            fmt = dict(width=w, height=h, vcodec="h264", acodec="aac")
            self.assertEqual(self.select(min(w, h), [fmt]), [fmt])
        self.assertFalse(self.select(1080, [dict(width=2160, height=3840)]))
        self.assertFalse(self.select(2160, [dict(width=7680, height=4320)]))

    def test_merge(self):
        audio = dict(format_id="a", vcodec="none", acodec="aac", protocol="https")
        video = dict(
            format_id="v",
            vcodec="h264",
            acodec="none",
            protocol="https",
            width=1920,
            height=1080,
        )
        combined = self.select(1080, [audio, video])[0]
        self.assertEqual(combined["requested_formats"], [video, audio])
